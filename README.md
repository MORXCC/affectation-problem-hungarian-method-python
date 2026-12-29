# Implémentation de la méthode hongroise en Python

Conception et implémentation de la **méthode hongroise** pour la résolution optimale des problèmes d'affectation.

Projet réalisé à l'**École Nationale des Sciences Appliquées d'Oujda** (Université Mohammed Premier), filière IDSCC, 3ème année, année universitaire 2026–2027.

![Python](https://img.shields.io/badge/Python-3-blue)
![Dépendances](https://img.shields.io/badge/d%C3%A9pendances-aucune-green)

## Sommaire

- [Présentation](#présentation)
- [Fonctionnalités](#fonctionnalités)
- [Installation et utilisation](#installation-et-utilisation)
- [Structure du projet](#structure-du-projet)
- [La méthode hongroise](#la-méthode-hongroise)
- [Exemple détaillé (5 × 5)](#exemple-détaillé-5--5)
- [Architecture du code](#architecture-du-code)
- [Interface graphique](#interface-graphique)
- [Tests et résultats](#tests-et-résultats)
- [Performances](#performances)
- [Limites et perspectives](#limites-et-perspectives)
- [Références](#références)
- [Auteurs](#auteurs)

## Présentation

Le **problème d'affectation** consiste à attribuer un ensemble d'agents à un ensemble de tâches, de façon que chaque agent effectue une seule tâche et que chaque tâche soit réalisée par un seul agent, tout en minimisant un coût total ou en maximisant un gain total. Il intervient en logistique, en gestion des ressources humaines et en planification de la production.

Ce projet étudie et implémente la méthode hongroise, qui résout ce problème de manière exacte. Le programme est écrit en Python pur, **sans bibliothèque externe** pour les calculs.

## Fonctionnalités

- Problèmes de **minimisation** et de **maximisation**
- Matrices **carrées** ou **rectangulaires** (ajout de lignes ou colonnes fictives de coût nul)
- **Validation des saisies** (entiers uniquement, dimensions ≥ 1)
- Distinction des **affectations fictives**, non comptabilisées dans le résultat
- **Interface graphique** Tkinter avec visualisation pas à pas des étapes (zéros encadrés et barrés, traits de couverture, ajustements), remplissage aléatoire, exemple prédéfini et mesure du temps de calcul
- Taille maximale dans l'interface : 50 × 50

## Installation et utilisation

Prérequis : Python 3 (Tkinter est inclus dans la plupart des distributions Python).

```bash
git clone https://github.com/<MORXCC>/<affectation-problem-hungarian-method-python>.git
cd <affectation-problem-hungarian-method-python>
```

**Version console**

```bash
python codesource.py
```

Le programme demande le nombre d'agents, le nombre de tâches, les coûts, puis l'objectif (`min` ou `max`).

**Version graphique**

```bash
python interface22.py
```

> Le fichier d'interface importe les fonctions de `codesource.py` : les deux fichiers doivent se trouver dans le même dossier.

## Structure du projet

```
.

├── code-source/
│   └── codesource.py     # Algorithme + version console (Annexe A du rapport)
│   └── interface22.py     # Interface graphique Tkinter (Annexe B du rapport)
├── images/
│   └── ... #toutes les images utilisées dans le rapport et le README
├── Affectascience.exe   # fichier executable
├── RAPPORT.pdf   # Rapport complet
├── RAPPORT.tex   # Rapport complet
└── README.md
```

## La méthode hongroise

### Historique

| Année | Auteur | Contribution |
|-------|--------|--------------|
| 1916 | Kőnig | Théorème sur les graphes bipartis |
| 1931 | Egerváry | Extension au cas pondéré |
| 1953–1955 | Kuhn | Construction et publication de la méthode |
| 1957 | Munkres | Variante précisée, preuve de correction, extension au transport |

Les méthodes de Kuhn et de Munkres sont en O(n⁴). Des travaux ultérieurs (Dinitz et Kronrod en 1969, Tomizawa en 1971, Edmonds et Karp en 1972, Lawler en 1976) ont ramené la complexité à O(n³).

### Principe

La méthode repose sur une propriété d'invariance : soustraire une constante à tous les éléments d'une ligne ou d'une colonne ne change pas l'affectation optimale. Elle s'interprète aussi par la dualité en programmation linéaire (potentiels `uᵢ`, `vⱼ`, coûts réduits `rᵢⱼ = cᵢⱼ − uᵢ − vⱼ ≥ 0`, écarts complémentaires).

### Algorithme

1. **Préparation** : transformer en minimisation si besoin (`c'ᵢⱼ = Cmax − cᵢⱼ`) et rendre la matrice carrée avec des lignes ou colonnes fictives de zéros.
2. **Réduction des lignes** : soustraire le minimum de chaque ligne.
3. **Réduction des colonnes** : soustraire le minimum de chaque colonne.
4. **Couplage et couverture** : chercher un couplage maximum de zéros indépendants, puis une couverture minimale des zéros (théorème de Kőnig).
5. **Test d'optimalité** : si le nombre de traits est égal à n, passer à l'affectation. Sinon, soit `k` le plus petit élément non couvert : le soustraire aux éléments non couverts, l'ajouter aux éléments à l'intersection de deux traits, laisser les autres inchangés, puis retourner à l'étape 4.
6. **Affectation** : un zéro par ligne et par colonne, puis calcul du coût total sur la **matrice initiale**.

### Cas particuliers

- **Matrice rectangulaire** : lignes ou colonnes fictives de coût nul (une autre valeur est possible si le contexte impose une pénalité).
- **Maximisation** : `cᵢⱼ = M − pᵢⱼ` avec `M = max pᵢⱼ`. Pour toute affectation complète, `Σ cᵢ,π(i) = nM − Σ pᵢ,π(i)`, donc minimiser le coût revient à maximiser le profit.
- **Affectations interdites** : coût très grand (approximation numérique, à manier avec précaution).
- **Solutions multiples** : la méthode garantit une solution optimale, pas l'énumération de toutes.

## Exemple détaillé (5 × 5)

Matrice initiale des coûts :

|    | T1 | T2 | T3 | T4 | T5 |
|----|----|----|----|----|----|
| M1 | 17 | 15 | 9  | 5  | 12 |
| M2 | 16 | 16 | 10 | 5  | 10 |
| M3 | 12 | 15 | 14 | 11 | 5  |
| M4 | 4  | 8  | 14 | 17 | 13 |
| M5 | 13 | 9  | 8  | 12 | 17 |

Après réduction des lignes (minimums 5, 5, 5, 4, 8) puis de la colonne T2 (minimum 1) :

|    | T1 | T2 | T3 | T4 | T5 |
|----|----|----|----|----|----|
| M1 | 12 | 9  | 4  | 0  | 7  |
| M2 | 11 | 10 | 5  | 0  | 5  |
| M3 | 7  | 9  | 9  | 6  | 0  |
| M4 | 0  | 3  | 10 | 13 | 9  |
| M5 | 5  | 0  | 0  | 4  | 9  |

Seulement 4 zéros indépendants (< 5) : on marque, on couvre, puis on ajuste avec `k = 4`. On obtient :

|    | T1 | T2 | T3 | T4 | T5 |
|----|----|----|----|----|----|
| M1 | 8  | 5  | 0  | 0  | 3  |
| M2 | 7  | 6  | 1  | 0  | 1  |
| M3 | 7  | 9  | 9  | 10 | 0  |
| M4 | 0  | 3  | 10 | 17 | 9  |
| M5 | 5  | 0  | 0  | 8  | 9  |

Cette fois, 5 zéros indépendants existent. Affectation optimale :

| Affectation | Coût initial |
|-------------|--------------|
| (M1, T3) | 9 |
| (M2, T4) | 5 |
| (M3, T5) | 5 |
| (M4, T1) | 4 |
| (M5, T2) | 9 |
| **Total** | **32** |

## Architecture du code

| Fonction | Rôle |
|----------|------|
| `lire_entier()` | Saisie et validation des entiers |
| `choisir_objectif()` | Choix entre minimisation et maximisation |
| `convertir_pour_maximisation()` | Transforme une matrice de gains en matrice de coûts |
| `rendre_carree()` | Équilibre une matrice rectangulaire |
| `trouver_chemin()` | Recherche récursive d'un chemin augmentant dans le graphe des zéros |
| `methode_hongroise()` | Cœur de l'algorithme |
| `afficher_matrice()` | Affichage des matrices |

Le programme se découpe en quatre modules logiques : saisie et validation, préparation des données, résolution, affichage des résultats. Les matrices sont représentées par des listes Python (indices internes à partir de 0, affichage à partir de 1).

## Interface graphique

![Vue sur l'interface](images/viewinterfacehoriz.png)

L'interface permet de saisir la matrice, de choisir l'objectif, de charger un exemple 4×4, de remplir aléatoirement la matrice dans une plage donnée, d'afficher ou masquer les étapes intermédiaires et de consulter le temps de calcul.

## Tests et résultats

Les résultats obtenus concordent avec les solutions théoriques attendues.

| Test | Matrice | Résultat | Coût |
|------|---------|----------|------|
| 1. Minimisation carrée | `[[4,1],[2,3]]` | (1,2), (2,1) | 3 |
| 2. Maximisation carrée | `[[8,2],[5,7]]` | (1,1), (2,2) | 15 |
| 3. Plus d'agents que de tâches | `[[4,1],[2,3],[1,5]]` | (1,2), (3,1), agent 2 non affecté | 2 |
| 4. Plus de tâches que d'agents | `[[5,1,4],[2,6,3]]` | (1,2), (2,1), tâche 3 non affectée | 3 |
| 5. Solutions multiples | `[[1,1],[1,1]]` | une solution optimale retournée | 2 |

La validation des entrées est testée : texte à la place d'un nombre, dimension nulle ou négative, objectif différent de `min`/`max` et nombre décimal sont refusés avec un message d'erreur et une nouvelle demande.

### Captures des tests

#### Test 1 : minimisation carrée

![Matrice des coûts du test 1](images/test1matrix.png)

![Solution du test 1](images/test1solution.png)

#### Test 2 : maximisation carrée

![Matrice des coûts du test 2](images/test2matrix.png)

![Solution du test 2](images/test2solution.png)

#### Test 3 : plus d'agents que de tâches

![Matrice des coûts du test 3](images/test3matrix.png)

![Solution du test 3](images/test3solution.png)

#### Test 4 : plus de tâches que d'agents

![Matrice des coûts du test 4](images/test4matrix.png)

![Solution du test 4](images/test4solution.png)

#### Test 5 : solutions optimales multiples

![Matrice des coûts du test 5](images/test5matrix.png)

![Solution du test 5](images/test5solution.png)

## Performances

Temps d'exécution moyens, mesurés sur un Intel Core i7-13650HX, 16 Go de RAM :

| Dimension n | 5 | 10 | 20 | 30 | 50 |
|-------------|---|----|----|----|----|
| Minimisation sans étapes | 0,11 ms | 0,21 ms | 0,52 ms | 0,94 ms | 2,26 ms |
| Maximisation sans étapes | 0,14 ms | 0,36 ms | 1,05 ms | 1,28 ms | 2,42 ms |
| Minimisation avec étapes | 0,16 ms | 0,45 ms | 1,27 ms | 1,56 ms | 3,21 ms |
| Maximisation avec étapes | 0,21 ms | 0,52 ms | 1,43 ms | 1,73 ms | 3,87 ms |

Les temps varient selon la machine. La maximisation et l'enregistrement des étapes intermédiaires entraînent un surcoût systématique.

## Limites et perspectives

**Limites actuelles**

- Coûts entiers uniquement
- Une seule solution optimale retournée
- Affectations interdites non gérées comme contrainte stricte
- Couplage maximum recalculé à chaque itération (implémentation à vocation pédagogique)

**Perspectives**

- Prise en charge des nombres réels
- Gestion fiable des affectations interdites et détection des problèmes sans solution admissible
- Optimisation de la recherche des chemins augmentants (éviter les recalculs)
- Énumération de plusieurs solutions optimales
- Exportation des matrices et des solutions dans des fichiers

## Références

1. Munkres, J. (1957). *Algorithms for the Assignment and Transportation Problems*. Journal of the SIAM, 5(1), 32–38. https://doi.org/10.1137/0105003
2. Kőnig, D. (1936). *Theorie der endlichen und unendlichen Graphen*. Akademische Verlagsgesellschaft, Leipzig.
3. Egerváry, J. (1931). *Matrixok kombinatorikus tulajdonságairól*. Matematikai és Fizikai Lapok, 38, 16–28.
4. Kuhn, H. W. (1956). *Variants of the Hungarian Method for Assignment Problems*. Naval Research Logistics Quarterly, 3(4), 253–258. https://doi.org/10.1002/nav.3800030404
5. Kuhn, H. W. (2012). *A tale of three eras: The discovery and rediscovery of the Hungarian Method*. EJOR, 219(3), 641–651. https://doi.org/10.1016/j.ejor.2011.11.008
6. Dinitz, E. A. et Kronrod, M. A. (1969). *An algorithm for the solution of the assignment problem*. Soviet Mathematics Doklady, 10, 1324–1326.
7. Tomizawa, N. (1971). *On some techniques useful for solution of transportation network problems*. Networks, 1(2), 173–194. https://doi.org/10.1002/net.3230010206
8. Edmonds, J. et Karp, R. M. (1972). *Theoretical improvements in algorithmic efficiency for network flow problems*. Journal of the ACM, 19(2), 248–264. https://doi.org/10.1145/321694.321699
9. Lawler, E. L. (1976). *Combinatorial Optimization: Networks and Matroids*. Holt, Rinehart and Winston.
10. Burkard, R., Dell'Amico, M. et Martello, S. (2012). *Assignment Problems* (éd. révisée). SIAM. https://doi.org/10.1137/1.9781611972238
11. Hillier, F. S. et Lieberman, G. J. (2021). *Introduction to Operations Research* (11e éd.). McGraw-Hill.

## Auteurs

**Réalisé par :** SALMI Alae, MORO Ahmed, KASMI Ilyass, OMARI Firdawss, CHEKRANI Wissal, MELHAOUI Ibtihal, AZOUAOU Mustapha, BERRAGHDECH Mohamed, BERRANEB Mohamed Essadik.

**Encadré par :** [M. Dr. MBARKI Abderrahim](https://www.researchgate.net/profile/Abderrahim-Mbarki).

**Filière :** IDSCC, 3ème année (3ème/5), année universitaire 2026–2027.