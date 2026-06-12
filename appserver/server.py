from flask import Flask,jsonify, request
import uuid
import battle as b


b.load_battle("battle.txt")

app = Flask(__name__)
robots={}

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
    return str(b.nb_mouvements)

@app.route("/step", methods=["POST"])
def step():
    rid = request.form.get("rid")
    col = request.form.get("col")
    arm = request.form.get("arm")
    exp = request.form.get("exp")
    print(f"[SERVEUR] {rid} | col={col} arm={arm} exp={exp}")
    pts = b.calculate_points(col, arm, exp)
    robots[rid] = robots.get(rid, 0) + pts
    print(f"[SERVEUR] Points pour ce pas: {pts} | Total: {robots[rid]}")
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
    app.run(debug=True)