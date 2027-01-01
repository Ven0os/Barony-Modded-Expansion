"""Gambanteinn, le baton legendaire, et son sort Maelstrom : modeles, icone et logo.
usage : python gambanteinn.py <dossier de jeu> [<autre dossier> ...]"""
import math, os, random, sys
from PIL import Image
import logos
from voxel import V

BOIS = [(66, 36, 26), (106, 64, 38), (148, 98, 54), (200, 152, 92)]   # frene, du creux a l'arete
OR = [(126, 74, 20), (196, 132, 32), (240, 190, 72)]
EAU = [(10, 52, 56), (20, 112, 104), (52, 188, 160), (128, 244, 216), (224, 255, 244)]


def bois(x, y, z): return BOIS[1 + ((x * 3 + y * 5 + z // 2) % 4 == 0) + ((z * 5 + x + y * 2) % 11 == 0)]


def courbe(pts, n=60):  # Catmull-Rom
    P = [pts[0]] + pts + [pts[-1]]; out = []
    for i in range(1, len(P) - 2):
        for k in range(n):
            t = k / n; a, b, c, d = P[i - 1:i + 3]
            out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(len(a))))
    return out + [pts[-1]]


def vue_main():  # 7 x 13 x 53, manche au centre (3, 6), tete large sur y
    v = V(7, 13, 53); CX, CY = 3, 6
    croix = ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))
    for z in range(17, 53):
        for a, b in croix: v.p(CX + a, CY + b, z, bois(a, b, z))
    # deux rameaux qui se referment sur la pierre ; l'un monte plus haut que l'autre
    for pts in ([(6, 18), (3.2, 16), (1.2, 11.5), (1.2, 6), (3.2, 2), (5.4, .6)], [(6, 18), (8.8, 16), (10.8, 12.5), (11, 8.5), (9.6, 5.6)]):
        C = courbe(pts)
        for i, (y, z) in enumerate(C):
            fin = i > len(C) * .8
            for a, b, c in (((0, 0, 0),) if fin else ((0, 0, 0), (1, 0, 0), (-1, 0, 0), (0, 1 if y < 6 else -1, 0))):
                X, Y, Z = CX + a, round(y) + b, round(z) + c
                v.p(X, Y, Z, bois(X, Y, Z))
    for y, z in ((0, 10), (0, 9), (12, 12), (12, 11)): v.p(CX, y, z, BOIS[1])      # bourgeons
    # pierre : un octaedre, clair en haut
    for x in range(7):
        for y in range(13):
            for z in range(18):
                d = abs(x - CX) + abs(y - CY) + abs(z - 9) * .62
                if d <= 2.6: v.p(x, y, z, EAU[4] if z <= 6 and d < 2 else EAU[3] if z < 9 else EAU[2] if z < 11 else EAU[1])
    def bague(z, r, tons):
        for x in range(-2, 3):
            for y in range(-2, 3):
                if x * x + y * y <= r: v.p(CX + x, CY + y, z, OR[tons])
    bague(16, 2, 2); bague(17, 4, 2); bague(18, 4, 1); bague(19, 2, 0)
    bague(31, 2, 2); bague(32, 2, 0); bague(43, 2, 2); bague(44, 2, 0)
    bague(49, 2, 2); bague(50, 2, 1)
    for a, b in croix: v.p(CX + a, CY + b, 51, EAU[2])
    v.p(CX, CY, 52, EAU[3])
    for a, b in croix[1:]: v.p(CX + a, CY + b, 52, None)
    garde = [c for c in EAU]
    # runes gravees : sur chaque face, des entailles de la couleur de la pierre
    for a, b in croix[1:]:
        for z in ((22, 23, 25, 27) if a else (23, 24, 26, 28)): v.p(CX + a, CY + b, z, EAU[3 if z in (22, 23) else 2])
    return v.grain(.07, 4, garde)


def au_sol():  # 5 x 7 x 30, manche au centre (2, 3)
    v = V(5, 7, 30); CX, CY = 2, 3
    for z in range(9, 29): v.p(CX, CY, z, bois(0, 0, z))
    for y, z in ((2, 9), (1, 8), (0, 7), (0, 6), (0, 5), (0, 4), (0, 3), (1, 2), (1, 1), (2, 0), (4, 9), (5, 8), (6, 7), (6, 6), (6, 5), (5, 4)):
        v.p(CX, y, z, BOIS[1 + (z % 3 == 0) + (z < 3)])
    for z, k in ((3, 4), (4, 3), (5, 2), (6, 1)):
        v.p(CX, CY, z, EAU[k])
        if z in (4, 5):
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)): v.p(CX + a, CY + b, z, EAU[k])
    for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): v.p(CX + a, CY + b, 9, OR[2])
    v.p(CX, CY, 10, OR[1]); v.p(CX, CY, 12, EAU[3]); v.p(CX, CY, 14, EAU[2])
    for z in (17, 23): v.p(CX, CY, z, OR[2])
    v.p(CX, CY, 27, OR[1]); v.p(CX, CY, 28, EAU[2])
    return v.grain(.07, 4, EAU)


# --- Maelstrom : une vraie tornade. Des rafales en forme de comete, empilees autour d'un coeur sombre ; le jeu fait tourner chaque etage a son pas (moveStorm, mod_legendes.inl)
ORAGE = [(4, 16, 22), (14, 50, 62), (44, 120, 126), (126, 214, 206), (255, 255, 250)]    # l'eau de la pierre, assombrie par l'orage ; le jeu eclaircit les tons sombres de ce qui brille
ETAGES, ETAGE = 12, 4    # douze etages de quatre cases : les huit premiers vont du sol a un plafond bas ; une salle haute les reprend, plus serres, et finit par les quatre autres
TOUR = 2 * math.pi


def rayon(i, e=0):  # en cases, a e cases au-dessus du milieu de l'etage. Les memes courbes que stormRadius dans le jeu
    return 1.8 + 14.5 * max(0, ((i + .5) * ETAGE + e) / 32) ** 2 if i < 8 else 1.8 + 24.2 * (((i + 4.5) * ETAGE + e) / 64) ** 1.9


def moucheture(graine):  # des paquets de deux cases, comme la matiere du jeu
    r = random.Random(graine); d = {}
    return lambda x, y, z: d.setdefault((x // 2, y // 2, z // 2), r.random())


def ton(t): return ORAGE[max(0, min(4, int(round(t))))]


def rafales(i, n=9):  # un etage : une a trois rafales, tete epaisse et claire, queue fine et sombre qui traine plus bas
    r = random.Random(40 + i); q0 = rayon(i); k = 1 if q0 < 4.5 else 2 if q0 < 11 else 3; large = min(1, (i + .5) / 8)
    arcs = [(TOUR * j / k + r.uniform(-.25, .25), (5.4, 3.3, 2.5)[k - 1] * r.uniform(.85, 1.08), 1.8 + 1.6 * large, 3.0 + 1.2 * large) for j in range(k)]
    R = int(rayon(i, n / 2)) + 5; v = V(2 * R + 1, 2 * R + 1, n); g = moucheture(7 + i)
    for z in range(n):
        q = rayon(i, n / 2 - .5 - z)
        for x in range(2 * R + 1):
            for y in range(2 * R + 1):
                d, a = math.hypot(x - R, y - R), math.atan2(y - R, x - R)
                for tete, long, epais, haut in arcs:
                    u = (tete - a) % TOUR / long                          # 0 a la tete, 1 au bout de la queue
                    if u > 1: continue
                    gros = (1 - u) ** .55 * min(1, .35 + d * long * u * .22)
                    dz = (z - 1.6 - haut * .5 - u * (n - haut - 2.2)) / max(.55, haut * gros * .5)
                    if abs(dz) > 1 or not q - 1.2 < d <= q + max(1.0, epais * gros * math.sqrt(1 - .55 * dz * dz)) - .4: continue
                    v.p(x, y, z, ton(2.75 - 1.5 * u - 1.3 * dz + .9 * (g(x, y, z) - .5) + (.6 if u < .12 else 0) - (1.2 if d < q - .2 else 0))); break
    return v


def coeur(i):  # le dedans : une paroi sombre, rayee dans le sens du vent
    R = int(rayon(i, 2)) + 2; v = V(2 * R + 1, 2 * R + 1, ETAGE); g = moucheture(70 + i)
    for z in range(ETAGE):
        q = max(1.4, rayon(i, ETAGE / 2 - .5 - z) - 1.2)
        for x in range(2 * R + 1):
            for y in range(2 * R + 1):
                if not q - 1.1 < math.hypot(x - R, y - R) <= q: continue
                raie = math.sin(2 * math.atan2(y - R, x - R) - .5 * (z + i * ETAGE) + 1.6 * g(x, y, z))
                v.p(x, y, z, ORAGE[2 if raie > .92 else 1 if raie > .1 else 0])
    return v


def nuage(R, creux, bras, n):  # au plafond : des bras qui s'enroulent autour de l'entonnoir, vus d'en dessous
    v = V(2 * R + 1, 2 * R + 1, n); g = moucheture(91)
    for x in range(2 * R + 1):
        for y in range(2 * R + 1):
            q, a = math.hypot(x - R, y - R), math.atan2(y - R, x - R)
            f = (bras * (a + 1.5 * math.log(max(q, 1) / 8)) / TOUR) % 1    # 1 au front du bras, 0 a sa traine
            bosse = math.sin(math.pi * f) ** .7                                # des bords ronds et dechires, comme un nuage
            if q < creux or q > R * (.8 + .2 * bosse) - 4 * g(x, y, 0): continue
            bas = max(1, round((n - .2) * (1 - ((q - creux) / (R + 1 - creux)) ** 1.6) * (.5 + .5 * bosse)))
            for z in range(bas): v.p(x, y, z, ton(.3 + 2.5 * f ** 3 + .9 * (g(x, y, z) - .5)))
    return v


def courant(long=46, large=2, courbure=9):  # un vent au ras du sol, en demi-cases comme les poussieres du jeu : tete vers l'avant, longue queue qui suit le cercle qu'il decrit
    v = V(long, 2 * large + courbure + 1, 2); g = moucheture(long)
    for x in range(long):
        u = (long - 1 - x) / (long - 1); m = large + courbure * u * u; e = large * (1 - u) ** .8 * min(1, .3 + u * 6)
        for y in range(2 * large + courbure + 1):
            for z in range(2):
                if abs(y - m) <= e - .8 * (1 - z) + .3: v.p(x, y, z, ton(4.2 - 2.1 * u - .6 * z + .3 * (g(x, y, z) - .5)))
    return v


TONS = dict(zip('0123', BOIS)); TONS.update(zip('456', OR)); TONS.update(zip('789AB', EAU)); TONS['k'] = (0, 0, 0)
# dessin deja ombre a la main, comme les batons du jeu : grosse tete, manche coupe dans le coin
ICONE = '''
.......2332......
.....23321.......
....3321.....32..
...3320..9A..321.
..1320..AABA..20.
...320.ABBA99.310
...221.ABA998.210
.1.220.9A9988.210
..12210.9988..110
...2221..87..1210
....2221....1210.
....1665211210.0.
.....6654110.....
....325440.......
...32A10.........
..3290...........
.3210............
3210.............'''
# le sort : deux bras d'eau qui plongent dans un trou noir
LOGO = '''
....JKKJ......
..JKLLKKKJ....
.KLLKJ..JKKJ..
KLKJ.....JKKJ.
LKJ..IJJI.JKK.
LK..KLLK.K..JK
K..KLkkKI..IKJ
KJ..JKkkKJ..KJ
LK..K.JKKI.JKJ
LK..KJ.II.JKJ.
KL..IKJ..JKKI.
.KL..JKKKKKJ..
.JK....JJJI...
..JKJ.........'''


def icone():
    rows = ICONE.strip('\n').split('\n'); im = Image.new('RGBA', (18, 18)); P = im.load()
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.': P[x + 1, y] = TONS[c] + (255,)
    return logos.outline(im)


def fichiers():
    logo = logos.paint(LOGO)
    out = {'models/mod/gambanteinn.vox': au_sol(), 'models/mod/gambanteinn_fp.vox': vue_main(), 'items/images/mod/gambanteinn.png': icone(),
           'images/ui/mod/legende_gambanteinn.png': logo, 'images/ui/mod/legende_gambanteinn_off.png': logos.off(logo)}
    out.update({'models/mod/maelstrom_0.vox': courant(), 'models/mod/maelstrom_1.vox': nuage(27, 11, 4, 4), 'models/mod/maelstrom_2.vox': nuage(41, 18, 5, 5)})
    for i in range(ETAGES): out['models/mod/tornade_%d.vox' % i] = rafales(i); out['models/mod/tornade_coeur_%d.vox' % i] = coeur(i)
    return out


if __name__ == '__main__':
    for dossier in sys.argv[1:]:
        for nom, o in fichiers().items():
            chemin = os.path.join(dossier, nom)
            if isinstance(o, V): o.ecrit(chemin)
            else: o.resize((o.width * 2, o.height * 2), Image.NEAREST).save(chemin)
