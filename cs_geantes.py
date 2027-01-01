"""House of Cards, les grandes images decoupees en blocs de 32 x 32 : plafonds de cartes, cartes geantes des murs, emblemes des portes,
chemins de tapis, plafonds des salles. Appele par cs_tuiles.py, qui ajoute ces blocs a la suite des siens (meme ordre que l'enum HouseTile).
usage, pour voir seulement : python cs_geantes.py <dossier du jeu> planche.png"""
import math, random, sys
from PIL import Image
from cs_tuiles import ACAJOU, OR, VIN, FEUTRE, NUIT, SANG, MOUSSE, AMBRE, ACIER, BRUN, JAIS, GRENAT
N = 32
PAPIER = [(104, 82, 60), (150, 124, 90), (188, 162, 122), (214, 192, 152), (232, 214, 178)]
ENCRE = [(12, 11, 20), (22, 21, 36), (36, 34, 56), (54, 52, 80), (84, 82, 116)]
RUBIS = [(58, 8, 18), (98, 14, 26), (146, 24, 34), (186, 40, 42), (222, 92, 78)]
CHAIR = [(96, 52, 38), (146, 88, 62), (190, 130, 94), (216, 164, 124), (236, 196, 156)]
LIN = [(84, 78, 92), (130, 122, 134), (172, 164, 170), (206, 200, 200), (232, 228, 224)]
NOIR = [(6, 5, 9)] * 5
def signe(c, u, v):  # les couleurs en grand : des courbes sans pointe parasite, lisibles des neuf pixels
    if c == "d": return (abs(u) / .80) ** .92 + abs(v) ** .92 <= 1
    if c == "h": return v <= 1 and ((abs(u) - .47) ** 2 + (v - .45) ** 2 <= .285 or (-1 <= v <= .45 and abs(u) <= ((v + 1) / 1.45) ** .78))
    if c == "s": return signe("h", u, -(v - .15) * 1.10) or (-1 <= v < -.15 and abs(u) <= .09 + .40 * max(0, (-v - .45) / .55) ** 1.6)
    return u * u + (v - .50) ** 2 <= .225 or (abs(u) - .53) ** 2 + (v + .17) ** 2 <= .215 or abs(u) + abs(v + .02) <= .38 or (-1 <= v < 0 and abs(u) <= .09 + .40 * max(0, (-v - .45) / .55) ** 1.6)
DESSINS = {"c": ".....#####..... ....#######.... ....#######.... ....#######.... .....#####..... ..###.###.###.. .#####.#.#####. ############### ############### .######.######. ..###..#..###.. ......###...... .....#####.....",  # en petit, trois lobes bien ronds ne se confondent pas avec un pique
    "s": "......#...... .....###..... ....#####.... ...#######... ..#########.. .###########. ############# ############# ############# .#####.#####. ..###..#.###. .....###..... ....#####...."}
class Toile:  # comme T dans cs_tuiles, mais de la taille qu'on veut : une teinte et un niveau de lumiere par pixel
    def __init__(s, l, h, graine, tons=ACAJOU, niveau=1.0): s.l, s.h = l, h; s.t = [[tons] * l for _ in range(h)]; s.v = [[niveau] * l for _ in range(h)]; s.r = random.Random(graine)
    def p(s, x, y, tons, v):
        if 0 <= x < s.l and 0 <= y < s.h: s.t[y][x] = tons; s.v[y][x] = v
    def plus(s, x, y, d):
        if 0 <= x < s.l and 0 <= y < s.h: s.v[y][x] += d
    def zone(s, x0, y0, x1, y1, tons, v=2.0):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): s.p(x, y, tons, v(x, y) if callable(v) else v)
    def biseau(s, x0, y0, x1, y1, haut=1.0, bas=1.0):
        for x in range(x0, x1 + 1): s.plus(x, y0, haut); s.plus(x, y1, -bas)
        for y in range(y0 + 1, y1): s.plus(x0, y, haut * .8); s.plus(x1, y, -bas)
    def taches(s, x0, y0, x1, y1, combien, force, taille=3):
        for _ in range(combien):
            x, y, q = s.r.randint(x0, x1), s.r.randint(y0, y1), s.r.choice((-1, 1)) * force
            for _ in range(taille * 3):
                if x0 <= x <= x1 and y0 <= y <= y1: s.plus(x, y, q * s.r.uniform(.4, 1))
                x += s.r.randint(-1, 1); y += s.r.randint(-1, 1)
    def relief(s, c, cx, cy, l, h, tons, base=2.4, contour=None, fort=1.2, tete_en_bas=False):  # une couleur en relief ; contour : la teinte de son trait
        q = -1 if tete_en_bas else 1; g = DESSINS[c].split() if l < 15 and h < 15 and c in DESSINS else None
        f = (lambda x, y: 0 <= y - int(cy) + len(g) // 2 < len(g) and 0 <= x - int(cx) + len(g[0]) // 2 < len(g[0]) and g[y - int(cy) + len(g) // 2][x - int(cx) + len(g[0]) // 2] == "#") if g else lambda x, y: signe(c, (x + .5 - cx) / (l / 2), q * (cy - y - .5) / (h / 2))
        for y in range(int(cy - h / 2) - 3, int(cy + h / 2) + 4):
            for x in range(int(cx - l / 2) - 3, int(cx + l / 2) + 4):
                if f(x, y):
                    haut = not f(x - 1, y) or not f(x, y - 1); bas = not f(x + 1, y) or not f(x, y + 1)
                    haut2 = not haut and (not f(x - 2, y) or not f(x, y - 2)); bas2 = not bas and (not f(x + 2, y) or not f(x, y + 2))
                    s.p(x, y, tons, base + (fort if haut else -fort * .9 if bas else fort * .5 if haut2 and l > 16 else -fort * .45 if bas2 and l > 16 else 0))
                elif contour is not None and any(f(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): s.p(x, y, contour, 0)
                elif contour is None and any(f(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): s.plus(x, y, -1.5)
    def image(s, grain=.55):
        im = Image.new("RGBA", (s.l, s.h)); q = im.load(); g = [[s.r.gauss(0, grain) for _ in range(s.l)] for _ in range(s.h)]
        for y in range(s.h):
            for x in range(s.l):
                tons = s.t[y][x]; q[x, y] = tuple(tons[max(0, min(len(tons) - 1, int(round(s.v[y][x] + .6 * g[y][x] + .25 * (g[y][x - 1] + g[y - 1][x])))))]) + (255,)
        return im
def coupe(im, nom):  # une grande image en blocs, de gauche a droite puis de haut en bas
    return [(f"{nom}_{j * (im.width // N) + i}", im.crop((i * N, j * N, i * N + N, j * N + N))) for j in range(im.height // N) for i in range(im.width // N)]
PETITS = {"h": ".##.##. ####### ####### .#####. ..###.. ...#...", "s": "...#... ..###.. .#####. ####### .##.##. ..###..", "c": "..###.. ..###.. ####### ####### ...#... ..###..", "d": "...#... ..###.. .#####. .#####. ..###.. ...#..."}
def petit(t, x0, y0, c, tons, l=3.1):
    for j, ligne in enumerate(PETITS[c].split()):
        for i, q in enumerate(ligne):
            if q == "#": t.p(x0 + i, y0 + j, tons, l - (1.1 if i > 3 and j > 2 else 0))
def coins(l, h, r):  # un rectangle aux coins arrondis, en coordonnees de 0 a l-1
    def dedans(x, y):
        if not (0 <= x < l and 0 <= y < h): return False
        a, b = min(x, l - 1 - x), min(y, h - 1 - y)
        return a + b >= r - 1 if a < r and b < r else True
    return dedans
def carton(t, x0, y0, l, h, r=3):  # une carte posee : papier chaud, lumiere en haut a gauche, tranche a l'ombre en bas a droite, un trait noir autour
    f = coins(l, h, r)
    for y in range(-1, h + 1):
        for x in range(-1, l + 1):
            if f(x, y):
                v = 3.0 + (.9 if not f(x - 1, y) or not f(x, y - 1) else 0) - (1.9 if not f(x + 1, y) or not f(x, y + 1) else .9 if not f(x + 2, y) or not f(x, y + 2) else 0); t.p(x0 + x, y0 + y, PAPIER, v)
            elif any(f(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))): t.p(x0 + x, y0 + y, NOIR, 0)
    t.taches(x0 + 3, y0 + 3, x0 + l - 4, y0 + h - 4, l * h // 260, .55, 5)
# ------------------------------------------------------------ plafonds
def dos(tons, graine):  # le plafond des salles hautes : le dos d'une carte geante, deux blocs sur trois
    t = Toile(64, 96, graine, NOIR, 0); carton(t, 1, 1, 62, 94, 4)
    X0, Y0, X1, Y1 = 7, 7, 56, 88
    for y in range(96):                                                                  # au plafond, le papier reste un ton en dessous des cartes qu'on a devant soi
        for x in range(64): t.plus(x, y, -.6)
    t.zone(X0 - 2, Y0 - 2, X1 + 2, Y1 + 2, OR, 2.2); t.biseau(X0 - 2, Y0 - 2, X1 + 2, Y1 + 2, 1.0, 1.2); t.zone(X0, Y0, X1, Y1, tons, 1.5)
    for y in range(Y0, Y1 + 1):
        for x in range(X0, X1 + 1):
            a, b = (x - 31.5 + y - 47.5) % 14, (x - 31.5 - y + 47.5) % 14
            if a < 1 or b < 1: t.p(x, y, tons, 2.9)
            elif a < 2 or b >= 13: t.p(x, y, tons, .5)
            if a < 2 and b < 2: t.p(x, y, OR, 2.0)
    for y in range(Y0, Y1 + 1):                                                          # un filet sombre contre l'or, puis le medaillon
        for x in range(X0, X1 + 1):
            if min(x - X0, X1 - x, y - Y0, Y1 - y) == 0: t.p(x, y, tons, .2)
            r = math.hypot(x - 31.5, y - 47.5)
            if r <= 16.5: t.p(x, y, OR if r > 13.6 else tons, (3.3 if x + y < 79 else 1.5) if r > 13.6 else .6)
            q = min(math.hypot(x - u, y - v) for u in (X0 - .5, X1 + .5) for v in (Y0 - .5, Y1 + .5))
            if q <= 11: t.p(x, y, OR if q > 9 else tons, 2.4 if q > 9 else .8)
    for y in range(34, 62):                                                              # une etoile a quatre branches, comme sur le marbre du tripot : elle se lit dans les deux sens
        for x in range(18, 46):
            u, v = x - 31.5, y - 47.5; q = (abs(u) / 12.6) ** .60 + (abs(v) / 12.6) ** .60
            if q <= 1: t.p(x, y, OR, 3.5 if (u < 0) == (abs(u) < abs(v)) and v < 0 or (u < 0 and abs(u) >= abs(v) and v < 0) else 2.5 if u < 0 else 1.5)
            elif q <= 1.13: t.p(x, y, NOIR, 0)
    return t.image(.42)
def plafond_pique():  # l'armurerie : des caissons de pierre, une croix de fer au fond
    t = Toile(N, N, 301, NUIT, 1.6); t.taches(0, 0, 31, 31, 9, .6); t.biseau(0, 0, 31, 31, 1.0, 1.6)
    t.zone(5, 5, 26, 26, NUIT, .4); t.biseau(5, 5, 26, 26, -1.2, -1.5)
    for k in range(6, 26): t.p(k, 15, ACIER, 2.3); t.p(k, 16, ACIER, 1.0); t.p(15, k, ACIER, 2.3); t.p(16, k, ACIER, 1.0)
    t.zone(13, 13, 18, 18, ACIER, 2.2); t.biseau(13, 13, 18, 18, 1.3, 1.5)
    return t.image(.45)
def plafond_coeur():  # le salon : un dais raye, une bande ecarlate, une bande creme, un galon d'or entre les deux ; les bandes courent vers le coeur
    t = Toile(N, N, 302, SANG, 1.5)
    for y in range(N):
        b = y % 16; tons, v = (SANG, 1.5) if y < 16 else (PAPIER, 2.1)
        for x in range(N):
            pli = math.sin((b + .5) * math.pi / 16)                                      # chaque bande pend un peu entre ses deux galons
            t.p(x, y, tons, v + 1.0 * pli - .55 * (b > 11) + .22 * math.sin(x * math.pi / 8 + (y // 16) * 2))
        if b < 2:
            for x in range(N): t.p(x, y, OR, (3.1 if b == 0 else 1.5) - (.9 if x % 4 == 3 else 0))
        elif b == 2:
            for x in range(N): t.plus(x, y, -1.3)
    return t.image(.3)
def plafond_trefle(k):  # le jardin : une pergola de bois sombre, le feuillage par-dessus
    t = Toile(N, N, 303 + k, MOUSSE, .2)
    def feuille(cx, cy, l, v):
        for dy in range(-l - 1, l + 2):
            for dx in range(-l - 1, l + 2):
                if signe("c", dx / (l + .4), -dy / (l + .4)): t.p((cx + dx) % N, (cy + dy) % N, MOUSSE, v - .5 * (dx + dy) / l)
    for _ in range(34): feuille(t.r.randint(0, 31), t.r.randint(0, 31), t.r.choice((2, 3)), t.r.uniform(1.0, 2.6))
    for a in (4, 20):
        for u in range(N):
            for w, v in enumerate((2.6, 2.0, 1.7, 1.0, .1)):
                t.p(a + w, u, ACAJOU, v)
    for a in (4, 20):
        for u in range(N):
            for w, v in enumerate((3.2, 2.5, 2.1, 1.2, .1)):
                t.p(u, a + w, ACAJOU, v)
    for _ in range(5 + 4 * k): feuille(t.r.randint(0, 31), t.r.choice((5, 22, 7)), 2, 3.0)
    return t.image(.4)
def plafond_carreau(serti):  # la joaillerie : des caissons d'ebene ; un sur deux est ourle d'or et porte un rubis serti, l'autre un simple losange de bois
    t = Toile(N, N, 306 if serti else 309, ACAJOU, 1.2); t.taches(0, 0, 31, 31, 9, .5, 4); t.biseau(0, 0, 31, 31, 1.1, 1.0); t.zone(4, 4, 27, 27, ACAJOU, .5); t.taches(5, 5, 26, 26, 6, .4, 3)
    for a in range(4, 28):                                                                # le filet du caisson
        for x, y, v in ((a, 4, 1.5), (4, a, 1.7), (a, 27, 3.0), (27, a, 2.7)): t.p(x, y, OR if serti else ACAJOU, v - (.8 if a % 5 == 0 else 0) if serti else .2 if v < 2 else 2.4)
    for a in range(5, 27): t.p(a, 5, ACAJOU, 0); t.p(5, a, ACAJOU, 0)
    for y in range(N):
        for x in range(N):
            u, v = x - 15.5, y - 15.5; q = abs(u) + abs(v)
            if not serti:
                if q <= 9: t.p(x, y, ACAJOU, (2.5 if u + v < 0 else .1) if q > 7 else 1.3)
                continue
            if q <= 9: t.p(x, y, OR, 3.0 if u + v < 0 else 1.2)
            if q <= 7: t.p(x, y, RUBIS, 3.6 if v < 0 and abs(v) > abs(u) else 2.7 if u < 0 else 1.0 if u > 0 and abs(u) > abs(v) else 1.7)
            if q <= 2: t.p(x, y, RUBIS, 3.0)
    return t.image(.35)
def plafond_coffre():  # la chambre forte : des plaques d'acier boulonnees
    t = Toile(N, N, 307, ACIER, 1.3); t.taches(0, 0, 31, 31, 9, .5, 4)
    for a in (0, 16): t.zone(0, a, 31, a + 15, ACIER, 1.3 if a else 1.7); t.biseau(0, a, 31, a + 15, 1.1, 1.5)
    t.zone(13, 0, 18, 31, ACIER, 2.0); t.biseau(13, -1, 18, 32, 1.1, 1.5)
    for y in (4, 12, 20, 28):
        for x in (15, 5, 26): t.p(x, y, ACIER, 4); t.p(x + 1, y, ACIER, 2.6); t.p(x, y + 1, ACIER, 2.4); t.p(x + 1, y + 1, ACIER, 0)
    return t.image(.42)
def linteau():  # le dessous et la tranche des passages bas : une poutre d'acajou ourlee d'or
    t = Toile(N, N, 308, ACAJOU, 1.7)
    for y in range(N):
        for x in range(N): t.p(x, y, ACAJOU, 1.7 + .35 * math.sin(y * 1.9 + .6 * math.sin(x * .2)))
    for y, v, tons in ((0, .2, ACAJOU), (1, 3.4, OR), (2, 2.2, OR), (3, .9, OR), (4, .1, ACAJOU), (27, .1, ACAJOU), (28, 3.2, OR), (29, 2.0, OR), (30, .8, OR), (31, .1, ACAJOU)): t.zone(0, y, 31, y, tons, v)
    for x0 in (2, 18): t.zone(x0, 8, x0 + 11, 23, ACAJOU, 1.2); t.biseau(x0, 8, x0 + 11, 23, -1.1, -1.3); t.biseau(x0 + 2, 10, x0 + 9, 21, 1.1, 1.1)
    return t.image(.35)
# ------------------------------------------------------------ murs des salles hautes : trois blocs, le lambris en bas, la corniche en haut
def damas(t, x0=0, y0=0):  # la tapisserie de cs_tuiles, pour raccorder
    t.zone(0, 0, t.l - 1, t.h - 1, VIN, 1.7)
    for y in range(t.h):
        for x in range(t.l):
            a, b = (x + y) % 16, (x - y) % 16
            if a == 0 or b == 0: t.plus(x, y, 1.3)
            elif a == 1 or b == 15: t.plus(x, y, -.8)
    for cy in range(0, t.h + 1, 16):
        for cx in range(0, t.l + 1, 16):
            for dy in range(-3, 4):
                for dx in range(-3, 4):
                    if signe("s" if (cx + cy) % 32 == 0 else "h", (dx + .5 if dx < 0 else dx + .0) / 2.7, -dy / 3.2): t.p((cx + dx) % t.l, cy + 8 + dy, OR, 1.5 - .3 * (dx + dy > 1))
def mur_milieu(): t = Toile(N, N, 311); damas(t); return t.image()
def mur_milieu_pilastre():  # le fut de la colonne, entre son socle et son chapiteau
    t = Toile(N, N, 312); damas(t); t.zone(8, 0, 23, 31, ACAJOU, 2.3)
    for x, l, tons in ((7, .3, ACAJOU), (8, 3.6, OR), (9, 2.2, OR), (11, .7, ACAJOU), (12, 3.4, ACAJOU), (15, .7, ACAJOU), (16, 3.4, ACAJOU), (19, .7, ACAJOU), (20, 3.4, ACAJOU), (22, 2.6, OR), (23, 1.1, OR), (24, .2, ACAJOU)): t.zone(x, 0, x, 31, tons, l)
    return t.image()
def mur_haie():  # les haies du jardin : un feuillage serre, plus sombre au pied
    t = Toile(N, N, 313, MOUSSE, .2)
    for k in range(150):
        cx, cy, l = t.r.randint(0, 31), t.r.randint(0, 31), t.r.choice((1, 2, 2, 3)); v = .9 + 1.7 * k / 150 + t.r.uniform(-.3, .5) - .8 * (cy > 22)
        for dy in range(-l, l + 1):
            for dx in range(-l, l + 1):
                if dx * dx + dy * dy <= l * l + .6 and 0 <= cy + dy < 32: t.p((cx + dx) % N, cy + dy, MOUSSE, v - .55 * (dx + dy) / l)
        for dx in range(-l, l + 1):
            if 0 <= cy + l + 1 < 32: t.plus((cx + dx) % N, cy + l + 1, -.5)
    for x in range(N): t.p(x, 31, MOUSSE, 0); t.p(x, 30, ACAJOU, 1.0 + .5 * (x % 5 == 0))
    return t.image(.4)
# ------------------------------------------------------------ emblemes des portes : deux blocs sur deux, au-dessus de chaque passage
CHAMPS = {"s": (NUIT, LIN), "h": (GRENAT, RUBIS), "c": (FEUTRE, LIN), "d": (AMBRE, RUBIS)}
def cadre_or(t, x0, y0, x1, y1, e=3):
    for k in range(e):
        for x in range(x0 + k, x1 + 1 - k): t.p(x, y0 + k, OR, 3.6 - k * .9); t.p(x, y1 - k, OR, .6 + k * .8)
        for y in range(y0 + k, y1 + 1 - k): t.p(x0 + k, y, OR, 3.3 - k * .9); t.p(x1 - k, y, OR, .8 + k * .8)
    for x in range(x0 - 1, x1 + 2): t.p(x, y0 - 1, NOIR, 0); t.p(x, y1 + 1, NOIR, 0)
    for y in range(y0 - 1, y1 + 2): t.p(x0 - 1, y, NOIR, 0); t.p(x1 + 1, y, NOIR, 0)
def embleme(c, graine):
    champ, metal = CHAMPS[c]; t = Toile(64, 64, graine, ACAJOU, 1.6)
    for y in range(64):
        for x in range(64): t.p(x, y, ACAJOU, 1.6 + .35 * math.sin(y * 1.7 + .5 * math.sin(x * .2)))
    cadre_or(t, 3, 2, 60, 58); t.zone(6, 5, 57, 55, champ, 1.3); t.biseau(6, 5, 57, 55, -1.3, -.9)
    for y in range(7, 54):                                                              # des rais qui partent du centre, a peine visibles
        for x in range(8, 56):
            a = math.atan2(y - 30.5, x - 31.5) * 12 / math.pi
            if int(math.floor(a)) % 2 == 0: t.plus(x, y, .75)
    t.relief(c, 32, 30.5, 42 if c != "d" else 38, 44, metal, 2.6, NOIR, 1.3)
    for x in range(64): t.p(x, 60, ACAJOU, .1); t.p(x, 61, OR, 3.2); t.p(x, 62, OR, 1.8); t.p(x, 63, ACAJOU, .1)
    return t.image(.4)
def eteint(im):  # la couleur est perdue : l'embleme ne luit plus
    q = im.copy(); p = q.load()
    for y in range(q.height):
        for x in range(q.width):
            r, g, b, a = p[x, y]; m = (r * 3 + g * 5 + b * 2) / 10; p[x, y] = (int((m * .75 + r * .25) * .44), int((m * .75 + g * .25) * .42), int((m * .75 + b * .25) * .47), a)
    return q
def petite_carte(t, cx, cy, a, c, l=15, h=21, dedans=None):  # une carte penchee, tenue dans un eventail
    a = math.radians(a); ca, sa = math.cos(a), math.sin(a); f = lambda x, y: (lambda u, w: abs(u) <= l / 2 and abs(w) <= h / 2 and not (abs(u) > l / 2 - 1 and abs(w) > h / 2 - 1))(*((x - cx) * ca + (y - cy) * sa, -(x - cx) * sa + (y - cy) * ca))
    for y in range(int(cy - h), int(cy + h) + 1):
        for x in range(int(cx - h), int(cx + h) + 1):
            if dedans and not dedans(x, y): continue
            if f(x, y):
                u, w = (x - cx) * ca + (y - cy) * sa, -(x - cx) * sa + (y - cy) * ca; t.p(x, y, PAPIER, 3.1 + (.8 if not f(x - 1, y) or not f(x, y - 1) else -1.4 if not f(x + 1, y) or not f(x, y + 1) else 0))
                if signe(c, u / 4.2, -(w + 2.5) / 4.8): t.p(x, y, RUBIS if c in "hd" else ENCRE, 2.7 if u + w < 0 else 1.6)
            elif any(f(x + i, y + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))): t.p(x, y, NOIR, 0)
def couronne(t, cx, cy, k=1.0):  # cinq pointes, des rubis
    for y in range(int(cy - 11 * k), int(cy + 7 * k)):
        for x in range(int(cx - 17 * k), int(cx + 17 * k) + 1):
            u, v = (x - cx) / k, (y - cy) / k; pic = abs((u + 16) % 8 - 4) / 4; haut = 1.5 - 10 * (1 - pic) * (1.0 - abs(u) / 40)
            if abs(u) <= 15.5 + .12 * (-v) and haut <= v <= 5.5: t.p(x, y, OR, 3.0 - .9 * (u > 7) - .5 * (v > 3) + .8 * (abs(v - haut) < 1.1))
    for y in range(int(cy - 12 * k), int(cy + 8 * k)):
        for x in range(int(cx - 19 * k), int(cx + 19 * k) + 1):
            if 0 <= x < t.l and 0 <= y < t.h and t.t[y][x] is not OR and any(0 <= x + a < t.l and 0 <= y + b < t.h and t.t[y + b][x + a] is OR for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): t.p(x, y, NOIR, 0)
    for u in (-12, -6, 0, 6, 12):
        for dy in range(2):
            for dx in range(2): t.p(int(cx + u * k) + dx, int(cy + 2 * k) + dy, RUBIS, 3.6 - dx - dy)
def embleme_croupier(graine=330):  # la porte du patron : cinq cartes en eventail sous une couronne
    t = Toile(64, 64, graine, ACAJOU, 1.6)
    for y in range(64):
        for x in range(64): t.p(x, y, ACAJOU, 1.6 + .35 * math.sin(y * 1.7 + .5 * math.sin(x * .2)))
    cadre_or(t, 3, 2, 60, 58); t.zone(6, 5, 57, 55, JAIS, 1.0); t.biseau(6, 5, 57, 55, -1.0, -.9)
    for y in range(7, 54):
        for x in range(8, 56):
            if int(math.floor(math.atan2(y - 52, x - 31.5) * 14 / math.pi)) % 2 == 0: t.p(x, y, GRENAT, 1.6)
    dans = lambda x, y: 6 < x < 57 and 5 < y < 55
    for a, c in ((-44, "c"), (-22, "h"), (44, "d"), (22, "s"), (0, "h")): petite_carte(t, 31.5 + 27 * math.sin(math.radians(a)), 61 - 27 * math.cos(math.radians(a)), a, c, 15, 23, dans)
    couronne(t, 31.5, 16)
    for x in range(64): t.p(x, 60, ACAJOU, .1); t.p(x, 61, OR, 3.2); t.p(x, 62, OR, 1.8); t.p(x, 63, ACAJOU, .1)
    return t.image(.38)
LETTRES = {"A": ".##. #..# #..# #### #..# #..# #..#", "C": ".### #... #... #... #... #... .###", "D": "###. #..# #..# #..# #..# #..# ###.", "E": "#### #... #... ###. #... #... ####", "F": "#### #... #... ###. #... #... #...",
    "H": "#..# #..# #..# #### #..# #..# #..#", "O": ".##. #..# #..# #..# #..# #..# .##.", "R": "###. #..# #..# ###. #.#. #..# #..#", "S": ".### #... #... .##. ...# ...# ###.", "U": "#..# #..# #..# #..# #..# #..# .##.", " ": ".. .. .. .. .. .. .."}
GRANDES = {"C": ".####. ##..## ##.... ##.... ##.... ##.... ##.... ##..## .####.", "A": "..##.. .####. ##..## ##..## ##..## ###### ##..## ##..## ##..##", "R": "#####. ##..## ##..## ##..## #####. ####.. ##.##. ##..## ##..##",
    "D": "####.. ##.##. ##..## ##..## ##..## ##..## ##..## ##.##. ####..", "S": ".####. ##..## ##.... ###... .####. ...### ....## ##..## .####."}
def ecrit(t, mot, police, y0):  # des lettres d'or en relief, leur ombre en bas a droite
    large = sum(len(police[c].split()[0]) + 1 for c in mot) - 1; x = 32 - large // 2; points = set()
    for c in mot:
        g = police[c].split()
        points |= {(x + i, y0 + j) for j, ligne in enumerate(g) for i, q in enumerate(ligne) if q == "#"}; x += len(g[0]) + 1
    h = len(police[mot[0]].split())
    for x, y in points:
        for a, b in ((1, 1), (1, 0), (0, 1)):
            if (x + a, y + b) not in points: t.p(x + a, y + b, NOIR, 0)
    for x, y in points: t.p(x, y, OR, 4 if (x, y - 1) not in points else 3.1 if y - y0 < h * .6 else 2.2)
def enseigne(graine=331):  # au-dessus de l'entree : cinq cartes en eventail et le nom de la maison
    t = Toile(64, 64, graine, ACAJOU, 1.6)
    for y in range(64):
        for x in range(64): t.p(x, y, ACAJOU, 1.6 + .35 * math.sin(y * 1.7 + .5 * math.sin(x * .2)))
    cadre_or(t, 3, 2, 60, 58); t.zone(6, 5, 57, 55, VIN, .9); t.biseau(6, 5, 57, 55, -1.0, -.9)
    for y in range(6, 34):
        for x in range(7, 57):
            if int(math.floor(math.atan2(y - 40, x - 31.5) * 14 / math.pi)) % 2 == 0: t.p(x, y, VIN, 1.9)
    dans = lambda x, y: 6 < x < 57 and 5 < y < 33
    for a, c in ((-52, "s"), (-26, "h"), (52, "d"), (26, "c"), (0, "s")): petite_carte(t, 31.5 + 21 * math.sin(math.radians(a)), 41 - 23 * math.cos(math.radians(a)), a, c, 15, 21, dans)
    t.zone(6, 33, 57, 33, NOIR, 0); t.zone(6, 34, 57, 55, VIN, .5); ecrit(t, "HOUSE OF", LETTRES, 36); ecrit(t, "CARDS", GRANDES, 45)
    for cx in (12, 52): t.relief("d", cx, 49.5, 7, 9, RUBIS, 2.8, NOIR)
    for x in range(64): t.p(x, 60, ACAJOU, .1); t.p(x, 61, OR, 3.2); t.p(x, 62, OR, 1.8); t.p(x, 63, ACAJOU, .1)
    return t.image(.34)
def retour(graine=332):  # vu d'une salle, le passage vers la galerie : une poutre et les quatre couleurs
    t = Toile(64, 32, graine, ACAJOU, 1.6)
    for y in range(32):
        for x in range(64): t.p(x, y, ACAJOU, 1.6 + .35 * math.sin(y * 1.7 + .5 * math.sin(x * .2)))
    for y, v, tons in ((0, .2, ACAJOU), (1, 3.4, OR), (2, 1.6, OR), (3, .1, ACAJOU), (28, .2, ACAJOU), (29, 3.0, OR), (30, 1.6, OR), (31, .1, ACAJOU)): t.zone(0, y, 63, y, tons, v)
    t.zone(5, 6, 58, 25, JAIS, 1.0); t.biseau(5, 6, 58, 25, -1.0, -1.0)
    for k, c in enumerate("shcd"): t.relief(c, 14 + 12 * k, 16, 10, 12, RUBIS if c in "hd" else LIN, 2.6, NOIR)
    return t.image(.38)
# ------------------------------------------------------------ les chemins de tapis : deux blocs de large, un lisere d'or de chaque cote
def chemin(champ, motif, metal, graine):  # vu vers le nord ; on le tourne pour les portes
    t = Toile(64, 32, graine, champ, 1.7)
    for y in range(32):
        for x in range(64): t.p(x, y, champ, 1.6 + (.35 if (x + y) % 2 else -.1))
    for y in range(32):
        for x, v, tons in ((0, .1, champ), (1, .9, champ), (2, 2.0, OR), (3, 3.1, OR), (4, 1.3, OR), (5, .2, champ), (8, 2.9, champ), (9, .6, champ)): t.p(x, y, tons, v); t.p(63 - x, y, tons, v - (.5 if tons is OR else 0))
        for x in range(64):                                                             # une frise de losanges au milieu, qui se suit de bloc en bloc
            q = abs(x - 31.5) * .72 + abs(y - 15.5)
            if 14.2 <= q < 16.2: t.p(x, y, OR, 2.8 if x < 32 else 1.9)
            elif 12.6 <= q < 14.2: t.p(x, y, champ, .2)
            elif q < 12.6: t.plus(x, y, -.5)
    t.relief(motif, 32, 16, 13, 14, metal, 2.7, NOIR)
    return t.image(.42)
def chemins():
    L = coupe(chemin(SANG, "d", OR, 340), "chemin")
    for c, cote in (("s", 90), ("h", 90), ("c", -90), ("d", -90)):                      # piques et coeurs a l'ouest, trefles et carreaux a l'est : la pointe montre la porte
        L += coupe(chemin({"s": NUIT, "h": GRENAT, "c": FEUTRE, "d": AMBRE}[c], c, {"s": LIN, "h": RUBIS, "c": LIN, "d": RUBIS}[c], 341 + "shcd".index(c)).rotate(cote, expand=True), "chemin_" + {"s": "pique", "h": "coeur", "c": "trefle", "d": "carreau"}[c])
    return L
def blocs():  # tous, dans l'ordre de l'enum
    from cs_figures import figures
    envers = lambda im: im.transpose(Image.FLIP_TOP_BOTTOM)                              # un plafond se lit d'en dessous
    L = coupe(envers(dos(VIN, 300)), "dos_rouge") + coupe(envers(dos(NUIT, 299)), "dos_bleu")
    L += [("plafond_pique", plafond_pique()), ("plafond_coeur", envers(plafond_coeur())), ("plafond_trefle", plafond_trefle(0)), ("plafond_trefle_b", plafond_trefle(1)), ("plafond_carreau", plafond_carreau(True)), ("plafond_carreau_b", plafond_carreau(False)), ("plafond_coffre", plafond_coffre()), ("linteau", linteau()), ("linteau_eteint", eteint(linteau()))]
    L += [("mur_milieu", mur_milieu()), ("mur_milieu_pilastre", mur_milieu_pilastre()), ("mur_haie", mur_haie())]
    for c, n in zip("shcd", ("pique", "coeur", "trefle", "carreau")):
        im = embleme(c, 320 + "shcd".index(c)); L += coupe(im, "embleme_" + n) + coupe(eteint(im), "embleme_eteint_" + n)
    L += coupe(embleme_croupier(), "embleme_croupier") + coupe(enseigne(), "enseigne") + coupe(retour(), "retour") + chemins()
    for nom, im in figures(): L += coupe(im, "carte_" + nom)
    return L
if __name__ == "__main__":
    k = 4; ims = [("dos rouge", dos(VIN, 300)), ("dos bleu", dos(NUIT, 299))] + [(c, embleme(c, 320)) for c in "shcd"] + [("eteint", eteint(embleme("h", 320))), ("croupier", embleme_croupier()), ("enseigne", enseigne()), ("retour", retour())]
    plats = [(f.__name__, f()) for f in (plafond_pique, plafond_coeur, plafond_coffre, linteau, mur_milieu, mur_milieu_pilastre, mur_haie)] + [("trefle", plafond_trefle(0)), ("trefle b", plafond_trefle(1)), ("carreau", plafond_carreau(True)), ("carreau b", plafond_carreau(False))]
    for n, im in plats:                                                                  # un bloc repete, comme dans une salle
        q = Image.new("RGBA", (64, 64)); [q.paste(im, (a, b)) for a in (0, 32) for b in (0, 32)]; ims.append((n, q))
    ims += [("chemin " + c, chemin(*a)) for c, a in (("rouge", (SANG, "d", OR, 340)), ("s", (NUIT, "s", LIN, 341)), ("h", (GRENAT, "h", RUBIS, 342)), ("c", (FEUTRE, "c", LIN, 343)), ("d", (AMBRE, "d", RUBIS, 344)))]
    L = 1560; x = y = 6; bas = 0; P = Image.new("RGB", (L, 2400), (24, 24, 28))
    for n, im in ims:
        im = im.convert("RGB").resize((im.width * k, im.height * k), 0)
        if x + im.width > L: x = 6; y += bas + 6; bas = 0
        P.paste(im, (x, y)); x += im.width + 6; bas = max(bas, im.height)
    P.crop((0, 0, L, y + bas + 6)).save(sys.argv[2]); print(y + bas)
