"""Script principal : genere les donnees, lance l'AG et les references,
produit toutes les figures et tableaux du rapport."""

import io
import sys
import time

import numpy as np
import pandas as pd

from probleme import generer_jeu_de_donnees, decoder_planning, evaluer_planning, fitness_permutation
from algorithme_genetique import executer_ga
from references import planning_aleatoire, planning_glouton
from visualisation import (
    figure_gantt_comparaison,
    figure_convergence,
    figure_boxplot_comparaison,
    figure_sensibilite,
    figure_terminal,
)

DOSSIER_DATA = "../data"
DOSSIER_FIGURES = "../results/figures"
DOSSIER_LOGS = "../results/logs"

TAILLE_POP = 150
N_GENERATIONS = 150
TAUX_MUTATION = 0.05
TAILLE_TOURNOI = 3
ELITISME = 5
N_REPETITIONS = 20


def ligne(car="-", n=70):
    print(car * n)


def main():
    lignes_console = []

    def log(msg=""):
        print(msg)
        lignes_console.extend(str(msg).split("\n"))

    log("=" * 70)
    log(" PROJET AG - ORDONNANCEMENT DES INTERVENTIONS CHIRURGICALES")
    log("=" * 70)

    donnees = generer_jeu_de_donnees(n_interventions=24, n_salles=4, n_chirurgiens=5, duree_salle=480, graine=42)
    df = pd.DataFrame(donnees["interventions"])
    df.to_csv(f"{DOSSIER_DATA}/interventions.csv", index=False)
    log(f"\n[1/5] Jeu de donnees genere : {len(donnees['interventions'])} interventions, "
        f"{len(donnees['salles'])} salles, {donnees['n_chirurgiens']} chirurgiens.")
    log(f"      -> sauvegarde dans data/interventions.csv")

    log("\n[2/5] Calcul de la reference gloutonne (regle priorite puis duree)...")
    perm_glouton = planning_glouton(donnees)
    planning_glou = decoder_planning(perm_glouton, donnees)
    metriques_glouton = evaluer_planning(planning_glou, donnees)
    log(f"      Fitness gloutonne = {metriques_glouton['fitness']:.1f} "
        f"(makespan={metriques_glouton['makespan']:.0f} min, "
        f"depassement={metriques_glouton['depassement']:.0f} min)")

    budget = TAILLE_POP * N_GENERATIONS

    log(f"\n[3/5] Algorithme genetique (pop={TAILLE_POP}, generations={N_GENERATIONS}, "
        f"mutation={TAUX_MUTATION}) ...")
    t0 = time.time()
    meilleur_ga, fitness_ga, historique_ga = executer_ga(
        donnees, taille_pop=TAILLE_POP, n_generations=N_GENERATIONS,
        taux_mutation=TAUX_MUTATION, taille_tournoi=TAILLE_TOURNOI, elitisme=ELITISME, graine=0,
    )
    dt = time.time() - t0
    planning_ga = decoder_planning(meilleur_ga, donnees)
    metriques_ga = evaluer_planning(planning_ga, donnees)
    log(f"      Fitness AG = {metriques_ga['fitness']:.1f} en {dt:.2f}s "
        f"(makespan={metriques_ga['makespan']:.0f} min, depassement={metriques_ga['depassement']:.0f} min)")

    log(f"\n[4/5] Recherche aleatoire avec le meme budget de calcul ({budget} evaluations)...")
    fitness_alea, historique_alea = planning_aleatoire(donnees, budget, graine=0)
    log(f"      Meilleure fitness aleatoire = {fitness_alea:.1f}")

    log(f"\n      Gain AG vs glouton  : {100 * (1 - fitness_ga / metriques_glouton['fitness']):.1f} %")
    log(f"      Gain AG vs aleatoire: {100 * (1 - fitness_ga / fitness_alea):.1f} %")

    # --- Figures : Gantt, convergence ---
    log("\n[5/5] Generation des figures et des analyses statistiques...")
    figure_gantt_comparaison(
        planning_glou, "Avant optimisation - regle gloutonne",
        planning_ga, "Apres optimisation - algorithme genetique",
        donnees, f"{DOSSIER_FIGURES}/gantt_avant_apres.png",
    )
    figure_convergence(historique_ga, metriques_glouton["fitness"], historique_alea,
                        f"{DOSSIER_FIGURES}/convergence.png")

    # --- Repetitions multiples pour le boxplot ---
    fitness_ga_repetitions = []
    fitness_alea_repetitions = []
    for graine in range(N_REPETITIONS):
        _, f_ga, _ = executer_ga(
            donnees, taille_pop=TAILLE_POP, n_generations=N_GENERATIONS,
            taux_mutation=TAUX_MUTATION, taille_tournoi=TAILLE_TOURNOI, elitisme=ELITISME, graine=graine,
        )
        f_alea, _ = planning_aleatoire(donnees, budget, graine=graine)
        fitness_ga_repetitions.append(f_ga)
        fitness_alea_repetitions.append(f_alea)

    figure_boxplot_comparaison(
        fitness_ga_repetitions, fitness_alea_repetitions, metriques_glouton["fitness"],
        f"{DOSSIER_FIGURES}/boxplot_comparaison.png",
    )

    # --- Analyse de sensibilite : taux de mutation ---
    taux_mutation_valeurs = [0.01, 0.02, 0.05, 0.1, 0.2]
    moyennes_mut, ecarts_mut = [], []
    for tm in taux_mutation_valeurs:
        resultats = []
        for graine in range(5):
            _, f, _ = executer_ga(donnees, taille_pop=TAILLE_POP, n_generations=N_GENERATIONS,
                                   taux_mutation=tm, taille_tournoi=TAILLE_TOURNOI, elitisme=ELITISME, graine=graine)
            resultats.append(f)
        moyennes_mut.append(np.mean(resultats))
        ecarts_mut.append(np.std(resultats))
    figure_sensibilite(taux_mutation_valeurs, moyennes_mut, ecarts_mut, "Taux de mutation",
                        f"{DOSSIER_FIGURES}/sensibilite_mutation.png")

    # --- Analyse de sensibilite : taille de population ---
    taille_pop_valeurs = [50, 100, 150, 200, 300]
    moyennes_pop, ecarts_pop = [], []
    for tp in taille_pop_valeurs:
        resultats = []
        for graine in range(5):
            _, f, _ = executer_ga(donnees, taille_pop=tp, n_generations=N_GENERATIONS,
                                   taux_mutation=TAUX_MUTATION, taille_tournoi=TAILLE_TOURNOI, elitisme=ELITISME, graine=graine)
            resultats.append(f)
        moyennes_pop.append(np.mean(resultats))
        ecarts_pop.append(np.std(resultats))
    figure_sensibilite(taille_pop_valeurs, moyennes_pop, ecarts_pop, "Taille de la population",
                        f"{DOSSIER_FIGURES}/sensibilite_population.png")

    # --- Tableau recapitulatif ---
    recap = pd.DataFrame([
        {"Methode": "Regle gloutonne", **metriques_glouton},
        {"Methode": "Recherche aleatoire (meilleure)", "fitness": fitness_alea,
         "makespan": np.nan, "depassement": np.nan, "attente_ponderee": np.nan},
        {"Methode": "Algorithme genetique", **metriques_ga},
    ])
    recap.to_csv(f"{DOSSIER_LOGS}/tableau_recapitulatif.csv", index=False)

    stats_repetitions = pd.DataFrame({
        "AG": fitness_ga_repetitions,
        "Aleatoire": fitness_alea_repetitions,
    })
    stats_repetitions.to_csv(f"{DOSSIER_LOGS}/repetitions_fitness.csv", index=False)

    log("\nTableau recapitulatif :")
    log(recap.to_string(index=False))

    log(f"\nStatistiques sur {N_REPETITIONS} executions independantes :")
    log(f"  AG        : moyenne={np.mean(fitness_ga_repetitions):.1f}  "
        f"ecart-type={np.std(fitness_ga_repetitions):.1f}  min={np.min(fitness_ga_repetitions):.1f}")
    log(f"  Aleatoire : moyenne={np.mean(fitness_alea_repetitions):.1f}  "
        f"ecart-type={np.std(fitness_alea_repetitions):.1f}  min={np.min(fitness_alea_repetitions):.1f}")

    log("\nFigures generees dans results/figures/ :")
    for nom in ["gantt_avant_apres.png", "convergence.png", "boxplot_comparaison.png",
                "sensibilite_mutation.png", "sensibilite_population.png"]:
        log(f"  - {nom}")

    log("\nTermine.")
    log("=" * 70)

    figure_terminal(lignes_console, f"{DOSSIER_FIGURES}/capture_terminal.png")


if __name__ == "__main__":
    main()
