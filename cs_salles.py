"""House of Cards, le grand decor des salles : cartes geantes de la galerie, monuments des quatre couleurs, tables de jeu, lustres, roue de la fortune.
usage : python cs_salles.py <dossier du jeu, seulement lu> <dossier ou ecrire models/mod> [planche.png]   ; l'ordre de NOMS est celui de l'enum ModModel et de la fin de models/models.txt"""
import math, random, sys
from cs_maison import ACIER, ACIER1, ACIER2, TAPIS, TAPIS1, TAPIS2, BOIS, BOIS1, BOIS2
from cs_modeles import PAPIER, PLI, ROUGE, ROUGE2, ENCRE, ENCRE2, OR, OR1, OR2, VIN, VIN1, VIN2, LIN, LIN1, NUIT, NUIT1
from cs_geantes import signe, dos, coins, VIN as DOS_ROUGE, NUIT as DOS_BLEU
from cs_figures import face
from voxel import V, vue, planche, melange
ICI, PLANCHE = sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None
FEU, FEU1 = (255, 196, 84), (255, 240, 176); FEUILLE = ((18, 52, 32), (28, 74, 38), (42, 98, 46), (66, 126, 58)); PIERRE = ((40, 42, 60), (58, 62, 84), (80, 86, 112), (108, 116, 144))
ROUGES = ((84, 12, 22), (122, 20, 30), (162, 30, 36), (196, 48, 46), (232, 104, 88))
def bruit(x, y, z, k=3, g=0):  # des taches de k voxels, toujours les memes
    return (((x // k) * 73856093 ^ (y // k) * 19349663 ^ (z // k) * 83492791 ^ g * 2654435) % 1009) / 1009
def or_(x, y, z): return OR1 if (x + 2 * y + z) % 7 == 0 else OR2 if (2 * x + y + 3 * z) % 11 == 0 else OR
def bronze(x, y, z): return OR if (x + y + 2 * z) % 9 == 0 else (122, 76, 26) if (2 * x + y + z) % 7 == 0 else OR2
def noyer(x, y, z): return BOIS1 if (y * 3 + z) % 7 == 0 or (x * 3 + z) % 11 == 0 else BOIS2 if (x + y + z) % 9 == 0 else BOIS
def velours(x, y, z): return VIN1 if (x + y + z) % 5 == 0 else VIN if bruit(x, y, z, 2) > .3 else VIN2
def geante(c, tons, graine):  # une carte haute comme trois hommes : l'as devant, le dos derriere
    L, H = 62, 94; v = V(3, L, H); f = coins(L, H, 4); q = face("A", c, graine).load(); d = dos(tons, graine + 9).load()
    for i in range(L):
        for z in range(H):
            if not f(i, z): continue
            v.p(2, L - 1 - i, z, q[1 + i, 1 + z][:3]); v.p(0, i, z, d[1 + i, 1 + z][:3]); v.p(1, i, z, PLI if (i + z) % 5 else (150, 124, 90))
    return v
def marches(v, cx, cy, sol, etages, teinte):  # un socle carre a degres, ourle d'or ; etages : (demi-profondeur, demi-largeur, hauteur), du bas vers le haut
    z = sol
    for a, b, h in etages:
        for x in range(int(cx - a), int(cx + a)):
            for y in range(int(cy - b), int(cy + b)):
                bord = x in (int(cx - a), int(cx + a) - 1) or y in (int(cy - b), int(cy + b) - 1)
                for k in range(h): v.p(x, y, z - k, or_(x, y, z - k) if k == h - 1 and bord else teinte[int(bruit(x, y, z - k, 3, 5) * 2.4) + (1 if k == h - 1 else 0)])
        z -= h
    return z
def grand_pique():  # l'armurerie : un pique d'acier noir ourle d'or, dresse comme une lame
    v = V(24, 50, 62); haut = marches(v, 12, 25, 61, ((11, 20, 4), (8, 14, 4)), PIERRE); R = lambda y, z: ((y + .5 - 25) / 23, (27 - z - .5) / 27)
    for y in range(50):
        for z in range(haut + 1):
            if not signe("s", *R(y, z)): continue
            bord = min((math.hypot(a, b) for a in range(-7, 8) for b in range(-7, 8) if not signe("s", *R(y + a, z + b))), default=8)
            e = 1.4 + min(5, bord * .62)
            for x in range(int(12 - e), int(12 + e) + 1):
                u = (y - 25) / 23
                if bord < 2.1: q = or_(x, y, z)
                elif abs(y + .5 - 25) < 1.2 and bord > 3: q = ACIER1
                else: q = PIERRE[3] if u < 0 and (u * 5 + z * .06 + bruit(x, y, z, 3) * .6) < -1.2 else PIERRE[2] if u < 0 else PIERRE[1] if bruit(x, y, z, 3) > .35 else PIERRE[0]
                v.p(x, y, z, q)
    return v.grain(.06, 501)
def grand_coeur():  # le salon : un coeur de satin rouge, cousu d'un galon d'or
    X, Y, Z = 28, 48, 44; v = V(X, Y, Z); R = lambda y, z: ((y + .5 - 24) / 23.5, (21.5 - z - .5) / 21.5)
    for y in range(Y):
        for z in range(Z):
            if not signe("h", *R(y, z)): continue
            bord = min((math.hypot(a, b) for a in range(-13, 14) for b in range(-13, 14) if not signe("h", *R(y + a, z + b))), default=13); e = 1 + 11.5 * math.sqrt(max(0, 1 - (1 - min(1, bord / 12)) ** 2))
            for x in range(int(14 - e), int(14 + e) + 1):
                u, w = R(y, z); lum = .55 * w - .5 * u + .5 * (abs(x - 14) / 12) + (bruit(x, y, z, 3) - .5) * .35
                v.p(x, y, z, ROUGES[4] if lum > .78 else ROUGES[3] if lum > .48 else ROUGES[2] if lum > .02 else ROUGES[1] if lum > -.35 else ROUGES[0])
                if bord < 2.2 and abs(x - 13.5) < 2: v.p(x, y, z, or_(x, y, z))
    return v.grain(.05, 502)
def estrade():  # le socle rond des merveilles : deux degres de velours, des moulures d'or
    v = V(46, 46, 11)
    for r, z0, z1 in ((22.5, 6, 10), (16.5, 1, 5)):
        v.cylindre(23, 23, z0, z1, r, lambda x, y, z: velours(x, y, z)); v.cylindre(23, 23, z0, z0, r, lambda x, y, z: or_(x, y, z) if math.hypot(x + .5 - 23, y + .5 - 23) > r - 2.2 else VIN1 if (x + y) % 4 == 0 or (x - y) % 4 == 0 else VIN)
        for x in range(46):
            for y in range(46):
                if r - 1.1 < math.hypot(x + .5 - 23, y + .5 - 23) <= r: v.p(x, y, z1, or_(x, y, z1))
    v.cylindre(23, 23, 0, 0, 7, or_); return v.grain(.05, 503)
def grand_trefle():  # le jardin : un buis taille en trefle, dans un bac d'acajou
    v = V(36, 56, 62); c = (18, 28)
    v.cylindre(*c, 53, 61, 11, lambda x, y, z: or_(x, y, z) if z in (53, 54, 61) else noyer(x, y, z), 9); v.cylindre(*c, 52, 52, 9.4, lambda x, y, z: (48, 30, 20) if (x + y) % 3 else (64, 40, 24))
    v.tube((18, 28, 52), (18, 28, 30), 2.6, noyer, 2.2); v.tube((18, 28, 40), (18, 17, 32), 1.6, noyer); v.tube((18, 28, 40), (18, 39, 32), 1.6, noyer)
    def feuillage(cx, cy, cz, a, b):
        for x in range(36):
            for y in range(56):
                for z in range(62):
                    d = math.sqrt(((x + .5 - cx) / a) ** 2 + ((y + .5 - cy) / b) ** 2 + ((z + .5 - cz) / b) ** 2) + (bruit(x, y, z, 2, 3) - .5) * .16
                    if d <= 1:
                        lum = 1.5 - .07 * (z - cz) - .05 * (y - cy) + (bruit(x, y, z, 2, 7) - .5) * 2.1; v.p(x, y, z, FEUILLE[max(0, min(3, int(round(lum))))])
    feuillage(18, 14.5, 31, 11.5, 13.2); feuillage(18, 41.5, 31, 11.5, 13.2); feuillage(18, 28, 14.5, 11.8, 13.6)
    return v.grain(.07, 504)
def grand_rubis():  # la joaillerie : un rubis taille en brillant ; chaque facette est un plan, sa teinte vient de sa pente
    L, H, c = 42, 34, 21.; v = V(L, L, H); plans = [((0., 0., -1.), 0.)]                  # la table, puis la couronne et la culasse : normale, distance au centre (c, c, 10)
    R, zc = 20.4, 10.
    for k in range(8):
        a = k * math.pi / 4 + .2
        for pente, rayon, d in ((.80, R, 0), (.50, R * .965, math.pi / 8)):               # la couronne : huit losanges, huit triangles
            n = (math.cos(a + d), math.sin(a + d), -pente * 1.25); plans.append((n, rayon))
        for pente, rayon, d in ((.86, R * 1.0, 0), (.62, R * .985, math.pi / 8)):         # la culasse
            n = (math.cos(a + d), math.sin(a + d), pente); plans.append((n, rayon))
    def teinte(i, x, y, z):                                                               # la table est claire et calme ; la couronne joue sur trois tons, la culasse s'enfonce dans le sombre
        if i == 0: return ROUGES[4] if (x + y) % 42 in range(14, 19) else ROUGES[3]
        n = plans[i][0]; m = math.hypot(n[0], n[1]); q = (.55 * n[0] - .75 * n[1]) / m + (.30 if i % 2 else -.30) * (1 if (i // 4) % 2 else -1)
        return (ROUGES[4] if q > .72 else ROUGES[3] if q > .05 else ROUGES[2]) if n[2] < 0 else (ROUGES[3] if q > .72 else ROUGES[2] if q > .05 else ROUGES[1] if q > -.62 else ROUGES[0])
    for x in range(L):
        for y in range(L):
            for z in range(H):
                q = (x + .5 - c, y + .5 - c, z + .5 - zc); e = [(-(z + .5), 0)]
                for i, (n, d) in enumerate(plans[1:], 1): e.append(((sum(n[j] * q[j] for j in range(3)) - d) / math.sqrt(sum(w * w for w in n)), i))
                e.sort(reverse=True)
                if e[0][0] > 0: continue
                bord = z == 0 and e[1][0] > -1.0                                          # un fil clair autour de la table et de la ceinture
                v.p(x, y, z, (244, 150, 132) if bord or (int(z) == int(zc) - 1 and e[0][0] > -1.1 and (x + y) % 3) else teinte(e[0][1], x, y, z))
    return v.grain(.04, 505)
def pieds(v, x0, x1, y0, y1, z0, z1):  # quatre pieds tournes, chausses d'or
    for x in (x0, x1):
        for y in (y0, y1): v.cylindre(x, y, z0, z1, 2.6, lambda a, b, z: or_(a, b, z) if z > z1 - 2 or z == z0 + 2 else noyer(a, b, z), 1.8)
def table_roulette():  # la grande table : son cylindre d'un cote, le tapis des mises de l'autre ; assez basse pour qu'on voie le jeu
    X, Y, Z = 34, 62, 16; v = V(X, Y, Z); pieds(v, 5, 29, 6, 56, 10, 15)
    f = coins(X, Y, 5)
    for x in range(X):
        for y in range(Y):
            if not f(x, y): continue
            i = min(x, X - 1 - x, y, Y - 1 - y); trou = math.hypot(x + .5 - 17, y + .5 - 16) < 14.2
            if i < 3: v.boite(x, y, 0, x, y, 9, lambda a, b, z: or_(a, b, z) if z in (2, 9) and i == 0 or z == 0 and i == 2 else noyer(a, b, z))
            elif trou: v.p(x, y, 8, BOIS2); v.p(x, y, 9, BOIS2)
            else:
                q = TAPIS1 if (x * 3 + y * 5) % 13 == 0 else TAPIS; a, b = x - 6, y - 33
                if 0 <= a <= 21 and 0 <= b <= 24:                                          # trois colonnes de numeros, une case sur deux rouge
                    q = (196, 168, 92) if a % 7 == 0 or b % 6 == 0 else ROUGE2 if (a // 7 + b // 6) % 2 == 0 and 2 <= a % 7 <= 5 and 2 <= b % 6 <= 4 else ENCRE if 2 <= a % 7 <= 5 and 2 <= b % 6 <= 4 else q
                if 13.9 < math.hypot(x + .5 - 17, y + .5 - 16) < 15.4: q = or_(x, y, 0)
                v.p(x, y, 1, q); v.p(x, y, 2, TAPIS2)
    for x, y, h, t in ((9, 40, 3, ROUGE), (23, 52, 4, (40, 74, 140)), (16, 46, 2, OR1)):     # des mises
        for k in range(h): v.cylindre(x + .5, y + .5, 1 - k - 0, 1 - k, 1.9, t if k % 2 == 0 else LIN)
    return v.grain(.05, 506)
def table_cartes():  # la table ovale : cinq cartes, deux piles de jetons
    X, Y, Z = 34, 62, 13; v = V(X, Y, Z)
    for x in range(X):
        for y in range(Y):
            u, w = (x + .5 - 17) / 16.8, (y + .5 - 31) / 30.8; r = (abs(u) ** 2.4 + abs(w) ** 2.4) ** (1 / 2.4)
            if r > 1: continue
            if r > .84: v.boite(x, y, 1, x, y, 5, lambda a, b, z: or_(a, b, z) if z == 4 and r > .95 else VIN1 if z == 1 and (a + b) % 4 == 0 else VIN if z < 4 else noyer(a, b, z))
            else: v.p(x, y, 2, (196, 168, 92) if .66 < r < .71 else TAPIS1 if (x * 3 + y * 5) % 13 == 0 else TAPIS); v.boite(x, y, 3, x, y, 5, TAPIS2)
    v.boite(11, 15, 6, 22, 46, 10, lambda a, b, z: BOIS1 if b % 8 == 7 else noyer(a, b, z)); v.boite(8, 12, 11, 25, 49, 12, lambda a, b, z: or_(a, b, z) if z == 11 else noyer(a, b, z))
    for k, c in enumerate("shdch"):                                                       # la main etalee devant le tapis
        y0 = 16 + 6 * k
        for a in range(7):
            for b in range(5): v.p(14 + a, y0 + b, 1, (ROUGE if c in "hd" else ENCRE) if (a, b) in ((2, 2), (3, 1), (3, 2), (3, 3), (4, 2)) else PAPIER if 0 < a < 6 and 0 < b < 4 else PLI)
    for x, y, h, t in ((9, 24, 4, ROUGE), (9, 29, 2, (38, 104, 62)), (26, 38, 5, (40, 74, 140)), (25, 33, 3, ENCRE)):
        for k in range(h): v.cylindre(x + .5, y + .5, 1 - k if k < 2 else 0, 1 if k < 2 else 0, 2.1, t)
    o = V(X, Y, Z + 4)                                                                     # de la place au-dessus pour les jetons
    for (x, y, z), q in v.d.items(): o.p(x, y, z + 4, q)
    for x, y, h, t in ((9, 24, 5, ROUGE), (9, 29, 3, (38, 104, 62)), (26, 38, 6, (40, 74, 140)), (25, 33, 4, ENCRE)):
        for k in range(h): o.cylindre(x + .5, y + .5, 5 - k, 5 - k, 2.1, t if k % 2 == 0 else LIN)
    return o.grain(.05, 507)
def lustre():  # le lustre : deux couronnes de bronze dore, des bougies, des larmes de rubis
    v = V(48, 48, 40); c = 24; cire = lambda a, b, z: (206, 190, 158) if (a + b + z) % 5 else (186, 168, 134)
    for z in range(0, 13): v.boite(23, 23, z, 24, 24, z, (122, 76, 26) if z % 3 == 2 else OR2)
    v.boule(c, c, 15, 3.4, 3.4, 3.4, bronze); v.cylindre(c, c, 18, 30, 1.6, bronze); v.boule(c, c, 32, 4, 4, 3.4, bronze); v.boule(c, c, 37, 1.7, 1.7, 2.4, ROUGES[2])
    def couronne(r, z, n, d):
        for x in range(48):
            for y in range(48):
                q = math.hypot(x + .5 - c, y + .5 - c)
                if r - 1.6 <= q <= r + .4: v.p(x, y, z, bronze(x, y, z)); v.p(x, y, z + 1, (122, 76, 26))
        for k in range(n):
            a = d + k * 2 * math.pi / n; x, y = c + r * math.cos(a), c + r * math.sin(a); v.tube((c, c, z + 4), (x, y, z + .5), .8, OR2 if k % 2 else (122, 76, 26))
            v.cylindre(x, y, z - 2, z - 1, 2.2, bronze); v.cylindre(x, y, z - 7, z - 3, 1.2, cire); v.boule(x, y, z - 9, 1.3, 1.3, 2.2, lambda a_, b_, z_: FEU1 if z_ > z - 10 else FEU)
            v.boite(x - .5, y - .5, z + 2, x - .5, y - .5, z + 4, ROUGES[2]); v.p(x - .5, y - .5, z + 5, ROUGES[3])
    couronne(20.5, 26, 10, .3); couronne(11, 17, 6, 0); return v
def applique():  # au mur : un losange d'acajou ourle d'or, un bras, une bougie
    X, Y, Z = 11, 11, 22; v = V(X, Y, Z); cire = lambda a, b, z: (222, 206, 172) if (a + b + z) % 5 else (196, 178, 142)
    for y in range(Y):
        for z in range(Z):
            q = abs(y + .5 - 5.5) / 5.2 + abs(z + .5 - 14) / 7.8
            if q <= 1: v.p(0, y, z, bronze(0, y, z)); v.p(1, y, z, OR if q > .72 else OR2 if q > .62 else (70, 32, 22) if (y + z) % 3 else (88, 42, 26))
    v.boule(2, 5.5, 14, 1.8, 1.8, 1.8, OR1); v.tube((2, 5.5, 14), (5, 5.5, 15.4), .9, OR2); v.tube((5, 5.5, 15.4), (7, 5.5, 12.5), .9, OR2)
    v.cylindre(7.5, 5.5, 11, 11, 3.1, OR); v.cylindre(7.5, 5.5, 12, 12, 2.1, OR2); v.cylindre(7.5, 5.5, 6, 10, 1.5, cire)
    v.boule(7.5, 5.5, 3.6, 1.6, 1.6, 2.9, lambda x, y, z: FEU1 if z > 3 else FEU if z > 1 else (240, 130, 40)); return v
def divan():  # le salon : un divan creme capitonne, bois dore, deux coussins rouges
    X, Y, Z = 20, 46, 22; v = V(X, Y, Z); pieds(v, 4, 16, 4, 42, 18, 21)
    satin = lambda x, y, z: (224, 206, 172) if (x + 2 * y + z) % 7 == 0 else (206, 186, 150) if bruit(x, y, z, 3) > .45 else (190, 168, 132)
    v.boite(2, 1, 13, 18, 44, 17, lambda x, y, z: bronze(x, y, z) if z in (13, 17) and (x == 18 or y in (1, 44)) else satin(x, y, z) if x < 18 else noyer(x, y, z))
    v.boite(5, 5, 10, 18, 40, 12, lambda x, y, z: (176, 152, 116) if y in (22, 23) or z == 12 else satin(x, y, z))
    for y in range(1, 45):
        haut = 1 + int(2.4 * (1 - math.cos((y - 22.5) / 22 * math.pi)) * .9)
        for z in range(haut, 14):
            for x in range(1, 5): v.p(x, y, z, bronze(x, y, z) if z <= haut + 1 else OR if x == 4 and (y - 4) % 8 == 0 and z in (7, 8) else (176, 152, 116) if x == 4 and ((y + z) % 8 == 0 or (y - z) % 8 == 0) else satin(x, y, z))
    for y0 in (1, 40):
        v.boite(2, y0, 7, 18, y0 + 4, 12, satin)
        for a in range(5): v.p(18, y0 + a, 6, bronze(18, a, 6)); v.p(18, y0 + a, 7, OR if 0 < a < 4 else OR2)
        v.boite(2, y0, 6, 18, y0 + 4, 6, bronze)
    for y0 in (7, 31):                                                                    # deux coussins, calles contre le dossier
        for a in range(8):
            for b in range(8):
                if (a in (0, 7)) and (b in (0, 7)): continue
                for x in range(5, 8): v.p(x + (b < 4), y0 + a, 3 + b, VIN1 if x == 7 and a == b else VIN if x == 7 else VIN2)
    return v.grain(.04, 508)
def ratelier():  # l'armurerie : trois lances au fer de pique, dans leur ratelier
    X, Y, Z = 12, 46, 50; v = V(X, Y, Z); v.boite(1, 1, 46, 10, 44, 49, noyer); v.boite(3, 2, 20, 6, 43, 22, noyer); v.boite(3, 2, 38, 6, 43, 40, noyer)
    for y in (1, 42): v.boite(3, y, 17, 6, y + 2, 46, noyer); v.boite(2, y, 15, 7, y + 2, 16, or_)
    for k, y0 in enumerate((11.5, 23, 34.5)):
        v.tube((8, y0, 14), (8, y0, 46), 1.1, lambda x, y, z: OR if z in (20, 21, 39) else (96, 24, 32) if z % 6 else (60, 14, 22))
        for y in range(Y):
            for z in range(0, 16):
                if signe("s", (y + .5 - y0) / 5.2, (7.6 - z - .5) / 7.6):
                    for x in (7, 8): v.p(x, y, z, ACIER1 if y + .5 < y0 and z < 11 else ACIER2 if y + .5 > y0 + 2 else ACIER)
    return v.grain(.06, 509)
def lanterne():  # le jardin : une lanterne de fer, du verre vert
    v = V(14, 14, 52); v.cylindre(7, 7, 49, 51, 5, lambda x, y, z: PIERRE[1] if (x + y) % 3 else PIERRE[2]); v.cylindre(7, 7, 20, 48, 1.3, lambda x, y, z: OR2 if z % 14 == 6 else PIERRE[0]); v.boite(3, 3, 18, 10, 10, 19, or_)
    for z in range(7, 18):
        for x in range(4, 10):
            for y in range(4, 10):
                coin = x in (4, 9) and y in (4, 9)
                if coin: v.p(x, y, z, OR2)
                elif x in (4, 9) or y in (4, 9): v.p(x, y, z, (196, 244, 150) if 9 < z < 15 and (x in (6, 7) or y in (6, 7)) else (104, 190, 92) if z % 5 else (70, 150, 74))
    for k, r in enumerate((1, 2, 3, 4, 5)): v.cylindre(7, 7, 2 + k, 2 + k, r, or_ if k == 4 else PIERRE[0])
    v.boite(6, 6, 0, 7, 7, 2, OR); return v.grain(.05, 510)
def coffre_fort():  # la chambre forte : une porte d'acier, son volant d'or
    X, Y, Z = 28, 32, 40; v = V(X, Y, Z); v.boite(1, 1, 2, 24, 30, 37, lambda x, y, z: ACIER2 if bruit(x, y, z, 4) > .4 else (70, 74, 94))
    for z in (0, 1, 38, 39): v.boite(0, 0, z, 25, 31, z, lambda a, b, c: or_(a, b, c) if a in (0, 25) or b in (0, 31) else ACIER if c == 0 and (a in (3, 22) or b in (3, 28)) else ACIER2)
    v.boite(25, 3, 4, 25, 28, 35, lambda x, y, z: ACIER1 if y == 3 or z == 4 else ACIER2 if y == 28 or z == 35 else ACIER)
    for y, z in ((5, 6), (26, 6), (5, 33), (26, 33), (5, 19), (26, 19)): v.boite(26, y, z, 26, y + 1, z + 1, OR1)
    for y in range(32):
        for z in range(40):
            r = math.hypot(y + .5 - 16, z + .5 - 20)
            if 6 < r <= 7.8: v.p(27, y, z, or_(27, y, z)); v.p(26, y, z, OR2)
            elif r <= 7 and (abs(y + .5 - 16) < 1 or abs(z + .5 - 20) < 1) or r < 2.4: v.p(26, y, z, OR); v.p(27, y, z, OR1 if r < 2.4 else OR2)
    return v.grain(.05, 511)
def montagne():  # un tas d'or plus haut que la ceinture, quelques joyaux, une couronne
    X, Y, Z = 60, 60, 30; v = V(X, Y, Z); r = random.Random(512)
    for x in range(X):
        for y in range(Y):
            a = math.atan2(y - 30, x - 30); q = math.hypot(x + .5 - 30, y + .5 - 30) / (27 + 2.4 * math.sin(3 * a + 1) + 1.6 * math.sin(5 * a)); h = 21 * (1 - q) ** .85 if q < 1 else 0
            if h > 0:
                for z in range(int(h + r.random() * 1.6) + 1): v.p(x, y, 29 - z, OR1 if r.random() < .20 else OR2 if r.random() < .34 else OR)
    haut = lambda x, y: min([z for z in range(Z) if (x, y, z) in v.d] or [29])
    for _ in range(110):                                                                 # des pieces posees de travers
        x, y = r.randint(6, 52), r.randint(6, 52); z = haut(x, y)
        if z < 28: v.boite(x, y, z - 1, x + 2, y + 1, z - 1, lambda a, b, c: OR1 if a == x else OR)
    for c, x, y in ((ROUGES[3], 18, 24), ((60, 140, 220), 40, 20), ((70, 180, 90), 30, 44), (ROUGES[3], 42, 38), ((60, 140, 220), 16, 38)):
        z = haut(x, y); v.boite(x, y, z - 2, x + 2, y + 2, z, c); v.boite(x, y, z - 2, x + 1, y, z - 2, melange(c, (255, 255, 255), .5))
    z = haut(30, 30) + 1                                                                  # au sommet, une couronne de roi : un bandeau, huit pointes, sa toque de velours
    for x in range(X):
        for y in range(Y):
            d = math.hypot(x + .5 - 30, y + .5 - 30); a = (math.atan2(y + .5 - 30, x + .5 - 30) + math.pi) / (2 * math.pi) * 8
            if d <= 6.4: v.boite(x, y, z - 4 - int(3.6 * math.sqrt(max(0, 1 - (d / 6.4) ** 2))), x, y, z, lambda p, q, s: VIN1 if (p + q + s) % 5 == 0 else VIN)
            elif d <= 7.9: v.boite(x, y, z - 4 - int(5.2 * max(0, 1 - 2.6 * abs(a % 1 - .5))), x, y, z, lambda p, q, s: ROUGES[3] if s in (z - 2, z - 1) and abs(a % 1 - .5) < .16 else OR1 if s == z or (p + 2 * q + s) % 7 == 0 else OR if s > z - 4 else OR1)
    v.boite(29, 29, z - 10, 30, 30, z - 8, OR1)
    return v.grain(.06, 513)
def vitrine():  # la joaillerie : un joyau sur son coussin, dans une cage d'or
    v = V(22, 22, 40); v.boite(1, 1, 22, 20, 20, 39, lambda x, y, z: or_(x, y, z) if z in (22, 23, 38, 39) else BOIS1 if (x in (1, 20) and y % 6 == 3) or (y in (1, 20) and x % 6 == 3) else noyer(x, y, z))
    v.boite(4, 4, 20, 17, 17, 21, lambda x, y, z: VIN1 if (x + y) % 4 == 0 else VIN)
    for x in (2, 19):
        for y in (2, 19): v.boite(x, y, 4, x, y, 21, OR)
    for k in range(2, 20):
        for a in (2, 19): v.p(k, a, 4, OR1 if k % 5 == 0 else OR); v.p(a, k, 4, OR1 if k % 5 == 0 else OR)
    for z in range(9, 20):                                                                # le joyau, sur sa pointe
        r = 4.6 if z == 9 else 5.6 if z < 12 else 5.6 * (20 - z) / 8.5
        for x in range(5, 17):
            for y in range(5, 17):
                a, b = abs(x + .5 - 11), abs(y + .5 - 11); q = max(a, b, (a + b) * .72)
                if q <= r: v.p(x, y, z, ROUGES[4] if z == 9 else ROUGES[3] if (x + .5 > 11) == (y + .5 > 11) else ROUGES[2] if z < 14 else ROUGES[1])
    return v.grain(.05, 514)
def roue():  # la roue de la fortune : huit quartiers, une couleur dans chacun, un moyeu d'or, des chevilles
    N = 56; v = V(4, N, N); IVOIRE = (206, 188, 150); SIGNES = "hcsdhcsd"; T = {"h": ROUGES[2], "c": IVOIRE, "s": ENCRE, "d": IVOIRE}
    for y in range(N):
        for z in range(N):
            a, b = y + .5 - 28, z + .5 - 28; r = math.hypot(a, b); an = (math.atan2(b, a) + math.pi) / (2 * math.pi) * 8; k = int(an) % 8
            if r > 27.6: continue
            q = or_(0, y, z) if r > 25 or r < 5 else OR2 if r > 24 or r < 6 or min(an % 1, 1 - an % 1) * 2 * math.pi / 8 * r < .6 else melange(T[SIGNES[k]], (255, 255, 255) if SIGNES[k] in "hs" else (96, 70, 44), .12 if bruit(0, y, z, 2) > .6 else 0)
            for x in ((0, 1, 2, 3) if r > 25 or r < 4 else (1, 2)): v.p(x, y, z, q)
    for k, c in enumerate(SIGNES):
        an = (k + .5) / 8 * 2 * math.pi - math.pi; y0, z0 = 28 + 16 * math.cos(an), 28 + 16 * math.sin(an); d = OR1 if c in "hs" else ROUGES[2] if c == "d" else ENCRE
        for y in range(N):
            for z in range(N):
                u, w = y + .5 - y0, z + .5 - z0; e, f = -u * math.sin(an) + w * math.cos(an), u * math.cos(an) + w * math.sin(an)
                if signe(c, e / 5.4, f / 6.2): v.p(2, y, z, d); v.p(1, y, z, d)
        for j in (0, .5):
            bn = an + j * 2 * math.pi / 8; yy, zz = 28 + 26.2 * math.cos(bn) - .5, 28 + 26.2 * math.sin(bn) - .5; v.boite(3, yy, zz, 3, yy, zz, OR1)
    return v.grain(.04, 515)
def pied_roue():  # son pied : deux montants d'acajou, une aiguille d'or
    X, Y, Z = 20, 60, 66; v = V(X, Y, Z); v.boite(2, 8, 61, 17, 51, 65, lambda x, y, z: or_(x, y, z) if z == 61 and (x in (2, 3, 16, 17) or y in (8, 9, 50, 51)) or z == 65 else VIN if z == 61 else noyer(x, y, z))
    for s in (-1, 1): v.tube((5, 30 + s * 17, 61), (5, 30, 32), 2.3, noyer)
    v.tube((5, 30, 62), (5, 30, 4), 2.2, noyer); v.boule(6, 30, 32, 3, 4, 4, or_); v.boite(3, 26, 0, 7, 33, 3, or_)
    for k in range(6): v.boite(11, 27 + k * .6, 2 + k, 12, 32 - k * .6, 2 + k, ROUGES[3] if k < 5 else OR1)
    v.boite(5, 28, 1, 12, 31, 2, or_); return v.grain(.05, 516)
NOMS = "geante_s geante_h geante_c geante_d grand_pique grand_coeur estrade grand_trefle grand_rubis table_roulette table_cartes lustre applique divan ratelier lanterne coffre_fort montagne vitrine roue pied_roue".split()
def tout():
    M = {"geante_" + c: geante(c, t, 480 + k) for k, (c, t) in enumerate((("s", DOS_BLEU), ("h", DOS_ROUGE), ("c", DOS_BLEU), ("d", DOS_ROUGE)))}
    for n in NOMS[4:]: M[n] = globals()[n]()
    return M
if __name__ == "__main__":
    M = tout()
    for n in NOMS: M[n].ecrit(f"{ICI}/models/mod/cs_{n}.vox")
    print(", ".join(f"{n} {M[n].s}" for n in NOMS))
    if PLANCHE: print(planche([vue(M[n], 3) for n in NOMS], PLANCHE, 1560))
