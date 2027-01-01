"""Modeles 3D de la race Slime, jouable : un corps humain coule dans la gelee des slimes du jeu, un noyau clair au fond du torse.
Le jeu n'ombre pas les voxels : tout le volume est peint ici, avec les tons exacts de SlimeGreen.vox (haut citron, dessous sarcelle).
La gelee est claire la ou elle est mince et sombre la ou elle est epaisse ; le noyau est en retrait d'un voxel, au fond d'un creux sombre.
Les boites gardent la taille des membres humains du jeu, donc leurs points d'attache.
usage : python cs_slime.py <dossier du jeu avec le mod complet> [planche.png]"""
import math, os, random, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from voxel import V, lire, vue, planche
JEU = sys.argv[1] if len(sys.argv) > 1 else None; PLANCHE = sys.argv[2] if len(sys.argv) > 2 else None
BASE = "C:/Program Files (x86)/Steam/steamapps/common/Barony"  # le jeu d'origine, en lecture seule
# du plus sombre au plus clair ; le dernier n'est qu'un eclat
GELEE = [(0, 44, 40), (0, 64, 44), (0, 76, 36), (0, 88, 36), (0, 104, 36), (0, 124, 24), (0, 144, 28), (0, 168, 4), (0, 188, 0), (24, 208, 0), (112, 252, 56)]
NOYAU = {"0": (252, 252, 188), "1": (248, 232, 92), "2": (204, 184, 36), "3": (116, 140, 16)}  # le meme jaune dans les yeux

# chaque coupe se lit de l'avant (en haut) vers l'arriere ; les colonnes vont de la gauche du personnage vers sa droite
TETE = {0: "....... ....... ....... ..##... ..#.... ....... .......",
        1: "....... ....... ..###.. ..###.. ..###.. ....... .......",
        2: "....... ..###.. .#####. .#####. .#####. ..###.. .......",
        3: "..###.. .#####. .#####. ####### .#####. .#####. ..###..",
        4: "..###.. .#####. ####### ####### ####### .#####. ..###..",
        5: "..###.. .#####. ####### ####### ####### .#####. ..###..",
        6: "....... ..###.. .#####. .#####. .#####. ..###.. .......",
        7: "....... ....... ..###.. ..###.. ..###.. ....... ......."}
TORSE = {0: "........... ........... ....###.... ....###.... ....###.... ...........",
         1: "........... ...#####... ..#######.. ..#######.. ...#####... ...........",
         2: "...#####... .#########. ########### ########### .#########. ...#####...",
         3: "..#######.. .#########. ########### ########### .#########. ..#######..",
         4: "..##...##.. .#########. .#########. .#########. .#########. ..##...##..",
         5: "..##...##.. ..#######.. .#########. .#########. ..#######.. ..##...##..",
         6: "..##...##.. ..#######.. ..#######.. ..#######.. ..#######.. ..##...##..",
         7: "...#####... ..#######.. ..#######.. ..#######.. ..#######.. ...#####...",
         8: "...#####... ..#######.. ..#######.. ..#######.. ..#######.. ...#####...",
         9: "........... ..#######.. ..#######.. ..#######.. ..#######.. ...........",
         10: "........... ...#.#.#... ..#######.. ..#######.. ...#.#.#... ..........."}
BRAS = {0: ".. ## ## ..", 1: ".. ## ## #.", 2: ".. ## ## ##", 3: ".. ## ## ##", 4: ".. ## ## ##", 5: ".# ## ## ..", 6: "## ## ## ..", 7: "## ## .# .."}
PLIE = {0: "... ... ... ##. ##.", 1: "... ... ... ##. ##.", 2: "... ... .#. .## .##", 3: "##. ##. ### .## .##", 4: "##. ##. .## .## ..."}
JAMBE = {0: "... ### ### ##. ...", 1: "... ### ### ### ...", 2: "... ### ### ### ...", 3: "... ##. ### ##. ...", 4: "... ##. ### ##. ...", 5: "... ##. ### ##. ...",
         6: "... ### ### ### ...", 7: ".#. ### ### ### .#.", 8: "### ### ### ### ###"}  # elle s'amincit, puis s'etale en flaque
COURTE = {z - 3: JAMBE[z] for z in range(3, 9)}

def sculpte(taille, coupes):
    v = V(*taille)
    for z, t in coupes.items():
        for i, l in enumerate(t.split()):
            for y, q in enumerate(l):
                if q != ".": v.p(taille[0] - 1 - i, y, z, GELEE[5])
    return v
def normale(v, k):  # vers ou regarde la surface, d'apres les vides voisins
    n = [0., 0., 0.]
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                if (a or b or c) and (k[0] + a, k[1] + b, k[2] + c) not in v.d:
                    l = math.sqrt(a * a + b * b + c * c); n[0] += a / l; n[1] += b / l; n[2] += c / l
    l = math.sqrt(sum(q * q for q in n)) or 1; return [q / l for q in n]
def epaisseur(v, k, axe):  # voxels de gelee traverses le long d'un axe
    n = -1
    for s in (1, -1):
        q = list(k)
        while tuple(q) in v.d: n += 1; q[axe] += s
    return n
def tons(v, graine, clair, lumiere, e, m, bruit=.9):  # clair : ton selon la hauteur ; lumiere : ce qu'ajoute chaque direction ; e, m : gelee epaisse plus sombre
    r = random.Random(graine); t = {}
    for k in sorted(v.d):
        n = normale(v, k); a, b = abs(n[0]), abs(n[1])
        ep = (a * epaisseur(v, k, 0) + b * epaisseur(v, k, 1)) / (a + b) if a + b > .05 else m
        t[k] = clair(k) + sum(p * q for p, q in zip(n, lumiere)) - e * (ep - m) + (r.random() - .5) * bruit
    return t
def peint(v, t, maxi=9):
    for k, q in t.items(): v.d[k] = GELEE[max(0, min(maxi, int(round(q))))]
    return v
def corps(v, graine, z0, haut, bas, e, m):  # z0 : hauteur de la piece dans le corps entier, pour un seul degrade de la tete aux pieds
    return tons(v, graine, lambda k: haut - (haut - bas) * (z0 + k[2] + 7) / 25.5, (.4, .4, -1.6), e, m)

def tete():  # une goutte : la pointe penche, deux yeux du jaune du noyau dans un creux d'ombre
    v = sculpte((7, 7, 8), TETE); peint(v, corps(v, 1, -7, 8.8, 3., .22, 5.5)); face = lambda y, z: max(x for x in range(7) if (x, y, z) in v.d)
    for y in range(7):
        v.d[face(y, 4), y, 4] = NOYAU["1" if y in (2, 4) else "2"] if y in (1, 2, 4, 5) else GELEE[0 if y == 3 else 3]
        if 0 < y < 6: v.d[face(y, 3), y, 3] = GELEE[6 if y == 3 else 4]
    for k in ((3, 3, 0), (4, 4, 1), (4, 4, 2)): v.d[k] = GELEE[10]                 # l'eclat, du meme cote que sur le portrait
    return v
def torse():
    v = sculpte((6, 11, 11), TORSE); t = corps(v, 2, -.5, 9.5, 3., .3, 3.)
    for k in t:
        x, y, z = k; d = math.hypot((y - 5) * .95, z - 5)
        if (x >= 4 or x <= 1) and d < 3.9: t[k] -= (3.9 - d) * 2                      # le creux
        if z == 0: t[k] -= 3.2                                                       # l'ombre du menton
        if z >= 9: t[k] = max(t[k], 3.6)                                             # il se fond dans les jambes
    peint(v, t)
    for x in (4, 1):
        for j, l in enumerate("313 102 323".split()):
            for i, q in enumerate(l): v.d[x, 4 + i, 4 + j] = NOYAU[q]
    return v
def bras(taille, coupes, z0, graine): v = sculpte(taille, coupes); return peint(v, corps(v, graine, z0, 9.6, 3., .42, 2.4))
def jambe(taille, coupes, z0, graine):
    v = sculpte(taille, coupes); t = corps(v, graine, z0, 8.8, 3.4, .3, 3.)
    for k in t:
        if z0 < 12 and k[2] == 0: t[k] -= 2.4                                        # sous le torse, pas de bord clair
        if k[2] == taille[2] - 1: t[k] -= .6
    return peint(v, t)
def flou(A, s):
    import numpy as np
    r = int(3 * s + .5); k = np.exp(-np.arange(-r, r + 1) ** 2 / (2 * s * s)); k /= k.sum()
    for a in range(3): A = np.apply_along_axis(lambda q: np.convolve(q, k, mode="same"), a, A)
    return A
def main_fp():  # vu de ses yeux : l'avant-bras gante du jeu, lisse comme de la gelee, sans pli ni poignet
    import numpy as np
    b = lire(BASE + "/models/creatures/human/Glove_FP.vox"); p = 5; A = np.zeros([q + 2 * p for q in b.s])
    for x, y, z in b.d: A[x + p, y + p, z + p] = 1
    for z in range(p): A[:, :, z] = A[:, :, p]                                       # le bras continue hors de l'ecran
    A = flou(A, .95); v = V(*b.s); bornes = [(min(k[i] for k in b.d), max(k[i] for k in b.d)) for i in range(3)]
    for x in range(bornes[0][0], bornes[0][1] + 1):
        for y in range(bornes[1][0], bornes[1][1] + 1):
            for z in range(bornes[2][0], bornes[2][1] + 1):
                if A[x + p, y + p, z + p] > .46: v.p(x, y, z, GELEE[5])
    t = tons(v, 7, lambda k: 3.7 + 2.7 * k[2] / 29, (1.9, -.9, .3), .34, 3.6, 1.2)
    dessus = lambda y, z: max((x for x in range(6) if (x, y, z) in v.d), default=None)
    for y, z in ((4, 4), (6, 9), (4, 13), (5, 17), (3, 21)):                         # quelques bulles prises dans la gelee
        x = dessus(y, z)
        if x is not None: t[x, y, z] += 2.6; q = (dessus(y, z + 1), y, z + 1); t[q] = t.get(q, 0) - 1.4
    return peint(v, {k: q for k, q in t.items() if k in v.d})

M = {}
def tout():  # dans l'ordre de l'enumeration Jack du jeu
    M["tete"], M["torse"] = tete(), torse()
    M["brasD"] = bras((4, 2, 8), BRAS, 2, 3); M["brasG"] = M["brasD"].miroir()
    M["brasDplie"] = bras((5, 3, 5), PLIE, 3, 4); M["brasGplie"] = M["brasDplie"].miroir()
    M["fpD"] = main_fp(); M["fpG"] = M["fpD"].miroir()
    M["jambeD"] = jambe((5, 3, 9), JAMBE, 9.5, 5); M["jambeG"] = M["jambeD"].miroir()
    M["courteD"] = jambe((5, 3, 6), COURTE, 12.5, 6); M["courteG"] = M["courteD"].miroir()
    return M

if __name__ == "__main__":
    tout()
    for n, v in M.items(): v.ecrit(f"{JEU}/models/mod/cs_slime_{n}.vox")
    print(len(M), "modeles")
    if PLANCHE: print(planche([vue(M[n], 9, d) for n in ("tete", "torse") for d in (False, True)] + [vue(M[n], 9) for n in ("brasD", "brasDplie", "fpD", "jambeD", "courteD")], PLANCHE))
