# Optimisation de l'ordonnancement des interventions chirurgicales par AG

Projet TP — Techniques de Calcul Intelligent (approche Algorithmes Génétiques).

## Prérequis

- Python 3.12
- Dépendances : `pip install numpy pandas matplotlib flask`

## 1. Exécuter les expériences (génère les données, les figures et les tableaux)

```bash
cd src
python experiences.py
```

Régénère `data/interventions.csv`, toutes les figures dans `results/figures/`
et les tableaux dans `results/logs/` (comparaison gloutonne / aléatoire / AG,
convergence, analyse de sensibilité). Durée : environ 15 minutes.

## 2. Lancer l'interface web

```bash
cd web
python app.py
```

Puis ouvrir http://127.0.0.1:5050 dans un navigateur. Le formulaire permet de
régler le jeu de données et les hyperparamètres de l'AG ; la page de résultats
affiche en direct le Gantt avant/après, la courbe de convergence, le tableau
comparatif, le taux d'occupation des salles et des chirurgiens, le planning
détaillé intervention par intervention, et en option une analyse de
robustesse sur plusieurs exécutions.

## Structure du projet

```
src/      modélisation, algorithme génétique, méthodes de référence, figures
web/      interface web Flask
data/     jeu de données généré
results/  figures et tableaux générés
rapport/  rapport final (Word/PDF)
```
