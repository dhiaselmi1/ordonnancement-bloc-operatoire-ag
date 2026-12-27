"""Genere rapport.docx a partir du contenu du projet (chiffres + figures reelles)."""

import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

FIG = "../results/figures"
LOG = "../results/logs"

ENCRE = RGBColor(0x0B, 0x0B, 0x0B)
ACCENT = RGBColor(0x2A, 0x78, 0xD6)
GRIS = RGBColor(0x52, 0x51, 0x4E)

recap = pd.read_csv(f"{LOG}/tableau_recapitulatif.csv")
reps = pd.read_csv(f"{LOG}/repetitions_fitness.csv")

doc = Document()

# ---------- Styles globaux ----------
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)
style.font.color.rgb = ENCRE
style.paragraph_format.space_after = Pt(8)
style.paragraph_format.line_spacing = 1.15

for i, size in zip((1, 2, 3), (20, 15, 12.5)):
    hs = doc.styles[f"Heading {i}"]
    hs.font.name = "Calibri"
    hs.font.size = Pt(size)
    hs.font.bold = True
    hs.font.color.rgb = ACCENT if i == 1 else ENCRE
    hs.paragraph_format.space_before = Pt(18 if i == 1 else 12)
    hs.paragraph_format.space_after = Pt(8)

sections = doc.sections
for s in sections:
    s.page_width = Cm(21)
    s.page_height = Cm(29.7)
    s.top_margin = Cm(2.5)
    s.bottom_margin = Cm(2.5)
    s.left_margin = Cm(2.5)
    s.right_margin = Cm(2.5)


def para(text="", size=11, bold=False, italic=False, color=ENCRE, align=None, space_after=8):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    if align is not None:
        p.alignment = align
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    r.font.color.rgb = color
    r.font.name = "Calibri"
    return p


def caption(text):
    para(text, size=9.5, italic=True, color=GRIS, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16)


def figure(path, width_cm=15.5, legende=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(path, width=Cm(width_cm))
    if legende:
        caption(legende)


def set_cell(cell, text, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT, size=10, color=ENCRE):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    r = p.add_run(text)
    r.bold = bold
    r.font.size = Pt(size)
    r.font.color.rgb = color
    r.font.name = "Calibri"


def shade_cell(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def table_simple(headers, rows, widths_cm=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    for j, h in enumerate(headers):
        set_cell(t.rows[0].cells[j], h, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF), align=WD_ALIGN_PARAGRAPH.CENTER)
        shade_cell(t.rows[0].cells[j], "2A78D6")
    for row in rows:
        cells = t.add_row().cells
        for j, val in enumerate(row):
            set_cell(cells[j], str(val), align=WD_ALIGN_PARAGRAPH.CENTER if j > 0 else WD_ALIGN_PARAGRAPH.LEFT)
    if widths_cm:
        for row in t.rows:
            for j, w in enumerate(widths_cm):
                row.cells[j].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return t


def page_break():
    doc.add_page_break()


def toc_field():
    p = doc.add_paragraph()
    run = p.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = 'TOC \\o "1-3" \\h \\z \\u'
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_text = OxmlElement("w:t")
    fld_text.text = "Faire un clic droit puis 'Mettre à jour les champs' pour générer la table des matières."
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    r_element = run._r
    r_element.append(fld_begin)
    r_element.append(instr)
    r_element.append(fld_sep)
    r_element.append(fld_text)
    r_element.append(fld_end)


# =====================================================================
# PAGE DE GARDE
# =====================================================================
for _ in range(4):
    doc.add_paragraph()

para("Institut Supérieur d'Informatique", size=13, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, color=GRIS)
para("Techniques de Calcul Intelligent", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, color=GRIS)

for _ in range(3):
    doc.add_paragraph()

para("RAPPORT DE PROJET", size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, color=GRIS)
doc.add_paragraph()
para("Optimisation de l'ordonnancement des interventions", size=24, bold=True,
     align=WD_ALIGN_PARAGRAPH.CENTER, color=ACCENT, space_after=2)
para("chirurgicales par algorithme génétique", size=24, bold=True,
     align=WD_ALIGN_PARAGRAPH.CENTER, color=ACCENT)

for _ in range(3):
    doc.add_paragraph()

t = doc.add_table(rows=3, cols=2)
t.alignment = WD_TABLE_ALIGNMENT.CENTER
labels = [("Approche retenue", "Algorithmes Génétiques (AG)"),
          ("Réalisé par", "[Nom Prénom à compléter]"),
          ("Date", "Novembre 2026")]
for i, (k, v) in enumerate(labels):
    set_cell(t.rows[i].cells[0], k, bold=True)
    set_cell(t.rows[i].cells[1], v)
    t.rows[i].cells[0].width = Cm(5)
    t.rows[i].cells[1].width = Cm(8)

for _ in range(6):
    doc.add_paragraph()
para("Année universitaire 2026 / 2027", size=11, align=WD_ALIGN_PARAGRAPH.CENTER, color=GRIS)

page_break()

# =====================================================================
# TABLE DES MATIERES
# =====================================================================
para("Table des matières", size=18, bold=True, color=ACCENT)
toc_field()
page_break()

# =====================================================================
# 1. INTRODUCTION
# =====================================================================
doc.add_heading("1. Introduction et contexte", level=1)
para(
    "La gestion d'un bloc opératoire est l'une des activités les plus critiques et "
    "les plus coûteuses d'un établissement hospitalier. Chaque jour, un nombre "
    "limité de salles et de chirurgiens doit absorber un flux d'interventions aux "
    "contraintes hétérogènes : durées variables, degrés d'urgence différents, "
    "disponibilité des équipes chirurgicales. Un mauvais ordonnancement se traduit "
    "directement par des dépassements d'horaires (heures supplémentaires "
    "coûteuses), des temps d'attente excessifs pour les patients les plus "
    "urgents, et une sous-utilisation des ressources disponibles."
)
para(
    "Ce type de problème appartient à la famille des problèmes d'ordonnancement "
    "(scheduling), classés NP-difficiles dès que le nombre de ressources et de "
    "tâches dépasse quelques unités. Les méthodes exactes (programmation linéaire "
    "en nombres entiers, branch and bound) deviennent rapidement impraticables en "
    "temps réel. Les métaheuristiques, et en particulier les algorithmes "
    "génétiques (AG), offrent un compromis efficace entre qualité de solution et "
    "temps de calcul, ce qui justifie leur utilisation récurrente dans la "
    "littérature hospitalière."
)

doc.add_heading("2. Problématique", level=1)
para(
    "Comment affecter un ensemble d'interventions chirurgicales à un ensemble de "
    "salles d'opération, en respectant la disponibilité des chirurgiens et les "
    "horaires d'ouverture des salles, de façon à :"
)
for item in [
    "minimiser la durée totale d'occupation des salles (makespan) ;",
    "minimiser les dépassements d'horaire (heures supplémentaires) ;",
    "minimiser le temps d'attente des patients, pondéré par leur degré d'urgence ?",
]:
    doc.add_paragraph(item, style="List Bullet")
para(
    "Ce problème combine des aspects du job-shop scheduling (plusieurs machines, "
    "plusieurs tâches, contraintes de ressources partagées — ici les chirurgiens) "
    "et des contraintes de priorité propres au contexte médical."
)

# =====================================================================
# 3. ETAT DE L'ART
# =====================================================================
doc.add_heading("3. État de l'art des algorithmes génétiques", level=1)
para(
    "Les algorithmes génétiques, introduits par Holland (1975) et popularisés par "
    "Goldberg (1989), sont des métaheuristiques d'optimisation inspirées de la "
    "sélection naturelle. Ils manipulent une population de solutions candidates "
    "(individus), évaluées par une fonction de fitness, et les font évoluer par "
    "des opérateurs de sélection, de croisement et de mutation sur plusieurs "
    "générations."
)
para("Principes clés mobilisés dans ce projet :", bold=True)
principes = [
    ("Encodage", "représentation d'une solution sous forme de chromosome. Pour les "
     "problèmes d'ordonnancement, l'encodage par permutation est classique : le "
     "chromosome représente un ordre de priorité de traitement des tâches, "
     "traduit ensuite en planning concret par un algorithme de décodage."),
    ("Sélection par tournoi", "k individus sont tirés au hasard, le meilleur est "
     "conservé comme parent. Simple, efficace, et facilement réglable via la "
     "taille du tournoi."),
    ("Croisement par ordre (Order Crossover, OX)", "opérateur de croisement dédié "
     "aux encodages de permutation, qui préserve la validité des chromosomes "
     "(chaque intervention apparaît une seule fois)."),
    ("Mutation par échange (swap mutation)", "échange aléatoire de deux gènes, qui "
     "introduit de la diversité sans briser la contrainte de permutation."),
    ("Élitisme", "conservation des meilleurs individus d'une génération à l'autre, "
     "garantissant que la qualité de la meilleure solution ne régresse jamais."),
]
for titre, texte in principes:
    p = doc.add_paragraph(style="List Bullet")
    r1 = p.add_run(titre + " — ")
    r1.bold = True
    p.add_run(texte)
para(
    "L'utilisation des AG pour l'ordonnancement hospitalier est largement "
    "documentée (ordonnancement de blocs opératoires, planification des gardes, "
    "affectation des lits), précisément parce que la fonction de fitness peut "
    "agréger facilement des critères hétérogènes (temps, coût, satisfaction) sous "
    "forme d'une somme pondérée — ce que les méthodes exactes gèrent plus "
    "difficilement dès que les critères deviennent non linéaires ou combinés."
)

page_break()

# =====================================================================
# 4. MODELISATION
# =====================================================================
doc.add_heading("4. Modélisation du problème", level=1)

doc.add_heading("4.1 Données", level=2)
para("Un jeu de données synthétique mais réaliste a été généré (data/interventions.csv) :")
table_simple(
    ["Paramètre", "Valeur"],
    [
        ["Nombre d'interventions", "24"],
        ["Nombre de salles d'opération", "4"],
        ["Nombre de chirurgiens", "5"],
        ["Durée d'ouverture d'une salle", "480 min (08h00 - 16h00)"],
        ["Durée d'une intervention", "30 à 180 minutes (aléatoire)"],
        ["Degré de priorité", "Urgente (20%), Semi-urgente (30%), Élective (50%)"],
        ["Temps au plus tôt (cas urgents)", "arrivée aléatoire entre 0 et 240 min"],
    ],
    widths_cm=[8, 8],
)

doc.add_heading("4.2 Variables de décision", level=2)
para("Pour chaque intervention i, il faut déterminer :")
doc.add_paragraph("la salle d'affectation salle(i) ;", style="List Bullet")
doc.add_paragraph("l'heure de début début(i).", style="List Bullet")

doc.add_heading("4.3 Contraintes", level=2)
for c in [
    "Une salle ne peut traiter qu'une intervention à la fois.",
    "Un chirurgien ne peut opérer qu'une intervention à la fois.",
    "Une intervention ne peut démarrer avant son temps au plus tôt (temps_pret).",
]:
    doc.add_paragraph(c, style="List Bullet")

doc.add_heading("4.4 Fonction objectif (fitness à minimiser)", level=2)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("fitness = w1·makespan + w2·dépassement + w3·attente_pondérée")
r.bold = True
r.italic = True
r.font.size = Pt(12)
para("avec :")
for c in [
    "makespan : instant de fin de la dernière intervention, toutes salles confondues ;",
    "dépassement : somme, sur toutes les salles, du temps au-delà de l'horaire de fermeture ;",
    "attente_pondérée : somme des temps d'attente de chaque intervention (début - temps au plus tôt), "
    "pondérée par un poids d'urgence (3 pour urgente, 2 pour semi-urgente, 1 pour élective) ;",
    "poids retenus : w1 = 1, w2 = 5 (les heures supplémentaires sont fortement pénalisées), w3 = 1.",
]:
    doc.add_paragraph(c, style="List Bullet")

page_break()

# =====================================================================
# 5. METHODOLOGIE
# =====================================================================
doc.add_heading("5. Méthodologie (conception de l'AG)", level=1)

doc.add_heading("5.1 Encodage", level=2)
para(
    "Chaque chromosome est une permutation des 24 interventions. Il ne décrit pas "
    "directement le planning, mais l'ordre de priorité dans lequel les "
    "interventions sont proposées à l'algorithme de décodage."
)

doc.add_heading("5.2 Décodage (heuristique de liste)", level=2)
para(
    "Pour transformer une permutation en planning réalisable, on parcourt les "
    "interventions dans l'ordre du chromosome. Pour chacune, on calcule, pour "
    "chaque salle, l'instant de démarrage possible le plus tôt (le maximum entre "
    "la disponibilité de la salle, celle du chirurgien, et le temps au plus tôt "
    "de l'intervention), puis on retient la salle qui permet le démarrage le plus "
    "précoce. Cette heuristique garantit qu'aucune permutation ne produit de "
    "planning invalide : la fitness reflète uniquement la qualité de "
    "l'ordonnancement, sans besoin de mécanisme de réparation."
)

doc.add_heading("5.3 Opérateurs génétiques", level=2)
table_simple(
    ["Opérateur", "Choix", "Justification"],
    [
        ["Sélection", "Tournoi (k = 3)", "Pression de sélection modérée et réglable"],
        ["Croisement", "Order Crossover (OX)", "Préserve la validité de la permutation"],
        ["Mutation", "Échange (taux = 5%)", "Diversité sans invalider le chromosome"],
        ["Élitisme", "5 meilleurs individus", "Monotonie de la convergence"],
    ],
    widths_cm=[3.5, 4.5, 7.5],
)

doc.add_heading("5.4 Paramètres retenus", level=2)
table_simple(
    ["Paramètre", "Valeur par défaut"],
    [
        ["Taille de la population", "150"],
        ["Nombre de générations", "150"],
        ["Taux de mutation", "0,05"],
        ["Taille du tournoi", "3"],
        ["Élitisme", "5"],
    ],
    widths_cm=[8, 8],
)
para("Ces valeurs ont été choisies après l'analyse de sensibilité présentée en section 8.3.")

# =====================================================================
# 6. IMPLEMENTATION
# =====================================================================
doc.add_heading("6. Implémentation", level=1)
para(
    "Le projet est implémenté en Python 3.12, sans dépendance à une bibliothèque "
    "d'AG externe (implémentation « from scratch » à but pédagogique), en "
    "s'appuyant uniquement sur numpy, pandas et matplotlib."
)
para("Organisation du code (dossier src/) :", bold=True)
code_struct = (
    "src/\n"
    "├── probleme.py             # génération des données, décodage, fonction de fitness\n"
    "├── algorithme_genetique.py # boucle AG : sélection, croisement OX, mutation, élitisme\n"
    "├── references.py           # méthodes de référence : gloutonne et aléatoire\n"
    "├── visualisation.py        # génération des figures (Gantt, convergence, boxplot...)\n"
    "└── experiences.py          # script principal, orchestre l'ensemble des expériences"
)
p = doc.add_paragraph()
r = p.add_run(code_struct)
r.font.name = "Consolas"
r.font.size = Pt(9.5)
p.paragraph_format.space_after = Pt(12)

doc.add_heading("6.1 Capture d'écran — exécution du programme", level=2)
figure(f"{FIG}/capture_terminal.png", width_cm=15.5,
       legende="Figure 1 — Sortie console de experiences.py : génération des données, "
               "exécution de l'AG, calcul des références, génération des figures.")

page_break()

# =====================================================================
# 7. PROTOCOLE EXPERIMENTAL
# =====================================================================
doc.add_heading("7. Protocole expérimental", level=1)
para("Trois approches sont comparées sur le même jeu de données :")
protocole = [
    ("Règle gloutonne (statique)", "les interventions sont triées par priorité "
     "décroissante puis par durée croissante (règle Shortest Processing Time), "
     "puis décodées une seule fois. Représente la pratique manuelle courante."),
    ("Recherche aléatoire", "au même budget de calcul que l'AG (150 × 150 = "
     "22 500 évaluations), on tire des permutations aléatoires et on conserve la "
     "meilleure. Permet de vérifier que l'AG fait mieux qu'un simple tirage "
     "massif à effort de calcul égal."),
    ("Algorithme génétique", "tel que décrit en section 5."),
]
for i, (titre, texte) in enumerate(protocole, 1):
    p = doc.add_paragraph(style="List Number")
    r1 = p.add_run(titre + " — ")
    r1.bold = True
    p.add_run(texte)
para(
    "Pour chaque approche stochastique (AG, aléatoire), 20 exécutions "
    "indépendantes (graines différentes) sont effectuées afin de mesurer la "
    "robustesse des résultats (moyenne, écart-type)."
)
para(
    "Une analyse de sensibilité est également menée sur deux hyperparamètres "
    "clés de l'AG : le taux de mutation et la taille de la population (5 graines "
    "par valeur testée)."
)

page_break()

# =====================================================================
# 8. RESULTATS
# =====================================================================
doc.add_heading("8. Résultats et analyse", level=1)

doc.add_heading("8.1 Comparaison des trois approches", level=2)
figure(f"{FIG}/gantt_avant_apres.png", width_cm=16,
       legende="Figure 2 — Diagramme de Gantt du planning obtenu par la règle gloutonne "
               "(haut) comparé à celui obtenu par l'algorithme génétique (bas). Les "
               "couleurs indiquent le degré d'urgence de chaque intervention.")

rows = []
for _, r in recap.iterrows():
    def fmt(v):
        return "—" if pd.isna(v) else f"{v:,.0f}".replace(",", " ")
    rows.append([r["Methode"], fmt(r["fitness"]), fmt(r["makespan"]), fmt(r["depassement"]), fmt(r["attente_ponderee"])])
table_simple(["Méthode", "Fitness", "Makespan (min)", "Dépassement (min)", "Attente pondérée"],
             rows, widths_cm=[5, 2.7, 3, 3, 3])

g = recap.set_index("Methode")
gain_makespan = 100 * (1 - g.loc["Algorithme genetique", "makespan"] / g.loc["Regle gloutonne", "makespan"])
gain_depassement = 100 * (1 - g.loc["Algorithme genetique", "depassement"] / g.loc["Regle gloutonne", "depassement"])
gain_attente = 100 * (1 - g.loc["Algorithme genetique", "attente_ponderee"] / g.loc["Regle gloutonne", "attente_ponderee"])
para(
    f"L'AG réduit le makespan de {gain_makespan:.0f}% "
    f"({g.loc['Regle gloutonne','makespan']:.0f} → {g.loc['Algorithme genetique','makespan']:.0f} min), "
    f"le dépassement d'horaire de {gain_depassement:.0f}% "
    f"({g.loc['Regle gloutonne','depassement']:.0f} → {g.loc['Algorithme genetique','depassement']:.0f} min) "
    f"et l'attente pondérée des patients de {gain_attente:.0f}% "
    f"({g.loc['Regle gloutonne','attente_ponderee']:.0f} → {g.loc['Algorithme genetique','attente_ponderee']:.0f}) "
    "par rapport à la règle gloutonne."
)

doc.add_heading("8.2 Convergence et comparaison à budget de calcul égal", level=2)
figure(f"{FIG}/convergence.png", width_cm=14.5,
       legende="Figure 3 — Évolution de la meilleure fitness au fil des générations pour "
               "l'AG, comparée à la recherche aléatoire (même budget) et à la règle "
               "gloutonne (référence statique).")
figure(f"{FIG}/boxplot_comparaison.png", width_cm=13,
       legende="Figure 4 — Distribution de la fitness finale obtenue sur 20 exécutions "
               "indépendantes de l'AG et de la recherche aléatoire, comparée à la règle "
               "gloutonne.")

page_break()

doc.add_heading("8.3 Analyse de sensibilité des hyperparamètres", level=2)
figure(f"{FIG}/sensibilite_mutation.png", width_cm=13.5,
       legende="Figure 5 — Fitness finale moyenne (5 graines) en fonction du taux de mutation.")
figure(f"{FIG}/sensibilite_population.png", width_cm=13.5,
       legende="Figure 6 — Fitness finale moyenne (5 graines) en fonction de la taille de la population.")

doc.add_heading("8.4 Synthèse chiffrée", level=2)
gain_glouton = 100 * (1 - g.loc["Algorithme genetique", "fitness"] / g.loc["Regle gloutonne", "fitness"])
gain_alea = 100 * (1 - g.loc["Algorithme genetique", "fitness"] / g.loc["Recherche aleatoire (meilleure)", "fitness"])
ga_moy, ga_std, ga_min = reps["AG"].mean(), reps["AG"].std(), reps["AG"].min()
al_moy, al_std, al_min = reps["Aleatoire"].mean(), reps["Aleatoire"].std(), reps["Aleatoire"].min()

table_simple(
    ["Indicateur", "Valeur"],
    [
        ["Gain AG vs règle gloutonne", f"{gain_glouton:.1f}%"],
        ["Gain AG vs recherche aléatoire (même budget)", f"{gain_alea:.1f}%"],
        ["Fitness AG — moyenne sur 20 exécutions", f"{ga_moy:,.1f} (écart-type {ga_std:.1f} ; min {ga_min:.0f})".replace(",", " ")],
        ["Fitness aléatoire — moyenne sur 20 exécutions", f"{al_moy:,.1f} (écart-type {al_std:.1f} ; min {al_min:.0f})".replace(",", " ")],
        ["Temps de calcul d'une exécution de l'AG", "≈ 6,4 s (150 pop × 150 générations)"],
    ],
    widths_cm=[9, 7],
)
para(
    f"L'écart-type de l'AG ({ga_std:.1f}) est près de {al_std/ga_std:.0f} fois plus faible que celui de "
    f"la recherche aléatoire ({al_std:.1f}) : non seulement l'AG trouve de meilleures "
    "solutions, mais il le fait de façon beaucoup plus reproductible d'une "
    "exécution à l'autre — un critère important pour un outil destiné à un usage "
    "opérationnel récurrent."
)

page_break()

# =====================================================================
# 9. DISCUSSION
# =====================================================================
doc.add_heading("9. Discussion", level=1)
for c in [
    "L'AG converge vers une solution nettement meilleure que la règle gloutonne "
    "statique, en particulier sur la réduction des dépassements d'horaire (le "
    "terme le plus fortement pondéré de la fitness).",
    "À budget de calcul identique, l'AG surpasse systématiquement la recherche "
    "aléatoire pure, ce qui confirme l'intérêt des opérateurs de sélection, "
    "croisement et mutation par rapport à un simple échantillonnage.",
    "L'analyse de sensibilité montre qu'un taux de mutation trop faible ralentit "
    "la convergence (manque de diversité), tandis qu'un taux trop élevé la "
    "dégrade (perte d'exploitation des bonnes solutions) — un compromis autour "
    "de 5% s'est révélé le plus robuste.",
]:
    doc.add_paragraph(c, style="List Bullet")
p = doc.add_paragraph(style="List Bullet")
r1 = p.add_run("Limites — ")
r1.bold = True
p.add_run(
    "le modèle ne prend pas en compte les temps de nettoyage/changement de "
    "salle entre deux interventions, ni les contraintes d'enchaînement liées au "
    "matériel spécifique. Une extension naturelle consisterait à ajouter un "
    "temps de battement fixe entre deux interventions dans la même salle."
)

# =====================================================================
# 10. CONCLUSION
# =====================================================================
doc.add_heading("10. Conclusion et perspectives", level=1)
para(
    "Ce projet a permis de modéliser le problème d'ordonnancement des "
    "interventions chirurgicales comme un problème d'optimisation combinatoire, "
    "puis de le résoudre à l'aide d'un algorithme génétique à encodage par "
    "permutation. Les résultats expérimentaux montrent un gain significatif par "
    "rapport à une règle de gestion manuelle (gloutonne) et par rapport à une "
    "recherche aléatoire à effort de calcul équivalent. Les pistes "
    "d'amélioration incluent la prise en compte de contraintes supplémentaires "
    "(temps de nettoyage, disponibilité partielle des chirurgiens, salles "
    "spécialisées) et la comparaison avec d'autres métaheuristiques (recherche "
    "tabou, essaims particulaires)."
)

# =====================================================================
# 11. REFERENCES
# =====================================================================
doc.add_heading("11. Références", level=1)
for ref in [
    "J. H. Holland, Adaptation in Natural and Artificial Systems, 1975.",
    "D. E. Goldberg, Genetic Algorithms in Search, Optimization and Machine Learning, Addison-Wesley, 1989.",
    "M. Gen, R. Cheng, Genetic Algorithms and Engineering Optimization, Wiley, 2000.",
    "Littérature sur l'ordonnancement des blocs opératoires (operating room scheduling) par métaheuristiques.",
]:
    doc.add_paragraph(ref, style="List Bullet")

page_break()

# =====================================================================
# 12. ANNEXE
# =====================================================================
doc.add_heading("12. Annexe : extraits de code source", level=1)
para(
    "Le code source complet est fourni séparément (dossier src/). Les deux "
    "extraits ci-dessous présentent le cœur de la modélisation (fonction de "
    "fitness) et le cœur de l'algorithme génétique (boucle principale)."
)

doc.add_heading("12.1 Fonction de fitness (probleme.py)", level=2)
code_fitness = '''def evaluer_planning(planning, donnees):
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
    return {"fitness": fitness, "makespan": makespan,
            "depassement": depassement, "attente_ponderee": attente_ponderee}'''
p = doc.add_paragraph()
r = p.add_run(code_fitness)
r.font.name = "Consolas"
r.font.size = Pt(8.5)
p.paragraph_format.space_after = Pt(14)

doc.add_heading("12.2 Boucle principale de l'AG (algorithme_genetique.py)", level=2)
code_ga = '''for generation in range(n_generations):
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
    fitnesses = np.array([fitness_permutation(ind, donnees) for ind in population])'''
p = doc.add_paragraph()
r = p.add_run(code_ga)
r.font.name = "Consolas"
r.font.size = Pt(8.5)

doc.save("rapport.docx")
print("Document genere : rapport.docx")
