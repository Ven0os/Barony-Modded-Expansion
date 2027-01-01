"""Tenue du Humanoid Slime : long manteau sombre a col de fourrure ouvert sur le noyau, ceinture-echarpe, bottes, et des meches en gelee.
Dessin original, pour l'allure seulement. Les mains, le visage, les cheveux et la poitrine restent la gelee de cs_slime.py.
Repere du corps : tete a l'origine, +x devant, +y a sa droite, z vers le bas ; chaque piece garde le centre du membre du jeu, donc ses attaches.
usage : python slime_tenue.py <dossier>   (ecrit <dossier>/models/mod/tenue_slime_*.vox, rien d'autre)"""
import math, os, random, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
_args, sys.argv = sys.argv, sys.argv[:1]
import cs_slime as gelee
from voxel import V
sys.argv = _args
GELEE, NOYAU = gelee.GELEE, gelee.NOYAU

# du plus sombre au plus clair ; le jeu eclaircit beaucoup les tons sombres : (28, 40, 48) s'y voit (104, 112, 128), d'ou un drap presque noir ici
TONS = {
    "drap": [(0, 4, 8), (4, 8, 16), (8, 16, 28), (16, 28, 40), (28, 44, 56), (48, 68, 76)],
    "fourrure": [(84, 60, 44), (116, 88, 64), (148, 116, 84), (180, 148, 108), (208, 180, 136), (232, 212, 172)],
    "echarpe": [(80, 24, 20), (112, 36, 24), (148, 56, 28), (184, 84, 32), (216, 120, 48), (240, 164, 84)],
    "cuir": [(20, 12, 8), (32, 20, 16), (44, 28, 20), (64, 44, 28), (88, 64, 40), (116, 88, 60)],
    "pantalon": [(8, 8, 16), (16, 16, 24), (24, 24, 32), (36, 36, 44), (48, 48, 56), (60, 60, 68)],
}


class Piece:
    """des voxels ranges par matiere ; ecrite dans une boite centree sur le membre du jeu"""
    def __init__(s, centre, taille): s.c, s.t, s.m, s.fixe = centre, taille, {}, {}
    def p(s, x, y, z, matiere, ton=0.0): s.m[x, y, z] = (matiere, ton); s.fixe.pop((x, y, z), None)
    def couleur(s, x, y, z, c): s.fixe[x, y, z] = c; s.m.pop((x, y, z), None)
    def ote(s, x, y, z): s.m.pop((x, y, z), None); s.fixe.pop((x, y, z), None)
    def plein(s, x, y, z): return (x, y, z) in s.m or (x, y, z) in s.fixe
    def modele(s, graine):
        r = random.Random(graine); tout = set(s.m) | set(s.fixe); d = dict(s.fixe); v = V(*s.t)
        for k in sorted(s.m):
            m, ton = s.m[k]; n = [0., 0., 0.]
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    for c in (-1, 0, 1):
                        if (a or b or c) and (k[0] + a, k[1] + b, k[2] + c) not in tout:
                            l = math.sqrt(a * a + b * b + c * c); n[0] += a / l; n[1] += b / l; n[2] += c / l
            l = math.sqrt(sum(q * q for q in n)) or 1
            d[k] = TONS[m][max(0, min(5, int(round(2.1 - 1.3 * n[2] / l + .25 * n[0] / l + ton + (r.random() - .5) * (1.9 if m == "fourrure" else 1.3)))))]
        for (x, y, z), q in d.items():
            k = [x - s.c[0] + s.t[0] / 2 - .5, y - s.c[1] + s.t[1] / 2 - .5, z - s.c[2] + s.t[2] / 2 - .5]
            assert all(abs(w - round(w)) < .01 for w in k), (k, s.c, s.t)
            k = tuple(int(round(w)) for w in k); assert all(0 <= k[i] < s.t[i] for i in range(3)), ((x, y, z), k, s.t)
            v.d[k] = q
        return v


def coupes(P, tranches, x0, matieres):
    """chaque tranche se lit de l'avant vers l'arriere ; les colonnes vont de sa gauche vers sa droite"""
    for z, t in tranches.items():
        for i, l in enumerate(t.split()):
            for y, q in enumerate(l):
                if q != ".": matieres(P, x0 - i, y, z, q)
    return P


# --- le manteau -----------------------------------------------------------------------------------------------------------------------
def sous_cape(x, y):  # jusqu'ou la cape du jeu laisse de la place, de l'echine vers les bords
    return x >= (-4, -4, -4, -3, -2, -2, 0)[min(6, abs(y))]


POITRINE = [(2, 2, 3), (3, 2, 3), (1, 3, 3), (2, 3, 4), (3, 3, 4), (4, 3, 3), (2, 4, 4), (3, 4, 4), (4, 4, 3), (2, 5, 3), (3, 5, 3)]  # cote, hauteur, jusqu'ou vers l'avant


def manteau(cape=False, femme=False):
    """ouvert du col a l'ourlet : la poitrine et le noyau restent visibles ; la taille serree, les pans larges.
    cape : la version portee sous une cape, sans le gros du col ni l'evasement du dos, pour que rien ne la traverse.
    femme : les pans se bombent d'un voxel a la poitrine, comme FemaleTorso.vox, et se referment un peu ; la taille et le reste ne changent pas"""
    P = Piece((-.5, 0, 5), (10, 13, 19))
    for (x, y, z), c in gelee.torse().d.items():
        if z < 7 and abs(y - 5) <= 3: P.couleur(x - 3, y - 5, z, c)
    demi = {1: 5, 2: 5, 3: 5, 4: 4, 5: 4, 6: 3}                         # le buste : deux pans et le dos, l'ouverture large de cinq cases
    for z, w in demi.items():
        for y in range(-w, w + 1):
            for x in range(-3, 3):
                if abs(y) == w and x in (-3, 2) or abs(y) <= 2 and x > -3: continue
                P.p(x, y, z, "drap", .5 if z == 1 else -.9 if y == 0 and z > 2 else 0)
    for z in (7, 8):                                                    # l'echarpe : elle serre la taille, nouee sur la hanche gauche, un bout qui pend
        for y in range(-3, 4):
            for x in range(-2, 3): P.p(x, y, z, "echarpe", -.3 if z == 8 else .3)
            if abs(y) <= 2: P.p(3, y, z, "echarpe", -.2 if z == 8 else .5); P.p(-3, y, z, "echarpe", -.3 if z == 8 else .2)
    for y, z in ((-3, 7), (-3, 8), (-4, 7), (-4, 8)): P.p(3, y, z, "echarpe", 1.0)
    for y, z in ((-3, 9), (-3, 10), (-4, 9), (-4, 10), (-4, 11), (-4, 12)): P.p(3, y, z, "echarpe", .4 if z < 12 else -.8)
    for z in range(9, 15):                                              # les pans : ouverts devant, une fente courte derriere, l'ourlet clair
        cote, dos, ouvert = {9: (4, -3, 2), 10: (4, -3, 2), 11: (4, -4, 2), 12: (5, -4, 3), 13: (5, -4, 3), 14: (5, -5, 3)}[z]
        ourlet = z == 14
        for y in range(-cote, cote + 1):
            if z >= 13 and y == 0 or ourlet and abs(y) == 5: continue
            P.p(dos, y, z, "drap", .9 if ourlet else -.9 if y == 0 and z > 9 else 0)
            if z in (10, 13) and abs(y) < cote: P.p(dos + 1, y, z, "drap", -1)
        for s in (-1, 1):
            for x in range(dos + 1, 2):
                if ourlet and x > 0: continue
                P.p(x, s * cote, z, "drap", .9 if ourlet else 0)
            for y in range(ouvert, cote + 1):
                if not ourlet or y == 4: P.p(2, s * y, z, "drap", .9 if y == ouvert or ourlet else 0)
    # le col : une couronne de fourrure posee sur les epaules, plus haute derriere, qui descend en revers le long de l'ouverture
    for y in range(-4, 5):
        for x, z in ((-4, -1), (-4, 0), (-4, 1), (-5, 0), (-5, 1)):
            if abs(y) == 4 and z == -1: continue
            P.p(x, y, z, "fourrure")
    for s in (-1, 1):
        for x in range(-3, 3):
            for y, z in ((4, 0), (5, 0), (4, 1), (5, 1)): P.p(x, s * y, z, "fourrure")
        for x, y, z in ((3, 4, 1), (3, 4, 2), (3, 3, 1), (3, 3, 2), (3, 3, 3), (3, 3, 4), (2, 3, 1), (2, 3, 2), (2, 4, 2), (2, 3, 3), (2, 3, 4), (3, 2, 4)): P.p(x, s * y, z, "fourrure")
    if femme:
        for s in (-1, 1):
            for y, z, x in POITRINE:
                for k in range(2, x + 1): P.p(k, s * y, z, "fourrure" if y >= 3 and z < 5 else "drap", .7 if z == 2 else .2 if z < 5 else -.9)
    if cape:
        for x, y, z in list(P.m) + list(P.fixe):
            if z < 13 and not sous_cape(x, y): P.ote(x, y, z)
    return P


# --- la tete : h meche, H bout de meche, f visage, o orbite, 1/2 oeil ------------------------------------------------------------------
TETE = {  # la frange descend en meches inegales, les cotes et la nuque finissent en gouttes claires ; deux grands yeux du jaune du noyau
    -6: "......... ......... ......... ......... ......... ....H.... ...hhH... ....hh... .....H...",
    -5: "......... ......... ...hhh... ..hhhhh.. ..hhhhh.. ..hhhhh.. ..hhhhh.. ..hhhh... ....hh...",
    -4: "......... ..hhhhh.. .hhhhhhh. .hhhhhhh. .hhhhhhh. .hhhhhhh. .hhhhhhh. .hhhhhhh. ..hhhhh..",
    -3: "......... .hhhhhhh. .hhhhhhh. hhhhhhhhh hhhhhhhhh hhhhhhhhh .hhhhhhh. .hhhhhhh. .........",
    -2: "......... .hhohfhh. .hfffffh. .hfffffhh hhfffffh. .hhhhhhh. hhhhhhhhh .hhhhhhh. .........",
    -1: "......... .hf1f1fh. .hfffffh. .hfffffHh Hhfffffh. .hhhhhhh. Hhhhhhhh. .hhhhhhh. .........",
    0: "......... .Hf2f2fh. .hfffffh. .hfffffh. .hfffffh. .hhhhhhh. .hhhhhhh. .Hhh.hhh. .........",
    1: "......... ..fffff.. ..fffff.. ..ffffh.. ..fffff.. .hhhhhh.. ..hhhhhh. ..H..hH.. .........",
    2: "......... ......... ...fff... ...fff... ...fff... ..hfff... ...fffH.. ......... ........."}
MECHES = [-1.3, 1.0, -.6, 1.5, -.9, .9, -1.5, .7, -.4, 1.2, -1.1, .5, -.8, 1.3]


def tete(tranches=TETE, gel=GELEE, ton=0.):
    P = Piece((0, 0, -1.5), (9, 9, 12)); r = random.Random(5)
    def pose(P, x, j, z, q):
        y = j - 4; haut = (z + 6) / 8; b = r.random() - .5
        s = MECHES[int((math.atan2(y, x + .5) + math.pi) / (2 * math.pi) * 14) % 14]                 # une meche par secteur, du sommet aux pointes
        c = {"h": 6.3 - 2.9 * haut + s * 1.2 + b * .5, "H": 9, "f": 9.2 - 1.9 * haut + b * .9, "o": 5}.get(q)
        P.couleur(x, y, z, NOYAU[q] if q in NOYAU else (gel if q in "hH" else GELEE)[max(0, min(10, int(round(c + (ton if q in "hH" else 0)))))])
    return coupes(P, tranches, 4, pose)


# --- les autres coiffures : la meme tete, une autre gelee pour les cheveux, une autre coupe. Les quatre premieres gelees sont celles des slimes du jeu
def hexa(t): return [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in t.split()]
GELS = {
    "bleu": hexa("20002c 200040 14004c 140058 00007c 000090 00189c 001ca8 0024bc 0040d0 3894fc"),      # SlimeBlue
    "magma": hexa("642400 782c00 843000 8c4000 b05800 c46000 d06800 dc6c00 f07800 fc8c00 fcb800"),     # SlimeMagma
    "metal": hexa("141010 201c1c 282824 4c4844 605c58 6c6460 78746c 8c847c 989088 a8a098 c4c4c4"),     # SlimeMetal
    "goudron": hexa("000000 040008 0c001c 0c0020 100028 140034 200048 280054 380054 48106c 7c3ca4"),   # SlimeTar
    "rose": hexa("4c0034 600040 740048 880050 9c0858 b41464 cc2474 dc3884 ec5098 f870b0 fcb4d8"),      # les memes marches, d'autres teintes
    "violet": hexa("28003c 340050 400064 4c007c 5c0494 6c0cac 7c18c0 8c28d4 9c40e4 b060f4 d8a8fc"),
    "rouge": hexa("2c0008 40000c 540010 680010 7c0010 940410 ac0c10 c01814 d42c18 e84820 fc9058"),
}


def coupe(change, base=TETE):
    """change : {hauteur: {(rangee depuis l'avant, colonne depuis sa gauche): voxel}}"""
    t = {z: [list(l) for l in base.get(z, "......... " * 9).split()] for z in range(-6, 5)}
    for z, d in change.items():
        for (i, j), q in d.items(): t[z][i][j] = q
    return {z: " ".join("".join(l) for l in g) for z, g in t.items() if any(q != "." for l in g for q in l)}


def pave(i, j, q="h"): return {(a, b): q for a in i for b in j}
COUPES = {
    "courte": coupe({-6: pave(range(9), range(9), "."), 0: {(4, 7): "h", (3, 8): ".", (7, 1): "H", (7, 4): "H"}, -1: {(3, 8): ".", (4, 0): ".", (6, 0): "."}, -2: {(3, 8): ".", (4, 0): ".", (6, 0): "."},
                     1: {**pave([5], range(1, 7), "f"), **pave([6, 7], range(9), "."), **pave([6], range(3, 6), "f"), (5, 1): ".", (4, 2): "f", (3, 6): "f"}, 2: {(5, 2): ".", (6, 6): ".", (5, 3): "f"},
                     -5: {**pave([1], range(2, 7)), (0, 3): "H", (0, 4): "h"}, -4: {**pave([0], range(3, 6)), (1, 1): "h"}}),
    "longue": coupe({0: {**pave([6, 7], range(1, 8)), (3, 8): "h", (4, 0): "h", (4, 8): "h", (3, 0): "h"}, -1: {(4, 8): "h", (3, 0): "h"},
                     1: {**pave([5, 6, 7], range(1, 8)), (3, 8): "h", (4, 0): "h", (4, 8): "h", (3, 0): "h", (3, 1): "h", (3, 7): "h"}, 2: {**pave([5], (1, 7)), (3, 8): "h", (3, 0): "H", (4, 0): "h", (4, 8): "h"},
                     3: {(4, 8): "H", (4, 0): "H", (3, 8): "H"}}),  # derriere, elle s'arrete au col pour ne pas traverser le manteau
    "queue": coupe({-6: pave(range(9), range(9), "."), -5: {**pave([7, 8], range(3, 6)), (6, 2): "h"}, -4: {(8, 2): ".", (8, 6): "."}, -3: {**pave([8], range(3, 6))}, -2: {**pave([8], range(3, 6)), (6, 0): "."}, -1: {**pave([8], range(3, 6)), (6, 0): "."},
                    0: {**pave([8], range(3, 6)), (7, 1): ".", (7, 7): ".", (7, 4): "h"}, 1: {**pave([7], range(9), "."), **pave([7, 8], range(3, 6)), (6, 7): "."}, 2: {(6, 6): ".", (5, 2): "."}}),
    "meche": coupe({-2: {**pave([1], range(4, 8)), **pave([0], range(5, 7))}, -1: {**pave([1], range(5, 8)), (0, 5): "h", (0, 6): "h"}, 0: {**pave([1], range(5, 8)), (0, 6): "h"}, 1: {(1, 6): "h", (1, 7): "H"}, 2: {(1, 6): "H"},
                    -6: {(3, 4): ".", (5, 3): "h", (7, 3): "h", (8, 3): "H", (8, 5): "."}}),
}
# dans l'ordre de SLIME_HAIR, mod_soldat.inl ; la premiere coiffure est celle de TETE, en gelee verte
COIFFURES = [("bleu", "queue", 0), ("magma", "courte", 0), ("metal", "longue", .6), ("goudron", "meche", .8), ("rose", "longue", 0), ("violet", "meche", 0), ("rouge", "courte", 0)]


# --- les bras : manches du manteau, un revers au poignet, la main reste de gelee -----------------------------------------------------------
BRAS = {0: ".. mm mm ..", 1: ".. mm mm m.", 2: ".. mm mm mm", 3: ".. mm mm mm", 4: ".. mm mm mm", 5: ".r rr rr ..", 6: "gg gg gg ..", 7: "gg gg .g .."}
PLIE = {0: "... ... ... mm. mm.", 1: "... ... ... mm. mm.", 2: "... ... .m. .mm .mm", 3: "gg. gg. rrm .mm .mm", 4: "gg. gg. .rr .mm ..."}


def bras(tranches, nu, x0, centre, taille, graine):
    P = Piece(centre, taille)
    def pose(P, x, y, z, q):
        if q == "g": P.couleur(x, y, z, nu.d.get((x, y, z), GELEE[5]))
        else: P.p(x, y, z, "drap", .5 if q == "r" else .2)
    return coupes(P, tranches, x0, pose)


def bras_droit():
    P = bras(BRAS, gelee.bras((4, 2, 8), gelee.BRAS, 2, 3), 3, (1.5, .5, 3.5), (6, 4, 10), 4)
    for x, y, z in ((2, 2, 4), (1, 2, 4), (0, 2, 4), (2, 2, 5), (1, 2, 5), (0, 1, 5), (0, 0, 5), (3, 0, 5), (3, 1, 4), (3, 0, 4)): P.p(x, y, z, "drap", .5)
    return P


def bras_plie():
    P = bras(PLIE, gelee.bras((5, 3, 5), gelee.PLIE, 3, 4), 4, (2, 1, 2), (7, 5, 7), 6)
    for x, y, z in ((2, -1, 3), (2, -1, 4), (2, 0, 2), (2, 0, 5), (2, 1, 5), (2, 2, 3), (2, 2, 4), (2, 0, 4), (2, 1, 4)): P.p(x, y, z, "drap", .5)
    return P


# --- les jambes : pantalon sombre, bottes de cuir a revers --------------------------------------------------------------------------------
JAMBE = {0: "... ppp ppp ppp ...", 1: "... ppp ppp ppp ...", 2: "... ppp ppp pp. ...", 3: "... pp. ppp pp. ...", 4: "... rrr rrr rrr ...",
         5: "... cc. ccc cc. ...", 6: "... ccc ccc ccc ...", 7: ".c. ccc ccc ccc ...", 8: "sss sss sss sss ..."}


def jambe():
    P = Piece((2, 1, 4), (7, 5, 9))
    def pose(P, x, y, z, q): P.p(x, y, z, "pantalon" if q == "p" else "cuir", {"p": 0, "r": 1.1, "c": .2, "s": -1.3}[q])
    coupes(P, JAMBE, 4, pose)
    for x, y in ((4, 1), (1, 3), (2, 3), (3, 3), (0, 1)): P.p(x, y, 4, "cuir", 1.0)                                   # le revers deborde
    return P


# --- vu de ses yeux : la manche, son revers, puis la main de gelee ------------------------------------------------------------------------
def main_fp():
    nu = gelee.main_fp(); P = Piece((5.5, 4, 21), (14, 11, 45))
    for (x, y, z), c in nu.d.items():
        if z >= 20: P.couleur(x, y, z, c)
        else: P.p(x, y, z, "drap", .2 + .5 * (x - 5) / 6 * -1)
    poignet = [(x, y, z) for (x, y, z) in nu.d if 16 <= z <= 19]
    for x, y, z in poignet:
        P.p(x, y, z, "drap", 1.0)
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + a, y + b, z) not in nu.d: P.p(x + a, y + b, z, "drap", 1.3 if z in (16, 19) else .7)
    return P


M = {}
def tout():  # dans l'ordre de l'enumeration du jeu : tete, manteau, manteau sous une cape, bras D, G, D plie, G plie, mains D, G, jambes D, G
    M["tete"] = tete().modele(1); M["manteau"] = manteau().modele(3); M["manteau_cape"] = manteau(True).modele(3)
    M["brasD"] = bras_droit().modele(4); M["brasG"] = M["brasD"].miroir()
    M["brasDplie"] = bras_plie().modele(5); M["brasGplie"] = M["brasDplie"].miroir()
    M["fpD"] = main_fp().modele(6); M["fpG"] = M["fpD"].miroir()
    M["jambeD"] = jambe().modele(7); M["jambeG"] = M["jambeD"].miroir()
    return M


def variantes():  # a la fin de models.txt : les sept autres coiffures, puis les deux manteaux de la femme
    d = {f"tete_{i}": tete(COUPES[c], GELS[g], t).modele(1) for i, (g, c, t) in enumerate(COIFFURES, 1)}
    d["manteau_femme"] = manteau(femme=True).modele(3); d["manteau_cape_femme"] = manteau(True, True).modele(3)
    return d


if __name__ == "__main__":
    DST = sys.argv[1] + "/models/mod"; os.makedirs(DST, exist_ok=True)
    tout(); M.update(variantes())
    for n, v in M.items(): v.ecrit(f"{DST}/tenue_slime_{n}.vox")
    print(len(M), "modeles :", ", ".join(f"{n} {v.s}" for n, v in M.items()))
