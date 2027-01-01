"""Blocs de la House of Cards : murs, sols et plafond de 32 x 32 pixels, dans la matiere des blocs du jeu.
usage : python cs_tuiles.py <dossier du jeu avec le mod complet> [planche.png]
Leurs lignes vont a la fin de images/tiles.txt, dans l'ordre de NOMS (le meme que l'enum HouseTile du mod)."""
import math, os, random, sys
from PIL import Image
JEU = sys.argv[1]; PLANCHE = sys.argv[2] if len(sys.argv) > 2 else None
N = 32; PREMIERE = 456  # le jeu a 456 blocs
def lame(*t): return list(t)
ACAJOU = lame((30, 13, 10), (52, 23, 16), (76, 35, 22), (100, 49, 29), (128, 68, 40))
OR = lame((74, 42, 14), (122, 76, 22), (176, 118, 34), (216, 160, 54), (246, 208, 104))
VIN = lame((40, 9, 16), (62, 13, 23), (86, 19, 30), (110, 27, 37), (138, 40, 46))
FEUTRE = lame((10, 40, 28), (15, 54, 37), (21, 69, 46), (28, 84, 56), (42, 106, 70))
NUIT = lame((20, 21, 34), (32, 34, 52), (46, 49, 72), (62, 66, 94), (88, 94, 126))
SANG = lame((52, 8, 14), (82, 14, 20), (116, 22, 27), (148, 34, 35), (190, 62, 54))
MOUSSE = lame((18, 32, 20), (30, 50, 29), (44, 70, 38), (62, 92, 48), (92, 124, 64))
AMBRE = lame((66, 36, 14), (104, 60, 20), (148, 92, 30), (188, 126, 44), (228, 176, 80))
ACIER = lame((28, 30, 38), (48, 51, 62), (70, 74, 88), (94, 99, 114), (132, 138, 150))
OS = lame((92, 78, 64), (136, 118, 94), (178, 158, 126), (212, 194, 160), (238, 226, 198))
def signe(c, u, v):  # la couleur dans un carre de -1 a 1, v vers le haut
    if c == "d": return abs(u) / .78 + abs(v) <= 1
    if c == "h": return (abs(u) - .47) ** 2 + (v - .42) ** 2 <= .27 or (v <= .5 and abs(u) <= .92 * (v + 1) / 1.28 and v >= -1)
    if c == "s": return signe("h", u, -(v - .14) * 1.08) or (-1 <= v < -.2 and abs(u) <= .10 + .5 * max(0, -v - .55))
    return u * u + (v - .5) ** 2 <= .21 or (abs(u) - .5) ** 2 + (v + .16) ** 2 <= .21 or u * u + (v - .06) ** 2 <= .08 or (-1 <= v < 0 and abs(u) <= .10 + .5 * max(0, -v - .55))
class T:  # un bloc : une teinte et un niveau de lumiere par pixel ; le grain fait passer d'un ton a l'autre, comme dans le jeu
    def __init__(s, graine): s.t = [[None] * N for _ in range(N)]; s.l = [[2.0] * N for _ in range(N)]; s.r = random.Random(graine)
    def p(s, x, y, tons, l):
        if 0 <= x < N and 0 <= y < N: s.t[y][x] = tons; s.l[y][x] = l
    def zone(s, x0, y0, x1, y1, tons, l=2.0):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): s.p(x, y, tons, l(x, y) if callable(l) else l)
    def plus(s, x, y, d):
        if 0 <= x < N and 0 <= y < N: s.l[y][x] += d
    def biseau(s, x0, y0, x1, y1, haut=1.0, bas=1.0):  # lumiere en haut a gauche, ombre en bas a droite
        for x in range(x0, x1 + 1): s.plus(x, y0, haut); s.plus(x, y1, -bas)
        for y in range(y0 + 1, y1): s.plus(x0, y, haut * .8); s.plus(x1, y, -bas)
    def taches(s, x0, y0, x1, y1, combien, force, taille=3):  # usure : des plaques plus claires ou plus sombres
        for _ in range(combien):
            x, y, q = s.r.randint(x0, x1), s.r.randint(y0, y1), s.r.choice((-1, 1)) * force
            for _ in range(taille * 3):
                if x0 <= x <= x1 and y0 <= y <= y1: s.plus(x, y, q * s.r.uniform(.4, 1))
                x += s.r.randint(-1, 1); y += s.r.randint(-1, 1)
    def relief(s, c, cx, cy, l, h, tons, base=2.4):  # une couleur en relief : son contour sombre, sa lumiere, son ombre
        f = lambda x, y: signe(c, (x + .5 - cx) / (l / 2), (cy - y - .5) / (h / 2))
        for y in range(N):
            for x in range(N):
                if f(x, y): s.p(x, y, tons, base + (1.2 if not f(x - 1, y) or not f(x, y - 1) else -1.0 if not f(x + 1, y) or not f(x, y + 1) else 0))
                elif any(f(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): s.plus(x, y, -1.5)
    def image(s, grain=.55):
        im = Image.new("RGBA", (N, N)); q = im.load(); g = [[s.r.gauss(0, grain) for _ in range(N)] for _ in range(N)]
        for y in range(N):
            for x in range(N):
                tons = s.t[y][x]; q[x, y] = tuple(tons[max(0, min(len(tons) - 1, int(round(s.l[y][x] + .6 * g[y][x] + .25 * (g[y][x - 1] + g[y - 1][x])))))]) + (255,)
        return im
def veines(t, x0, y0, x1, y1, debout=True, force=.7):  # le fil du bois
    k = [t.r.uniform(-force, force) for _ in range(N)]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1): t.plus(x, y, k[x if debout else y])
def boiserie(t, y0):  # lambris d'acajou sous une moulure d'or
    t.zone(0, y0, 31, 31, ACAJOU, 2.0); veines(t, 0, y0, 31, 31, force=.35)
    t.zone(0, y0, 31, y0 + 2, OR, lambda x, y: 3.4 - 1.3 * (y - y0)); t.zone(0, y0 + 3, 31, y0 + 3, ACAJOU, .2)
    for x0 in (0, 16):
        t.zone(x0 + 2, y0 + 6, x0 + 13, 27, ACAJOU, 1.5); veines(t, x0 + 2, y0 + 6, x0 + 13, 27); t.biseau(x0 + 2, y0 + 6, x0 + 13, 27, -1.2, -1.4); t.biseau(x0 + 4, y0 + 8, x0 + 11, 25, 1.1, 1.1)
    t.zone(0, 30, 31, 31, ACAJOU, lambda x, y: 3.0 if y == 30 else .3)
def tapisserie(t, y0, y1):  # damas bordeaux : des losanges et de petits as d'or fane
    t.zone(0, y0, 31, y1, VIN, 1.7)
    for y in range(y0, y1 + 1):
        for x in range(N):
            a, b = (x + y) % 16, (x - y) % 16
            if a == 0 or b == 0: t.plus(x, y, 1.3)
            elif a == 1 or b == 15: t.plus(x, y, -.8)
    for cy in range(0, 33, 16):
        for cx in range(0, 33, 16):
            for dy in range(-3, 4):
                for dx in range(-3, 4):
                    x, y = cx + dx, cy + 8 + dy
                    if y0 <= y <= y1 and signe("s" if (cx + cy) % 32 == 0 else "h", (dx + .5 if dx < 0 else dx + .0) / 2.7, -dy / 3.2): t.p(x % 32, y, OR, 1.5 - .3 * (dx + dy > 1))
def mur():
    t = T(1); tapisserie(t, 0, 31); boiserie(t, 14); return t.image()
def pilastre(t, y0, y1):  # colonne d'acajou cannelee, ourlee d'or
    t.zone(8, y0, 23, y1, ACAJOU, 2.3); veines(t, 8, y0, 23, y1, force=.3)
    for x, l, tons in ((7, .3, ACAJOU), (8, 3.6, OR), (9, 2.2, OR), (11, .7, ACAJOU), (12, 3.4, ACAJOU), (15, .7, ACAJOU), (16, 3.4, ACAJOU), (19, .7, ACAJOU), (20, 3.4, ACAJOU), (22, 2.6, OR), (23, 1.1, OR), (24, .2, ACAJOU)): t.zone(x, y0, x, y1, tons, l)
def mur_pilastre():
    t = T(2); tapisserie(t, 0, 31); boiserie(t, 14); pilastre(t, 0, 31)
    t.zone(6, 27, 25, 31, ACAJOU, 2.6); t.biseau(6, 27, 25, 31, 1.4, 1.6); t.zone(7, 26, 24, 26, OR, 3)
    for y in range(4, 20):  # le medaillon et son as
        for x in range(8, 24):
            r = math.hypot(x - 15.5, y - 11.5)
            if r <= 7.6: t.p(x, y, OR if r > 5.8 else VIN, (3.6 if x + y < 25 else 1.4) if r > 5.8 else 1.2)
    t.relief("s", 16, 11.6, 8, 9, OR, 2.8); return t.image()
def corniche(t):
    t.zone(0, 0, 31, 4, ACAJOU, lambda x, y: 3.2 - .8 * y); t.zone(0, 5, 31, 6, OR, lambda x, y: 3.6 if y == 5 else 1.4); t.zone(0, 7, 31, 7, VIN, .2)
    for x in range(2, 32, 8): t.zone(x, 1, x + 3, 3, ACAJOU, 3.6); t.biseau(x, 1, x + 3, 3, .8, 1.6)
def mur_haut():
    t = T(3); tapisserie(t, 0, 31); corniche(t); return t.image()
def mur_haut_pilastre():
    t = T(4); tapisserie(t, 0, 31); pilastre(t, 0, 31); corniche(t); t.zone(6, 7, 25, 10, OR, lambda x, y: 3.7 - .8 * (y - 7)); t.biseau(6, 7, 25, 10, .4, 1); return t.image()
def parquet():  # carres de lames croisees
    t = T(5); t.zone(0, 0, 31, 31, ACAJOU, 2.2)
    for qy in (0, 16):
        for qx in (0, 16):
            debout = (qx + qy) % 32 == 0
            for k in range(4):
                a = (qx + 4 * k, qy, qx + 4 * k + 3, qy + 15) if debout else (qx, qy + 4 * k, qx + 15, qy + 4 * k + 3); d = t.r.uniform(-.55, .55)
                t.zone(*a, ACAJOU, 2.1 + d); veines(t, *a, debout, .35)
                if debout: t.zone(a[2], a[1], a[2], a[3], ACAJOU, .5)
                else: t.zone(a[0], a[3], a[2], a[3], ACAJOU, .5)
            for x in range(16): t.p(qx + x, qy + 15, ACAJOU, .1); t.p(qx + 15, qy + x, ACAJOU, .1)
    return t.image(.4)
def tapis():  # le chemin rouge : trame, losanges d'or, un as au milieu
    t = T(6); t.zone(0, 0, 31, 31, SANG, lambda x, y: 1.6 + (.35 if (x + y) % 2 else -.1))
    for y in range(N):
        for x in range(N):
            q = abs(x - 15.5) + abs(y - 15.5)
            if 14 <= q < 16: t.p(x, y, OR, 2.7 if x + y < 31 else 1.7)
            elif 12 <= q < 14 or 16 <= q < 17: t.p(x, y, SANG, .3)
            if min(x, 31 - x) + min(y, 31 - y) < 4: t.p(x, y, OR, 2.5 if min(x, 31 - x) + min(y, 31 - y) < 2 else 1.4)
    t.relief("d", 16, 16, 9, 12, OR, 2.4); return t.image(.45)
def feutre():  # le tapis de jeu sous les pieds
    t = T(7); t.zone(0, 0, 31, 31, FEUTRE, 2.0); t.taches(0, 0, 31, 31, 9, .5, 5); return t.image(.7)
def feutre_ligne():  # une case tracee a la craie d'or, usee
    t = T(8); t.zone(0, 0, 31, 31, FEUTRE, 1.9); t.taches(0, 0, 31, 31, 6, .5, 5)
    for y in range(N):
        for x in range(N):
            q = abs(x - 15.5) + abs(y - 15.5)
            if 13.5 <= q < 15 and t.r.random() > .1: t.p(x, y, OR, 2.6)
    t.relief("c", 16, 16, 11, 12, OR, 2.0); return t.image(.5)
def pierres(t, tons, hauteur=8, l=2.0):  # un appareil de blocs, en quinconce
    for k, y0 in enumerate(range(0, 32, hauteur)):
        for x0 in range(-8 if k % 2 else 0, 32, 16):
            d = t.r.uniform(-.4, .4)
            for y in range(y0, y0 + hauteur):
                for x in range(max(0, x0), min(32, x0 + 16)): t.p(x, y, tons, l + d)
            for x in range(max(0, x0), min(32, x0 + 16)): t.p(x, y0, tons, l + 1.2 + d); t.p(x, y0 + hauteur - 2, tons, l - .8 + d); t.p(x, y0 + hauteur - 1, tons, 0)
            for y in range(y0, y0 + hauteur - 1):
                if x0 >= 0: t.p(x0, y, tons, l + .9)
                if x0 + 15 < 32: t.p(x0 + 15, y, tons, 0)
def mur_pique():
    t = T(9); pierres(t, NUIT); t.taches(0, 0, 31, 31, 8, .7); return t.image()
def niche(t, tons, c, metal, fond):  # une dalle creusee qui porte la couleur de la salle
    t.zone(5, 3, 26, 28, tons, 2.6); t.biseau(5, 3, 26, 28, 1.2, 1.5); t.zone(8, 6, 23, 25, fond, .9); t.biseau(8, 6, 23, 25, -1.2, -1.6); t.relief(c, 16, 16, 13, 16, metal, 2.5)
def mur_pique_b():
    t = T(10); pierres(t, NUIT); niche(t, NUIT, "s", ACIER, NUIT); return t.image()
def capiton(t, tons):  # cuir matelasse, un clou d'or a chaque pli
    for y in range(N):
        for x in range(N):
            a, b = (x + y) % 16, (x - y) % 16; q = min(a, 16 - a, b, 16 - b); t.p(x, y, tons, [0, .9, 1.7, 2.1, 2.4, 2.6, 2.8, 2.9, 3][q] + (.7 if a < 8 and b > 8 else -.3))
    for cy in (0, 8, 16, 24):
        for cx in range(0 if cy % 16 == 0 else 8, 32, 16): t.p(cx, cy, OR, 4); t.p((cx + 1) % 32, cy, OR, 2); t.p(cx, (cy + 1) % 32, OR, 2); t.p((cx + 1) % 32, (cy + 1) % 32, OR, .5)
def mur_coeur():
    t = T(11); capiton(t, SANG); return t.image(.4)
def mur_coeur_b():
    t = T(12); capiton(t, SANG); t.zone(4, 2, 27, 29, OR, 2.6); t.biseau(4, 2, 27, 29, 1.2, 1.5); t.zone(7, 5, 24, 26, SANG, .8); t.biseau(7, 5, 24, 26, -1, -1.2); t.relief("h", 16, 16, 15, 16, SANG, 3.1); return t.image(.45)
def mur_trefle():  # planches couvertes de lierre
    t = T(13)
    for x0 in range(0, 32, 8): t.zone(x0, 0, x0 + 7, 31, ACAJOU, 1.6 + t.r.uniform(-.3, .3)); veines(t, x0, 0, x0 + 7, 31); t.zone(x0, 0, x0, 31, ACAJOU, 2.8); t.zone(x0 + 7, 0, x0 + 7, 31, ACAJOU, 0)
    for _ in range(30):
        cx, cy = t.r.randint(0, 31), t.r.choice((t.r.randint(0, 9), t.r.randint(0, 31)))
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if signe("c", dx / 2.4, -dy / 2.4) and 0 <= cy + dy < 32: t.p((cx + dx) % 32, cy + dy, MOUSSE, 3.2 - .55 * (dx + dy))
                elif abs(dx) + abs(dy) < 4 and 0 <= cy + dy < 32 and t.t[cy + dy][(cx + dx) % 32] is ACAJOU: t.plus((cx + dx) % 32, cy + dy, -.9)
    return t.image(.45)
def mur_trefle_b():
    t = T(14); im = None; pierres(t, MOUSSE, 8, 1.7); niche(t, ACAJOU, "c", MOUSSE, ACAJOU); return t.image(.5)
def facettes(t, tons):  # des pointes de diamant taillees
    for y in range(N):
        for x in range(N):
            u, v = x % 16 - 7.5, y % 16 - 7.5; t.p(x, y, tons, 0 if max(abs(u), abs(v)) > 7 else 3.7 if v < 0 and abs(v) >= abs(u) else 2.7 if u < 0 and abs(u) > abs(v) else 1.7 if u > 0 and abs(u) > abs(v) else .9)
            if max(abs(u), abs(v)) < 2: t.p(x, y, tons, 3.2)
def mur_carreau():
    t = T(15); facettes(t, AMBRE); return t.image(.45)
def mur_carreau_b():
    t = T(16); facettes(t, AMBRE); niche(t, AMBRE, "d", SANG, AMBRE); return t.image(.45)
def dalles(t, tons, pas, l=2.0):
    for y0 in range(0, 32, pas):
        for x0 in range(0, 32, pas): t.zone(x0, y0, x0 + pas - 1, y0 + pas - 1, tons, l + t.r.uniform(-.35, .35)); t.biseau(x0, y0, x0 + pas - 1, y0 + pas - 1, 1.0, 1.9)
def sol_pique():
    t = T(17); dalles(t, NUIT, 16, 1.5); t.taches(0, 0, 31, 31, 6, .6)
    for cx, cy in ((8, 8), (24, 24)): t.relief("s", cx, cy, 7, 8, NUIT, 2.8)
    return t.image()
def sol_coeur():
    t = T(18); t.zone(0, 0, 31, 31, SANG, lambda x, y: 1.3 + (.4 if (x + y) % 2 else 0))
    for y in range(N):
        for x in range(N):
            if (x + y) % 16 == 0 or (x - y) % 16 == 0: t.p(x, y, SANG, 2.7)
    for cx, cy in ((8, 8), (24, 8), (8, 24), (24, 24), ): t.relief("h", cx, cy, 6, 6, OR if cx == cy else SANG, 1.9 if cx == cy else 3.0)
    return t.image(.45)
def sol_trefle():
    t = T(19); dalles(t, MOUSSE, 16, 1.7); t.taches(0, 0, 31, 31, 10, .7, 4)
    for cx, cy in ((24, 8), (8, 24)): t.relief("c", cx, cy, 7, 8, MOUSSE, 3.0)
    return t.image()
def sol_carreau():
    t = T(20); dalles(t, AMBRE, 16, 2.0); t.taches(0, 0, 31, 31, 5, .5)
    for cx, cy in ((16, 16), (0, 0), (32, 0), (0, 32), (32, 32)): t.relief("d", cx, cy, 11, 13, SANG, 2.0)
    return t.image(.45)
def tiroirs(t, ouvert=None):  # les casiers de la chambre forte
    t.zone(0, 0, 31, 31, ACIER, .5)
    for j in range(3):
        for i in range(2):
            x0, y0 = 1 + 16 * i, 1 + 10 * j + (j > 0); x1, y1 = x0 + 13, y0 + 8; t.zone(x0, y0, x1, y1, ACIER, 2.0 + t.r.uniform(-.3, .3)); t.biseau(x0, y0, x1, y1, 1.3, 1.4); t.biseau(x0 + 2, y0 + 2, x1 - 2, y1 - 2, -.7, -.7)
            if ouvert == (i, j):  # celui-la est reste ouvert : l'or luit au fond
                t.zone(x0 + 1, y0 + 1, x1 - 1, y1 - 1, ACIER, 0)
                for x in range(x0 + 2, x1 - 1):
                    for y in range(y0 + 4 + (abs(x - x0 - 6) > 3), y1): t.p(x, y, OR, 3.6 if t.r.random() < .4 else 2.3)
                continue
            t.zone(x0 + 5, y0 + 3, x0 + 8, y0 + 5, OR, 2.6); t.biseau(x0 + 5, y0 + 3, x0 + 8, y0 + 5, 1.2, 1.4); t.p(x0 + 6, y0 + 4, ACIER, 0); t.p(x0 + 7, y0 + 4, ACIER, 0)
def mur_coffre():
    t = T(21); tiroirs(t); return t.image(.4)
def mur_coffre_b():
    t = T(22); tiroirs(t, (0, 1)); return t.image(.4)
def sol_coffre():  # plaques d'acier rivetees, un lisere d'or
    t = T(23); t.zone(0, 0, 31, 31, ACIER, 1.6); t.taches(1, 1, 30, 30, 8, .5, 4); t.biseau(0, 0, 31, 31, 1.2, 1.6)
    for k in range(4, 28):
        for x, y, l in ((k, 4, 2.8), (k, 27, 1.6), (4, k, 2.6), (27, k, 1.5)): t.p(x, y, OR, l)
    for x, y in ((2, 2), (28, 2), (2, 28), (28, 28), (15, 2), (15, 28), (2, 15), (28, 15)): t.p(x, y, ACIER, 4); t.p(x + 1, y, ACIER, 2.4); t.p(x, y + 1, ACIER, 2.4); t.p(x + 1, y + 1, ACIER, 0)
    for y in range(8, 24, 4):
        for x in range(8 + (y // 4 % 2) * 2, 24, 4): t.plus(x, y, 1.4); t.plus(x + 1, y + 1, -1)
    return t.image(.45)
BRUN = lame((34, 16, 11), (46, 22, 15), (58, 28, 18), (69, 34, 21), (80, 40, 25), (92, 48, 30), (108, 58, 36))
DETAILS = (                                                                                # par dalle : (rang, quoi, x) ; noeud, planche rapportee, fente
    ((2, "noeud", 9), ), ((0, "piece", 7), (3, "noeud", 23)), ((1, "about", 18), ), ((3, "piece", 5), (0, "fente", 14)),
    ((1, "noeud", 21), (2, "about", 8)), ((0, "about", 24), (3, "fente", 6)), ((2, "piece", 9), ), ((0, "noeud", 13), (1, "fente", 17), (3, "about", 11)))
def lambris(k, details=True):  # le centre du plafond : du bois brun ; les planches filent d'une dalle a l'autre, et huit dalles melangees evitent toute repetition
    t = T(240 + k); quoi = {r: (q, x) for r, q, x in (DETAILS[k] if details else ())}
    for r in range(4):
        y0 = 8 * r; ton = 2.9 + (.0, .3, -.2, .15)[r]; q, cx = quoi.get(r, ("", 0)); piece = range(cx, cx + 19) if q == "piece" else ()
        fils = []                                                                          # les veines du bois : elles entrent et sortent toujours a la meme hauteur, et ondulent entre les deux
        for base in (2, 4): d1, d2 = t.r.choice((-1, 0, 1)), t.r.choice((-1, 0, 1)); fils.append([base + (0 if x < 4 or x > 27 else d1 if x < 15 else d2) for x in range(N)])
        for y in range(7):
            for x in range(N):
                v = ton + (.45 if y == 0 else -.45 if y == 6 else 0) + ((.55 if r % 2 else -.55) if x in piece else 0)
                if y in (fils[0][x], fils[1][x]) and (x * 7 + r * 5 + y) % 11 > 2: v -= .75
                elif (y - 1 == fils[0][x]) and (x + r * 3) % 9 < 4: v += .4
                t.p(x, y0 + y, BRUN, v)
        for x in range(N): t.p(x, y0 + 7, BRUN, .7)                                         # le joint entre deux planches
        if q == "noeud":
            for y in range(7):
                for x in range(cx - 5, cx + 6):
                    d = ((x - cx) / 1.9) ** 2 + ((y - 3) / 1.15) ** 2
                    if d < 7: t.p(x, y0 + y, BRUN, .3 if d < .6 else 1.5 if d < 1.6 else 3.6 if d < 3.4 else 2.1 if d < 5 else ton + .3)
        for x in ((cx, ) if q == "about" else (cx, cx + 18) if q == "piece" else ()):        # deux planches bout a bout, clouees de part et d'autre
            for y in range(7): t.p(x, y0 + y, BRUN, .7); t.plus((x + 1) % N, y0 + y, .35)
            for dx in ((-3, 3) if q == "about" else (3, ) if x == cx else (-3, )):
                for y in (1, 5): t.p(x + dx, y0 + y, BRUN, .2); t.p(x + dx, y0 + y - 1, BRUN, 5.4)
        if q == "fente":
            for i in range(11): t.p(cx + i, y0 + 3 + (i > 4), BRUN, .5 if 1 < i < 9 else 1.4); t.plus(cx + i, y0 + 4 + (i > 4), .5)
    return t
def dalle(k): return lambris(k).image(.1)
def rebord(coin, k):  # la bordure qui referme le plafond contre les murs : deux planches sombres clouees le long du mur, des denticules, une moulure claire ; coin : d'onglet
    t = lambris(0, False); cotes = ((k, ) if not coin else ((0, 3), (0, 1), (2, 1), (2, 3))[k])     # 0 nord, 1 est, 2 sud, 3 ouest
    PROFIL = (.2, 1.9, 1.5, 1.5, 1.5, 1.4, 1.2, .3, 2.3, 1.9, 1.9, 1.9, 1.8, 1.5, .2, 3.4, 0, 0, 0, .4, 5.4, 5.0, 4.2, 3.0, .2)
    for y in range(N):
        for x in range(N):
            loin = {0: y, 1: 31 - x, 2: 31 - y, 3: x}; c = min(cotes, key=lambda q: loin[q]); d = loin[c]; long_ = y if c in (1, 3) else x
            if d < len(PROFIL):
                ton = PROFIL[d] + (.5 if c in (1, 2) and d in (20, 21) else 0)
                if d in (3, 5, 10, 12) and (long_ * 5 + d * 3) % 16 < 9: ton -= .6           # le fil des deux planches
                if d in (4, 11) and (long_ * 3 + d) % 16 < 5: ton += .45
                if 16 <= d <= 18: ton = (.4 if long_ % 4 == 3 else 4.3 if d == 16 or long_ % 4 == 0 else 3.6 if d == 17 else 2.8)   # les denticules
                if long_ % 16 == 7 and d in (4, 11): ton = .1                              # les clous
                if long_ % 16 == 7 and d in (3, 10): ton = 5.0
                if coin and abs(loin[cotes[0]] - loin[cotes[1]]) == 0 and d < 24: ton = .3    # la coupe d'onglet
                t.p(x, y, BRUN, ton)
            elif d <= 28: t.plus(x, y, (-1.5, -1.0, -.6, -.3)[d - 25])
    return t.image(.1)
def plafond(): return dalle(0)
# ------------------------------------------------------------ le marbre du tripot
JAIS = lame((14, 13, 20), (24, 23, 34), (37, 35, 50), (54, 51, 70), (92, 86, 108))
GRENAT = lame((34, 8, 16), (56, 12, 24), (80, 18, 33), (106, 28, 44), (152, 62, 74))
IVOIRE = lame((96, 84, 76), (140, 124, 108), (184, 166, 142), (214, 198, 172), (238, 228, 206))
def filon(t, tons, combien, l, x0=0, y0=0, x1=31, y1=31):  # des veines qui serpentent en travers de la dalle
    for _ in range(combien):
        x, y, a = t.r.uniform(x0, x1), t.r.uniform(y0, y1), t.r.uniform(.4, 1.1) * t.r.choice((-1, 1))
        for _ in range(t.r.randint(16, 30)):
            i, j = int(x), int(y)
            if x0 <= i <= x1 and y0 <= j <= y1: t.p(i, j, tons, l + t.r.uniform(-.7, .4))
            a += t.r.uniform(-.45, .45); x += math.cos(a); y += math.sin(a)
def marbre(t, tons, or_=2):
    t.zone(0, 0, 31, 31, tons, lambda x, y: 1.55 + .55 * math.sin((x + 1.7 * y) * .21 + 1.3 * math.sin(y * .33)))
    t.taches(1, 1, 30, 30, 10, .5, 6); filon(t, tons, 3, 3.6); filon(t, OR, or_, 1.7)
def joint(t):  # un filet d'or entre les dalles, un cabochon a chaque coin
    for k in range(32):
        t.p(k, 0, OR, 2.4); t.p(0, k, OR, 2.4); t.p(k, 31, OR, .8); t.p(31, k, OR, .8)
    for cx in (0, 31):
        for cy in (0, 31):
            for y in range(N):
                for x in range(N):
                    q = abs(x - cx) + abs(y - cy)
                    if q < 5: t.p(x, y, OR, 3.0 if q < 3 else 1.2)
def marbre_noir(): t = T(31); marbre(t, JAIS); joint(t); return t.image(.35)
def marbre_grenat(): t = T(32); marbre(t, GRENAT); joint(t); return t.image(.35)
def bande(q, u):  # la bordure : distance au mur, abscisse le long du mur
    if q in (3, 14): return OR, 3.0
    if q in (4, 13): return OR, 1.3
    if 4 < q < 13:
        v = abs(u % 16 - 7.5) / 6.5 + abs(q - 8.5) / 4.0
        return (IVOIRE, 2.6 if v < .55 else 1.6) if v <= 1 else (JAIS, 1.4)
    return (GRENAT, 1.7) if q < 3 else None
def bord(coin, tours):
    t = T(33 + coin); marbre(t, JAIS)
    for y in range(N):
        for x in range(N):
            f = bande(y, x) if not coin else bande(min(x, y), max(x, y))
            if f: t.p(x, y, *f)
            elif x in (0, 31) and not coin or y == 31 or coin and x == 31: t.p(x, y, OR, 1.6)
    if coin:  # un cabochon d'or dans l'angle
        for y in range(N):
            for x in range(N):
                r = math.hypot(x - 8.5, y - 8.5)
                if r <= 5.6: t.p(x, y, OR if r > 4 else GRENAT, (3.3 if x + y < 16 else 1.4) if r > 4 else 2.4)
    return t.image(.4).rotate(-90 * tours)
def rose(i, j):  # la grande rosace, quatre dalles sur quatre : une etoile d'ivoire et d'or, les quatre couleurs entre ses branches
    t = T(60 + i + 4 * j); marbre(t, JAIS, 1)
    for y in range(N):
        for x in range(N):
            X, Y = i * 32 + x - 63.5, j * 32 + y - 63.5; r = math.hypot(X, Y); a = math.degrees(math.atan2(Y, X)) % 360
            f = None
            if 58 <= r < 62: f = OR, 3.2 if r < 60 else 1.4
            elif 46 <= r < 58:
                v = abs(a % 15 - 7.5) / 7.5 + abs(r - 52) / 4.6
                f = (IVOIRE, 2.7 if v < .5 else 1.6) if v <= 1 else (GRENAT, 1.7)
            elif 43 <= r < 46: f = OR, 1.3 if r < 44.5 else 3.0
            elif r < 43:
                for depart, l, larg, clair, sombre in ((0, 42, 10.5, (IVOIRE, 3.4), (IVOIRE, 1.2)), (45, 27, 9.5, (OR, 3.0), (OR, 1.1))):
                    d = (a - depart + 45) % 90 - 45; u, v = r * math.cos(math.radians(d)), r * math.sin(math.radians(d))
                    if u >= 0 and abs(v) <= larg * (1 - u / l) and u > abs(v): f = clair if v < 0 else sombre; break
                if not f: f = GRENAT, 1.5 + .4 * math.sin(X * .3 + Y * .2)
                if r < 10: f = (OR, 3.4 if X + Y < 0 else 1.4) if r > 7.8 else (JAIS, 1.6)
            elif r >= 62: continue
            t.p(x, y, *f)
    for c, X, Y in (("s", -1, -1), ("h", 1, -1), ("d", -1, 1), ("c", 1, 1)): t.relief(c, 64 + 25 * X - 32 * i, 64 + 25 * Y - 32 * j, 11, 12, OR if c in "sc" else SANG, 2.6)
    t.relief("s", 64 - 32 * i, 64 - 32 * j, 10, 11, OR, 2.7)
    if i in (0, 3) or j in (0, 3):  # le filet des dalles, hors du cercle
        for y in range(N):
            for x in range(N):
                if math.hypot(i * 32 + x - 63.5, j * 32 + y - 63.5) >= 62 and (x == 31 and i == 3 or x == 0 and i == 0 or y == 31 and j == 3 or y == 0 and j == 0): t.p(x, y, OR, 2.4 if x == 0 or y == 0 else .8)
    return t.image(.35)
NOMS = "mur mur_pilastre mur_haut mur_haut_pilastre parquet tapis feutre feutre_ligne mur_pique mur_pique_b mur_coeur mur_coeur_b mur_trefle mur_trefle_b mur_carreau mur_carreau_b sol_pique sol_coeur sol_trefle sol_carreau mur_coffre mur_coffre_b sol_coffre plafond marbre_noir marbre_grenat bord_n bord_e bord_s bord_o coin_no coin_ne coin_se coin_so".split() + [f"rose_{k}" for k in range(16)] + [f"plafond_{k}" for k in range(2, 9)] + ["corniche_" + k for k in ("n", "e", "s", "o", "no", "ne", "se", "so")]
if __name__ == "__main__":
    for k, n in enumerate("neso"): globals()["bord_" + n] = lambda k=k: bord(0, k)
    for k, n in enumerate(("no", "ne", "se", "so")): globals()["coin_" + n] = lambda k=k: bord(1, k)
    for k in range(16): globals()[f"rose_{k}"] = lambda k=k: rose(k % 4, k // 4)
    for k in range(1, 8): globals()[f"plafond_{k + 1}"] = lambda k=k: dalle(k)
    for k, n in enumerate(("n", "e", "s", "o")): globals()["corniche_" + n] = lambda k=k: rebord(0, k)
    for k, n in enumerate(("no", "ne", "se", "so")): globals()["corniche_" + n] = lambda k=k: rebord(1, k)
    ims = {n: globals()[n]() for n in NOMS}; BASE = list(NOMS)
    from cs_geantes import blocs  # les grandes images, coupees en blocs
    for n, im in blocs(): ims[n] = im; NOMS.append(n)
    for n, im in ims.items(): im.save(f"{JEU}/images/ui/mod/bloc_{n}.png")
    liste = f"{JEU}/images/tiles.txt"; lignes = open(liste, newline="").read().split("\n")[:PREMIERE]
    assert len(lignes) == PREMIERE and "fortress_mulch" in lignes[-1]
    fin = "\r" if lignes[0].endswith("\r") else ""; lignes[-1] = lignes[-1].rstrip("\r") + fin
    os.remove(liste)  # un lien vers un fichier partage : on ecrit le notre a cote, jamais dedans
    open(liste, "w", newline="").write("\n".join(lignes + [f"images/ui/mod/bloc_{n}.png" + fin for n in NOMS]).rstrip("\r"))
    print(len(NOMS), "blocs, a partir de", PREMIERE)
    if PLANCHE:
        k = 3; W = 8; P = Image.new("RGB", (W * (2 * N * k + 12), 8 * (2 * N * k + 12)), (24, 24, 28))
        for i, n in enumerate(BASE):
            for a in range(2):
                for b in range(2): P.paste(ims[n].convert("RGB").resize((N * k, N * k), 0), ((i % W) * (2 * N * k + 12) + a * N * k, (i // W) * (2 * N * k + 12) + b * N * k))
        P.save(PLANCHE)
        plan = Image.new("RGB", (22 * N, 9 * N))  # le sol du tripot, vu d'en haut
        for y in range(9):
            for x in range(22):
                n = ('coin_no' if x == 0 else 'coin_ne' if x == 21 else 'bord_n') if y == 0 else ('coin_so' if x == 0 else 'coin_se' if x == 21 else 'bord_s') if y == 8 else 'bord_o' if x == 0 else 'bord_e' if x == 21 else f'rose_{x - 9 + 4 * (y - 4)}' if 9 <= x < 13 and 4 <= y < 8 else 'marbre_noir' if (x + y) % 2 else 'marbre_grenat'
                plan.paste(ims[n].convert('RGB'), (x * N, y * N))
        plan.resize((22 * N * 2, 9 * N * 2), 0).save(PLANCHE[:-4] + '_plan.png')
