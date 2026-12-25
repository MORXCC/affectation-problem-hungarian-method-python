def trouver_chemin(i, matrice, visite, col_vers_ligne):

    n = len(matrice)
    for j in range(n):
        if matrice[i][j] == 0 and not visite[j]:
            visite[j] = True
            # colonne libre OU on peut déplacer la ligne qui l'occupe
            if col_vers_ligne[j] == -1 or trouver_chemin(col_vers_ligne[j],
                                                         matrice, visite, col_vers_ligne):
                col_vers_ligne[j] = i
                return True
    return False


def methode_hongroise(couts):
    n = len(couts)

    # On travaille sur une copie pour ne pas abimer la matrice de départ
    matrice = []
    for ligne in couts:
        matrice.append(ligne[:])

    # ---------- ETAPE 1 : réduction des lignes ----------
    for i in range(n):
        minimum = min(matrice[i])
        for j in range(n):
            matrice[i][j] = matrice[i][j] - minimum

    # ---------- ETAPE 2 : réduction des colonnes ----------
    for j in range(n):
        minimum = matrice[0][j]
        for i in range(n):
            if matrice[i][j] < minimum:
                minimum = matrice[i][j]
        for i in range(n):
            matrice[i][j] = matrice[i][j] - minimum

    # ---------- BOUCLE PRINCIPALE ----------
    while True:
        # ETAPE 3 : on essaie d'affecter un maximum de lignes avec des zéros
        # col_vers_ligne[j] = ligne affectée à la colonne j
        col_vers_ligne = [-1] * n
        nb_affectations = 0
        for i in range(n):
            visite = [False] * n
            if trouver_chemin(i, matrice, visite, col_vers_ligne):
                nb_affectations = nb_affectations + 1

        # ETAPE 4 : si toutes les lignes sont affectées, c'est fini !
        if nb_affectations == n:
            break

        # ETAPE 5 : sinon, on cherche les lignes à tracer pour couvrir les zéros
        # On marque d'abord les lignes qui n'ont pas d'affectation
        ligne_marquee = [True] * n
        for j in range(n):
            if col_vers_ligne[j] != -1:
                ligne_marquee[col_vers_ligne[j]] = False
        colonne_marquee = [False] * n

        # On répète jusqu'à ce qu'il n'y ait plus rien de nouveau à marquer
        changement = True
        while changement:
            changement = False
            for i in range(n):
                if ligne_marquee[i]:
                    for j in range(n):
                        if matrice[i][j] == 0 and not colonne_marquee[j]:
                            colonne_marquee[j] = True
                            changement = True
                            # si cette colonne a une affectation, on marque sa ligne
                            if col_vers_ligne[j] != -1:
                                ligne_marquee[col_vers_ligne[j]] = True

        # Les lignes tracées = lignes NON marquées
        # Les colonnes tracées = colonnes marquées
        # Une case est non couverte si sa ligne est marquée ET sa colonne n'est pas marquée

        # ETAPE 6 : plus petit élément non couvert
        petit = None
        for i in range(n):
            for j in range(n):
                if ligne_marquee[i] and not colonne_marquee[j]:
                    if petit is None or matrice[i][j] < petit:
                        petit = matrice[i][j]

        # On ajuste la matrice
        for i in range(n):
            for j in range(n):
                if ligne_marquee[i] and not colonne_marquee[j]:
                    matrice[i][j] = matrice[i][j] - \
                        petit      # case non couverte
                elif (not ligne_marquee[i]) and colonne_marquee[j]:
                    matrice[i][j] = matrice[i][j] + \
                        petit      # intersection de 2 traits
        # puis on recommence la boucle

    # ---------- RESULTAT ----------
    affectation = []   # liste de couples (agent, tache)
    cout_total = 0
    for j in range(n):
        i = col_vers_ligne[j]
        affectation.append((i, j))
        # on utilise les couts d'origine
        cout_total = cout_total + couts[i][j]
    affectation.sort()
    return affectation, cout_total


# ============================================================
#  PARTIES AJOUTÉES
# ============================================================

def lire_entier(message, minimum=None):
    """Demande un nombre entier et recommence tant que la saisie est invalide."""
    while True:
        texte = input(message)
        try:
            valeur = int(texte)
        except ValueError:
            print("Erreur : entrez un nombre entier.")
            continue
        if minimum is not None and valeur < minimum:
            print("Erreur : le nombre doit être au moins", minimum)
            continue
        return valeur


def rendre_carree(couts):
    """Ajoute des lignes ou des colonnes de 0 pour obtenir une matrice carrée."""
    nb_lignes = len(couts)
    nb_colonnes = len(couts[0])

    # On travaille sur une copie pour garder la matrice d'origine intacte
    carree = []
    for ligne in couts:
        carree.append(ligne[:])

    # Plus de lignes que de colonnes : on ajoute des colonnes fictives (des 0)
    if nb_lignes > nb_colonnes:
        for i in range(nb_lignes):
            for k in range(nb_lignes - nb_colonnes):
                carree[i].append(0)

    # Plus de colonnes que de lignes : on ajoute des lignes fictives (des 0)
    if nb_colonnes > nb_lignes:
        for k in range(nb_colonnes - nb_lignes):
            carree.append([0] * nb_colonnes)

    return carree


def choisir_objectif():
    """Demande à l'utilisateur : minimisation (min) ou maximisation (max)."""
    while True:
        choix = input(
            "Minimisation (min) ou maximisation (max) ? ").strip().lower()
        if choix == "min" or choix == "max":
            return choix
        print("Erreur : tapez min ou max.")


def convertir_pour_maximisation(couts):
    """
    Maximiser le total revient à minimiser (plus_grand - cout).
    On remplace chaque cout par (plus grand cout - cout), puis on utilise
    la méthode hongroise normalement.
    """
    plus_grand = couts[0][0]
    for ligne in couts:
        for valeur in ligne:
            if valeur > plus_grand:
                plus_grand = valeur

    nouvelle = []
    for ligne in couts:
        nouvelle_ligne = []
        for valeur in ligne:
            nouvelle_ligne.append(plus_grand - valeur)
        nouvelle.append(nouvelle_ligne)
    return nouvelle


def afficher_matrice(matrice, titre):
    print()
    print(titre)
    for ligne in matrice:
        print(ligne)


# ============================================================
#  PROGRAMME PRINCIPAL
# ============================================================
if __name__ == "__main__":

    # ---------- Saisie de la matrice ----------
    nb_lignes = lire_entier("Nombre de lignes (agents) : ", 1)
    nb_colonnes = lire_entier("Nombre de colonnes (taches) : ", 1)

    couts = []
    for i in range(nb_lignes):
        ligne = []
        for j in range(nb_colonnes):
            ligne.append(lire_entier("cout de l'agent " +
                         str(i + 1) + " pour la tache " + str(j + 1) + " : "))
        couts.append(ligne)

    # ---------- Choix : minimisation ou maximisation ----------
    objectif = choisir_objectif()

    # ---------- Matrices ----------
    afficher_matrice(couts, "Matrice initiale :")

    if objectif == "max":
        # Maximisation : on convertit en problème de minimisation
        matrice_calcul = convertir_pour_maximisation(couts)
        afficher_matrice(
            matrice_calcul, "Matrice convertie (plus grand cout - cout) :")
    else:
        matrice_calcul = couts

    carree = rendre_carree(matrice_calcul)
    afficher_matrice(carree, "Matrice carrée utilisée :")

    # ---------- Méthode hongroise (inchangée) ----------
    affectation, total_carree = methode_hongroise(carree)

    # ---------- Résultats ----------
    print()
    print("Affectation optimale :")
    cout_total = 0
    for i, j in affectation:
        if i < nb_lignes and j < nb_colonnes:
            # vraie affectation : on utilise la matrice ORIGINALE
            cout_total = cout_total + couts[i][j]
            print("Agent", i + 1, "->", "Tache",
                  j + 1, "(cout :", couts[i][j], ")")
        elif i < nb_lignes:
            print("Agent", i + 1, "-> Tache fictive (non comptée)")
        elif j < nb_colonnes:
            print("Agent fictif -> Tache", j + 1, "(non comptée)")

    if objectif == "max":
        print("cout total maximum :", cout_total)
    else:
        print("cout total minimum :", cout_total)
