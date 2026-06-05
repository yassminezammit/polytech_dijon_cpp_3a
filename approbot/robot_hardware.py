from martypy import Marty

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