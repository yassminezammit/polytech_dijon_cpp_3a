# ui_window.py — Fenêtre principale de l'application AppRobot

import sys
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLineEdit, QLabel, QGroupBox
)
from PyQt6.QtCore import Qt
import robot_hardware as hw


class AppRobotWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AppRobot — Dance Battle")
        self.setMinimumSize(600, 400)
        self._build_ui()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # --- Connexion ---
        grp_connect = QGroupBox("Connexion robot")
        row = QHBoxLayout(grp_connect)
        self.ip_input = QLineEdit()
        self.ip_input.setPlaceholderText("Adresse IP du robot")
        self.btn_connect = QPushButton("Connecter")
        self.btn_disconnect = QPushButton("Déconnecter")
        self.lbl_status = QLabel("Non connecté")
        self.btn_connect.clicked.connect(self._on_connect)
        self.btn_disconnect.clicked.connect(self._on_disconnect)
        row.addWidget(self.ip_input)
        row.addWidget(self.btn_connect)
        row.addWidget(self.btn_disconnect)
        row.addWidget(self.lbl_status)
        layout.addWidget(grp_connect)

        # --- Pilotage ---
        grp_move = QGroupBox("Pilotage (clavier : Z Q S D R)")
        grid = QVBoxLayout(grp_move)
        row1 = QHBoxLayout()
        row2 = QHBoxLayout()
        row3 = QHBoxLayout()
        self.btn_forward  = QPushButton("Avancer (Z)")
        self.btn_backward = QPushButton("Reculer (S)")
        self.btn_left     = QPushButton("Gauche (Q)")
        self.btn_right    = QPushButton("Droite (D)")
        self.btn_turn_l   = QPushButton("Tourner G (A)")
        self.btn_turn_r   = QPushButton("Tourner D (E)")
        self.btn_forward.clicked.connect(hw.move_forward)
        self.btn_backward.clicked.connect(hw.move_backward)
        self.btn_left.clicked.connect(hw.move_left)
        self.btn_right.clicked.connect(hw.move_right)
        self.btn_turn_l.clicked.connect(hw.turn_left)
        self.btn_turn_r.clicked.connect(hw.turn_right)
        row1.addWidget(self.btn_forward)
        row2.addWidget(self.btn_left)
        row2.addWidget(self.btn_backward)
        row2.addWidget(self.btn_right)
        row3.addWidget(self.btn_turn_l)
        row3.addWidget(self.btn_turn_r)
        grid.addLayout(row1)
        grid.addLayout(row2)
        grid.addLayout(row3)
        layout.addWidget(grp_move)

    def _on_connect(self):
        ip = self.ip_input.text().strip()
        if ip:
            hw.connect(ip)
            if hw.is_connected():
                self.lbl_status.setText(f"Connecté à {ip}")
            else:
                self.lbl_status.setText("Échec connexion")

    def _on_disconnect(self):
        hw.disconnect()
        self.lbl_status.setText("Non connecté")

    def keyPressEvent(self, event):
        key = event.key()
        if key == Qt.Key.Key_Z:
            hw.move_forward()
        elif key == Qt.Key.Key_S:
            hw.move_backward()
        elif key == Qt.Key.Key_Q:
            hw.move_left()
        elif key == Qt.Key.Key_D:
            hw.move_right()
        elif key == Qt.Key.Key_A:
            hw.turn_left()
        elif key == Qt.Key.Key_E:
            hw.turn_right()