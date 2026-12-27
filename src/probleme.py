"""Modelisation du probleme d'ordonnancement des interventions chirurgicales."""

import numpy as np

# Poids de penalite pour la fonction de fitness (plus petit = meilleur)
POIDS_MAKESPAN = 1.0
POIDS_DEPASSEMENT = 5.0
POIDS_ATTENTE = 1.0

# Poids d'urgence utilises pour ponderer le temps d'attente de chaque priorite
POIDS_PRIORITE = {1: 3.0, 2: 2.0, 3: 1.0}  # 1 = urgente, 2 = semi-urgente, 3 = elective
NOM_PRIORITE = {1: "Urgente", 2: "Semi-urgente", 3: "Elective"}


def generer_jeu_de_donnees(
    n_interventions=24,
    n_salles=4,
    n_chirurgiens=5,
    duree_salle=480,  # 8h d'ouverture (08h00-16h00), en minutes
    graine=42,
):
    """Genere un jeu de donnees synthetique mais realiste de bloc operatoire."""
    rng = np.random.default_rng(graine)

    durees = rng.integers(30, 181, size=n_interventions)  # 30 a 180 minutes
    priorites = rng.choice([1, 2, 3], size=n_interventions, p=[0.2, 0.3, 0.5])
    chirurgiens = rng.integers(0, n_chirurgiens, size=n_interventions)

    # Les cas urgents peuvent arriver en cours de journee, les autres sont prets a 8h00
    temps_pret = np.zeros(n_interventions, dtype=int)
    masque_urgent = priorites == 1
    temps_pret[masque_urgent] = rng.integers(0, 240, size=masque_urgent.sum())

    interventions = []
    for i in range(n_interventions):
        interventions.append(
            {
                "id": i,
                "nom": f"Intervention {i + 1}",
                "duree": int(durees[i]),
                "priorite": int(priorites[i]),
                "chirurgien": int(chirurgiens[i]),
                "temps_pret": int(temps_pret[i]),
            }
        )

    salles = [{"id": j, "nom": f"Salle {j + 1}", "duree_ouverture": duree_salle} for j in range(n_salles)]

    return {
        "interventions": interventions,
        "salles": salles,
        "n_chirurgiens": n_chirurgiens,
        "duree_salle": duree_salle,
    }


def decoder_planning(permutation, donnees):
    """Decode une permutation d'interventions en planning realisable.

    Heuristique de liste : on parcourt les interventions dans l'ordre donne par
    la permutation et on affecte chacune a la salle qui permet le demarrage le
    plus tot, en respectant la disponibilite de la salle, du chirurgien et le
    temps au plus tot (temps_pret) de l'intervention. Cette heuristique garantit
    qu'un planning sans conflit est toujours produit, quelle que soit la
    permutation.
    """
    interventions = donnees["interventions"]
    n_salles = len(donnees["salles"])
    n_chirurgiens = donnees["n_chirurgiens"]

    temps_libre_salle = np.zeros(n_salles)
    temps_libre_chirurgien = np.zeros(n_chirurgiens)

    planning = []
    for idx in permutation:
        itv = interventions[idx]
        candidats = np.maximum(temps_libre_salle, max(itv["temps_pret"], 0))
        candidats = np.maximum(candidats, temps_libre_chirurgien[itv["chirurgien"]])

        salle_choisie = int(np.argmin(candidats))
        debut = float(candidats[salle_choisie])
        fin = debut + itv["duree"]

        temps_libre_salle[salle_choisie] = fin
        temps_libre_chirurgien[itv["chirurgien"]] = fin

        planning.append(
            {
                "id": itv["id"],
                "nom": itv["nom"],
                "salle": salle_choisie,
                "chirurgien": itv["chirurgien"],
                "debut": debut,
                "fin": fin,
                "priorite": itv["priorite"],
                "temps_pret": itv["temps_pret"],
            }
        )

    return planning


def evaluer_planning(planning, donnees):
    """Calcule les metriques de qualite d'un planning et sa fitness (a minimiser)."""
    n_salles = len(donnees["salles"])
    duree_salle = donnees["duree_salle"]

    fin_par_salle = np.zeros(n_salles)
    for bloc in planning:
        fin_par_salle[bloc["salle"]] = max(fin_par_salle[bloc["salle"]], bloc["fin"])

    makespan = float(fin_par_salle.max())
    depassement = float(np.sum(np.maximum(0.0, fin_par_salle - duree_salle)))

    attente_ponderee = sum(
        POIDS_PRIORITE[bloc["priorite"]] * max(0.0, bloc["debut"] - bloc["temps_pret"])
        for bloc in planning
    )

    fitness = (
        POIDS_MAKESPAN * makespan
        + POIDS_DEPASSEMENT * depassement
        + POIDS_ATTENTE * attente_ponderee
    )

    return {
        "fitness": fitness,
        "makespan": makespan,
        "depassement": depassement,
        "attente_ponderee": attente_ponderee,
    }


def fitness_permutation(permutation, donnees):
    planning = decoder_planning(permutation, donnees)
    return evaluer_planning(planning, donnees)["fitness"]
