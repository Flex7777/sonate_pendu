import random
from flask import Flask, render_template_string, request, redirect, url_for, session

appli = Flask(__name__)
appli.config["SECRET_KEY"] = "secret"

nb_max_essais = 7
mots = []

with open("dictionnaire.txt", encoding="utf-8") as f:
    tableau_de_mots = [ligne.strip().split(";")[0] for ligne in f if ligne.strip()]

for mot in tableau_de_mots:
    mots.append(mot.upper())


def demarrer_nouvelle_partie():
    session["mot"] = random.choice(mots) if mots else "PYTHON"
    session["lettres_trouvees"] = []
    session["essais_restants"] = nb_max_essais
    session["statut"] = "en_cours"  # en_cours / gagne / perdu


@appli.route("/")
def accueil():
    if "mot" not in session:
        demarrer_nouvelle_partie()

    mot = session.get("mot", "PYTHON")
    lettres_trouvees = session.get("lettres_trouvees", [])
    essais_restants = session.get("essais_restants", nb_max_essais)
    statut = session.get("statut", "en_cours")

    liste_masquee = []
    for caractere in mot:
        if caractere in lettres_trouvees:
            liste_masquee.append(caractere)
        else:
            liste_masquee.append("_")
    mot_masque = " ".join(liste_masquee)

    erreurs = nb_max_essais - essais_restants
    etapes_pendu = [
        """
 +---+
 |   |
     |
     |
     |
     |
=======
""",
        """
 +---+
 |   |
 O   |
     |
     |
     |
=======
""",
        """
 +---+
 |   |
 O   |
 |   |
     |
     |
=======
""",
        """
 +---+
 |   |
 O   |
/|   |
     |
     |
=======
""",
        """
 +---+
 |   |
 O   |
/|\\  |
     |
     |
=======
""",
        """
 +---+
 |   |
 O   |
/|\\  |
/    |
     |
=======
""",
        """
 +---+
 |   |
 O   |
/|\\  |
/ \\  |
     |
=======
""",
    ]
    if erreurs < 0:
        erreurs = 0
    if erreurs >= len(etapes_pendu):
        erreurs = len(etapes_pendu) - 1
    potence_ascii = etapes_pendu[erreurs]

    return render_template_string(
        GABARIT_HTML,
        mot_masque=mot_masque,
        lettres_trouvees=lettres_trouvees,
        essais_restants=essais_restants,
        statut=statut,
        nb_max_essais=nb_max_essais,
        potence_ascii=potence_ascii,
        mot=mot,
    )


@appli.route("/proposer", methods=["POST"])
def proposer():
    mot = session.get("mot")
    lettres_trouvees = session.get("lettres_trouvees", [])
    essais_restants = session.get("essais_restants", nb_max_essais)
    statut = session.get("statut", "en_cours")

    if statut == "en_cours" and mot:
        lettre = request.form.get("lettre", "").strip().upper()

        if len(lettre) == 1 and lettre.isalpha():
            if lettre not in lettres_trouvees:
                lettres_trouvees.append(lettre)
                if lettre not in mot:
                    essais_restants -= 1

                tout_trouve = True
                for c in mot:
                    if c not in lettres_trouvees:
                        tout_trouve = False
                        break

                if tout_trouve:
                    statut = "gagne"
                elif essais_restants <= 0:
                    statut = "perdu"

    session["lettres_trouvees"] = lettres_trouvees
    session["essais_restants"] = essais_restants
    session["statut"] = statut

    return redirect(url_for("accueil"))


@appli.route("/nouveau")
def nouveau():
    demarrer_nouvelle_partie()
    return redirect(url_for("accueil"))


GABARIT_HTML = r"""
<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>Pendu</title>
</head>
<body>
  <h1>Jeu du Pendu</h1>
  <p><a href="{{ url_for('nouveau') }}">Nouvelle partie</a></p>

  <pre>{{ potence_ascii }}</pre>

  <p>Mot : <strong>{{ mot_masque }}</strong></p>
  <p>Tentatives restantes : <strong>{{ essais_restants }}</strong> / {{ nb_max_essais }}</p>

  {% if statut == 'en_cours' %}
    <form method="post" action="{{ url_for('proposer') }}">
      <label>Lettre : <input type="text" name="lettre" maxlength="1" autofocus></label>
      <button type="submit">Proposer</button>
    </form>
  {% elif statut == 'gagne' %}
    <p>Bravo ! Vous avez gagné. Le mot était : <strong>{{ mot }}</strong></p>
  {% else %}
    <p>Dommage ! Vous avez perdu. Le mot était : <strong>{{ mot }}</strong></p>
  {% endif %}

  <p>Lettres essayées : {{ lettres_trouvees|join(', ') if lettres_trouvees else '—' }}</p>
</body>
</html>
"""

if __name__ == "__main__":
    appli.run(debug=True)