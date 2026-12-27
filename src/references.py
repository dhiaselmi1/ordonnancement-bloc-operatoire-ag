"""Methodes de reference (baselines) pour comparer l'algorithme genetique."""

import numpy as np

from probleme import fitness_permutation


def planning_aleatoire(donnees, budget_evaluations, graine=0):
    """Meilleure fitness obtenue sur `budget_evaluations` permutations aleatoires.

    Le budget est fixe au meme nombre d'evaluations que l'AG (taille_pop *
    n_generations) afin de comparer les deux approches a effort de calcul egal.
    """
    rng = np.random.default_rng(graine)
    n = len(donnees["interventions"])

    meilleure_fitness = np.inf
    historique = []
    for _ in range(budget_evaluations):
        permutation = rng.permutation(n)
        f = fitness_permutation(permutation, donnees)
        meilleure_fitness = min(meilleure_fitness, f)
        historique.append(meilleure_fitness)

    return meilleure_fitness, historique


def planning_glouton(donnees):
    """Regle heuristique statique : priorite decroissante, puis duree croissante.

    Les cas urgents passent en premier, puis a priorite egale les interventions
    les plus courtes sont placees d'abord (regle "Shortest Processing Time").
    """
    interventions = donnees["interventions"]
    ordre = sorted(
        range(len(interventions)),
        key=lambda i: (interventions[i]["priorite"], interventions[i]["duree"]),
    )
    return np.array(ordre)
