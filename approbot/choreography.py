# choreography.py — Exécution de la chorégraphie

import robot_hardware as hw
from dance_parser import parse_dance


def execute(dance_path: str, max_steps: int, get_color, send_step):
    """
    Exécute la chorégraphie définie dans le fichier .dance.
    
    - dance_path : chemin vers le fichier .dance
    - max_steps  : nombre de mouvements défini par le serveur
    - get_color  : fonction qui retourne la couleur actuelle de la plaque
    - send_step  : fonction qui envoie col/arm/exp au serveur
    """
    dance = parse_dance(dance_path)
    moves = dance["moves"]
    actions = dance["actions"]

    if not moves:
        return

    step_count = 0
    move_index = 0

    while step_count < max_steps:
        move = moves[move_index % len(moves)]
        
        # Déplacement
        direction = move[-1]
        count = int(move[:-1])
        for _ in range(count):
            if direction == "U":
                hw.move_forward()
            elif direction == "B":
                hw.move_backward()
            elif direction == "L":
                hw.move_left()
            elif direction == "R":
                hw.move_right()

        # Couleur détectée
        color = get_color()

        # Expression et bras selon la couleur
        action = actions.get(color, {"arm": "", "exp": "XNT"})
        arm = action["arm"]
        exp = action["exp"]

        # Envoi au serveur
        send_step(color, arm, exp)

        move_index += 1
        step_count += 1