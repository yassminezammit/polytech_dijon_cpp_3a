# server.py — Serveur arbitre Dance Battle
# Lancer : python server.py

from flask import Flask, jsonify, request
import uuid
import battle as b

b.load_battle("battle.txt")

app = Flask(__name__)
robots = {}


@app.route("/", methods=["GET"])
def home():
    """Vérifie que le serveur répond."""
    return jsonify({"version": "1.2"})


@app.route("/hello", methods=["POST"])
def hello():
    """Enregistre un robot et renvoie son identifiant unique."""
    rid = str(uuid.uuid4())[:8].upper()
    robots[rid] = 0
    print(f"[SERVEUR] Nouveau robot enregistré : {rid}")
    return jsonify({"rid": rid})


@app.route("/start", methods=["POST"])
def start():
    """Déclare le démarrage d'une chorégraphie."""
    data = request.get_json(silent=True) or {}
    rid = data.get("rid")
    if rid not in robots:
        return jsonify({"error": "Robot inconnu"}), 404
    print(f"[SERVEUR] Démarrage chorégraphie pour {rid} — {b.nb_mouvements} pas")
    return jsonify({"steps": b.nb_mouvements})


@app.route("/step", methods=["POST"])
def step():
    """Reçoit un pas du robot et renvoie les points obtenus."""
    data = request.get_json(silent=True) or {}
    rid = data.get("rid")
    col = data.get("col", "")
    arm = data.get("arm", "")
    exp = data.get("exp", "")
    if rid not in robots:
        return jsonify({"error": "Robot inconnu"}), 404
    pts = b.calculate_points(col, arm, exp)
    robots[rid] = robots.get(rid, 0) + pts
    print(f"[SERVEUR] {rid} | col={col} arm={arm} exp={exp} → +{pts} pts (total={robots[rid]})")
    return jsonify({"points": pts})


@app.route("/score", methods=["GET"])
def score():
    """Renvoie le score total d'un robot."""
    rid = request.args.get("rid")
    if rid not in robots:
        return jsonify({"error": "Robot inconnu"}), 404
    print(f"[SERVEUR] Score {rid} : {robots[rid]} pts")
    return jsonify({"points": robots[rid]})


@app.route("/bye", methods=["POST"])
def bye():
    """Déconnecte un robot."""
    data = request.get_json(silent=True) or {}
    rid = data.get("rid")
    if rid in robots:
        print(f"[SERVEUR] Robot {rid} déconnecté. Score final : {robots[rid]} pts")
        del robots[rid]
    return jsonify({})


@app.route("/robots", methods=["GET"])
def list_robots():
    """(bonus) Liste tous les robots et leurs scores."""
    return jsonify(robots)


if __name__ == "__main__":
    app.run(debug=True)