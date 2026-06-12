# ui_window.py — Fenêtre principale + thread hardware

import threading
import requests
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QGroupBox, QProgressBar,
    QFileDialog, QTextEdit, QGridLayout, QStatusBar, QMessageBox
)
from PyQt6.QtCore import Qt, QTimer, QThread

import robot_hardware as hw
from ui_components import (
    COLORS, EXPRESSIONS, MOVES, STYLESHEET,
    ColorBadge, StatCard, parse_dance_file
)


class MoveThread(QThread):
    def __init__(self, step_code, arms, expr):
        super().__init__()
        self.step_code = step_code
        self.arms = arms
        self.expr = expr

    def run(self):
        # 1. Déplacement
        direction = self.step_code[-1]
        count = int(self.step_code[:-1])
        for _ in range(count):
            if direction == "U":
                hw.walk_forward()
            elif direction == "B":
                hw.walk_backward()
            elif direction == "L":
                hw.walk_left()
            elif direction == "R":
                hw.walk_right()

        # 2. Reset bras
        for code in MOVES:
            hw.move_arm_hw(code, False)

        # 3. Lever les bras demandés
        for arm_code in self.arms:
            hw.move_arm_hw(arm_code, True)

        # 4. Expression
        hw.set_expression_hw(self.expr)


class AppRobotWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AppRobot - Dance Battle")
        self.setMinimumSize(900, 700)

        self.robot_ip = ""
        self.server_url = ""
        self.robot_id = None
        self.dance_steps = []
        self.dance_act = {}
        self.current_step = 0
        self.max_steps = 0
        self.score = 0
        self.selected_arms = []
        self.selected_expr = "XNT"
        self.choreography_running = False
        self._hw_threads = []

        self.setStyleSheet(STYLESHEET)
        self._build_ui()
        self._update_status("Systeme pret.")

        self.poll_timer = QTimer(self)
        self.poll_timer.setInterval(5000)
        self.poll_timer.timeout.connect(self._poll_robot)

    # ------------------------------------------------------------------ UI --

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(15, 15, 15, 15)
        root.setSpacing(15)

        # ---- Sidebar ----
        sidebar = QVBoxLayout()

        conn_group = QGroupBox("Connexion robot")
        cg = QVBoxLayout(conn_group)
        self.ip_input = QLineEdit()
        self.ip_input.setPlaceholderText("Ex: 192.168.1.42")
        ip_row = QHBoxLayout()
        self.btn_discover = QPushButton("Chercher")
        self.btn_discover.clicked.connect(self._discover_robots)
        ip_row.addWidget(self.ip_input)
        ip_row.addWidget(self.btn_discover)
        self.btn_connect = QPushButton("Connecter Robot")
        self.btn_connect.setObjectName("btn_connect")
        self.btn_connect.clicked.connect(self._connect_robot)
        cg.addLayout(ip_row)
        cg.addWidget(self.btn_connect)
        sidebar.addWidget(conn_group)

        bat_group = QGroupBox("Batterie")
        bg = QVBoxLayout(bat_group)
        self.bat_bar = QProgressBar()
        bg.addWidget(self.bat_bar)
        sidebar.addWidget(bat_group)

        color_group = QGroupBox("Capteur Couleur")
        colg = QVBoxLayout(color_group)
        self.color_badge = ColorBadge("?", "Attente...", "#888780")
        colg.addWidget(self.color_badge)
        sidebar.addWidget(color_group)

        srv_group = QGroupBox("Serveur Arbitre")
        sg = QVBoxLayout(srv_group)
        self.server_input = QLineEdit("http://localhost:5000")
        btn_test = QPushButton("Tester Serveur")
        btn_test.clicked.connect(self._test_server)
        sg.addWidget(self.server_input)
        sg.addWidget(btn_test)
        sidebar.addWidget(srv_group)

        sidebar.addStretch()
        root.addLayout(sidebar, 0)

        # ---- Zone principale ----
        main_layout = QVBoxLayout()

        # Choregraphie
        dance_group = QGroupBox("Choregraphie")
        dg = QVBoxLayout(dance_group)
        self.dance_preview = QTextEdit()
        self.dance_preview.setFixedHeight(80)
        self.dance_preview.setReadOnly(True)
        dg.addWidget(self.dance_preview)
        btn_row = QHBoxLayout()
        btn_load = QPushButton("Charger .dance")
        btn_load.clicked.connect(self._load_dance)
        self.btn_start_choreo = QPushButton("Lancer la Choregraphie")
        self.btn_start_choreo.setObjectName("btn_launch")
        self.btn_start_choreo.setEnabled(False)
        self.btn_start_choreo.clicked.connect(self._start_choreography)
        btn_row.addWidget(btn_load)
        btn_row.addWidget(self.btn_start_choreo)
        dg.addLayout(btn_row)
        main_layout.addWidget(dance_group)

        # ---- Deplacements ----
        move_group = QGroupBox("Deplacements  (clavier: Z=avant  S=arriere  Q=gauche  D=droite  A=tourner G  E=tourner D)")
        mg = QGridLayout(move_group)
        mg.setSpacing(6)

        btn_av = QPushButton("Avancer")
        btn_re = QPushButton("Reculer")
        btn_ga = QPushButton("Gauche")
        btn_dr = QPushButton("Droite")
        btn_tg = QPushButton("Tourner G")
        btn_td = QPushButton("Tourner D")

        for b in [btn_av, btn_re, btn_ga, btn_dr, btn_tg, btn_td]:
            b.setMinimumHeight(35)

        btn_av.clicked.connect(self._move_forward)
        btn_re.clicked.connect(self._move_backward)
        btn_ga.clicked.connect(self._move_left)
        btn_dr.clicked.connect(self._move_right)
        btn_tg.clicked.connect(self._turn_left)
        btn_td.clicked.connect(self._turn_right)

        #        col0      col1      col2
        mg.addWidget(btn_tg, 0, 0)
        mg.addWidget(btn_av, 0, 1)
        mg.addWidget(btn_td, 0, 2)
        mg.addWidget(btn_ga, 1, 0)
        mg.addWidget(btn_re, 1, 1)
        mg.addWidget(btn_dr, 1, 2)

        main_layout.addWidget(move_group)

        # Mouvements bras
        arms_group = QGroupBox("Mouvements bras (manuel)")
        ag = QGridLayout(arms_group)
        self.arm_buttons = {}
        for code, r, c in [("ALU", 0, 0), ("ARU", 0, 1), ("ALB", 1, 0), ("ARB", 1, 1)]:
            btn = QPushButton(f"{code} : {MOVES[code]}")
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, cd=code: self._toggle_arm(cd, checked))
            ag.addWidget(btn, r, c)
            self.arm_buttons[code] = btn
        main_layout.addWidget(arms_group)

        # Expression faciale
        expr_group = QGroupBox("Expression Faciale (manuel)")
        eg = QHBoxLayout(expr_group)
        self.expr_buttons = {}
        for code, (name, color) in EXPRESSIONS.items():
            btn = QPushButton(f"{code}\n{name}")
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, cd=code: self._select_expr(cd))
            self.expr_buttons[code] = btn
            eg.addWidget(btn)
        main_layout.addWidget(expr_group)

        # Stats
        stats_row = QHBoxLayout()
        self.stat_step  = StatCard("Pas", "0 / 0")
        self.stat_score = StatCard("Score", "0 pts", "#3B6D11")
        stats_row.addWidget(self.stat_step)
        stats_row.addWidget(self.stat_score)
        main_layout.addLayout(stats_row)

        self.btn_send = QPushButton("ENVOYER LE PAS MANUELLEMENT")
        self.btn_send.setFixedHeight(40)
        self.btn_send.clicked.connect(self._send_step_manual)
        main_layout.addWidget(self.btn_send)

        root.addLayout(main_layout, 1)

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

    # ----------------------------------------------------------- LOGIQUE ---

    def _update_status(self, msg):
        self.status_bar.showMessage(f"  {msg}")

    def _discover_robots(self):
        self._update_status("Recherche des robots...")
        self.btn_discover.setEnabled(False)
        QApplication.processEvents()
        found = hw.discover_robots()
        self.btn_discover.setEnabled(True)
        if not found:
            self._update_status("Aucun robot trouve.")
            return
        self.ip_input.setText(found[0])
        self._update_status(f"Robot trouve : {found[0]}")

    def _connect_robot(self):
        ip = self.ip_input.text().strip()
        if not ip:
            return
        try:
            hw.disconnect()
            hw.connect(ip)
            self.robot_ip = ip
            level = hw.get_battery_level()
            self.bat_bar.setValue(level)
            self._update_status(f"Robot connecte ({ip}) — batterie {level}%")
            self.poll_timer.start()
        except Exception as e:
            self._update_status(f"Erreur connexion : {e}")

    def _poll_robot(self):
        if not hw.is_connected():
            return
        try:
            self.bat_bar.setValue(hw.get_battery_level())
        except Exception:
            pass
        try:
            col_code = hw.get_sensor_color()
            info = COLORS.get(col_code, ("#888780", "Inconnue"))
            self.color_badge.update_color(col_code, info[1], info[0])
        except Exception:
            pass

    def _test_server(self):
        url = self.server_input.text().strip()
        try:
            r = requests.get(url + "/", timeout=2)
            self.server_url = url
            data = r.json()
            self._update_status(f"Serveur OK (v{data.get("version", "?")}) — enregistrement...")
            self._register_robot()
        except Exception:
            self._update_status("Serveur introuvable.")

    def _register_robot(self):
        try:
            r = requests.post(self.server_url + "/hello", timeout=2)
            self.robot_id = r.json().get("rid", "").strip()
            self._update_status(f"Robot enregistre — ID : {self.robot_id}")
        except Exception as e:
            self._update_status(f"Erreur enregistrement : {e}")

    def _load_dance(self):
        path, _ = QFileDialog.getOpenFileName(self, "Ouvrir Dance", "", "*.dance")
        if not path:
            return
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
        self.dance_steps, self.dance_act = parse_dance_file(content)
        self.current_step = 0
        self.score = 0
        self.stat_score.set_value("0 pts")
        self.stat_step.set_value("0 / ?")
        preview = f"Pas ({len(self.dance_steps)}) : " + "  ".join(self.dance_steps)
        if self.dance_act:
            preview += "\n\nACT :"
            for col, rule in self.dance_act.items():
                preview += f"\n  {col} -> bras={rule['arms']}  expr={rule['expr']}"
        self.dance_preview.setPlainText(preview)
        self.btn_start_choreo.setEnabled(True)
        self._update_status(f"Choregraphie chargee — {len(self.dance_steps)} pas.")

    def _start_choreography(self):
        if not self.server_url or not self.robot_id:
            QMessageBox.warning(self, "Erreur", "Connectez-vous d'abord au serveur arbitre.")
            return
        if not self.dance_steps:
            QMessageBox.warning(self, "Erreur", "Chargez d'abord un fichier .dance.")
            return
        try:
            r = requests.post(self.server_url + "/start", json={"rid": self.robot_id}, timeout=2)
            self.max_steps = int(r.json().get("steps", 10))
        except Exception as e:
            self._update_status(f"Erreur /start : {e}")
            return
        self.current_step = 0
        self.score = 0
        self.stat_step.set_value(f"0 / {self.max_steps}")
        self.stat_score.set_value("0 pts")
        self.choreography_running = True
        self.btn_start_choreo.setEnabled(False)
        self._update_status(f"Choregraphie lancee — {self.max_steps} pas attendus.")
        self.choreo_timer = QTimer(self)
        self.choreo_timer.setInterval(5000)
        self.choreo_timer.timeout.connect(self._execute_next_step)
        self.choreo_timer.start()

    def _execute_next_step(self):
        if self.current_step >= self.max_steps or not self.dance_steps:
            self._end_choreography()
            return
        step_index = self.current_step % len(self.dance_steps)
        step_code  = self.dance_steps[step_index]
        col_code = hw.get_sensor_color() if hw.is_connected() else "N"
        info = COLORS.get(col_code, ("#888780", "Inconnue"))
        self.color_badge.update_color(col_code, info[1], info[0])
        rule = self.dance_act.get(col_code, {"arms": [], "expr": "XNT"})
        arms = rule["arms"]
        expr = rule["expr"]
        for code, btn in self.arm_buttons.items():
            btn.setChecked(code in arms)
        self.selected_expr = expr
        for c, btn in self.expr_buttons.items():
            btn.setChecked(c == expr)
        if hw.is_connected():
            self._hw_threads = [t for t in self._hw_threads if t.isRunning()]
            thread = MoveThread(step_code, arms, expr)
            self._hw_threads.append(thread)
            thread.start()
        arm_str = "+".join(arms) if arms else "XNT"
        try:
            r = requests.post(
                self.server_url + "/step",
                json={"rid": self.robot_id, "col": col_code, "arm": arm_str, "exp": expr},
                timeout=2
            )
            pts = int(r.json().get("points", 0))
            self.score += pts
            self.current_step += 1
            self.stat_step.set_value(f"{self.current_step} / {self.max_steps}")
            self.stat_score.set_value(f"{self.score} pts")
            self._update_status(
                f"Pas {self.current_step}/{self.max_steps} | "
                f"col={col_code} bras={arm_str} expr={expr} | +{pts} pts"
            )
        except Exception as e:
            self._update_status(f"Erreur /step : {e}")
            self._end_choreography()

    def _end_choreography(self):
        self.choreo_timer.stop()
        self.choreography_running = False
        for t in self._hw_threads:
            if t.isRunning():
                t.wait(2000)
        self._hw_threads.clear()
        self.btn_start_choreo.setEnabled(True)
        try:
            r = requests.get(self.server_url + "/score", params={"rid": self.robot_id}, timeout=2)
            final = int(r.json().get("points", 0))
            self.stat_score.set_value(f"{final} pts")
            self._update_status(f"Choregraphie terminee ! Score final : {final} pts")
        except Exception:
            self._update_status("Choregraphie terminee.")
        self._send_bye()

    def _send_bye(self):
        if self.server_url and self.robot_id:
            try:
                requests.post(self.server_url + "/bye", json={"rid": self.robot_id}, timeout=2)
                self.robot_id = None
            except Exception:
                pass

    def _toggle_arm(self, code, checked):
        if checked:
            if code not in self.selected_arms:
                self.selected_arms.append(code)
        else:
            if code in self.selected_arms:
                self.selected_arms.remove(code)
        hw.move_arm_hw(code, checked)

    def _select_expr(self, code):
        self.selected_expr = code
        for c, btn in self.expr_buttons.items():
            btn.setChecked(c == code)
        hw.set_expression_hw(code)

    def _send_step_manual(self):
        if not self.server_url or not self.robot_id:
            self._update_status("Erreur: serveur non configure.")
            return
        col_code = hw.get_sensor_color() if hw.is_connected() else "N"
        info = COLORS.get(col_code, ("#888780", "Inconnue"))
        self.color_badge.update_color(col_code, info[1], info[0])
        arm_str = "+".join(self.selected_arms) if self.selected_arms else "XNT"
        try:
            r = requests.post(
                self.server_url + "/step",
                json={"rid": self.robot_id, "col": col_code, "arm": arm_str, "exp": self.selected_expr},
                timeout=2
            )
            pts = int(r.json().get("points", 0))
            self.score += pts
            self.current_step += 1
            self.stat_step.set_value(f"{self.current_step} / {self.max_steps or '?'}")
            self.stat_score.set_value(f"{self.score} pts")
            self._update_status(f"Pas envoye ! +{pts} pts (total : {self.score})")
        except Exception as e:
            self._update_status(f"Erreur d'envoi: {e}")

    # --------------------------------------------------------- DEPLACEMENTS ---

    def _move_forward(self):
        self._update_status("Avancer")
        threading.Thread(target=hw.walk_forward, daemon=True).start()

    def _move_backward(self):
        self._update_status("Reculer")
        threading.Thread(target=hw.walk_backward, daemon=True).start()

    def _move_left(self):
        self._update_status("Gauche")
        threading.Thread(target=hw.walk_left, daemon=True).start()

    def _move_right(self):
        self._update_status("Droite")
        threading.Thread(target=hw.walk_right, daemon=True).start()

    def _turn_left(self):
        self._update_status("Tourner gauche")
        threading.Thread(target=hw.turn_left, daemon=True).start()

    def _turn_right(self):
        self._update_status("Tourner droite")
        threading.Thread(target=hw.turn_right, daemon=True).start()

    def keyPressEvent(self, event):
        key = event.key()
        if key in (Qt.Key.Key_Up, Qt.Key.Key_Z):
            self._move_forward()
        elif key in (Qt.Key.Key_Down, Qt.Key.Key_S):
            self._move_backward()
        elif key in (Qt.Key.Key_Left, Qt.Key.Key_Q):
            self._move_left()
        elif key in (Qt.Key.Key_Right, Qt.Key.Key_D):
            self._move_right()
        elif key == Qt.Key.Key_A:
            self._turn_left()
        elif key == Qt.Key.Key_E:
            self._turn_right()
        else:
            super().keyPressEvent(event)

    def closeEvent(self, event):
        self._send_bye()
        self.poll_timer.stop()
        hw.disconnect()
        event.accept()