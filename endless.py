"""Mode Endless : le Voyageur (robe, capuche et cape du jeu reteintes), son ouroboros, et sa fenetre de choix.
usage : python endless.py <dossier du jeu avec le mod complet> <images/ui/mod> [planche.png]"""
import math, os, random, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import cartes as C
from PIL import Image
from voxel import V, lire, vue, planche
JEU, UI = sys.argv[1:3]; PLANCHE = sys.argv[3] if len(sys.argv) > 3 else None
def item(n): return lire(f"{JEU}/models/items/{n}.vox")
OR, OR1, OR2, OR3 = (222, 164, 52), (252, 214, 104), (150, 96, 30), (104, 62, 22)
NUIT, NUIT1, NUIT2 = (38, 32, 72), (52, 46, 94), (24, 20, 46); CAPE, CAPE1, CAPE2 = (30, 26, 44), (40, 36, 58), (20, 18, 30)
LIN, LIN1 = (176, 164, 146), (132, 120, 108); PEAU, PEAU1 = (150, 124, 104), (112, 88, 76); CUIR = (84, 54, 34)
def teinte(v, tons):  # reteint une piece du jeu : garde ses clairs et ses ombres
    f = v.copie()
    for k, c in v.d.items():
        q = tons(c, k)
        if q: f.d[k] = q
    return f
def lum(c): return (c[0] * 2 + c[1] * 3 + c[2]) / 6
def nuit(c, k):
    if max(c) - min(c) > 24 and c[0] > c[2]: return CUIR if lum(c) < 90 else OR  # la ceinture
    q = lum(c)
    if q > 104: return LIN if q > 130 else LIN1
    return tuple(max(0, min(255, a * (.72 + q / 150))) for a in NUIT)
def robe():  # du col au sol : le haut de la robe du jeu, une jupe a plis, un bras tendu
    v = V(19, 17, 25); h = teinte(item("robe_wizard_top"), nuit); v.pose(h, 3, 2, 0)
    for z in range(11, 25):
        t = (z - 11) / 13; rx, ry = 3.4 + 1.3 * t, 4.6 + 1.1 * t
        for x in range(19):
            for y in range(17):
                a, b = (x + .5 - 8) / rx, (y + .5 - 8.5) / ry; d = a * a + b * b
                if d <= 1:
                    pli = (y * 2 + (x > 8)) % 5
                    c = NUIT1 if pli == 0 and d > .5 else NUIT2 if pli == 3 and d > .5 else NUIT
                    if z >= 23: c = OR if z == 23 else OR2
                    if (x, y, z) not in v.d or z > 14: v.p(x, y, z, c)
    for y in range(6, 11): v.p(12, y, 11, CUIR)
    v.tube((8, 13.4, 4), (11, 14.2, 7.5), 1.9, lambda x, y, z: NUIT1 if (x + z) % 4 == 0 else NUIT, 1.8)  # la manche, large au poignet
    v.tube((11, 14.2, 7.5), (14.2, 14, 7.6), 1.8, lambda x, y, z: NUIT1 if (x + y) % 4 == 0 else NUIT, 2.1)
    for x, y, z in list(v.d):
        if x == 16 and y > 10 and 4 <= z <= 10: v.d[x, y, z] = OR if z < 9 else OR2
    v.boite(17, 13, 7, 18, 14, 7, PEAU); v.p(18, 12, 6, PEAU); v.p(18, 15, 6, PEAU1); v.p(17, 14, 8, PEAU1)
    cape = teinte(item("cloak_silver"), lambda c, k: OR if lum(c) > 118 else OR2 if lum(c) > 84 else tuple(a * (.8 + lum(c) / 160) for a in CAPE))
    f = V(22, 17, 26); f.pose(v, 3, 0, 1); f.pose(cape, 0, 5, 1, dessus=False)
    return f.grain(.05, 5)
def tete():  # la capuche du jeu a lisere : dessous, le noir, une barbe grise, deux yeux d'or
    h = teinte(item("hood_silver"), lambda c, k: OR1 if lum(c) > 150 else OR if lum(c) > 96 else tuple(a * (.8 + lum(c) / 150) for a in NUIT))
    v = V(12, 10, 13); v.pose(h, 0, 0, 0)
    for x in range(3, 9):
        for y in range(2, 8):
            for z in range(2, 8):
                if (x, y, z) not in v.d: v.p(x, y, z, (16, 13, 24) if x == 8 else (22, 18, 32))
    for y in (3, 6): v.p(8, y, 4, (255, 226, 120))
    for z in range(6, 12):
        w = [2, 2, 2, 1, 1, 0][z - 6]
        for y in range(4 - w + (w == 0), 5 + w + (w == 0) * 0 + 1 - (w == 0)): v.p(8 if z < 9 else 9, y, z, LIN if (y + z) % 3 else LIN1); v.p(7, y, z, LIN1)
    return v.grain(.04, 7, garde=((255, 226, 120),))
def ouroboros():  # le serpent qui se mord la queue, debout ; ecailles d'or, gueule ouverte en haut
    n = 15; v = V(3, n, n); m = (n - 1) / 2
    for y in range(n):
        for z in range(n):
            u, w = y - m, z - m; r = math.hypot(u, w); a = (math.atan2(u, -w) / (2 * math.pi)) % 1  # 0 en haut, dans le sens des aiguilles
            ep = 1.35 if a < .72 else 1.35 - (a - .72) * 3.6                                            # la queue s'amincit
            if a > .955 or abs(r - 5.6) > max(.5, ep): continue
            for x in range(3):
                if x != 1 and abs(r - 5.6) > ep - .5: continue
                k = int(a * 24)
                v.p(x, y, z, OR2 if r < 5 else OR1 if k % 3 == 0 and r > 5.6 else OR)
    for x in range(3):  # la tete, a droite du sommet, tournee vers la queue
        for y, z, c in ((8, 0, OR1), (9, 0, OR1), (10, 0, OR), (7, 1, OR1), (8, 1, OR), (9, 1, OR), (10, 1, OR), (11, 1, OR2), (9, 2, OR), (10, 2, OR), (11, 2, OR2), (7, 3, OR2), (8, 3, OR2), (9, 3, OR2), (10, 3, OR2)): v.p(x, y, z, c)
    for x in (0, 2): v.p(x, 9, 1, (170, 30, 30))
    return v.grain(.04, 11, garde=((170, 30, 30),))
corps = robe(); M = {"en_corps": corps, "en_tete": tete(), "en_ouroboros": ouroboros()}
for n, v in M.items(): v.ecrit(f"{JEU}/models/mod/{n}.vox"); print(n, v.s)

# --- la fenetre : le bois du jeu, un drap de nuit, deux places
VERT = C.VERT; C.VERT = [(33, 31, 52), (28, 26, 44), (41, 38, 62)]
def serpent(d, cx, cy, R=12.0, ep=3.1):
    tons = C.OR; n = int(R + ep + 3); g = {}
    for y in range(-n, n + 1):
        for x in range(-n, n + 1):
            r = math.hypot(x, y); a = (math.atan2(x, -y) / (2 * math.pi)) % 1
            e = ep if a < .62 else ep - (a - .62) * 6.4
            if .035 < a < .95 and abs(r - R) <= e: g[x, y] = (r - R, a, e)
    for (x, y), (k, a, e) in g.items():
        jour = (-x - y) / (abs(x) + abs(y) + .1) * (1 if k > 0 else -1)
        c = tons[0] if k * 1 > e - 1.2 and x + y < 0 or k < -e + 1.2 and x + y > 0 else tons[2] if (k > e - 1.4 and x + y > 0) or (k < -e + 1.4 and x + y < 0) else tons[1]
        if int(a * 34) % 2 == 0 and abs(k) < 1.1: c = tons[2]
        d.p(cx + x, cy + y, c)
    tete = ["......##....", "...######...", ".#########..", "##########o.", "###e#######.", "..#########.", ".w.########.", "....#######.", ".#########..", "..#######..."]
    for j, l in enumerate(tete):
        for i, q in enumerate(l):
            if q == ".": continue
            c = {"e": (190, 36, 40), "w": (243, 230, 200), "o": tons[1]}.get(q) or (tons[0] if j < 3 and i < 8 else tons[2] if j > 7 or i > 9 else tons[1])
            g[i - 3, j - int(R) - 5] = 1; d.p(cx + i - 3, cy + j - int(R) - 5, c)
    contour(d, {(cx + x, cy + y) for x, y in g})
def contour(d, plein):
    for x, y in plein:
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + a, y + b) not in plein: d.p(x + a, y + b, C.NOIR)
def porte(d, cx, cy):  # l'arche au bout du chemin : pierre, marches, et le jour dehors
    r = random.Random(4); P = [(146, 140, 150), (112, 106, 122), (74, 70, 90)]; plein = set()
    def p(x, y, c): plein.add((cx + x, cy + y)); d.p(cx + x, cy + y, c)
    for y in range(-15, 14):
        for x in range(-12, 13):
            haut = math.hypot(x, max(0, -3 - y)) ; dedans = math.hypot(x, max(0, -3 - y)) if y < -3 else abs(x)
            if dedans > 12: continue
            if dedans <= 7.4 and y < 10:
                t = (y + 11) / 21; c = (255, 238, 170) if t < .3 else (250, 212, 112) if t < .6 else (222, 164, 62)
                if y >= 2: c = [(196, 148, 74), (150, 104, 56), (104, 70, 48)][min(2, (y - 2) // 3)] if (y - 2) % 3 else (240, 206, 128)
                p(x, y, c); continue
            bord = dedans <= 8.4; joint = (y % 6 == 0) if y >= -3 else int(math.atan2(-3 - y, x) / math.pi * 7) != int(math.atan2(-3 - y, x + 1) / math.pi * 7)
            q = r.random(); c = P[2] if bord or joint or x > 10 or y > 11 else P[0] if (x < -9 or (y < -10 and x < 2)) and q < .8 else P[0] if q < .1 else P[2] if q > .92 else P[1]
            p(x, y, c)
    contour(d, plein)
def fenetre(L=290, H=196):
    d = C.feutre(L, H, 17); C.ecusson(d, 70, 220)
    for i in range(2):
        m = 77 + 136 * i; C.creuse(d, m - 60, 27, m + 59, 164, (34, 20, 17))
        for x in range(m - 50, m + 50): d.p(x, 85, (74, 46, 34) if abs(x - m) > 3 else (188, 104, 20))
        for a, b in ((-60, 27), (59, 27), (-60, 164), (59, 164)):
            for k, (u, w) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))): d.p(m + a - (1 if a > 0 else 0) + u, b - (1 if b > 99 else 0) + w, C.OR[0] if k == 0 else C.OR[1] if k < 3 else C.OR[2])
    porte(d, 77, 49); serpent(d, 213, 49, 11.0, 2.9)
    return d
def cadre(l=120, h=138):  # la place choisie : lisere d'or
    d = C.Dessin(l, h)
    for y in range(h):
        for x in range(l):
            e = min(x, y, l - 1 - x, h - 1 - y); coin = min(x, l - 1 - x) + min(y, h - 1 - y)
            if coin and e < 2: d.p(x, y, C.OR[0] if e == 0 and (x == 0 or y == 0) else C.OR[2] if e == 0 or (e == 1 and coin == 2) else C.OR[1])
    return d
F, K = fenetre(), cadre(); F.double().save(f"{UI}/endless_choix.png"); K.double().save(f"{UI}/endless_cadre.png")
if PLANCHE:
    tout = V(30, 20, 44); tout.pose(corps, 1, 1, 7); tout.pose(M["en_tete"], 5, 5, 0); tout.pose(M["en_ouroboros"], 21, 8, 0)
    planche([vue(tout, 9), vue(tout, 9, True), vue(M["en_tete"], 14), vue(M["en_ouroboros"], 12)], PLANCHE, 1500)
    im = F.double(); im.alpha_composite(K.double(), (2 * (213 - 60), 54)); im.save(PLANCHE[:-4] + "_f.png")
