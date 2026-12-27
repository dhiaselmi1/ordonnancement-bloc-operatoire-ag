"""Generation des figures du rapport (convergence, Gantt, comparaisons)."""

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# Palette (cf. skill dataviz - palette de reference)
SURFACE = "#fcfcfb"
ENCRE_PRIMAIRE = "#0b0b0b"
ENCRE_SECONDAIRE = "#52514e"
ENCRE_MUTED = "#898781"
GRILLE = "#e1e0d9"
AXE = "#c3c2b7"

BLEU = "#2a78d6"      # AG
ORANGE = "#eb6834"    # Glouton
AQUA = "#1baf7a"      # Aleatoire

CRITIQUE = "#d03b3b"  # Priorite 1 - Urgente
AVERTISSEMENT = "#fab219"  # Priorite 2 - Semi-urgente
BON = "#0ca30c"        # Priorite 3 - Elective

COULEUR_PRIORITE = {1: CRITIQUE, 2: AVERTISSEMENT, 3: BON}
NOM_PRIORITE = {1: "Urgente", 2: "Semi-urgente", 3: "Elective"}

DEBUT_JOURNEE_MIN = 8 * 60  # la journee de bloc commence a 08h00


def minutes_vers_heure(m):
    total = DEBUT_JOURNEE_MIN + int(round(m))
    return f"{total // 60:02d}h{total % 60:02d}"


def _style_axes(ax):
    ax.set_facecolor(SURFACE)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_color(AXE)
    ax.tick_params(colors=ENCRE_SECONDAIRE)
    ax.grid(axis="y", color=GRILLE, linewidth=0.8, zorder=0)
    ax.set_axisbelow(True)


def figure_gantt_comparaison(planning_avant, titre_avant, planning_apres, titre_apres, donnees, chemin):
    n_salles = len(donnees["salles"])
    duree_salle = donnees["duree_salle"]

    fig, axes = plt.subplots(2, 1, figsize=(11, 7), facecolor=SURFACE)

    for ax, planning, titre in zip(axes, [planning_avant, planning_apres], [titre_avant, titre_apres]):
        _style_axes(ax)
        for bloc in planning:
            couleur = COULEUR_PRIORITE[bloc["priorite"]]
            ax.barh(
                bloc["salle"],
                bloc["fin"] - bloc["debut"],
                left=bloc["debut"],
                height=0.6,
                color=couleur,
                edgecolor=SURFACE,
                linewidth=1.5,
                zorder=3,
            )
            if bloc["fin"] - bloc["debut"] > 25:
                ax.text(
                    (bloc["debut"] + bloc["fin"]) / 2,
                    bloc["salle"],
                    f"I{bloc['id'] + 1}",
                    ha="center",
                    va="center",
                    fontsize=7,
                    color="white",
                    zorder=4,
                )

        ax.axvline(duree_salle, color=ENCRE_PRIMAIRE, linestyle="--", linewidth=1.2, zorder=2)
        ax.text(duree_salle + 4, n_salles - 0.4, "Fermeture", fontsize=8, color=ENCRE_PRIMAIRE)

        ax.set_yticks(range(n_salles))
        ax.set_yticklabels([s["nom"] for s in donnees["salles"]], color=ENCRE_PRIMAIRE)
        ax.set_ylim(-0.5, n_salles - 0.5)
        ax.invert_yaxis()

        xmax = max(duree_salle, max(b["fin"] for b in planning)) + 30
        xticks = np.arange(0, xmax, 60)
        ax.set_xticks(xticks)
        ax.set_xticklabels([minutes_vers_heure(t) for t in xticks], fontsize=8)
        ax.set_xlim(0, xmax)

        ax.set_title(titre, color=ENCRE_PRIMAIRE, fontsize=12, loc="left", fontweight="bold")

    legende = [mpatches.Patch(color=COULEUR_PRIORITE[p], label=NOM_PRIORITE[p]) for p in (1, 2, 3)]
    fig.legend(handles=legende, loc="lower center", ncol=3, frameon=False, labelcolor=ENCRE_PRIMAIRE)

    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(chemin, dpi=160, facecolor=SURFACE)
    plt.close(fig)


def figure_convergence(historique_ga, fitness_glouton, fitness_aleatoire_histo, chemin):
    fig, ax = plt.subplots(figsize=(8, 5), facecolor=SURFACE)
    _style_axes(ax)

    generations = np.arange(len(historique_ga))
    ax.plot(generations, historique_ga, color=BLEU, linewidth=2, label="Algorithme genetique", zorder=3)
    ax.plot(
        np.arange(len(fitness_aleatoire_histo)) / max(1, len(fitness_aleatoire_histo) - 1) * (len(historique_ga) - 1),
        fitness_aleatoire_histo,
        color=AQUA,
        linewidth=2,
        label="Recherche aleatoire (meme budget)",
        zorder=3,
    )
    ax.axhline(fitness_glouton, color=ORANGE, linewidth=2, linestyle="--", label="Regle gloutonne (statique)", zorder=3)

    ax.set_xlabel("Generation", color=ENCRE_SECONDAIRE)
    ax.set_ylabel("Fitness (plus petit = meilleur)", color=ENCRE_SECONDAIRE)
    ax.set_title("Convergence de l'algorithme genetique", color=ENCRE_PRIMAIRE, fontsize=13, loc="left", fontweight="bold")
    ax.legend(frameon=False, labelcolor=ENCRE_PRIMAIRE)

    fig.tight_layout()
    fig.savefig(chemin, dpi=160, facecolor=SURFACE)
    plt.close(fig)


def figure_boxplot_comparaison(fitness_ga, fitness_aleatoire, fitness_glouton, chemin, n_executions=None):
    fig, ax = plt.subplots(figsize=(7, 5), facecolor=SURFACE)
    _style_axes(ax)

    donnees_box = [fitness_aleatoire, fitness_ga]
    bp = ax.boxplot(
        donnees_box,
        tick_labels=["Aleatoire\n(meme budget)", "Algorithme\ngenetique"],
        patch_artist=True,
        widths=0.5,
        zorder=3,
    )
    for patch, couleur in zip(bp["boxes"], [AQUA, BLEU]):
        patch.set_facecolor(couleur)
        patch.set_alpha(0.75)
    for element in ("whiskers", "caps", "medians"):
        for line in bp[element]:
            line.set_color(ENCRE_PRIMAIRE)

    ax.axhline(fitness_glouton, color=ORANGE, linewidth=2, linestyle="--", label="Regle gloutonne (statique)", zorder=2)
    ax.legend(frameon=False, labelcolor=ENCRE_PRIMAIRE)

    ax.set_ylabel("Fitness finale (plus petit = meilleur)", color=ENCRE_SECONDAIRE)
    n_executions = n_executions if n_executions is not None else len(fitness_ga)
    ax.set_title(f"Distribution de la fitness finale sur {n_executions} executions", color=ENCRE_PRIMAIRE, fontsize=13, loc="left", fontweight="bold")

    fig.tight_layout()
    fig.savefig(chemin, dpi=160, facecolor=SURFACE)
    plt.close(fig)


def figure_sensibilite(valeurs_param, moyennes, ecarts_types, nom_param, chemin):
    fig, ax = plt.subplots(figsize=(7, 5), facecolor=SURFACE)
    _style_axes(ax)

    x = np.arange(len(valeurs_param))
    ax.errorbar(
        x, moyennes, yerr=ecarts_types, color=BLEU, linewidth=2, marker="o",
        markersize=7, capsize=4, ecolor=ENCRE_MUTED, zorder=3,
    )
    ax.set_xticks(x)
    ax.set_xticklabels([str(v) for v in valeurs_param])
    ax.set_xlabel(nom_param, color=ENCRE_SECONDAIRE)
    ax.set_ylabel("Fitness finale moyenne (5 graines)", color=ENCRE_SECONDAIRE)
    ax.set_title(f"Sensibilite au parametre : {nom_param}", color=ENCRE_PRIMAIRE, fontsize=13, loc="left", fontweight="bold")

    fig.tight_layout()
    fig.savefig(chemin, dpi=160, facecolor=SURFACE)
    plt.close(fig)


def figure_occupation_ressources(planning, donnees, chemin):
    """Barres du temps occupe par salle et par chirurgien (planning optimise),
    comparees a la duree d'ouverture d'une salle (ligne de reference)."""
    n_salles = len(donnees["salles"])
    n_chirurgiens = donnees["n_chirurgiens"]
    duree_salle = donnees["duree_salle"]

    temps_salle = np.zeros(n_salles)
    temps_chirurgien = np.zeros(n_chirurgiens)
    for bloc in planning:
        duree = bloc["fin"] - bloc["debut"]
        temps_salle[bloc["salle"]] += duree
        temps_chirurgien[bloc["chirurgien"]] += duree

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), facecolor=SURFACE)

    for ax, valeurs, etiquettes, titre in zip(
        axes,
        [temps_salle, temps_chirurgien],
        [[s["nom"] for s in donnees["salles"]], [f"Chir. {i + 1}" for i in range(n_chirurgiens)]],
        ["Temps occupe par salle", "Temps occupe par chirurgien"],
    ):
        _style_axes(ax)
        x = np.arange(len(valeurs))
        taux = 100 * valeurs / duree_salle
        couleurs = [BLEU if t <= 100 else CRITIQUE for t in taux]
        ax.bar(x, valeurs, color=couleurs, zorder=3, width=0.55)
        ax.axhline(duree_salle, color=ENCRE_PRIMAIRE, linestyle="--", linewidth=1.2, zorder=2)
        ax.text(len(valeurs) - 0.4, duree_salle + 8, "Ouverture", fontsize=8, color=ENCRE_PRIMAIRE, ha="right")

        for xi, (v, t) in enumerate(zip(valeurs, taux)):
            ax.text(xi, v + 10, f"{t:.0f}%", ha="center", fontsize=8, color=ENCRE_SECONDAIRE)

        ax.set_xticks(x)
        ax.set_xticklabels(etiquettes, fontsize=8.5)
        ax.set_ylabel("Minutes occupees", color=ENCRE_SECONDAIRE)
        ax.set_title(titre, color=ENCRE_PRIMAIRE, fontsize=12, loc="left", fontweight="bold")
        ax.set_ylim(0, max(duree_salle, valeurs.max()) * 1.2)

    fig.tight_layout()
    fig.savefig(chemin, dpi=160, facecolor=SURFACE)
    plt.close(fig)


def figure_terminal(lignes_texte, chemin, titre="Terminal - execution du projet"):
    """Rendu d'une capsule type terminal a partir d'une sortie console reelle."""
    fond = "#1a1a19"
    encre = "#f0efec"
    muted = "#898781"

    n_lignes = len(lignes_texte)
    hauteur = max(3.5, 0.26 * n_lignes + 0.8)

    fig = plt.figure(figsize=(10, hauteur), facecolor=fond)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.axis("off")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)

    ax.add_patch(mpatches.FancyBboxPatch((0.0, 1 - 0.09), 1.0, 0.09, boxstyle="round,pad=0,rounding_size=0",
                                          linewidth=0, facecolor="#262625", transform=ax.transAxes, zorder=1))
    for i, c in enumerate(["#e34948", "#eda100", "#1baf7a"]):
        ax.add_patch(mpatches.Circle((0.02 + i * 0.022, 1 - 0.045), 0.009, color=c, transform=ax.transAxes, zorder=2))
    ax.text(0.5, 1 - 0.045, titre, ha="center", va="center", color=muted, fontsize=10, family="monospace", transform=ax.transAxes)

    y0 = 1 - 0.09 - 0.05
    pas = (y0 - 0.03) / max(1, n_lignes)
    for i, ligne in enumerate(lignes_texte):
        ax.text(0.015, y0 - i * pas, ligne, ha="left", va="top", color=encre, fontsize=9, family="monospace", transform=ax.transAxes)

    fig.savefig(chemin, dpi=160, facecolor=fond)
    plt.close(fig)
