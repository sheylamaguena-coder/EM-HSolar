from flask import Flask, request, redirect, url_for, render_template_string
import mysql.connector
from mysql.connector import Error
from html import escape
import json

app = Flask(__name__)

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "em_hsolar",
    "port": 3306
}

PUISSANCE_PV = 327.2
ENERGIE_JOUR = 1566.7

CATALOGUE = {
    "Panneau solaire monocristallin 400 Wc": "400 Wc",
    "Panneau solaire monocristallin 450 Wc": "450 Wc",
    "Panneau solaire monocristallin 500 Wc": "500 Wc",
    "Panneau solaire monocristallin 550 Wc": "550 Wc",
    "Panneau solaire polycristallin": "Selon modèle",
    "Panneau solaire bifacial": "Selon modèle",
    "Batterie lithium LiFePO4": "Selon modèle",
    "Batterie lithium haute tension": "Selon modèle",
    "Batterie gel solaire": "Selon modèle",
    "Batterie AGM": "Selon modèle",
    "Régulateur MPPT 100/50": "100 V / 50 A",
    "Régulateur MPPT 150/70": "150 V / 70 A",
    "Régulateur MPPT 250/100": "250 V / 100 A",
    "Régulateur PWM": "Selon modèle",
    "Onduleur hybride": "Selon modèle",
    "Onduleur solaire 5 kW": "5 kW",
    "Onduleur solaire 10 kW": "10 kW",
    "Onduleur solaire 20 kW": "20 kW",
    "Onduleur solaire 50 kW": "50 kW",
    "Onduleur solaire 100 kW": "100 kW",
    "Onduleur solaire 140 kW": "140 kW",
    "Micro-onduleur": "Selon modèle",
    "Câble solaire rouge": "Section à déterminer",
    "Câble solaire noir": "Section à déterminer",
    "Câble de batterie": "Section à déterminer",
    "Câble de terre": "Section à déterminer",
    "Connecteur MC4 mâle": "Connecteur",
    "Connecteur MC4 femelle": "Connecteur",
    "Boîte de jonction DC": "Protection DC",
    "Coffret de protection DC": "Protection DC",
    "Coffret de protection AC": "Protection AC",
    "Disjoncteur DC": "Calibre à déterminer",
    "Disjoncteur AC": "Calibre à déterminer",
    "Parafoudre DC": "Protection surtension",
    "Parafoudre AC": "Protection surtension",
    "Fusible photovoltaïque": "Calibre à déterminer",
    "Sectionneur DC": "Coupure DC",
    "Tableau électrique": "Distribution",
    "Compteur d'énergie": "Mesure énergie",
    "Système de monitoring": "Surveillance",
    "Capteur de température": "Mesure température",
    "Capteur d'ensoleillement": "Mesure irradiation",
    "Capteur de tension": "Mesure tension",
    "Capteur de courant": "Mesure courant",
    "Structure de fixation toiture": "Support panneaux",
    "Structure de fixation au sol": "Support panneaux",
    "Rail de fixation": "Support panneaux",
    "Mise à la terre": "Sécurité électrique",
    "Ventilateur de refroidissement": "Refroidissement",
    "Armoire électrique": "Protection équipements",
    "Groupe électrogène de secours": "Secours électrique",
    "Éclairage LED": "Éclairage"
}

BASE = """
<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>EM-HSolar</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<style>
*{box-sizing:border-box}
body{margin:0;background:#071a2e;color:#fff;font-family:Arial,sans-serif}
header{background:#0c2945;padding:18px 24px;border-bottom:1px solid #174767}
header h2{margin:0;color:#35d7e8}
nav{display:flex;flex-wrap:wrap;gap:9px;background:#0b223a;padding:13px}
nav a{color:white;text-decoration:none;background:#153b5c;padding:11px 14px;border-radius:8px}
nav a:hover{background:#087f91}
main{max-width:1250px;margin:auto;padding:24px}
h1{color:#35d7e8}
.card{background:#102d49;border:1px solid #1c4968;border-radius:13px;padding:20px;margin:0 0 18px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}
.stat{font-size:27px;font-weight:bold;color:#35d7e8}
input,select,textarea{width:100%;padding:12px;margin:8px 0 15px;background:#081f35;color:white;border:1px solid #315775;border-radius:8px}
button{padding:12px 18px;background:#08aabd;color:white;border:0;border-radius:8px;font-weight:bold;cursor:pointer}
button:hover{background:#087f91}
table{width:100%;border-collapse:collapse}
td,th{text-align:left;padding:12px;border-bottom:1px solid #31516c}
th{color:#35d7e8}
.badge{display:inline-block;background:#087f91;padding:6px 10px;border-radius:15px;font-size:12px}
.alert{background:#713b22;padding:14px;border-radius:8px;margin-bottom:15px}
footer{text-align:center;color:#91aabd;padding:24px}
</style>
</head>
<body>
<header><h2>☀️ EM-HSolar</h2><p>Gestion du système photovoltaïque EM-GABON</p></header>
<nav>
<a href="/">Tableau de bord</a>
<a href="/simulation">Simulation</a>
<a href="/statistiques">Statistiques</a>
<a href="/equipements">Équipements</a>
<a href="/rapports">Rapports</a>
<a href="/administration">Administration</a>
</nav>
<main>
{% if erreur %}<div class="alert">Erreur : {{ erreur }}</div>{% endif %}
{{ contenu|safe }}
</main>
<footer>EM-HSolar — Prototype de gestion solaire</footer>
</body>
</html>
"""


def connexion():
    return mysql.connector.connect(**DB_CONFIG)


def initialiser_base():
    config = DB_CONFIG.copy()
    config.pop("database")
    conn = mysql.connector.connect(**config)
    cur = conn.cursor()
    cur.execute("CREATE DATABASE IF NOT EXISTS em_hsolar")
    cur.close()
    conn.close()

    conn = connexion()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS simulations (
            id INT AUTO_INCREMENT PRIMARY KEY,
            meteo VARCHAR(50) NOT NULL,
            intensite INT NOT NULL,
            production FLOAT NOT NULL,
            date_simulation DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS equipements (
            id INT AUTO_INCREMENT PRIMARY KEY,
            nom VARCHAR(150) NOT NULL,
            quantite VARCHAR(100) NOT NULL,
            puissance VARCHAR(150) NOT NULL,
            etat VARCHAR(100) NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS rapports (
            id INT AUTO_INCREMENT PRIMARY KEY,
            titre VARCHAR(200) NOT NULL,
            contenu TEXT NOT NULL,
            date_creation DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("SELECT COUNT(*) FROM equipements")
    if cur.fetchone()[0] == 0:
        initial = [
            ("Panneau solaire monocristallin 400 Wc", "818 unités", "400 Wc", "Étudié"),
            ("Batterie lithium LiFePO4", "2 176 kWh", "Stockage", "À vérifier"),
            ("Régulateur MPPT 250/100", "82 unités", "250 V / 100 A", "À vérifier"),
            ("Onduleur solaire 140 kW", "2 unités", "140 kW", "Étudié"),
            ("Structure de fixation au sol", "À déterminer", "Support panneaux", "À définir"),
            ("Coffret de protection DC", "À déterminer", "Protection DC", "À définir")
        ]
        cur.executemany(
            "INSERT INTO equipements (nom,quantite,puissance,etat) VALUES (%s,%s,%s,%s)",
            initial
        )
    conn.commit()
    cur.close()
    conn.close()


def lire_sql(sql, params=()):
    conn = connexion()
    cur = conn.cursor(dictionary=True)
    cur.execute(sql, params)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def executer_sql(sql, params=()):
    conn = connexion()
    cur = conn.cursor()
    cur.execute(sql, params)
    conn.commit()
    cur.close()
    conn.close()


def afficher(contenu, erreur=None):
    return render_template_string(BASE, contenu=contenu, erreur=erreur)


@app.route("/")
def tableau_de_bord():
    try:
        simulations = lire_sql("SELECT COUNT(*) AS n FROM simulations")[0]["n"]
        equipements = lire_sql("SELECT COUNT(*) AS n FROM equipements")[0]["n"]
        rapports = lire_sql("SELECT COUNT(*) AS n FROM rapports")[0]["n"]
        contenu = f"""
        <h1>Tableau de bord</h1>
        <p>Vue générale de l'installation solaire EM-GABON, Mindoubé 2.</p>
        <div class="grid">
          <div class="card"><h3>☀️ Puissance photovoltaïque</h3><div class="stat">{PUISSANCE_PV} kWc</div></div>
          <div class="card"><h3>⚡ Énergie journalière étudiée</h3><div class="stat">{ENERGIE_JOUR} kWh</div></div>
          <div class="card"><h3>🔬 Simulations</h3><div class="stat">{simulations}</div></div>
          <div class="card"><h3>🔋 Équipements</h3><div class="stat">{equipements}</div></div>
          <div class="card"><h3>📄 Rapports</h3><div class="stat">{rapports}</div></div>
        </div>
        <div class="card"><h2>Caractéristiques du projet</h2>
        <p>818 panneaux étudiés de 400 Wc chacun.</p>
        <p>2 onduleurs étudiés de 140 kW chacun.</p>
        <p>Surface estimée : 1 612 m².</p>
        <p>Ces valeurs sont des estimations de l'étude, à vérifier sur site.</p></div>
        """
        return afficher(contenu)
    except Error as e:
        return afficher("<h1>Tableau de bord</h1>", str(e))


@app.route("/simulation", methods=["GET", "POST"])
def simulation():
    resultat = ""
    if request.method == "POST":
        try:
            meteo = request.form.get("meteo", "")
            intensite = int(request.form.get("intensite", "0"))
            facteurs = {"Ensoleillé": 1.0, "Nuageux": 0.65, "Pluvieux": 0.35, "Nuit": 0.0}
            if meteo not in facteurs or not 0 <= intensite <= 100:
                raise ValueError("Vérifie la météo et l'intensité (0 à 100).")
            production = PUISSANCE_PV * intensite / 100 * facteurs[meteo]
            executer_sql(
                "INSERT INTO simulations (meteo,intensite,production) VALUES (%s,%s,%s)",
                (meteo, intensite, production)
            )
            icones = {"Ensoleillé": "☀️", "Nuageux": "⛅", "Pluvieux": "🌧️", "Nuit": "🌙"}
            resultat = f"""
            <div class="card"><h2>{icones[meteo]} Résultat</h2>
            <p>Météo : {escape(meteo)}</p>
            <div class="stat">{production:.2f} kW</div>
            <p>Puissance instantanée théorique estimée.</p>
            <p>Intensité solaire : {intensite}%</p>
            <span class="badge">Simulation enregistrée</span></div>
            """
        except (Error, ValueError) as e:
            resultat = f'<div class="alert">{escape(str(e))}</div>'
    contenu = """
    <h1>Simulation solaire</h1>
    <div class="card"><h2>Conditions météorologiques</h2>
    <form method="POST">
      <label>Météo</label>
      <select name="meteo" required>
        <option value="Ensoleillé">☀️ Ensoleillé</option>
        <option value="Nuageux">⛅ Nuageux</option>
        <option value="Pluvieux">🌧️ Pluvieux</option>
        <option value="Nuit">🌙 Nuit</option>
      </select>
      <label>Intensité solaire (%)</label>
      <input type="number" name="intensite" min="0" max="100" value="100" required>
      <button type="submit">Lancer la simulation</button>
    </form></div>
    """
    return afficher(contenu + resultat)


@app.route("/statistiques")
def statistiques():
    try:
        rows = lire_sql("SELECT meteo,production,date_simulation FROM simulations ORDER BY id")
        labels = [r["date_simulation"].strftime("%d/%m %H:%M") for r in rows]
        values = [float(r["production"]) for r in rows]
        averages = lire_sql("SELECT meteo,AVG(production) AS moyenne FROM simulations GROUP BY meteo")
        table = ""
        for row in averages:
            table += "<tr><td>" + escape(str(row["meteo"])) + "</td><td>" + f'{float(row["moyenne"]):.2f} kW' + "</td></tr>"
        contenu = f"""
        <h1>Statistiques énergétiques</h1>
        <div class="card"><h2>📈 Production selon les simulations</h2>
        <canvas id="graphique"></canvas></div>
        <div class="card"><h2>Production moyenne selon la météo</h2>
        <table><tr><th>Météo</th><th>Production moyenne</th></tr>
        {table if table else '<tr><td colspan="2">Aucune simulation enregistrée.</td></tr>'}
        </table></div>
        <script>
        new Chart(document.getElementById('graphique'), {{
          type:'line',
          data:{{labels:{json.dumps(labels)},datasets:[{{
            label:'Production estimée (kW)',data:{json.dumps(values)},
            borderColor:'#35d7e8',backgroundColor:'rgba(53,215,232,0.15)',
            fill:true,tension:0.3
          }}]}},
          options:{{responsive:true,scales:{{y:{{beginAtZero:true}}}}}}
        }});
        </script>
        """
        return afficher(contenu)
    except Error as e:
        return afficher("<h1>Statistiques</h1>", str(e))


@app.route("/equipements", methods=["GET", "POST"])
def equipements():
    try:
        message = ""
        if request.method == "POST":
            nom = request.form.get("nom", "")
            quantite = request.form.get("quantite", type=int)
            if nom not in CATALOGUE:
                message = "<div class='alert'>Sélectionne un équipement du catalogue.</div>"
            elif quantite is None or quantite < 1:
                message = "<div class='alert'>La quantité doit être au moins égale à 1.</div>"
            else:
                executer_sql(
                    "INSERT INTO equipements (nom,quantite,puissance,etat) VALUES (%s,%s,%s,%s)",
                    (nom, str(quantite) + " unités", CATALOGUE[nom], "À vérifier")
                )
                return redirect(url_for("equipements"))

        rows = lire_sql("SELECT * FROM equipements ORDER BY id DESC")
        options = "".join(
            '<option value="' + escape(n, quote=True) + '">' +
            escape(n) + " — " + escape(p) + "</option>"
            for n, p in CATALOGUE.items()
        )
        icons = ["☀️", "🔋", "⚡", "🔌", "🔗", "🛡️", "🔧"]
        cards = ""
        for i, row in enumerate(rows):
            cards += f"""
            <div class="card">
              <div style="font-size:36px">{icons[i % len(icons)]}</div>
              <h3>{escape(str(row['nom']))}</h3>
              <p><strong>Quantité :</strong> {escape(str(row['quantite']))}</p>
              <p><strong>Puissance / type :</strong> {escape(str(row['puissance']))}</p>
              <span class="badge">{escape(str(row['etat']))}</span>
            </div>
            """
        contenu = f"""
        <h1>🔋 Équipements solaires</h1>
        <p>Inventaire du système photovoltaïque EM-GABON.</p>
        <div class="card"><h2>Ajouter un équipement</h2>
        <form method="POST">
          <label>Choisir dans le catalogue</label>
          <select name="nom" required>
            <option value="">-- Sélectionner un équipement --</option>
            {options}
          </select>
          <label>Quantité</label>
          <input type="number" name="quantite" min="1" placeholder="Exemple : 20" required>
          <button type="submit">Ajouter à l'inventaire</button>
        </form>{message}</div>
        <h2>Liste des équipements enregistrés</h2>
        <div class="grid">{cards if cards else '<div class="card">Aucun équipement.</div>'}</div>
        """
        return afficher(contenu)
    except Error as e:
        return afficher("<h1>Équipements solaires</h1>", str(e))


@app.route("/rapports", methods=["GET", "POST"])
def rapports():
    try:
        message = ""
        if request.method == "POST":
            titre = request.form.get("titre", "").strip()
            texte = request.form.get("contenu", "").strip()
            if not titre or not texte:
                message = "<div class='alert'>Remplis tous les champs.</div>"
            else:
                executer_sql(
                    "INSERT INTO rapports (titre,contenu) VALUES (%s,%s)",
                    (titre, texte)
                )
                return redirect(url_for("rapports"))

        rows = lire_sql("SELECT * FROM rapports ORDER BY id DESC")
        cards = ""
        for row in rows:
            texte_html = escape(str(row["contenu"])).replace("\n", "<br>")
            cards += (
                '<div class="card"><h3>' + escape(str(row["titre"])) +
                "</h3><p>" + texte_html + "</p><small>" +
                escape(str(row["date_creation"])) + "</small></div>"
            )
        contenu = f"""
        <h1>📄 Rapports</h1>
        <div class="card"><h2>Créer un rapport</h2>
        <form method="POST">
          <label>Titre du rapport</label>
          <input name="titre" required>
          <label>Contenu du rapport</label>
          <textarea name="contenu" rows="6" required></textarea>
          <button type="submit">Enregistrer le rapport</button>
        </form>{message}</div>
        <h2>Rapports enregistrés</h2>
        {cards if cards else '<p>Aucun rapport pour le moment.</p>'}
        """
        return afficher(contenu)
    except Error as e:
        return afficher("<h1>Rapports</h1>", str(e))


@app.route("/administration")
def administration():
    try:
        simulations = lire_sql("SELECT COUNT(*) AS n FROM simulations")[0]["n"]
        equipements = lire_sql("SELECT COUNT(*) AS n FROM equipements")[0]["n"]
        rapports = lire_sql("SELECT COUNT(*) AS n FROM rapports")[0]["n"]
        contenu = f"""
        <h1>⚙️ Administration</h1>
        <p>Indicateurs généraux de l'application.</p>
        <div class="grid">
          <div class="card"><h3>Simulations</h3><div class="stat">{simulations}</div></div>
          <div class="card"><h3>Équipements</h3><div class="stat">{equipements}</div></div>
          <div class="card"><h3>Rapports</h3><div class="stat">{rapports}</div></div>
        </div>
        <div class="card"><h2>Informations système</h2>
        <p>Application : EM-HSolar</p>
        <p>Base de données : MySQL</p>
        <p>Site étudié : EM-GABON, Mindoubé 2, Libreville.</p>
        </div>
        """
        return afficher(contenu)
    except Error as e:
        return afficher("<h1>Administration</h1>", str(e))


@app.route("/sante")
def sante():
    try:
        lire_sql("SELECT 1")
        return "EM-HSolar fonctionne et MySQL est connecté."
    except Error as e:
        return "Erreur MySQL : " + escape(str(e)), 500


if __name__ == "__main__":
    try:
        initialiser_base()
        print("Base MySQL et tables prêtes.")
    except Error as e:
        print("ERREUR MYSQL :", e)
        print("Vérifie que MySQL est démarré et que le mot de passe est correct.")

    print("EM-HSolar démarre sur http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=True)