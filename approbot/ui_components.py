# ui_components.py — Widgets réutilisables de l'interface

from PyQt6.QtWidgets import QLabel, QFrame, QVBoxLayout
from PyQt6.QtCore import Qt


COLORS = {
    "N": ("#2C2C2A", "Noir"),
    "P": ("#993556", "Mauve"),
    "B": ("#185FA5", "Bleu foncé"),
    "Y": ("#BA7517", "Jaune"),
    "C": ("#378ADD", "Bleu ciel"),
    "G": ("#639922", "Vert"),
    "R": ("#E24B4A", "Rouge"),
}

EXPRESSIONS = {
    "XNT": ("Neutre",  "#888780"),
    "XSD": ("Triste",  "#378ADD"),
    "XNG": ("Énervé",  "#E24B4A"),
    "XHP": ("Content", "#639922"),
    "XDN": ("Enjoué",  "#534AB7"),
}

MOVES = {
    "ALU": "Bras gauche ↑",
    "ARU": "Bras droit ↑",
    "ALB": "Bras gauche ↙",
    "ARB": "Bras droit ↘",
}

STYLESHEET = """
QMainWindow, QWidget {
    background-color: #F8F7F4;
    font-family: 'Segoe UI', sans-serif;
    font-size: 13px;
    color: #2C2C2A;
}
QGroupBox {
    border: 0.5px solid #D3D1C7;
    border-radius: 8px;
    background: #FFFFFF;
    margin-top: 16px;
    padding: 10px;
    font-weight: 500;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 6px;
    color: #5F5E5A;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}
QLineEdit {
    border: 0.5px solid #D3D1C7;
    border-radius: 6px;
    padding: 6px 10px;
    background: #FFFFFF;
    color: #2C2C2A;
    font-size: 13px;
}
QPushButton {
    border: 0.5px solid #D3D1C7;
    border-radius: 6px;
    padding: 7px 14px;
    background: #FFFFFF;
    color: #2C2C2A;
    font-size: 12px;
    font-weight: 500;
}
QPushButton:hover { background: #F1EFE8; }
QPushButton:checked {
    background: #EBE9E0;
    border-color: #534AB7;
}
QPushButton#btn_connect {
    background: #534AB7;
    color: #EEEDFE;
}
QPushButton#btn_launch {
    background: #3B6D11;
    color: #EAF3DE;
}
QPushButton#btn_launch:disabled {
    background: #C5D9B5;
    color: #8FAF7A;
}
QProgressBar {
    border: none;
    border-radius: 4px;
    background: #D3D1C7;
    height: 8px;
    text-align: center;
}
QProgressBar::chunk {
    border-radius: 4px;
    background: #639922;
}
QTextEdit {
    border: 0.5px solid #D3D1C7;
    border-radius: 8px;
    background: #FFFFFF;
    font-family: 'Consolas', monospace;
}
"""


class ColorBadge(QLabel):
    def __init__(self, code="?", name="Inconnue", hex_color="#888780"):
        super().__init__()
        self.update_color(code, name, hex_color)

    def update_color(self, code, name, hex_color):
        self.setText(f"  {code} — {name}  ")
        self.setStyleSheet(
            f"background-color: {hex_color}22; color: {hex_color}; "
            f"border: 1px solid {hex_color}66; border-radius: 6px; "
            f"padding: 4px 10px; font-weight: 500;"
        )


class StatCard(QFrame):
    def __init__(self, label, value, accent="#534AB7"):
        super().__init__()
        self.setStyleSheet(
            "QFrame { background: #FFFFFF; border: 0.5px solid #D3D1C7; border-radius: 8px; }"
        )
        layout = QVBoxLayout(self)
        lbl = QLabel(label)
        lbl.setStyleSheet("font-size: 11px; color: #888780; border: none;")
        layout.addWidget(lbl)
        self.value_lbl = QLabel(value)
        self.value_lbl.setStyleSheet(
            f"font-size: 20px; font-weight: 600; color: {accent}; border: none;"
        )
        layout.addWidget(self.value_lbl)

    def set_value(self, v):
        self.value_lbl.setText(str(v))


def parse_dance_file(content):
    """Parse un fichier .dance et retourne (steps, act)."""
    steps = []
    act = {}
    in_act = False

    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("SEQ"):
            in_act = False
            continue
        if line == "ACT":
            in_act = True
            continue

        if not in_act:
            steps.append(line)
        else:
            parts = line.split()
            if not parts:
                continue
            color = parts[0]
            arms = [p for p in parts[1:] if p in MOVES]
            expr_list = [p for p in parts[1:] if p in EXPRESSIONS]
            expr = expr_list[0] if expr_list else "XNT"
            act[color] = {"arms": arms, "expr": expr}

    return steps, act