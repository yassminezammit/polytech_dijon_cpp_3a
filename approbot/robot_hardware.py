from martypy import Marty
import socket
import concurrent.futures

MARTY_PORT = 80
marty = None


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




def _try_ip(ip, port, timeout):
    try:
        with socket.create_connection((ip, port), timeout=timeout):
            return ip
    except (OSError, ConnectionRefusedError):
        return None

def _get_local_subnet():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ".".join(ip.split(".")[:3])
    except Exception:
        return None

def discover_robots(subnet=None, port=MARTY_PORT, timeout=0.3, max_workers=64):
    if subnet is None:
        subnet = _get_local_subnet()
        if subnet is None:
            return []
    candidates = [f"{subnet}.{i}" for i in range(1, 255)]
    found = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as ex:
        results = ex.map(lambda ip: _try_ip(ip, port, timeout), candidates)
    for ip in results:
        if ip:
            found.append(ip)
    return found

MOVE_TIME = 1000  # ms — durée de chaque mouvement

def move_forward():
    if marty:
        marty.walk(1, step_length=40, move_time=MOVE_TIME)

def move_backward():
    if marty:
        marty.walk(1, step_length=-40, move_time=MOVE_TIME)

def move_left():
    if marty:
        marty.sidestep("left", move_time=MOVE_TIME)

def move_right():
    if marty:
        marty.sidestep("right", move_time=MOVE_TIME)

def turn_left():
    if marty:
        marty.walk(1, turn=30, move_time=MOVE_TIME)

def turn_right():
    if marty:
        marty.walk(1, turn=-30, move_time=MOVE_TIME)