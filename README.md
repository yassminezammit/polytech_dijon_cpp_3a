Polytech 3A Robot — Dance Battle

Projet de "Dance Battle" entre deux robots Marty V2.
Chaque robot effectue une chorégraphie définie dans un fichier .dance, envoie ses actions à un serveur arbitre qui calcule les points selon les règles d'un fichier .battle.


Structure du projet

polytech-3a-robot/
├── approbot/               # Application robot/joueur (PyQt6)
│   ├── main.py             # Point d'entrée de l'application
│   ├── ui_window.py        # Fenêtre principale + logique
│   ├── ui_components.py    # Composants visuels (badges, cartes...)
│   ├── robot_hardware.py   # Couche matérielle Marty V2
│   ├── example.dance       # Exemple de fichier chorégraphie
│   └── requirements.txt    # Dépendances Python
│
└── appserver/              # Application serveur/arbitre (Flask)
    ├── server.py           # Serveur HTTP Flask
    ├── battle.py           # Chargement et calcul des règles .battle
    ├── battle.txt          # Fichier de règles de la battle
    ├── client.py           # Client de test du serveur
    └── requirements.txt    # Dépendances Python


Prérequis


Python 3.10 ou supérieur
Robot Marty V2 connecté au même réseau WiFi
Deux terminaux ouverts (un pour l'approbot, un pour le serveur)



Installation

Application Robot (approbot)

bashcd approbot
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Linux/Mac
pip install -r requirements.txt

Application Serveur (appserver)

bashcd appserver
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Linux/Mac
pip install -r requirements.txt


Lancement

1. Lancer le serveur arbitre

bashcd appserver
python server.py

Le serveur démarre sur http://localhost:5000 et charge automatiquement battle.txt.

2. Lancer l'application robot

bashcd approbot
python main.py


Utilisation

Connexion au robot


Cliquer sur Chercher pour scanner le réseau et trouver le robot automatiquement
Ou saisir manuellement l'adresse IP du robot (ex: 192.168.1.77)
Cliquer sur Connecter Robot
La batterie et la couleur détectée s'affichent automatiquement toutes les 5 secondes


Connexion au serveur


Vérifier que l'URL du serveur est correcte (par défaut http://localhost:5000)
Cliquer sur Tester Serveur — le robot est automatiquement enregistré


Contrôle manuel du robot

Déplacements par boutons :

BoutonActionAvancerUn pas en avantReculerUn pas en arrièreGaucheUn pas latéral gaucheDroiteUn pas latéral droitTourner GRotation à gaucheTourner DRotation à droite

Déplacements par clavier :

ToucheActionZ ou ↑AvancerS ou ↓ReculerQ ou ←GaucheD ou →DroiteATourner gaucheETourner droite

Mouvements des bras :

CodeDescriptionALULever bras gaucheARULever bras droitALBBras gauche en arrièreARBBras droit en arrière

Expressions :

CodeDescriptionCouleur LEDXNTNeutreEteintesXSDTristeBleuesXNGEnergeRougesXHPContentVertesXDNEnjoueOrange

Lancer une chorégraphie


Cliquer sur Charger .dance et choisir un fichier .dance
Vérifier l'aperçu de la chorégraphie affiché
Cliquer sur Lancer la Chorégraphie
Le robot exécute automatiquement chaque pas toutes les 5 secondes
Le score s'affiche en temps réel



Format des fichiers

Fichier .dance

Définit la chorégraphie du robot.

SEQ 1
1U        <- 1 pas en avant
2L        <- 2 pas a gauche
1B        <- 1 pas en arriere
ACT
N ARU ALB XNG    <- sur noir : bras droit leve, bras gauche arriere, expression energe
G ALU XHP        <- sur vert : bras gauche leve, expression contente
B XSD            <- sur bleu : expression triste

Directions :


U = avant (Up)
B = arriere (Back)
L = gauche (Left)
R = droite (Right)


Fichier .battle

Definit les regles de calcul des points.

MVS 10          <- nombre de mouvements
[N]             <- section couleur Noir
ALB+ARB=1       <- ET : les deux bras en arriere = +1 point
ALU=-1          <- bras gauche leve = -1 point
XSD=1           <- expression triste = +1 point
[R]             <- section couleur Rouge
ALU,ARU=1       <- OU : au moins un bras leve = +1 point
XNG=3           <- expression energe = +3 points

Operateurs :


+ = ET (les deux conditions doivent etre vraies)
, = OU (au moins une condition doit etre vraie)



API du serveur

Toutes les requetes et reponses sont en JSON.

MethodeRouteDescriptionGET/Verifie que le serveur repond → {"version": "1.2"}POST/helloEnregistre un robot → {"rid": "ABC123"}POST/startDemarre une choregraphie → {"steps": 10}POST/stepEnvoie un pas → {"points": 2}GET/scoreObtient le score → {"points": 12}POST/byeDeconnecte un robot → {}GET/robotsListe tous les robots → {"ABC123": 12}


Couleurs reconnues

CodeCouleurNNoirRRougeGVertBBleu fonceCBleu cielYJaunePMauve