from flask import Flask, request
import uuid

app = Flask(__name__)

robots = {}       # rid -> score
battle_rules = {} # couleur -> liste de règles
nb_mouvements = 10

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

@app.route("/")
def home():
    return "1.2"

@app.route("/hello", methods=["POST"])
def hello():
    rid = str(uuid.uuid4())[:8].upper()
    robots[rid] = 0
    print(f"[SERVEUR] Nouveau robot enregistré : {rid}")
    return rid

@app.route("/start", methods=["POST"])
def start():
    rid = request.form.get("rid")
    print(f"[SERVEUR] Démarrage chorégraphie pour {rid}")
    return str(nb_mouvements)

@app.route("/step", methods=["POST"])
def step():
    rid = request.form.get("rid")
    col = request.form.get("col")
    arm = request.form.get("arm")
    exp = request.form.get("exp")
    print(f"[SERVEUR] {rid} | col={col} arm={arm} exp={exp}")
    pts = calculate_points(col, arm, exp)
    robots[rid] = robots.get(rid, 0) + pts
    print(f"[SERVEUR] Points ce pas: {pts} | Total: {robots[rid]}")
    return str(pts)

@app.route("/score", methods=["GET"])
def score():
    rid = request.args.get("rid")
    return str(robots.get(rid, 0))

@app.route("/bye", methods=["POST"])
def bye():
    rid = request.form.get("rid")
    if rid in robots:
        print(f"[SERVEUR] Robot {rid} déconnecté. Score final: {robots[rid]}")
        del robots[rid]
    return ""

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)