"""Interface web Flask du projet d'ordonnancement chirurgical par AG.

Permet de parametrer le jeu de donnees et les hyperparametres de l'algorithme
genetique depuis un formulaire, de lancer l'optimisation, et d'afficher les
resultats (Gantt avant/apres, convergence, occupation des ressources, tableau
detaille du planning et, en option, une analyse de robustesse sur plusieurs
executions) directement dans le navigateur.
"""

import os
import sys
import time
import uuid

import numpy as np
from flask import Flask, render_template, request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from probleme import generer_jeu_de_donnees, decoder_planning, evaluer_planning, NOM_PRIORITE  # noqa: E402
from algorithme_genetique import executer_ga  # noqa: E402
from references import planning_aleatoire, planning_glouton  # noqa: E402
from visualisation import (  # noqa: E402
    figure_gantt_comparaison,
    figure_convergence,
    figure_boxplot_comparaison,
    figure_occupation_ressources,
    minutes_vers_heure,
)

BASE_DIR = os.path.dirname(__file__)
DOSSIER_IMG = os.path.join(BASE_DIR, "static", "img")
os.makedirs(DOSSIER_IMG, exist_ok=True)

app = Flask(__name__)

VALEURS_DEFAUT = {
    "n_interventions": 24,
    "n_salles": 4,
    "n_chirurgiens": 5,
    "duree_salle": 480,
    "graine_donnees": 42,
    "taille_pop": 150,
    "n_generations": 150,
    "taux_mutation": 0.05,
    "taille_tournoi": 3,
    "elitisme": 5,
    "graine_ga": 0,
    "n_repetitions": 1,
}


def _lire_params(form):
    p = dict(VALEURS_DEFAUT)
    for cle in ("n_interventions", "n_salles", "n_chirurgiens", "duree_salle",
                "graine_donnees", "taille_pop", "n_generations", "taille_tournoi",
                "elitisme", "graine_ga", "n_repetitions"):
        if cle in form and form[cle].strip():
            p[cle] = int(form[cle])
    if "taux_mutation" in form and form["taux_mutation"].strip():
        p["taux_mutation"] = float(form["taux_mutation"])
    p["n_repetitions"] = max(1, min(50, p["n_repetitions"]))
    return p


def _nettoyer_vieilles_images(garder):
    for nom in os.listdir(DOSSIER_IMG):
        if nom not in garder:
            try:
                os.remove(os.path.join(DOSSIER_IMG, nom))
            except OSError:
                pass


def _planning_detaille(planning, donnees):
    lignes = sorted(planning, key=lambda b: (b["salle"], b["debut"]))
    details = []
    for bloc in lignes:
        details.append({
            "intervention": bloc["nom"],
            "salle": donnees["salles"][bloc["salle"]]["nom"],
            "chirurgien": f"Chirurgien {bloc['chirurgien'] + 1}",
            "priorite": NOM_PRIORITE[bloc["priorite"]],
            "debut": minutes_vers_heure(bloc["debut"]),
            "fin": minutes_vers_heure(bloc["fin"]),
            "attente": max(0, round(bloc["debut"] - bloc["temps_pret"])),
        })
    return details


@app.route("/")
def accueil():
    return render_template("index.html", params=VALEURS_DEFAUT)


@app.route("/executer", methods=["POST"])
def executer():
    p = _lire_params(request.form)

    donnees = generer_jeu_de_donnees(
        n_interventions=p["n_interventions"],
        n_salles=p["n_salles"],
        n_chirurgiens=p["n_chirurgiens"],
        duree_salle=p["duree_salle"],
        graine=p["graine_donnees"],
    )

    perm_glouton = planning_glouton(donnees)
    planning_glou = decoder_planning(perm_glouton, donnees)
    metriques_glouton = evaluer_planning(planning_glou, donnees)

    t0 = time.time()
    meilleur_ga, fitness_ga, historique_ga = executer_ga(
        donnees,
        taille_pop=p["taille_pop"],
        n_generations=p["n_generations"],
        taux_mutation=p["taux_mutation"],
        taille_tournoi=p["taille_tournoi"],
        elitisme=p["elitisme"],
        graine=p["graine_ga"],
    )
    duree_calcul = time.time() - t0
    planning_ga = decoder_planning(meilleur_ga, donnees)
    metriques_ga = evaluer_planning(planning_ga, donnees)

    budget = p["taille_pop"] * p["n_generations"]
    fitness_alea, historique_alea = planning_aleatoire(donnees, budget, graine=p["graine_ga"])

    gain_glouton = 100 * (1 - fitness_ga / metriques_glouton["fitness"]) if metriques_glouton["fitness"] else 0
    gain_alea = 100 * (1 - fitness_ga / fitness_alea) if fitness_alea else 0

    jeton = uuid.uuid4().hex[:8]
    noms_images = {}

    noms_images["gantt"] = f"gantt_{jeton}.png"
    figure_gantt_comparaison(
        planning_glou, "Avant optimisation - regle gloutonne",
        planning_ga, "Apres optimisation - algorithme genetique",
        donnees, os.path.join(DOSSIER_IMG, noms_images["gantt"]),
    )

    noms_images["convergence"] = f"convergence_{jeton}.png"
    figure_convergence(
        historique_ga, metriques_glouton["fitness"], historique_alea,
        os.path.join(DOSSIER_IMG, noms_images["convergence"]),
    )

    noms_images["occupation"] = f"occupation_{jeton}.png"
    figure_occupation_ressources(
        planning_ga, donnees, os.path.join(DOSSIER_IMG, noms_images["occupation"]),
    )

    robustesse = None
    if p["n_repetitions"] > 1:
        fitness_ga_reps, fitness_alea_reps = [], []
        for graine in range(p["n_repetitions"]):
            _, f_ga, _ = executer_ga(
                donnees, taille_pop=p["taille_pop"], n_generations=p["n_generations"],
                taux_mutation=p["taux_mutation"], taille_tournoi=p["taille_tournoi"],
                elitisme=p["elitisme"], graine=graine,
            )
            f_alea, _ = planning_aleatoire(donnees, budget, graine=graine)
            fitness_ga_reps.append(f_ga)
            fitness_alea_reps.append(f_alea)

        noms_images["boxplot"] = f"boxplot_{jeton}.png"
        figure_boxplot_comparaison(
            fitness_ga_reps, fitness_alea_reps, metriques_glouton["fitness"],
            os.path.join(DOSSIER_IMG, noms_images["boxplot"]),
        )

        robustesse = {
            "n": p["n_repetitions"],
            "ga_moyenne": float(np.mean(fitness_ga_reps)),
            "ga_ecart_type": float(np.std(fitness_ga_reps)),
            "ga_min": float(np.min(fitness_ga_reps)),
            "alea_moyenne": float(np.mean(fitness_alea_reps)),
            "alea_ecart_type": float(np.std(fitness_alea_reps)),
            "alea_min": float(np.min(fitness_alea_reps)),
            "boxplot": noms_images["boxplot"],
        }

    _nettoyer_vieilles_images(set(noms_images.values()))

    resultats = {
        "glouton": metriques_glouton,
        "ga": metriques_ga,
        "fitness_alea": fitness_alea,
        "gain_glouton": gain_glouton,
        "gain_alea": gain_alea,
        "duree_calcul": duree_calcul,
        "gantt": noms_images["gantt"],
        "convergence": noms_images["convergence"],
        "occupation": noms_images["occupation"],
        "n_interventions": p["n_interventions"],
        "n_salles": p["n_salles"],
        "n_chirurgiens": p["n_chirurgiens"],
        "planning_detail": _planning_detaille(planning_ga, donnees),
        "robustesse": robustesse,
    }

    return render_template("resultats.html", params=p, r=resultats)


if __name__ == "__main__":
    app.run(debug=False, host="127.0.0.1", port=5050, threaded=True)
