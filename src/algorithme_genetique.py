"""Algorithme genetique a encodage permutation pour l'ordonnancement chirurgical."""

import numpy as np

from probleme import fitness_permutation


def population_initiale(taille_pop, n_interventions, rng):
    return [rng.permutation(n_interventions) for _ in range(taille_pop)]


def selection_tournoi(population, fitnesses, k, rng):
    indices = rng.integers(0, len(population), size=k)
    meilleur = indices[np.argmin(fitnesses[indices])]
    return population[meilleur].copy()


def croisement_ox(parent1, parent2, rng):
    """Order Crossover (OX), standard pour les encodages de permutation."""
    n = len(parent1)
    a, b = sorted(rng.choice(n, size=2, replace=False))

    enfant = np.full(n, -1, dtype=int)
    enfant[a:b] = parent1[a:b]

    restants = [g for g in parent2 if g not in enfant[a:b]]
    pos = 0
    for i in range(n):
        if enfant[i] == -1:
            enfant[i] = restants[pos]
            pos += 1

    return enfant


def mutation_echange(individu, taux_mutation, rng):
    individu = individu.copy()
    n = len(individu)
    for i in range(n):
        if rng.random() < taux_mutation:
            j = rng.integers(0, n)
            individu[i], individu[j] = individu[j], individu[i]
    return individu


def executer_ga(
    donnees,
    taille_pop=150,
    n_generations=150,
    taux_mutation=0.05,
    taille_tournoi=3,
    elitisme=5,
    graine=0,
):
    """Boucle principale de l'algorithme genetique.

    Retourne le meilleur individu trouve, sa fitness, et l'historique de
    convergence (meilleure fitness par generation).
    """
    rng = np.random.default_rng(graine)
    n_interventions = len(donnees["interventions"])

    population = population_initiale(taille_pop, n_interventions, rng)
    fitnesses = np.array([fitness_permutation(ind, donnees) for ind in population])

    historique = []

    for generation in range(n_generations):
        ordre = np.argsort(fitnesses)
        population = [population[i] for i in ordre]
        fitnesses = fitnesses[ordre]

        historique.append(fitnesses[0])

        nouvelle_population = population[:elitisme]

        while len(nouvelle_population) < taille_pop:
            parent1 = selection_tournoi(population, fitnesses, taille_tournoi, rng)
            parent2 = selection_tournoi(population, fitnesses, taille_tournoi, rng)
            enfant = croisement_ox(parent1, parent2, rng)
            enfant = mutation_echange(enfant, taux_mutation, rng)
            nouvelle_population.append(enfant)

        population = nouvelle_population
        fitnesses = np.array([fitness_permutation(ind, donnees) for ind in population])

    ordre = np.argsort(fitnesses)
    meilleur_individu = population[ordre[0]]
    meilleure_fitness = fitnesses[ordre[0]]
    historique.append(meilleure_fitness)

    return meilleur_individu, meilleure_fitness, historique
