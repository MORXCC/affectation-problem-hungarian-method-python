import random
import time
import tkinter as tk
from tkinter import messagebox, ttk

from codesource import (
    convertir_pour_maximisation,
    methode_hongroise,
    rendre_carree,
    trouver_chemin,
)

# Palette visuelle centralisée
COULEURS = {
    "fond_app": "#f1f5f9",
    "fond_carte": "#ffffff",
    "bordure_carte": "#cbd5e1",
    "texte": "#0f172a",
    "texte_sec": "#334155",
    "texte_discret": "#64748b",
    "bleu_titre": "#1d4ed8",
    "violet_iter": "#6d28d9",
    "vert_succes": "#15803d",
    "ambre_alerte": "#b45309",
    # Badge durée
    "badge_duree_fond": "#e2e8f0",
    "badge_duree_bord": "#94a3b8",
    "badge_duree_texte": "#0f172a",
    # Cellules de la matrice
    "cell_vide": "#ffffff",
    "cell_fictive": "#f8fafc",
    "cell_couverte_1": "#e0f2fe",
    "cell_couverte_2": "#c7d2fe",
    "cell_min": "#fef3c7",
    "bordure_min": "#d97706",
    "texte_min": "#92400e",
    # Zéros encadrés / barrés
    "zero_encadre_fond": "#dcfce7",
    "zero_encadre_bord": "#16a34a",
    "zero_encadre_texte": "#14532d",
    "zero_barre_trait": "#dc2626",
    "zero_barre_texte": "#991b1b",
    # Traits couvrants (Étape 5) & marques de Konig
    "trait": "#2563eb",
    "marque_konig": "#d97706",
    # Badges d'ajustement (Étape 6)
    "aj_moins_fond": "#ecfdf5",
    "aj_moins_texte": "#15803d",
    "aj_egal_fond": "#f0f9ff",
    "aj_plus_fond": "#eef2ff",
    "aj_plus_texte": "#4338ca",
    # Grille interne
    "grille": "#cbd5e1",
    "cadre_matrice": "#64748b",
}


def copier_matrice(matrice):
    """Retourne une copie indépendante d'une matrice 2D."""
    return [ligne[:] for ligne in matrice]


def noms_entetes(nb_lignes, nb_colonnes, n_carre):
    """Génère les étiquettes compactes des lignes (A/Af) et colonnes (T/Tf)."""
    lignes = [
        f"A{i + 1}" if i < nb_lignes else f"Af{i - nb_lignes + 1}"
        for i in range(n_carre)
    ]
    colonnes = [
        f"T{j + 1}" if j < nb_colonnes else f"Tf{j - nb_colonnes + 1}"
        for j in range(n_carre)
    ]
    return lignes, colonnes


def classer_zeros(matrice, affectations):
    """
    Sépare les zéros de la matrice en deux ensembles :
      - zeros_encadres : zéros affectés (retenus dans le couplage)
      - zeros_barres   : zéros non affectés (barrés)
    """
    ens_aff = set(affectations) if affectations is not None else set()
    zeros_encadres = set()
    zeros_barres = set()
    for i, ligne in enumerate(matrice):
        for j, val in enumerate(ligne):
            if (i, j) in ens_aff:
                zeros_encadres.add((i, j))
            elif val == 0:
                zeros_barres.add((i, j))
    return zeros_encadres, zeros_barres


def methode_hongroise_avec_etapes(couts):
    """
    Exécute exactement l'algorithme de methode_hongroise() de codesource.py
    (en réutilisant trouver_chemin) tout en enregistrant chaque étape.
    """
    n = len(couts)
    matrice = copier_matrice(couts)
    etapes = {
        "mins_lignes": [],
        "apres_lignes": None,
        "mins_colonnes": [],
        "apres_colonnes": None,
        "iterations": [],
    }

    # ---------- ÉTAPE 1 : réduction des lignes ----------
    for i in range(n):
        minimum = min(matrice[i])
        etapes["mins_lignes"].append(minimum)
        for j in range(n):
            matrice[i][j] = matrice[i][j] - minimum
    etapes["apres_lignes"] = copier_matrice(matrice)

    # ---------- ÉTAPE 2 : réduction des colonnes ----------
    for j in range(n):
        minimum = matrice[0][j]
        for i in range(n):
            if matrice[i][j] < minimum:
                minimum = matrice[i][j]
        etapes["mins_colonnes"].append(minimum)
        for i in range(n):
            matrice[i][j] = matrice[i][j] - minimum
    etapes["apres_colonnes"] = copier_matrice(matrice)

    # ---------- BOUCLE PRINCIPALE ----------
    numero_iter = 0
    while True:
        numero_iter += 1
        info_iter = {
            "numero": numero_iter,
            "matrice_debut": copier_matrice(matrice),
        }

        # ÉTAPE 3 : affectation maximale avec les zéros
        col_vers_ligne = [-1] * n
        nb_affectations = 0
        for i in range(n):
            visite = [False] * n
            if trouver_chemin(i, matrice, visite, col_vers_ligne):
                nb_affectations = nb_affectations + 1

        affectations_courantes = sorted(
            (col_vers_ligne[j], j) for j in range(n) if col_vers_ligne[j] != -1
        )
        zeros_encadres, zeros_barres = classer_zeros(
            matrice, affectations_courantes)

        info_iter["col_vers_ligne"] = col_vers_ligne[:]
        info_iter["affectations"] = affectations_courantes
        info_iter["zeros_encadres"] = zeros_encadres
        info_iter["zeros_barres"] = zeros_barres
        info_iter["nb_affectations"] = nb_affectations

        # ÉTAPE 4 : test d'optimalité
        if nb_affectations == n:
            info_iter["optimale"] = True
            etapes["iterations"].append(info_iter)
            break

        info_iter["optimale"] = False

        # ÉTAPE 5 : marquage (Konig) et tracé des traits
        ligne_marquee = [True] * n
        for j in range(n):
            if col_vers_ligne[j] != -1:
                ligne_marquee[col_vers_ligne[j]] = False
        colonne_marquee = [False] * n

        changement = True
        while changement:
            changement = False
            for i in range(n):
                if ligne_marquee[i]:
                    for j in range(n):
                        if matrice[i][j] == 0 and not colonne_marquee[j]:
                            colonne_marquee[j] = True
                            changement = True
                            if col_vers_ligne[j] != -1:
                                ligne_marquee[col_vers_ligne[j]] = True

        info_iter["ligne_marquee"] = ligne_marquee[:]
        info_iter["colonne_marquee"] = colonne_marquee[:]

        # ÉTAPE 6 : plus petit élément non couvert et ajustement
        petit = None
        pos_petit = None
        for i in range(n):
            for j in range(n):
                if ligne_marquee[i] and not colonne_marquee[j]:
                    if petit is None or matrice[i][j] < petit:
                        petit = matrice[i][j]
                        pos_petit = (i, j)

        if petit is None:
            raise RuntimeError(
                "Impossible de trouver un élément non couvert lors de l'étape 6."
            )

        info_iter["petit"] = petit
        info_iter["pos_petit"] = pos_petit

        for i in range(n):
            for j in range(n):
                if ligne_marquee[i] and not colonne_marquee[j]:
                    matrice[i][j] = matrice[i][j] - petit
                elif (not ligne_marquee[i]) and colonne_marquee[j]:
                    matrice[i][j] = matrice[i][j] + petit

        info_iter["matrice_apres"] = copier_matrice(matrice)
        etapes["iterations"].append(info_iter)

    # ---------- RÉSULTAT ----------
    affectation = []
    cout_total = 0
    for j in range(n):
        i = col_vers_ligne[j]
        affectation.append((i, j))
        cout_total = cout_total + couts[i][j]
    affectation.sort()
    return affectation, cout_total, etapes


def _creer_rectangle_arrondi(canevas, x1, y1, x2, y2, rayon=5, **kwargs):
    """Dessine un rectangle à coins arrondis via un polygone lissé sur Canvas."""
    r = min(rayon, (x2 - x1) / 2, (y2 - y1) / 2)
    points = [
        x1 + r, y1,
        x2 - r, y1,
        x2, y1,
        x2, y1 + r,
        x2, y2 - r,
        x2, y2,
        x2 - r, y2,
        x1 + r, y2,
        x1, y2,
        x1, y2 - r,
        x1, y1 + r,
        x1, y1,
    ]
    return canevas.create_polygon(points, smooth=True, **kwargs)


def dessiner_matrice_canvas(
    parent,
    matrice,
    etiquettes_lignes=None,
    etiquettes_colonnes=None,
    zeros_encadres=None,
    zeros_barres=None,
    lignes_tracees=None,
    colonnes_tracees=None,
    lignes_marquees=None,
    colonnes_marquees=None,
    pos_petit=None,
    mins_lignes=None,
    mins_colonnes=None,
    ajustement=None,
    nb_lignes_reelles=None,
    nb_colonnes_reelles=None,
):
    """
    Dessine une matrice sous forme de widget tk.Canvas lisible :
      - Zéros encadrés : rectangle vert autour du 0 (affecté)
      - Zéros barrés   : barre oblique rouge sur le 0 (non affecté)
      - Traits (Step 5): vraies lignes bleues continues traversant la ligne/colonne,
                         avec fond coloré (0 trait = blanc, 1 trait = bleu clair,
                         intersection 2 traits = indigo clair) et halo derrière le texte
      - Marques Konig  : coches ambre  sur les lignes et colonnes marquées
      - Min non couvert: contour ambre gras sur la case du plus petit élément
      - Étape 6        : pastilles discrètes -p / +p dans le coin des cases modifiées
    """
    nb_l = len(matrice)
    nb_c = len(matrice[0]) if nb_l else 0
    if nb_l == 0 or nb_c == 0:
        return tk.Canvas(parent, width=10, height=10, bg=COULEURS["fond_carte"])

    if etiquettes_lignes is None:
        etiquettes_lignes = [f"A{i + 1}" for i in range(nb_l)]
    if etiquettes_colonnes is None:
        etiquettes_colonnes = [f"T{j + 1}" for j in range(nb_c)]

    ens_encadres = set(zeros_encadres) if zeros_encadres else set()
    ens_barres = set(zeros_barres) if zeros_barres else set()
    a_traits = (lignes_tracees is not None) or (colonnes_tracees is not None)
    lt = lignes_tracees if lignes_tracees is not None else [False] * nb_l
    ct = colonnes_tracees if colonnes_tracees is not None else [False] * nb_c

    # Taille dynamique selon la dimension et le nombre de chiffres
    max_txt_val = max(len(str(v)) for ligne in matrice for v in ligne)
    max_lbl_col = max(len(lbl) for lbl in etiquettes_colonnes)
    max_lbl_lig = max(len(lbl) for lbl in etiquettes_lignes)

    grand = max(nb_l, nb_c) >= 8
    base_w = 46 if grand else 58
    cell_w = max(base_w, max(max_txt_val, max_lbl_col)
                 * 9 + (18 if ajustement else 22))
    cell_h = 40 if grand else 44
    font_val = ("TkDefaultFont", 9 if grand else 10)
    font_val_bold = ("TkDefaultFont", 9 if grand else 10, "bold")
    font_hdr = ("TkDefaultFont", 8 if grand else 9, "bold")
    font_hdr_fictif = ("TkDefaultFont", 8 if grand else 9, "italic")
    font_badge = ("TkDefaultFont", 7)

    # Marges pour étiquettes, coches Konig, dépassement des traits et minimums
    pad_left = 10
    pad_top = 8
    marge_gauche_trait = 10 if a_traits else 2
    header_w = max(40, max_lbl_lig * 8 + 14)
    marque_col_h = 18 if colonnes_marquees is not None else 0
    header_h = 30

    # Marge droite (coches Konig OU colonne "min soustrait")
    droite_w = 14
    if mins_lignes is not None:
        max_min_l = max(len(f"-{m}") for m in mins_lignes)
        droite_w = max(62, max_min_l * 8 + 30)
    elif lignes_marquees is not None:
        droite_w = 38
    elif a_traits:
        droite_w = 18

    # Marge basse (ligne "min soustrait")
    bas_h = 32 if mins_colonnes is not None else (16 if a_traits else 10)

    grid_x0 = pad_left + header_w + marge_gauche_trait
    grid_y0 = pad_top + marque_col_h + header_h
    grid_x1 = grid_x0 + nb_c * cell_w
    grid_y1 = grid_y0 + nb_l * cell_h

    total_w = grid_x1 + droite_w + 8
    total_h = grid_y1 + bas_h

    canevas = tk.Canvas(
        parent,
        width=total_w,
        height=total_h,
        bg=COULEURS["fond_carte"],
        highlightthickness=0,
    )

    # ---------- 1. FOND DE CHAQUE CASE ----------
    for i in range(nb_l):
        for j in range(nb_c):
            x1 = grid_x0 + j * cell_w
            y1 = grid_y0 + i * cell_h
            x2 = x1 + cell_w
            y2 = y1 + cell_h

            est_fictive = (
                (nb_lignes_reelles is not None and i >= nb_lignes_reelles)
                or (nb_colonnes_reelles is not None and j >= nb_colonnes_reelles)
            )

            if a_traits:
                nb_couv = int(lt[i]) + int(ct[j])
                if nb_couv == 0:
                    fill = (
                        COULEURS["cell_min"]
                        if pos_petit == (i, j)
                        else COULEURS["cell_vide"]
                    )
                elif nb_couv == 1:
                    fill = COULEURS["cell_couverte_1"]
                else:
                    fill = COULEURS["cell_couverte_2"]
            elif ajustement is not None:
                aj_lt, aj_ct, _ = ajustement
                nb_couv = int(aj_lt[i]) + int(aj_ct[j])
                if nb_couv == 0:
                    fill = COULEURS["aj_moins_fond"]
                elif nb_couv == 1:
                    fill = COULEURS["aj_egal_fond"]
                else:
                    fill = COULEURS["aj_plus_fond"]
            else:
                fill = COULEURS["cell_fictive"] if est_fictive else COULEURS["cell_vide"]

            canevas.create_rectangle(
                x1, y1, x2, y2, fill=fill, outline=COULEURS["grille"], width=1
            )

    # Cadre extérieur propre autour de la matrice
    canevas.create_rectangle(
        grid_x0, grid_y0, grid_x1, grid_y1,
        outline=COULEURS["cadre_matrice"], width=1.5,
    )

    # ---------- 2. TRAITS COUVRANTS (ÉTAPE 5) ----------
    if a_traits:
        for i in range(nb_l):
            if lt[i]:
                cy = grid_y0 + i * cell_h + cell_h / 2
                canevas.create_line(
                    grid_x0 - 9, cy, grid_x1 + 9, cy,
                    fill=COULEURS["trait"], width=2.8, capstyle="round",
                )
        for j in range(nb_c):
            if ct[j]:
                cx = grid_x0 + j * cell_w + cell_w / 2
                canevas.create_line(
                    cx, grid_y0 - 9, cx, grid_y1 + 9,
                    fill=COULEURS["trait"], width=2.8, capstyle="round",
                )

    # ---------- 3. VALEURS, ZÉROS ENCADRÉS, ZÉROS BARRÉS ----------
    for i in range(nb_l):
        for j in range(nb_c):
            x1 = grid_x0 + j * cell_w
            y1 = grid_y0 + i * cell_h
            cx = x1 + cell_w / 2
            cy = y1 + cell_h / 2
            val = matrice[i][j]
            txt = str(val)

            if a_traits:
                nb_couv = int(lt[i]) + int(ct[j])
                if nb_couv == 0:
                    bg_local = (
                        COULEURS["cell_min"]
                        if pos_petit == (i, j)
                        else COULEURS["cell_vide"]
                    )
                elif nb_couv == 1:
                    bg_local = COULEURS["cell_couverte_1"]
                else:
                    bg_local = COULEURS["cell_couverte_2"]
            elif ajustement is not None:
                aj_lt, aj_ct, _ = ajustement
                nb_couv = int(aj_lt[i]) + int(aj_ct[j])
                if nb_couv == 0:
                    bg_local = COULEURS["aj_moins_fond"]
                elif nb_couv == 1:
                    bg_local = COULEURS["aj_egal_fond"]
                else:
                    bg_local = COULEURS["aj_plus_fond"]
            else:
                bg_local = None

            if (i, j) in ens_encadres:
                box_hw = max(14, len(txt) * 5 + 9)
                box_hh = 13 if grand else 15
                _creer_rectangle_arrondi(
                    canevas,
                    cx - box_hw, cy - box_hh,
                    cx + box_hw, cy + box_hh,
                    rayon=4,
                    fill=COULEURS["zero_encadre_fond"],
                    outline=COULEURS["zero_encadre_bord"],
                    width=2.1,
                )
                canevas.create_text(
                    cx, cy, text=txt,
                    fill=COULEURS["zero_encadre_texte"], font=font_val_bold,
                )
            elif (i, j) in ens_barres:
                if a_traits and (lt[i] or ct[j]):
                    hw = max(10, len(txt) * 4 + 5)
                    hh = 10
                    canevas.create_rectangle(
                        cx - hw, cy - hh, cx + hw, cy + hh,
                        fill=bg_local, outline="",
                    )
                canevas.create_text(
                    cx, cy, text=txt,
                    fill=COULEURS["zero_barre_texte"], font=font_val_bold,
                )
                d_x = 8 if grand else 9
                d_y = 9 if grand else 11
                canevas.create_line(
                    cx - d_x, cy + d_y, cx + d_x, cy - d_y,
                    fill=COULEURS["zero_barre_trait"], width=2.1, capstyle="round",
                )
            else:
                if a_traits and (lt[i] or ct[j]):
                    hw = max(10, len(txt) * 4 + 5)
                    hh = 10
                    canevas.create_rectangle(
                        cx - hw, cy - hh, cx + hw, cy + hh,
                        fill=bg_local, outline="",
                    )

                couleur_txt = (
                    COULEURS["texte_min"]
                    if (a_traits and pos_petit == (i, j))
                    else COULEURS["texte"]
                )
                police_txt = (
                    font_val_bold
                    if (a_traits and pos_petit == (i, j))
                    else font_val
                )
                canevas.create_text(
                    cx, cy, text=txt, fill=couleur_txt, font=police_txt)

            if ajustement is not None:
                aj_lt, aj_ct, petit_val = ajustement
                nb_couv = int(aj_lt[i]) + int(aj_ct[j])
                if nb_couv == 0:
                    canevas.create_text(
                        x1 + cell_w - 4, y1 + 3,
                        text=f"-{petit_val}", anchor="ne",
                        fill=COULEURS["aj_moins_texte"], font=font_badge,
                    )
                elif nb_couv == 2:
                    canevas.create_text(
                        x1 + cell_w - 4, y1 + 3,
                        text=f"+{petit_val}", anchor="ne",
                        fill=COULEURS["aj_plus_texte"], font=font_badge,
                    )

    if a_traits and pos_petit is not None:
        pi, pj = pos_petit
        px1 = grid_x0 + pj * cell_w + 1
        py1 = grid_y0 + pi * cell_h + 1
        canevas.create_rectangle(
            px1, py1, px1 + cell_w - 2, py1 + cell_h - 2,
            outline=COULEURS["bordure_min"], width=2.2,
        )

    # ---------- 4. EN-TETES DE LIGNES & COLONNES ----------
    for j in range(nb_c):
        cx = grid_x0 + j * cell_w + cell_w / 2
        est_fictive = nb_colonnes_reelles is not None and j >= nb_colonnes_reelles
        if a_traits and ct[j]:
            couleur_hdr = COULEURS["trait"]
            pol = font_hdr
        elif est_fictive:
            couleur_hdr = COULEURS["texte_discret"]
            pol = font_hdr_fictif
        else:
            couleur_hdr = COULEURS["texte_sec"]
            pol = font_hdr
        canevas.create_text(
            cx, grid_y0 - header_h / 2 - (4 if a_traits else 0),
            text=etiquettes_colonnes[j], fill=couleur_hdr, font=pol,
        )
        if colonnes_marquees is not None and colonnes_marquees[j]:
            canevas.create_text(
                cx, pad_top + marque_col_h / 2,
                text="X", fill=COULEURS["marque_konig"],
                font=("TkDefaultFont", 10, "bold"),
            )

    for i in range(nb_l):
        cy = grid_y0 + i * cell_h + cell_h / 2
        est_fictive = nb_lignes_reelles is not None and i >= nb_lignes_reelles
        if a_traits and lt[i]:
            couleur_hdr = COULEURS["trait"]
            pol = font_hdr
        elif est_fictive:
            couleur_hdr = COULEURS["texte_discret"]
            pol = font_hdr_fictif
        else:
            couleur_hdr = COULEURS["texte_sec"]
            pol = font_hdr
        canevas.create_text(
            grid_x0 - marge_gauche_trait - 6, cy,
            text=etiquettes_lignes[i], anchor="e",
            fill=couleur_hdr, font=pol,
        )
        if lignes_marquees is not None and lignes_marquees[i]:
            canevas.create_text(
                grid_x1 + 22, cy,
                text="X", fill=COULEURS["marque_konig"],
                font=("TkDefaultFont", 10, "bold"),
            )

    # ---------- 5. ANNOTATIONS DES MINIMUMS (ÉTAPES 1 & 2) ----------
    if mins_lignes is not None:
        canevas.create_text(
            grid_x1 + droite_w / 2, grid_y0 - header_h / 2,
            text="min", fill=COULEURS["bleu_titre"], font=font_hdr,
        )
        for i, m in enumerate(mins_lignes):
            cy = grid_y0 + i * cell_h + cell_h / 2
            lbl = "0 (=)" if m == 0 else f"- {m}"
            col = COULEURS["texte_discret"] if m == 0 else COULEURS["bleu_titre"]
            canevas.create_text(
                grid_x1 + droite_w / 2, cy,
                text=lbl, fill=col, font=("TkDefaultFont", 9, "bold"),
            )

    if mins_colonnes is not None:
        canevas.create_text(
            grid_x0 - marge_gauche_trait - 6, grid_y1 + 17,
            text="min", anchor="e", fill=COULEURS["bleu_titre"], font=font_hdr,
        )
        for j, m in enumerate(mins_colonnes):
            cx = grid_x0 + j * cell_w + cell_w / 2
            lbl = "0 (=)" if m == 0 else f"- {m}"
            col = COULEURS["texte_discret"] if m == 0 else COULEURS["bleu_titre"]
            canevas.create_text(
                cx, grid_y1 + 17,
                text=lbl, fill=col, font=("TkDefaultFont", 9, "bold"),
            )

    return canevas


class ApplicationMethodeHongroise:
    TAILLE_MAX = 101

    def __init__(self, racine):
        self.racine = racine
        self.racine.title("Résolveur Méthode Hongroise")
        largeur = min(1280, self.racine.winfo_screenwidth() - 40)
        hauteur = min(820, self.racine.winfo_screenheight() - 90)
        self.racine.geometry(f"{largeur}x{hauteur}")
        self.racine.minsize(min(980, largeur), min(600, hauteur))
        self.racine.configure(bg=COULEURS["fond_app"])

        self.var_lignes = tk.IntVar(value=4)
        self.var_colonnes = tk.IntVar(value=4)
        self.var_objectif = tk.StringVar(value="min")
        self.var_afficher_etapes = tk.BooleanVar(value=True)
        self.var_min_alea = tk.StringVar(value="0")
        self.var_max_alea = tk.StringVar(value="50")

        self.champs = []
        self.nb_lignes_actuel = 0
        self.nb_colonnes_actuel = 0
        self.dernier_calcul = None
        self.duree_reponse_ms = None

        self._configurer_styles()
        self._construire_interface()
        self.construire_grille()

    def _configurer_styles(self):
        style = ttk.Style(self.racine)
        style.theme_use("clam")

        bg = COULEURS["fond_app"]
        style.configure("TFrame", background=bg)
        style.configure("TPanedwindow", background=bg)
        style.configure("TLabelframe", background=bg)
        style.configure(
            "TLabelframe.Label",
            background=bg,
            foreground=COULEURS["texte"],
            font=("TkDefaultFont", 10, "bold"),
        )
        style.configure("TLabel", background=bg, foreground="#1e293b")
        style.configure("TRadiobutton", background=bg, foreground="#1e293b")
        style.configure("TCheckbutton", background=bg,
                        foreground=COULEURS["texte"])

        style.configure(
            "Titre.TLabel",
            background=bg,
            foreground=COULEURS["texte"],
            font=("TkDefaultFont", 15, "bold"),
        )
        style.configure(
            "SousTitre.TLabel",
            background=bg,
            foreground="#475569",
            font=("TkDefaultFont", 9),
        )
        style.configure(
            "Accent.TButton",
            background="#2563eb",
            foreground="#ffffff",
            padding=(14, 6),
            font=("TkDefaultFont", 10, "bold"),
        )
        style.map(
            "Accent.TButton",
            background=[("active", "#1d4ed8"), ("pressed", "#1e40af")],
        )
        style.configure("TButton", padding=(10, 6))

    def _construire_interface(self):
        conteneur = ttk.Frame(self.racine, padding=14)
        conteneur.pack(fill="both", expand=True)

        # En-tEte
        ttk.Label(
            conteneur,
            text="Résolveur  Méthode Hongroise",
            style="Titre.TLabel",
        ).pack(anchor="w")

        # 1. Configuration
        cadre_config = ttk.LabelFrame(
            conteneur, text="Configuration", padding=10)
        cadre_config.pack(fill="x", pady=(0, 8))

        ttk.Label(cadre_config, text="Agents (lignes) :").grid(
            row=0, column=0, padx=(0, 6), sticky="w"
        )
        ttk.Spinbox(
            cadre_config,
            from_=1,
            to=self.TAILLE_MAX,
            textvariable=self.var_lignes,
            width=5,
        ).grid(row=0, column=1, padx=(0, 14))

        ttk.Label(cadre_config, text="Taches (colonnes) :").grid(
            row=0, column=2, padx=(0, 6), sticky="w"
        )
        ttk.Spinbox(
            cadre_config,
            from_=1,
            to=self.TAILLE_MAX,
            textvariable=self.var_colonnes,
            width=5,
        ).grid(row=0, column=3, padx=(0, 14))

        ttk.Button(
            cadre_config,
            text="Créer / Redimensionner",
            command=self.construire_grille,
        ).grid(row=0, column=4, padx=(0, 20))

        cadre_objectif = ttk.Frame(cadre_config)
        cadre_objectif.grid(row=1, column=0, columnspan=5,
                            sticky="w", pady=(8, 0))
        ttk.Label(cadre_objectif, text="Objectif :").pack(
            side="left", padx=(0, 10))
        for texte, valeur in (("Minimisation", "min"), ("Maximisation", "max")):
            ttk.Radiobutton(
                cadre_objectif,
                text=texte,
                variable=self.var_objectif,
                value=valeur,
            ).pack(side="left", padx=(0, 14))

        # 2. Actions + remplissage aléatoire + durée + option d'affichage des étapes
        cadre_actions = ttk.Frame(conteneur)
        cadre_actions.pack(fill="x", pady=(0, 8))

        ttk.Button(
            cadre_actions,
            text="Résoudre",
            style="Accent.TButton",
            command=self.resoudre,
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            cadre_actions,
            text="Charger un exemple (4*4)",
            command=self.charger_exemple,
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            cadre_actions,
            text="Effacer",
            command=self.effacer_grille,
        ).pack(side="left", padx=(0, 12))

        # Bloc remplissage aléatoire dans un range [min, max]
        cadre_alea = ttk.Frame(cadre_actions)
        cadre_alea.pack(side="left", padx=(0, 8))
        ttk.Label(cadre_alea, text="Range :").pack(side="left", padx=(0, 4))
        ttk.Entry(cadre_alea, textvariable=self.var_min_alea, width=6, justify="center").pack(
            side="left"
        )
        ttk.Label(cadre_alea, text="à").pack(side="left", padx=4)
        ttk.Entry(cadre_alea, textvariable=self.var_max_alea, width=6, justify="center").pack(
            side="left", padx=(0, 6)
        )
        ttk.Button(
            cadre_alea,
            text="Remplir aléatoirement",
            command=self.remplir_aleatoire,
        ).pack(side="left")

        # Partie droite : icone durée de réponse + case étapes
        cadre_droite = ttk.Frame(cadre_actions)
        cadre_droite.pack(side="right")

        self._construire_badge_duree(cadre_droite).pack(
            side="left", padx=(0, 14)
        )

        ttk.Checkbutton(
            cadre_droite,
            text="Afficher les étapes intermédiaires",
            variable=self.var_afficher_etapes,
            command=self._mettre_a_jour_affichage,
        ).pack(side="left")

        # 3. Saisie à gauche, étapes à droite (séparation déplaçable)
        volet = ttk.PanedWindow(conteneur, orient="horizontal")
        volet.pack(fill="both", expand=True)

        # 3a. Grille de saisie
        cadre_externe = ttk.LabelFrame(
            volet, text="Matrice des couts (entiers)", padding=8
        )
        self.canevas_saisie = tk.Canvas(
            cadre_externe, highlightthickness=0, bg="#f8fafc", width=430, height=185
        )
        def_saisie_v = ttk.Scrollbar(
            cadre_externe, orient="vertical", command=self.canevas_saisie.yview
        )
        def_saisie_h = ttk.Scrollbar(
            cadre_externe, orient="horizontal", command=self.canevas_saisie.xview
        )
        self.canevas_saisie.configure(
            yscrollcommand=def_saisie_v.set, xscrollcommand=def_saisie_h.set
        )
        self.canevas_saisie.grid(row=0, column=0, sticky="nsew")
        def_saisie_v.grid(row=0, column=1, sticky="ns")
        def_saisie_h.grid(row=1, column=0, sticky="ew")
        cadre_externe.rowconfigure(0, weight=1)
        cadre_externe.columnconfigure(0, weight=1)

        self.cadre_matrice = tk.Frame(self.canevas_saisie, bg="#f8fafc")
        self.canevas_saisie.create_window(
            (0, 0), window=self.cadre_matrice, anchor="nw"
        )
        self.cadre_matrice.bind(
            "<Configure>",
            lambda _e: self.canevas_saisie.configure(
                scrollregion=self.canevas_saisie.bbox("all")
            ),
        )
        volet.add(cadre_externe, weight=0)

        # 3b. Panneau visuel défilable des résultats et étapes
        cadre_resultats = ttk.LabelFrame(
            volet, text="Résultats et étapes visuelles", padding=8
        )
        self.canevas_etapes = tk.Canvas(
            cadre_resultats, highlightthickness=0, bg="#eef2f6"
        )
        def_res_v = ttk.Scrollbar(
            cadre_resultats, orient="vertical", command=self.canevas_etapes.yview
        )
        def_res_h = ttk.Scrollbar(
            cadre_resultats, orient="horizontal", command=self.canevas_etapes.xview
        )
        self.canevas_etapes.configure(
            yscrollcommand=def_res_v.set, xscrollcommand=def_res_h.set
        )
        self.canevas_etapes.grid(row=0, column=0, sticky="nsew")
        def_res_v.grid(row=0, column=1, sticky="ns")
        def_res_h.grid(row=1, column=0, sticky="ew")
        cadre_resultats.rowconfigure(0, weight=1)
        cadre_resultats.columnconfigure(0, weight=1)

        self.cadre_etapes = tk.Frame(self.canevas_etapes, bg="#eef2f6")
        self.fenetre_etapes_id = self.canevas_etapes.create_window(
            (0, 0), window=self.cadre_etapes, anchor="nw"
        )
        self.cadre_etapes.bind("<Configure>", self._actualiser_scroll_etapes)
        self.canevas_etapes.bind(
            "<Configure>", self._redimensionner_largeur_etapes)

        self._cadre_resultats = cadre_resultats
        self.racine.bind_all("<MouseWheel>", self._gerer_molette, add="+")
        self.racine.bind_all("<Shift-MouseWheel>",
                             self._gerer_molette_h, add="+")
        if self.racine.tk.call("tk", "windowingsystem") == "x11":
            self.racine.bind_all(
                "<Button-4>", self._gerer_molette_linux, add="+")
            self.racine.bind_all(
                "<Button-5>", self._gerer_molette_linux, add="+")

        volet.add(cadre_resultats, weight=1)

        self._afficher_message_accueil(
            "Saisissez des entiers dans la matrice (ou cliquez sur "
            " Charger un exemple (4*4)  /  Remplir aléatoirement ), "
            "puis cliquez sur  Résoudre .\n"
            "Cochez ou décochez  Afficher les étapes intermédiaires  "
            "à tout moment pour afficher ou masquer le détail visuel."
        )

    def _construire_badge_duree(self, parent):
        """Crée une icone chronomètre + texte affichant la durée de réponse."""
        canevas = tk.Canvas(
            parent,
            width=128,
            height=28,
            bg=COULEURS["fond_app"],
            highlightthickness=0,
        )
        _creer_rectangle_arrondi(
            canevas,
            1, 2, 127, 26,
            rayon=6,
            fill=COULEURS["badge_duree_fond"],
            outline=COULEURS["badge_duree_bord"],
            width=1.2,
        )
        # Icone chronomètre (cercle + bouton supérieur + aiguille)
        canevas.create_oval(
            9, 7, 23, 21, outline=COULEURS["bleu_titre"], width=1.8)
        canevas.create_line(
            16, 4, 16, 7, fill=COULEURS["bleu_titre"], width=1.8)
        canevas.create_line(
            16, 14, 16, 10, fill=COULEURS["bleu_titre"], width=1.6)
        canevas.create_line(
            16, 14, 19, 14, fill=COULEURS["bleu_titre"], width=1.6)

        self._badge_duree_texte_id = canevas.create_text(
            30, 14,
            text="Temps : ",
            anchor="w",
            fill=COULEURS["badge_duree_texte"],
            font=("TkDefaultFont", 9, "bold"),
        )
        self._canevas_duree = canevas
        return canevas

    def _mettre_a_jour_badge_duree(self, duree_ms):
        """Formate et affiche la durée de calcul dans le badge chronomètre."""
        self.duree_reponse_ms = duree_ms
        if duree_ms is None:
            libelle = "Temps : "
        elif duree_ms < 1000:
            libelle = f"Temps : {duree_ms:.1f} ms"
        else:
            libelle = f"Temps : {duree_ms / 1000:.3f} s"
        self._canevas_duree.itemconfigure(
            self._badge_duree_texte_id, text=libelle)

    def remplir_aleatoire(self):
        """Remplit la matrice avec des entiers aléatoires dans [min, max]."""
        try:
            borne_min = int(self.var_min_alea.get().strip())
            borne_max = int(self.var_max_alea.get().strip())
        except ValueError:
            messagebox.showerror(
                "Plage invalide",
                "Les bornes Min et Max doivent Etre des nombres entiers.",
            )
            return

        if borne_min > borne_max:
            messagebox.showerror(
                "Plage invalide",
                "La borne Min doit Etre inférieure ou égale à la borne Max.",
            )
            return

        self._reinitialiser_couleurs()
        self.dernier_calcul = None
        for champs_ligne in self.champs:
            for champ in champs_ligne:
                valeur = random.randint(borne_min, borne_max)
                champ.delete(0, "end")
                champ.insert(0, str(valeur))

        self._afficher_message_accueil(
            f"Matrice remplie aléatoirement avec des entiers entre {borne_min} et {borne_max}.\n"
            "Cliquez sur  Résoudre  pour lancer la méthode hongroise."
        )

    def _actualiser_scroll_etapes(self, _event=None):
        self.canevas_etapes.configure(
            scrollregion=self.canevas_etapes.bbox("all"))

    def _adapter_textes(self):
        """Fait passer à la ligne les textes longs selon la largeur du panneau."""
        largeur = self.canevas_etapes.winfo_width()
        if largeur <= 1:
            return
        a_traiter = [self.cadre_etapes]
        while a_traiter:
            widget = a_traiter.pop()
            a_traiter.extend(widget.winfo_children())
            if isinstance(widget, tk.Label):
                widget.configure(wraplength=max(
                    250, largeur - 70), justify="left")
        self.cadre_etapes.update_idletasks()

    def _redimensionner_largeur_etapes(self, event):
        self._adapter_textes()
        largeur_min = max(event.width, self.cadre_etapes.winfo_reqwidth())
        self.canevas_etapes.itemconfigure(
            self.fenetre_etapes_id, width=largeur_min)

    def _pointeur_dans_resultats(self, event):
        widget = self.racine.winfo_containing(event.x_root, event.y_root)
        while widget is not None:
            if widget == self._cadre_resultats:
                return True
            widget = getattr(widget, "master", None)
        return False

    def _gerer_molette(self, event):
        if not self._pointeur_dans_resultats(event):
            return
        pas = -1 if event.delta > 0 else 1
        if abs(event.delta) >= 120:
            pas = int(-event.delta / 120)
        self.canevas_etapes.yview_scroll(pas, "units")

    def _gerer_molette_h(self, event):
        if not self._pointeur_dans_resultats(event):
            return
        pas = -1 if event.delta > 0 else 1
        if abs(event.delta) >= 120:
            pas = int(-event.delta / 120)
        self.canevas_etapes.xview_scroll(pas, "units")

    def _gerer_molette_linux(self, event):
        if not self._pointeur_dans_resultats(event):
            return
        pas = -1 if event.num == 4 else 1
        if event.state & 0x0001:
            self.canevas_etapes.xview_scroll(pas, "units")
        else:
            self.canevas_etapes.yview_scroll(pas, "units")

    # ---------- Construction de la grille de saisie ----------

    def construire_grille(self, exemple=None):
        """Crée ou redimensionne la grille de saisie des couts."""
        try:
            lignes = int(self.var_lignes.get())
            colonnes = int(self.var_colonnes.get())
        except (tk.TclError, ValueError):
            messagebox.showerror(
                "Taille invalide",
                "Le nombre de lignes et de colonnes doit Etre un entier valide.",
            )
            return

        if not (1 <= lignes <= self.TAILLE_MAX) or not (1 <= colonnes <= self.TAILLE_MAX):
            messagebox.showerror(
                "Taille invalide",
                f"Veuillez choisir entre 1 et {self.TAILLE_MAX} lignes et colonnes.",
            )
            return

        precedentes = {}
        if exemple is None:
            for r, champs_ligne in enumerate(self.champs):
                for c, champ in enumerate(champs_ligne):
                    precedentes[(r, c)] = champ.get()

        for widget in self.cadre_matrice.winfo_children():
            widget.destroy()

        self.champs = []
        self.nb_lignes_actuel = lignes
        self.nb_colonnes_actuel = colonnes
        self.dernier_calcul = None
        self._mettre_a_jour_badge_duree(None)

        for c in range(colonnes):
            tk.Label(
                self.cadre_matrice,
                text=f"Tache {c + 1}",
                bg="#f8fafc",
                fg=COULEURS["texte_sec"],
                font=("TkDefaultFont", 9, "bold"),
                padx=6,
                pady=3,
            ).grid(row=0, column=c + 1)

        for r in range(lignes):
            tk.Label(
                self.cadre_matrice,
                text=f"Agent {r + 1}",
                bg="#f8fafc",
                fg=COULEURS["texte_sec"],
                font=("TkDefaultFont", 9, "bold"),
                padx=6,
                pady=3,
            ).grid(row=r + 1, column=0, sticky="e")

            champs_ligne = []
            for c in range(colonnes):
                champ = tk.Entry(
                    self.cadre_matrice,
                    width=8,
                    justify="center",
                    bg="#ffffff",
                    fg=COULEURS["texte"],
                    relief="solid",
                    borderwidth=1,
                    font=("TkDefaultFont", 10),
                )
                champ.grid(row=r + 1, column=c + 1, padx=4, pady=3, ipady=3)
                if exemple is not None:
                    champ.insert(0, str(exemple[r][c]))
                else:
                    champ.insert(0, precedentes.get((r, c), "0"))
                champs_ligne.append(champ)
            self.champs.append(champs_ligne)

        self.cadre_matrice.update_idletasks()
        self.canevas_saisie.configure(
            scrollregion=self.canevas_saisie.bbox("all"))

        if exemple is None:
            self._afficher_message_accueil(
                f"Grille prEte ({lignes}*{colonnes}). Saisissez des nombres "
                "entiers puis cliquez sur  Résoudre ."
            )

    def _reinitialiser_couleurs(self):
        for champs_ligne in self.champs:
            for champ in champs_ligne:
                champ.configure(bg="#ffffff", fg=COULEURS["texte"])

    def lire_matrice(self):
        """Lit et valide chaque case en tant que nombre entier."""
        couts = []
        for r in range(self.nb_lignes_actuel):
            valeurs_ligne = []
            for c in range(self.nb_colonnes_actuel):
                champ = self.champs[r][c]
                brut = champ.get().strip()
                try:
                    valeur = int(brut)
                except ValueError:
                    champ.configure(bg="#fecaca", fg="#7f1d1d")
                    champ.focus_set()
                    messagebox.showerror(
                        "Saisie invalide",
                        f"La case (Agent {r + 1}, Tache {c + 1}) doit contenir un nombre entier.",
                    )
                    return None
                valeurs_ligne.append(valeur)
            couts.append(valeurs_ligne)
        return couts

    # ---------- Résolution ----------

    def resoudre(self):
        """Exécute la résolution (avec ou sans trace des étapes) et mesure la durée."""
        self._reinitialiser_couleurs()
        couts = self.lire_matrice()
        if couts is None:
            return

        objectif = self.var_objectif.get()
        nb_lignes = self.nb_lignes_actuel
        nb_colonnes = self.nb_colonnes_actuel

        debut = time.perf_counter()

        if objectif == "max":
            matrice_calcul = convertir_pour_maximisation(couts)
        else:
            matrice_calcul = copier_matrice(couts)

        carree = rendre_carree(matrice_calcul)

        if self.var_afficher_etapes.get():
            affectation, _, etapes = methode_hongroise_avec_etapes(carree)
        else:
            affectation, _ = methode_hongroise(carree)
            etapes = None

        duree_ms = (time.perf_counter() - debut) * 1000.0
        self._mettre_a_jour_badge_duree(duree_ms)

        for i, j in affectation:
            if i < nb_lignes and j < nb_colonnes:
                self.champs[i][j].configure(
                    bg=COULEURS["zero_encadre_fond"],
                    fg=COULEURS["zero_encadre_texte"],
                )

        self.dernier_calcul = {
            "couts": copier_matrice(couts),
            "objectif": objectif,
            "nb_lignes": nb_lignes,
            "nb_colonnes": nb_colonnes,
            "matrice_calcul": copier_matrice(matrice_calcul),
            "carree": copier_matrice(carree),
            "affectation": affectation,
            "etapes": etapes,
            "duree_ms": duree_ms,
        }
        self._mettre_a_jour_affichage()

    def _vider_etapes(self):
        for w in self.cadre_etapes.winfo_children():
            w.destroy()

    def _nouvelle_carte(self, titre=None, couleur_titre=None, bandeau=None):
        """Crée une carte blanche à bordure fine dans la zone des étapes."""
        carte = tk.Frame(
            self.cadre_etapes,
            bg=COULEURS["fond_carte"],
            highlightbackground=bandeau if bandeau else COULEURS["bordure_carte"],
            highlightthickness=2 if bandeau else 1,
            padx=14,
            pady=10,
        )
        carte.pack(fill="x", padx=10, pady=6, anchor="nw")
        if titre:
            tk.Label(
                carte,
                text=titre,
                bg=COULEURS["fond_carte"],
                fg=couleur_titre or COULEURS["bleu_titre"],
                font=("TkDefaultFont", 10, "bold"),
                anchor="w",
            ).pack(anchor="w", pady=(0, 4))
        return carte

    def _ajouter_legende(self):
        """Affiche une légende visuelle compacte en haut des étapes."""
        carte = self._nouvelle_carte(
            titre="Légende visuelle", couleur_titre=COULEURS["texte_sec"]
        )
        ligne = tk.Frame(carte, bg=COULEURS["fond_carte"])
        ligne.pack(anchor="w")

        def item_icone(dessiner_fn, texte):
            bloc = tk.Frame(ligne, bg=COULEURS["fond_carte"])
            rang, colonne = divmod(len(ligne.winfo_children()) - 1, 3)
            bloc.grid(row=rang, column=colonne,
                      sticky="w", padx=(0, 14), pady=2)
            ic = tk.Canvas(
                bloc, width=28, height=22, bg=COULEURS["fond_carte"],
                highlightthickness=0,
            )
            ic.pack(side="left", padx=(0, 4))
            dessiner_fn(ic)
            tk.Label(
                bloc, text=texte, bg=COULEURS["fond_carte"],
                fg=COULEURS["texte_sec"], font=("TkDefaultFont", 8),
            ).pack(side="left")

        def ico_encadre(c):
            _creer_rectangle_arrondi(
                c, 3, 2, 25, 20, rayon=3,
                fill=COULEURS["zero_encadre_fond"],
                outline=COULEURS["zero_encadre_bord"], width=1.8,
            )
            c.create_text(14, 11, text="0", fill=COULEURS["zero_encadre_texte"],
                          font=("TkDefaultFont", 8, "bold"))

        def ico_barre(c):
            c.create_text(14, 11, text="0", fill=COULEURS["zero_barre_texte"],
                          font=("TkDefaultFont", 8, "bold"))
            c.create_line(7, 19, 21, 3, fill=COULEURS["zero_barre_trait"],
                          width=1.8, capstyle="round")

        def ico_trait(c):
            c.create_rectangle(
                2, 3, 26, 19, fill=COULEURS["cell_couverte_1"], outline="")
            c.create_line(0, 11, 28, 11, fill=COULEURS["trait"], width=2.4)

        def ico_inter(c):
            c.create_rectangle(2, 3, 26, 19, fill=COULEURS["cell_couverte_2"],
                               outline=COULEURS["grille"])
            c.create_line(0, 11, 28, 11, fill=COULEURS["trait"], width=2)
            c.create_line(14, 1, 14, 21, fill=COULEURS["trait"], width=2)

        def ico_min(c):
            c.create_rectangle(3, 2, 25, 20, fill=COULEURS["cell_min"],
                               outline=COULEURS["bordure_min"], width=1.8)
            c.create_text(14, 11, text="p", fill=COULEURS["texte_min"],
                          font=("TkDefaultFont", 8, "bold"))

        def ico_konig(c):
            c.create_text(14, 11, text="X", fill=COULEURS["marque_konig"],
                          font=("TkDefaultFont", 10, "bold"))

        item_icone(ico_encadre, "Zéro encadré (affecté)")
        item_icone(ico_barre, "Zéro barré (non affecté)")
        item_icone(ico_trait, "Trait (1*, inchangée)")
        item_icone(ico_inter, "Intersection (2*, +p)")
        item_icone(ico_min, "Min non couvert (p)")
        item_icone(ico_konig, "Marque Konig")

    def _ajouter_carte_resultat(self, couts, objectif, nb_lignes, nb_colonnes, affectation):
        """Affiche la carte récapitulative du résultat final."""
        carte = self._nouvelle_carte(
            titre="RÉSULTAT FINAL  Affectation optimale",
            couleur_titre=COULEURS["vert_succes"],
            bandeau=COULEURS["zero_encadre_bord"],
        )
        cout_total = 0
        for i, j in affectation:
            if i < nb_lignes and j < nb_colonnes:
                cout_total += couts[i][j]
                tk.Label(
                    carte,
                    text=f"    Agent {i + 1}  >  Tache {j + 1}    (cout : {couts[i][j]})",
                    bg=COULEURS["fond_carte"],
                    fg=COULEURS["texte"],
                    font=("TkDefaultFont", 10),
                ).pack(anchor="w", pady=1)
            elif i < nb_lignes:
                tk.Label(
                    carte,
                    text=f"    Agent {i + 1}  >  Tache fictive    (non comptée)",
                    bg=COULEURS["fond_carte"],
                    fg=COULEURS["texte_discret"],
                    font=("TkDefaultFont", 9, "italic"),
                ).pack(anchor="w", pady=1)
            elif j < nb_colonnes:
                tk.Label(
                    carte,
                    text=f"    Agent fictif  >  Tache {j + 1}    (non comptée)",
                    bg=COULEURS["fond_carte"],
                    fg=COULEURS["texte_discret"],
                    font=("TkDefaultFont", 9, "italic"),
                ).pack(anchor="w", pady=1)

        tk.Frame(carte, bg=COULEURS["bordure_carte"], height=1).pack(
            fill="x", pady=(8, 6)
        )
        libelle = "Cout total maximum" if objectif == "max" else "Cout total minimum"
        tk.Label(
            carte,
            text=f"{libelle} : {cout_total}",
            bg=COULEURS["fond_carte"],
            fg=COULEURS["vert_succes"],
            font=("TkDefaultFont", 11, "bold"),
        ).pack(anchor="w")

    def _afficher_message_accueil(self, texte):
        self._vider_etapes()
        carte = self._nouvelle_carte()
        tk.Label(
            carte,
            text=texte,
            bg=COULEURS["fond_carte"],
            fg=COULEURS["texte_discret"],
            font=("TkDefaultFont", 9),
            justify="left",
            anchor="w",
        ).pack(anchor="w")
        self._finaliser_scroll_etapes()

    def _finaliser_scroll_etapes(self):
        self.cadre_etapes.update_idletasks()
        self._adapter_textes()
        largeur = max(
            self.canevas_etapes.winfo_width(),
            self.cadre_etapes.winfo_reqwidth(),
        )
        if largeur > 1:
            self.canevas_etapes.itemconfigure(
                self.fenetre_etapes_id, width=largeur)
        self.canevas_etapes.configure(
            scrollregion=self.canevas_etapes.bbox("all"))
        self.canevas_etapes.yview_moveto(0.0)
        self.canevas_etapes.xview_moveto(0.0)

    def _mettre_a_jour_affichage(self):
        """Actualise instantanément l'affichage visuel selon la case à cocher."""
        if self.dernier_calcul is None:
            return

        c = self.dernier_calcul
        couts = c["couts"]
        objectif = c["objectif"]
        nb_lignes = c["nb_lignes"]
        nb_colonnes = c["nb_colonnes"]
        matrice_calcul = c["matrice_calcul"]
        carree = c["carree"]
        affectation = c["affectation"]

        self._vider_etapes()

        if not self.var_afficher_etapes.get():
            self._ajouter_carte_resultat(
                couts, objectif, nb_lignes, nb_colonnes, affectation
            )
            tk.Label(
                self.cadre_etapes,
                text=(
                    "Étapes intermédiaires masquées  cochez "
                    " Afficher les étapes intermédiaires  pour les voir."
                ),
                bg="#eef2f6",
                fg=COULEURS["texte_discret"],
                font=("TkDefaultFont", 9, "italic"),
            ).pack(anchor="w", padx=12, pady=(2, 8))
            self._finaliser_scroll_etapes()
            return

        if c["etapes"] is None:
            debut = time.perf_counter()
            _, _, etapes = methode_hongroise_avec_etapes(carree)
            duree_ms = (time.perf_counter() - debut) * 1000.0
            c["etapes"] = etapes
            c["duree_ms"] = duree_ms
            self._mettre_a_jour_badge_duree(duree_ms)
        etapes = c["etapes"]

        n = len(carree)
        etiq_l, etiq_c = noms_entetes(nb_lignes, nb_colonnes, n)
        etiq_l_init = [f"A{i + 1}" for i in range(nb_lignes)]
        etiq_c_init = [f"T{j + 1}" for j in range(nb_colonnes)]

        self._ajouter_legende()

        # ---------- ÉTAPE 0 : Préparation ----------
        c0 = self._nouvelle_carte(titre="ÉTAPE 0  Préparation de la matrice")
        tk.Label(
            c0,
            text=f"Matrice initiale ({nb_lignes}*{nb_colonnes}) :",
            bg=COULEURS["fond_carte"], fg=COULEURS["texte_sec"],
            font=("TkDefaultFont", 9, "bold"),
        ).pack(anchor="w", pady=(0, 4))
        dessiner_matrice_canvas(c0, couts, etiq_l_init, etiq_c_init).pack(
            anchor="w", pady=(0, 6)
        )

        if objectif == "max":
            plus_grand = max(val for ligne in couts for val in ligne)
            tk.Label(
                c0,
                text=f"Maximisation : conversion (plus grand cout -- cout), soit {plus_grand} - cout :",
                bg=COULEURS["fond_carte"], fg=COULEURS["texte_sec"],
                font=("TkDefaultFont", 9, "bold"),
            ).pack(anchor="w", pady=(4, 4))
            dessiner_matrice_canvas(
                c0, matrice_calcul, etiq_l_init, etiq_c_init
            ).pack(anchor="w", pady=(0, 6))

        if nb_lignes != nb_colonnes:
            if nb_lignes > nb_colonnes:
                ajout = f"{nb_lignes - nb_colonnes} colonne(s) fictive(s) de 0 (Tf)"
            else:
                ajout = f"{nb_colonnes - nb_lignes} ligne(s) fictive(s) de 0 (Af)"
            tk.Label(
                c0,
                text=f"Matrice rendue carrée ({n}*{n}) en ajoutant {ajout} :",
                bg=COULEURS["fond_carte"], fg=COULEURS["texte_sec"],
                font=("TkDefaultFont", 9, "bold"),
            ).pack(anchor="w", pady=(4, 4))
            dessiner_matrice_canvas(
                c0, carree, etiq_l, etiq_c,
                nb_lignes_reelles=nb_lignes, nb_colonnes_reelles=nb_colonnes,
            ).pack(anchor="w")
        else:
            tk.Label(
                c0, text="La matrice est déjà carrée.",
                bg=COULEURS["fond_carte"], fg=COULEURS["texte_discret"],
                font=("TkDefaultFont", 9, "italic"),
            ).pack(anchor="w")

        # ---------- ÉTAPE 1 : Réduction des lignes ----------
        c1 = self._nouvelle_carte(titre="ÉTAPE 1  Réduction des lignes")
        tk.Label(
            c1,
            text="On soustrait le minimum de chaque ligne (colonne  min  à droite) :",
            bg=COULEURS["fond_carte"], fg=COULEURS["texte_sec"],
            font=("TkDefaultFont", 9),
        ).pack(anchor="w", pady=(0, 4))
        dessiner_matrice_canvas(
            c1, etapes["apres_lignes"], etiq_l, etiq_c,
            mins_lignes=etapes["mins_lignes"],
            nb_lignes_reelles=nb_lignes, nb_colonnes_reelles=nb_colonnes,
        ).pack(anchor="w")

        # ---------- ÉTAPE 2 : Réduction des colonnes ----------
        c2 = self._nouvelle_carte(titre="ÉTAPE 2  Réduction des colonnes")
        tk.Label(
            c2,
            text="On soustrait le minimum de chaque colonne (ligne  min  en bas) :",
            bg=COULEURS["fond_carte"], fg=COULEURS["texte_sec"],
            font=("TkDefaultFont", 9),
        ).pack(anchor="w", pady=(0, 4))
        dessiner_matrice_canvas(
            c2, etapes["apres_colonnes"], etiq_l, etiq_c,
            mins_colonnes=etapes["mins_colonnes"],
            nb_lignes_reelles=nb_lignes, nb_colonnes_reelles=nb_colonnes,
        ).pack(anchor="w")

        # ---------- BOUCLE PRINCIPALE ----------
        for it in etapes["iterations"]:
            num = it["numero"]
            est_opt = it["optimale"]
            carte_it = self._nouvelle_carte(
                titre=f"ITÉRATION {num}" +
                ("    Solution optimale trouvée !" if est_opt else ""),
                couleur_titre=COULEURS["vert_succes"] if est_opt else COULEURS["violet_iter"],
                bandeau=COULEURS["zero_encadre_bord"] if est_opt else None,
            )

            txt_aff = ", ".join(
                f"{etiq_l[i]} > {etiq_c[j]}" for i, j in it["affectations"]
            ) or "aucune"
            nb_barres = len(it["zeros_barres"])
            tk.Label(
                carte_it,
                text=(
                    f"Étape 3  Zéros encadrés ({it['nb_affectations']}/{n}) "
                    f"et zéros barrés ({nb_barres}) :  {txt_aff}"
                ),
                bg=COULEURS["fond_carte"], fg=COULEURS["texte_sec"],
                font=("TkDefaultFont", 9, "bold"),
            ).pack(anchor="w", pady=(0, 4))

            dessiner_matrice_canvas(
                carte_it,
                it["matrice_debut"],
                etiq_l,
                etiq_c,
                zeros_encadres=it["zeros_encadres"],
                zeros_barres=it["zeros_barres"],
                nb_lignes_reelles=nb_lignes,
                nb_colonnes_reelles=nb_colonnes,
            ).pack(anchor="w", pady=(0, 6))

            if est_opt:
                tk.Label(
                    carte_it,
                    text=(
                        f"Étape 4  Optimalité atteinte : {it['nb_affectations']} == {n} "
                        "lignes affectées (un zéro encadré par ligne et par colonne)."
                    ),
                    bg=COULEURS["fond_carte"],
                    fg=COULEURS["vert_succes"],
                    font=("TkDefaultFont", 9, "bold"),
                ).pack(anchor="w")
                continue

            tk.Label(
                carte_it,
                text=(
                    f"Étape 4  Non optimal : {it['nb_affectations']} < {n} "
                    "zéros encadrés. On couvre tous les zéros avec des traits."
                ),
                bg=COULEURS["fond_carte"],
                fg=COULEURS["ambre_alerte"],
                font=("TkDefaultFont", 9, "bold"),
            ).pack(anchor="w", pady=(2, 6))

            ligne_m = it["ligne_marquee"]
            col_m = it["colonne_marquee"]
            lignes_tracees = [not x for x in ligne_m]
            colonnes_tracees = col_m[:]

            noms_l_marq = ", ".join(
                etiq_l[i] for i in range(n) if ligne_m[i]) or "aucune"
            noms_c_marq = ", ".join(etiq_c[j]
                                    for j in range(n) if col_m[j]) or "aucune"
            noms_l_trac = ", ".join(etiq_l[i] for i in range(
                n) if lignes_tracees[i]) or "aucun"
            noms_c_trac = ", ".join(etiq_c[j] for j in range(
                n) if colonnes_tracees[j]) or "aucun"
            nb_traits = sum(lignes_tracees) + sum(colonnes_tracees)

            tk.Label(
                carte_it,
                text=f"Étape 5  Couverture des zéros ({nb_traits} traits bleus) :",
                bg=COULEURS["fond_carte"], fg=COULEURS["texte_sec"],
                font=("TkDefaultFont", 9, "bold"),
            ).pack(anchor="w")
            tk.Label(
                carte_it,
                text=(
                    f"Lignes marquées (X) : {noms_l_marq}   |   "
                    f"Colonnes marquées (X) : {noms_c_marq}\n"
                    f"Traits horizontaux (lignes non marquées) : {noms_l_trac}   |   "
                    f"Traits verticaux (colonnes marquées) : {noms_c_trac}"
                ),
                bg=COULEURS["fond_carte"], fg=COULEURS["texte_discret"],
                font=("TkDefaultFont", 8), justify="left",
            ).pack(anchor="w", pady=(1, 4))

            petit = it["petit"]
            pi, pj = it["pos_petit"]

            dessiner_matrice_canvas(
                carte_it,
                it["matrice_debut"],
                etiq_l,
                etiq_c,
                zeros_encadres=it["zeros_encadres"],
                zeros_barres=it["zeros_barres"],
                lignes_tracees=lignes_tracees,
                colonnes_tracees=colonnes_tracees,
                lignes_marquees=ligne_m,
                colonnes_marquees=col_m,
                pos_petit=(pi, pj),
                nb_lignes_reelles=nb_lignes,
                nb_colonnes_reelles=nb_colonnes,
            ).pack(anchor="w", pady=(0, 8))

            tk.Label(
                carte_it,
                text=(
                    f"Étape 6  Ajustement avec le plus petit élément non couvert : "
                    f"p = {petit} (en {etiq_l[pi]}, {etiq_c[pj]})"
                ),
                bg=COULEURS["fond_carte"], fg=COULEURS["texte_sec"],
                font=("TkDefaultFont", 9, "bold"),
            ).pack(anchor="w")
            tk.Label(
                carte_it,
                text=(
                    f"Cases non couvertes : -{petit}   |   "
                    f"Intersections (2 traits) : +{petit}   |   "
                    f"Cases couvertes (1 trait) : inchangées"
                ),
                bg=COULEURS["fond_carte"], fg=COULEURS["texte_discret"],
                font=("TkDefaultFont", 8),
            ).pack(anchor="w", pady=(1, 4))

            dessiner_matrice_canvas(
                carte_it,
                it["matrice_apres"],
                etiq_l,
                etiq_c,
                ajustement=(lignes_tracees, colonnes_tracees, petit),
                nb_lignes_reelles=nb_lignes,
                nb_colonnes_reelles=nb_colonnes,
            ).pack(anchor="w")

        # ---------- RÉSULTAT FINAL ----------
        self._ajouter_carte_resultat(
            couts, objectif, nb_lignes, nb_colonnes, affectation
        )
        self._finaliser_scroll_etapes()

    # ---------- Utilitaires ----------

    def charger_exemple(self):
        """Charge une matrice 4*4 qui déclenche 3 ajustements (4 itérations)."""
        exemple = [
            [3, 1, 8, 7],
            [5, 2, 9, 9],
            [9, 3, 9, 9],
            [4, 5, 5, 3],
        ]
        self.var_lignes.set(4)
        self.var_colonnes.set(4)
        self.var_objectif.set("min")
        self.construire_grille(exemple=exemple)
        self._afficher_message_accueil(
            "Exemple 4*4 chargé (4 itérations en mode Minimisation).\n"
            "Cliquez sur  Résoudre  pour visualiser les zéros encadrés, "
            "les zéros barrés et les traits de couverture."
        )

    def effacer_grille(self):
        self._reinitialiser_couleurs()
        self.dernier_calcul = None
        self._mettre_a_jour_badge_duree(None)
        for champs_ligne in self.champs:
            for champ in champs_ligne:
                champ.delete(0, "end")
                champ.insert(0, "0")
        self._afficher_message_accueil("Matrice effacée.")


if __name__ == "__main__":
    racine = tk.Tk()
    ApplicationMethodeHongroise(racine)
    racine.mainloop()
