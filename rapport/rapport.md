# Optimisation de l'ordonnancement des interventions chirurgicales par algorithme génétique

**Module :** Techniques de Calcul Intelligent
**Approche retenue :** Algorithmes Génétiques (AG)
**Auteur :** _(à compléter)_
**Date :** Novembre 2026

---

## Table des matières

1. Introduction et contexte
2. Problématique
3. État de l'art des algorithmes génétiques
4. Modélisation du problème
5. Méthodologie (conception de l'AG)
6. Implémentation
7. Protocole expérimental
8. Résultats et analyse
9. Discussion
10. Conclusion et perspectives
11. Références
12. Annexe : code source

---

## 1. Introduction et contexte

La gestion d'un bloc opératoire est l'une des activités les plus critiques et les
plus coûteuses d'un établissement hospitalier. Chaque jour, un nombre limité de
salles et de chirurgiens doit absorber un flux d'interventions aux contraintes
hétérogènes : durées variables, degrés d'urgence différents, disponibilité des
équipes chirurgicales. Un mauvais ordonnancement se traduit directement par des
dépassements d'horaires (heures supplémentaires coûteuses), des temps d'attente
excessifs pour les patients les plus urgents, et une sous-utilisation des
ressources disponibles.

Ce type de problème appartient à la famille des problèmes d'ordonnancement
(*scheduling*), classés NP-difficiles dès que le nombre de ressources et de
tâches dépasse quelques unités. Les méthodes exactes (programmation linéaire en
nombres entiers, *branch and bound*) deviennent rapidement impraticables en
temps réel. Les métaheuristiques, et en particulier les algorithmes génétiques
(AG), offrent un compromis efficace entre qualité de solution et temps de
calcul, ce qui justifie leur utilisation récurrente dans la littérature
hospitalière.

## 2. Problématique

Comment affecter un ensemble d'interventions chirurgicales à un ensemble de
salles d'opération, en respectant la disponibilité des chirurgiens et les
horaires d'ouverture des salles, de façon à :

- minimiser la durée totale d'occupation des salles (*makespan*) ;
- minimiser les dépassements d'horaire (heures supplémentaires) ;
- minimiser le temps d'attente des patients, pondéré par leur degré d'urgence ?

Ce problème combine des aspects du *job-shop scheduling* (plusieurs machines,
plusieurs tâches, contraintes de ressources partagées — ici les chirurgiens) et
des contraintes de priorité propres au contexte médical.

## 3. État de l'art des algorithmes génétiques

Les algorithmes génétiques, introduits par Holland (1975) et popularisés par
Goldberg (1989), sont des métaheuristiques d'optimisation inspirées de la
sélection naturelle. Ils manipulent une population de solutions candidates
(individus), évaluées par une fonction de fitness, et les font évoluer par des
opérateurs de sélection, de croisement et de mutation sur plusieurs générations.

Principes clés mobilisés dans ce projet :

- **Encodage** : représentation d'une solution sous forme de chromosome. Pour
  les problèmes d'ordonnancement, l'encodage par **permutation** est classique :
  le chromosome représente un ordre de priorité de traitement des tâches, qui
  est ensuite traduit en planning concret par un algorithme de décodage
  (heuristique de liste).
- **Sélection par tournoi** : k individus sont tirés au hasard, le meilleur est
  conservé comme parent. Simple, efficace, et facilement réglable via la taille
  du tournoi.
- **Croisement par ordre (*Order Crossover*, OX)** : opérateur de croisement
  dédié aux encodages de permutation, qui préserve la validité des chromosomes
  (chaque intervention apparaît une seule fois).
- **Mutation par échange (*swap mutation*)** : échange aléatoire de deux gènes,
  qui introduit de la diversité sans briser la contrainte de permutation.
- **Élitisme** : conservation des meilleurs individus d'une génération à
  l'autre, garantissant que la qualité de la meilleure solution ne régresse
  jamais.

L'utilisation des AG pour l'ordonnancement hospitalier est largement documentée
(ordonnancement de blocs opératoires, planification des gardes, affectation des
lits), précisément parce que la fonction de fitness peut agréger facilement des
critères hétérogènes (temps, coût, satisfaction) sous forme d'une somme
pondérée — ce que les méthodes exactes gèrent plus difficilement dès que les
critères deviennent non linéaires ou combinés.

## 4. Modélisation du problème

### 4.1 Données

Un jeu de données synthétique mais réaliste a été généré (`data/interventions.csv`) :

| Paramètre | Valeur |
|---|---|
| Nombre d'interventions | 24 |
| Nombre de salles d'opération | 4 |
| Nombre de chirurgiens | 5 |
| Durée d'ouverture d'une salle | 480 min (08h00 - 16h00) |
| Durée d'une intervention | 30 à 180 minutes (aléatoire) |
| Degré de priorité | Urgente (20 %), Semi-urgente (30 %), Élective (50 %) |
| Temps au plus tôt (cas urgents) | arrivée aléatoire entre 0 et 240 min |

### 4.2 Variables de décision

Pour chaque intervention *i*, il faut déterminer :
- la salle d'affectation `salle(i)` ;
- l'heure de début `début(i)`.

### 4.3 Contraintes

- Une salle ne peut traiter qu'une intervention à la fois.
- Un chirurgien ne peut opérer qu'une intervention à la fois.
- Une intervention ne peut démarrer avant son temps au plus tôt (`temps_pret`).

### 4.4 Fonction objectif (fitness à minimiser)

<p>fitness = w₁·makespan + w₂·dépassement + w₃·attente_pondérée</p>

avec :
- **makespan** : instant de fin de la dernière intervention, toutes salles confondues ;
- **dépassement** : somme, sur toutes les salles, du temps au-delà de l'horaire de fermeture ;
- **attente_pondérée** : somme des temps d'attente de chaque intervention
  (début − temps au plus tôt), pondérée par un poids d'urgence
  (3 pour urgente, 2 pour semi-urgente, 1 pour élective) ;
- poids retenus : w₁ = 1, w₂ = 5 (les heures supplémentaires sont fortement
  pénalisées), w₃ = 1.

## 5. Méthodologie (conception de l'AG)

### 5.1 Encodage

Chaque chromosome est une **permutation des 24 interventions**. Il ne décrit pas
directement le planning, mais l'ordre de priorité dans lequel les interventions
sont *proposées* à l'algorithme de décodage.

### 5.2 Décodage (heuristique de liste)

Pour transformer une permutation en planning réalisable, on parcourt les
interventions dans l'ordre du chromosome. Pour chacune, on calcule, pour chaque
salle, l'instant de démarrage possible le plus tôt (le maximum entre la
disponibilité de la salle, celle du chirurgien, et le temps au plus tôt de
l'intervention), puis on retient la salle qui permet le démarrage le plus
précoce. Cette heuristique garantit qu'**aucune permutation ne produit de
planning invalide** : la fitness reflète uniquement la qualité de l'ordonnancement,
sans besoin de mécanisme de réparation.

### 5.3 Opérateurs génétiques

| Opérateur | Choix | Justification |
|---|---|---|
| Sélection | Tournoi (k = 3) | Pression de sélection modérée et réglable |
| Croisement | *Order Crossover* (OX) | Préserve la validité de la permutation |
| Mutation | Échange (taux = 5 %) | Introduit de la diversité sans invalider le chromosome |
| Élitisme | 5 meilleurs individus | Garantit la monotonie de la convergence |

### 5.4 Paramètres retenus

| Paramètre | Valeur par défaut |
|---|---|
| Taille de la population | 150 |
| Nombre de générations | 150 |
| Taux de mutation | 0,05 |
| Taille du tournoi | 3 |
| Élitisme | 5 |

Ces valeurs ont été choisies après l'analyse de sensibilité présentée en
section 8.3.

## 6. Implémentation

Le projet est implémenté en Python 3.12, sans dépendance à une bibliothèque
d'AG externe (implémentation « from scratch » à but pédagogique), en
s'appuyant uniquement sur `numpy`, `pandas` et `matplotlib`.

Organisation du code (dossier `src/`) :

```
src/
├── probleme.py            # génération des données, décodage, fonction de fitness
├── algorithme_genetique.py # boucle AG : sélection, croisement OX, mutation, élitisme
├── references.py          # méthodes de référence : gloutonne et aléatoire
├── visualisation.py       # génération des figures (Gantt, convergence, boxplot...)
└── experiences.py         # script principal, orchestre l'ensemble des expériences
```

*(Le code source complet est reproduit en annexe.)*

### 6.1 Capture d'écran — exécution du programme

![Capture d'écran de l'exécution du script principal](../results/figures/capture_terminal.png)

*Figure 1 — Sortie console de `experiences.py` : génération des données,
exécution de l'AG, calcul des références, génération des figures.*

## 7. Protocole expérimental

Trois approches sont comparées sur le même jeu de données :

1. **Règle gloutonne (statique)** : les interventions sont triées par priorité
   décroissante puis par durée croissante (règle *Shortest Processing Time*),
   puis décodées une seule fois. Représente la pratique manuelle courante.
2. **Recherche aléatoire** : au même budget de calcul que l'AG (`150 × 150 =
   22 500` évaluations), on tire des permutations aléatoires et on conserve la
   meilleure. Permet de vérifier que l'AG fait mieux qu'un simple tirage
   massif à effort de calcul égal.
3. **Algorithme génétique** : tel que décrit en section 5.

Pour chaque approche stochastique (AG, aléatoire), **20 exécutions
indépendantes** (graines différentes) sont effectuées afin de mesurer la
robustesse des résultats (moyenne, écart-type).

Une **analyse de sensibilité** est également menée sur deux hyperparamètres
clés de l'AG : le taux de mutation et la taille de la population (5 graines par
valeur testée).

## 8. Résultats et analyse

### 8.1 Comparaison des trois approches

![Comparaison des plannings avant/après optimisation](../results/figures/gantt_avant_apres.png)

*Figure 2 — Diagramme de Gantt du planning obtenu par la règle gloutonne
(haut) comparé à celui obtenu par l'algorithme génétique (bas). Les couleurs
indiquent le degré d'urgence de chaque intervention.*

**Tableau récapitulatif** (`results/logs/tableau_recapitulatif.csv`) :

| Méthode | Fitness | Makespan (min) | Dépassement (min) | Attente pondérée |
|---|---|---|---|---|
| Règle gloutonne | 17 411 | 867 | 1 310 | 9 994 |
| Recherche aléatoire (meilleure, même budget) | 11 824 | — | — | — |
| **Algorithme génétique** | **10 432** | **665** | **711** | **6 212** |

L'AG réduit le makespan de 23 % (867 → 665 min), le dépassement d'horaire de
46 % (1 310 → 711 min) et l'attente pondérée des patients de 38 % (9 994 →
6 212) par rapport à la règle gloutonne.

### 8.2 Convergence et comparaison à budget de calcul égal

![Courbe de convergence de l'AG](../results/figures/convergence.png)

*Figure 3 — Évolution de la meilleure fitness au fil des générations pour
l'AG, comparée à la recherche aléatoire (même budget) et à la règle
gloutonne (référence statique).*

![Distribution des résultats sur 20 exécutions](../results/figures/boxplot_comparaison.png)

*Figure 4 — Distribution de la fitness finale obtenue sur 20 exécutions
indépendantes de l'AG et de la recherche aléatoire, comparée à la règle
gloutonne.*

### 8.3 Analyse de sensibilité des hyperparamètres

![Sensibilité au taux de mutation](../results/figures/sensibilite_mutation.png)

*Figure 5 — Fitness finale moyenne (5 graines) en fonction du taux de
mutation.*

![Sensibilité à la taille de la population](../results/figures/sensibilite_population.png)

*Figure 6 — Fitness finale moyenne (5 graines) en fonction de la taille de la
population.*

### 8.4 Synthèse chiffrée

| Indicateur | Valeur |
|---|---|
| Gain AG vs règle gloutonne | **40,1 %** |
| Gain AG vs recherche aléatoire (même budget) | **11,8 %** |
| Fitness AG — moyenne sur 20 exécutions | 10 442,9 (écart-type 33,9 ; min 10 427,0) |
| Fitness aléatoire — moyenne sur 20 exécutions | 12 233,8 (écart-type 227,2 ; min 11 761,0) |
| Temps de calcul d'une exécution de l'AG (150 pop × 150 gén.) | ≈ 6,4 s |

L'écart-type de l'AG (33,9) est près de **sept fois plus faible** que celui de
la recherche aléatoire (227,2) : non seulement l'AG trouve de meilleures
solutions, mais il le fait de façon beaucoup plus **reproductible** d'une
exécution à l'autre — un critère important pour un outil destiné à un usage
opérationnel récurrent.

## 9. Discussion

- L'AG converge vers une solution nettement meilleure que la règle gloutonne
  statique, en particulier sur la réduction des dépassements d'horaire (le
  terme le plus fortement pondéré de la fitness).
- À budget de calcul identique, l'AG surpasse systématiquement la recherche
  aléatoire pure, ce qui confirme l'intérêt des opérateurs de sélection,
  croisement et mutation par rapport à un simple échantillonnage.
- L'analyse de sensibilité montre qu'un taux de mutation trop faible ralentit
  la convergence (manque de diversité), tandis qu'un taux trop élevé la
  dégrade (perte d'exploitation des bonnes solutions) — un compromis autour de
  5 % s'est révélé le plus robuste.
- **Limites** : le modèle ne prend pas en compte les temps de nettoyage/
  changement de salle entre deux interventions, ni les contraintes
  d'enchaînement liées au matériel spécifique. Une extension naturelle
  consisterait à ajouter un temps de battement fixe entre deux interventions
  dans la même salle.

## 10. Conclusion et perspectives

Ce projet a permis de modéliser le problème d'ordonnancement des interventions
chirurgicales comme un problème d'optimisation combinatoire, puis de le
résoudre à l'aide d'un algorithme génétique à encodage par permutation. Les
résultats expérimentaux montrent un gain significatif par rapport à une règle
de gestion manuelle (gloutonne) et par rapport à une recherche aléatoire à
effort de calcul équivalent. Les pistes d'amélioration incluent la prise en
compte de contraintes supplémentaires (temps de nettoyage, disponibilité
partielle des chirurgiens, salles spécialisées) et la comparaison avec
d'autres métaheuristiques (recherche tabou, essaims particulaires).

## 11. Références

- J. H. Holland, *Adaptation in Natural and Artificial Systems*, 1975.
- D. E. Goldberg, *Genetic Algorithms in Search, Optimization and Machine
  Learning*, Addison-Wesley, 1989.
- M. Gen, R. Cheng, *Genetic Algorithms and Engineering Optimization*, Wiley, 2000.
- Littérature sur l'ordonnancement des blocs opératoires (operating room
  scheduling) par métaheuristiques.

## 12. Annexe : code source

*(Voir fichiers joints dans `src/` : `probleme.py`, `algorithme_genetique.py`,
`references.py`, `visualisation.py`, `experiences.py`.)*
