battle_rules = {}
nb_mouvements = 0

def load_battle(path):
    global battle_rules, nb_mouvements
    battle_rules = {}
    current_color = None
    with open(path, "r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            if line.startswith("MVS"):
                nb_mouvements = int(line.split()[1])
            elif line.startswith("[") and line.endswith("]"):
                current_color = line[1:-1]
                battle_rules[current_color] = []
            elif "=" in line and current_color:
                combo, pts = line.split("=")
                battle_rules[current_color].append((combo.strip(), int(pts.strip())))


def calculate_points(col, arm, exp):
    points = 0
    rules = battle_rules.get(col, [])
    moves = arm.split("+") if arm else []
    all_actions = moves + [exp]
    for combo, pts in rules:
        parts_or = [p.strip() for p in combo.split(",")]
        parts_and = [p.strip() for p in combo.split("+")]
        if "," in combo:
            if any(a in all_actions for a in parts_or):
                points += pts
        elif "+" in combo:
            if all(a in all_actions for a in parts_and):
                points += pts
        else:
            if combo in all_actions:
                points += pts
    return points

