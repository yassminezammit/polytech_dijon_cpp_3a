# robot_hardware.py — Couche matérielle Marty V2

import socket
import concurrent.futures
from martypy import Marty

marty = None
MARTY_PORT = 80

# Constantes joints (identiques au projet de référence)
JOINT_LEFT_ARM   = 6
JOINT_RIGHT_ARM  = 7
ARM_UP           = 60
ARM_BACK         = -60
STEP_LENGTH      = 40
STEP_TIME_MS     = 1500
SIDE_STEP_LENGTH = 100
SIDE_STEP_TIME   = 1000


# ----------------------------------------------------------------- connexion

def connect(ip: str):
    global marty
    try:
        marty = Marty("wifi", ip)
        print(f"[HW] Connecté à Marty @ {ip}")
    except Exception as e:
        marty = None
        print(f"[HW] Erreur connexion : {e}")


def disconnect():
    global marty
    if marty:
        try:
            marty.stop()
        except Exception:
            pass
        marty = None
        print("[HW] Déconnecté")


def is_connected() -> bool:
    return marty is not None


# --------------------------------------------------------- recherche réseau

def _try_ip(ip, port, timeout):
    try:
        with socket.create_connection((ip, port), timeout=timeout):
            return ip
    except (OSError, ConnectionRefusedError):
        return None


def discover_robots(subnet=None, port=MARTY_PORT, timeout=0.3, max_workers=64):
    if subnet is None:
        subnet = _get_local_subnet()
        if subnet is None:
            return []
    candidates = [f"{subnet}.{i}" for i in range(1, 255)]
    found = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as ex:
        futures = {ex.submit(_try_ip, ip, port, timeout): ip for ip in candidates}
        for future in concurrent.futures.as_completed(futures):
            result = future.result()
            if result:
                found.append(result)
    found.sort(key=lambda ip: int(ip.split(".")[-1]))
    return found


def _get_local_subnet():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return ".".join(local_ip.split(".")[:3])
    except Exception:
        return None


# ----------------------------------------------------------------- capteurs

def get_battery_level() -> int:
    if not is_connected():
        return 0
    try:
        val = marty.get_battery_remaining()
        return int(val * 100) if val <= 1.0 else int(val)
    except Exception as e:
        print(f"[HW] get_battery_level erreur : {e}")
        return 0


def get_sensor_color() -> str:
    if not is_connected():
        return "N"
    try:
        hex_color = marty.get_color_sensor_hex("left")
        print(f"Couleur hex : {hex_color}")
        return map_hex(hex_color)
    except Exception as e:
        print(f"[HW] get_sensor_color erreur : {e}")
        return "N"

# Valeurs de référence mesurées sur le robot
COLOR_REFERENCES = {
    "R": (141, 25,  27),   # Rouge
    "P": (163, 34,  48),   # Rose/Mauve
    "Y": (54,  120, 63),   # Jaune arte 1 
   
    "Y2": (55,  120, 76),   # Jaune carte 2
    "G": (52,  46,  34),   # Vert
    "B": (37,  23,  28),   # Bleu foncé
    "C": (82,  79,  93),   # Bleu ciel
    "N": (10,  10,  10),   # Noir
}
ALIAS = {"Y2": "Y"}

def map_hex(hex_color: str) -> str:
    """Trouve la couleur la plus proche par distance euclidienne."""
    try:
        hex_color = hex_color.strip().lstrip("#")[-6:]
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        print(f"RGB : r={r} g={g} b={b}")

        best_color = "N"
        best_dist = float("inf")

        for code, (rr, rg, rb) in COLOR_REFERENCES.items():
            dist = ((r-rr)**2 + (g-rg)**2 + (b-rb)**2) ** 0.5
            if dist < best_dist:
                best_dist = dist
                best_color = code

        best_color = ALIAS.get(best_color, best_color)  # <-- ici
        print(f"Couleur detectee : {best_color} (distance={best_dist:.1f})")
        return best_color

    except Exception as e:
        print(f"[HW] map_hex erreur : {e}")
        return "N"
        return best_color
    

    except Exception as e:
        print(f"[HW] map_hex erreur : {e}")
        return "N"
    
    
def map_rgb(r: int, g: int, b: int) -> str:
    """Associe des valeurs RGB à un code couleur standard."""
    # Noir : tout faible
    if r < 30 and g < 30 and b < 30:
        return "N"
    # Rouge dominant
    if r > g * 1.5 and r > b * 1.5:
        return "R"
    # Vert dominant
    if g > r * 1.2 and g > b * 1.2:
        return "G"
    # Bleu dominant fort → bleu foncé
    if b > r * 2 and b > g * 2:
        return "B"
    # Bleu ciel : bleu + vert
    if b > r * 1.3 and g > r * 1.1:
        return "C"
    # Jaune : rouge + vert
    if r > b * 1.5 and g > b * 1.5:
        return "Y"
    # Mauve : rouge + bleu
    if r > g * 1.2 and b > g * 1.2:
        return "P"
    return "N"


# --------------------------------------------------------------- actionneurs bras

def move_arm_hw(arm_code: str, state: bool):
    """Déplace un bras selon le code ALU/ARU/ALB/ARB."""
    if not is_connected():
        return
    try:
        if arm_code == "ALU":
            marty.move_joint(JOINT_LEFT_ARM, ARM_UP, STEP_TIME_MS)
        elif arm_code == "ARU":
            marty.move_joint(JOINT_RIGHT_ARM, ARM_UP, STEP_TIME_MS)
        elif arm_code == "ALB":
            marty.move_joint(JOINT_LEFT_ARM, ARM_BACK, STEP_TIME_MS)
        elif arm_code == "ARB":
            marty.move_joint(JOINT_RIGHT_ARM, ARM_BACK, STEP_TIME_MS)
        elif not state:
            # Reset ce bras à 0
            if arm_code in ("ALU", "ALB"):
                marty.move_joint(JOINT_LEFT_ARM, 0, STEP_TIME_MS)
            else:
                marty.move_joint(JOINT_RIGHT_ARM, 0, STEP_TIME_MS)
        print(f"[HW] move_arm {arm_code} state={state}")
    except Exception as e:
        print(f"[HW] move_arm_hw erreur : {e}")


def reset_arms():
    """Remet les deux bras à la position neutre."""
    if not is_connected():
        return
    try:
        marty.move_joint(JOINT_LEFT_ARM, 0, STEP_TIME_MS)
        marty.move_joint(JOINT_RIGHT_ARM, 0, STEP_TIME_MS)
    except Exception as e:
        print(f"[HW] reset_arms erreur : {e}")


# --------------------------------------------------------------- expressions

def set_expression_hw(expr_code: str):
    """Applique une expression (yeux + LEDs) au robot."""
    if not is_connected():
        return
    try:
        expressions = {
            "XNT": ("normal",  (0,   0,   0)),
            "XSD": ("sad",     (0,   0,   255)),
            "XNG": ("angry",   (255, 0,   0)),
            "XHP": ("excited", (0,   255, 0)),
            "XDN": ("normal",  (255, 165, 0)),
        }
        if expr_code not in expressions:
            return
        eyes_mode, (r, g, b) = expressions[expr_code]
        marty.eyes(eyes_mode)
        marty.set_leds("eyes", r, g, b)
        print(f"[HW] expression {expr_code}")
    except Exception as e:
        print(f"[HW] set_expression_hw erreur : {e}")


# ----------------------------------------------------------------- déplacements

def walk_forward():
    if not is_connected():
        return
    try:
        marty.walk(1, step_length=STEP_LENGTH, move_time=STEP_TIME_MS)
        print("[HW] walk_forward")
    except Exception as e:
        print(f"[HW] walk_forward erreur : {e}")


def walk_backward():
    if not is_connected():
        return
    try:
        marty.walk(1, step_length=-STEP_LENGTH, move_time=STEP_TIME_MS)
        print("[HW] walk_backward")
    except Exception as e:
        print(f"[HW] walk_backward erreur : {e}")


def walk_left():
    if not is_connected():
        return
    try:
        marty.sidestep("left", step_length=SIDE_STEP_LENGTH, move_time=SIDE_STEP_TIME)
        print("[HW] walk_left")
    except Exception as e:
        print(f"[HW] walk_left erreur : {e}")


def walk_right():
    if not is_connected():
        return
    try:
        marty.sidestep("right", step_length=SIDE_STEP_LENGTH, move_time=SIDE_STEP_TIME)
        print("[HW] walk_right")
    except Exception as e:
        print(f"[HW] walk_right erreur : {e}")


def turn_left():
    if not is_connected():
        return
    try:
        marty.walk(2, step_length=STEP_LENGTH, turn=30, move_time=STEP_TIME_MS)
        print("[HW] turn_left")
    except Exception as e:
        print(f"[HW] turn_left erreur : {e}")


def turn_right():
    if not is_connected():
        return
    try:
        marty.walk(2, step_length=STEP_LENGTH, turn=-30, move_time=STEP_TIME_MS)
        print("[HW] turn_right")
    except Exception as e:
        print(f"[HW] turn_right erreur : {e}")