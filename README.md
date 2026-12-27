# Optimisation de l'ordonnancement des interventions chirurgicales par AG

Projet TP — Techniques de Calcul Intelligent (approche Algorithmes Génétiques).

## Structure

```
projet-emna/
├── rapport/
│   ├── rapport_final.docx     # RAPPORT FINAL — page de garde officielle ISI/UTM + corps complet, à envoyer
│   ├── rapport_final.pdf      # Export PDF du rapport final
│   ├── generer_rapport_final.py # Script qui (re)génère rapport_final.docx (lit la page de garde dans Downloads)
│   ├── rapport.docx           # Version générique de secours (page de garde maison, sans le template ISI)
│   ├── rapport.pdf            # Export PDF de la version générique
│   ├── generer_rapport.py     # Script qui (re)génère rapport.docx
│   └── convertir_pdf.py       # Script générique : convertit un .docx en PDF via Word
├── src/
│   ├── probleme.py             # Données, décodage de planning, fonction de fitness
│   ├── algorithme_genetique.py # Algorithme génétique (sélection, OX, mutation, élitisme)
│   ├── references.py           # Méthodes de référence : gloutonne et aléatoire
│   ├── visualisation.py        # Génération des figures
│   └── experiences.py          # Script principal : lance toutes les expériences
├── web/                     # Interface web Flask (front)
│   ├── app.py               # Serveur Flask (routes / et /executer), réutilise src/
│   ├── templates/           # index.html (formulaire), resultats.html, base.html
│   └── static/              # css/style.css + img/ (figures générées à la volée)
├── data/
│   └── interventions.csv   # Jeu de données généré
└── results/
    ├── figures/             # Toutes les figures (Gantt, convergence, boxplot, sensibilité)
    └── logs/                # Tableaux de résultats (CSV)
```

## Exécuter le projet

```bash
cd src
python experiences.py
```

Régénère `data/interventions.csv`, toutes les figures dans `results/figures/`
et les tableaux dans `results/logs/`. Durée : environ 15 minutes (20
répétitions + analyse de sensibilité sur mutation et taille de population).

## Lancer l'interface web (front Flask)

```bash
cd web
python app.py
```

Puis ouvrir http://127.0.0.1:5050 dans un navigateur. Le formulaire permet de
régler le jeu de données et les hyperparamètres de l'AG ; la page de résultats
affiche en direct le Gantt avant/après, la courbe de convergence, le tableau
comparatif (gloutonne / aléatoire / AG), le taux d'occupation des salles et
des chirurgiens, et le planning détaillé intervention par intervention.
Nécessite `flask` (déjà listé dans l'environnement du projet).

Un champ optionnel « nombre d'exécutions indépendantes » (fieldset « Analyse
de robustesse ») relance l'AG et la recherche aléatoire sur plusieurs graines
pour afficher une moyenne, un écart-type et un boxplot — à n'utiliser qu'avec
un petit nombre d'exécutions (le temps de calcul augmente proportionnellement,
~10 s par exécution d'AG avec les réglages par défaut).

## Régénérer le rapport Word (version finale — celle à envoyer)

```bash
cd rapport
python generer_rapport_final.py   # reconstruit rapport_final.docx :
                                   # page de garde = C:\Users\moham\Downloads\page_de_garde_tp_dynamique.docx
                                   # + corps complet (chiffres/figures lus depuis ../results)
                                   # + mise a jour automatique de la table des matieres (via Word)
```

Le script ouvre automatiquement `rapport_final.docx` dans Microsoft Word (en
arrière-plan) juste après sa génération pour recalculer la table des matières
et les numéros de page, puis le ressauvegarde — pas besoin de faire
manuellement un clic droit « Mettre à jour les champs » dans Word. Si Word
n'est pas installé, cette étape est ignorée (avertissement affiché) et la
table des matières devra être mise à jour manuellement à l'ouverture.

Pour reconvertir en PDF (nécessite Microsoft Word installé), voir `convertir_pdf.py`
(adapter le nom de fichier source vers `rapport_final.docx`).

## À faire avant l'envoi

- [x] Page de garde officielle ISI/UTM (logos, intitulés) appliquée, avec le nom
      **Mohamed Dhia Selmi** et le sujet du projet.
- [ ] La ligne classe/groupe a été retirée de la page de garde (inconnue) —
      ajoutez-la à la main sous le nom si votre enseignant l'exige.
- [ ] Renseigner votre ligne dans le fichier Excel commun à la classe
      (noms, sujet, approche AG/LF) — ce fichier est partagé par
      l'enseignant ou le groupe-classe, je ne peux pas le remplir à votre place.
- [ ] Envoyer à l'enseignant : `rapport_final.docx` (ou `.pdf`) + les dossiers
      `src/` et `web/` (code source complet, y compris l'interface web).
