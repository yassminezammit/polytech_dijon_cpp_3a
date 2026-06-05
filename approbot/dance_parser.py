# dance_parser.py — Parser pour les fichiers .dance

def parse_dance(path: str) -> dict:
    """
    Lit un fichier .dance et retourne un dictionnaire :
    {
        "moves": ["1U", "1L", "2B", ...],
        "actions": {
            "N": {"arm": "ARU+ALB", "exp": "XNG"},
            "B": {"arm": "", "exp": "XSD"},
            ...
        }
    }
    """
    moves = []
    actions = {}
    section = None

    with open(path, "r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            if line.startswith("SEQ"):
                section = "SEQ"
            elif line == "ACT":
                section = "ACT"
            elif section == "SEQ":
                moves.append(line)
            elif section == "ACT":
                parts = line.split()
                if len(parts) >= 2:
                    color = parts[0]
                    arms = []
                    exp = "XNT"
                    for p in parts[1:]:
                        if p.startswith("X"):
                            exp = p
                        else:
                            arms.append(p)
                    actions[color] = {
                        "arm": "+".join(arms),
                        "exp": exp
                    }

    return {"moves": moves, "actions": actions}