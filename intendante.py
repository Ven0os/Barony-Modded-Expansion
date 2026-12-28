"""La personne du depart qui propose le mode Endless : une intendante des annees 1500. Pourpoint noir a basques, fraise, manches a creves,
jupe ouverte sur un panneau clair, cles a la ceinture, linge sur le bras, longs cheveux roux sous un attifet noir et or.
Et le sept qui se tient entre les dents. A la densite des modeles du jeu.   usage : python intendante.py <jeu avec le mod> [planche.png]"""
import math, os, random, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from voxel import V, lire, vue, planche
JEU = sys.argv[1]; PLANCHE = sys.argv[2] if len(sys.argv) > 2 else None
# le jeu eclaircit beaucoup les modeles : des tons plus sourds que sur les images
OR, OR1, OR2 = (178, 122, 34), (222, 172, 72), (112, 70, 22)
NOIR, NOIR1, NOIR2 = (22, 20, 34), (36, 34, 56), (12, 11, 20)
LIN, LIN1, LIN2 = (176, 166, 148), (142, 132, 118), (108, 100, 94)
PEAU, PEAU1, PEAU2 = (186, 128, 94), (160, 104, 76), (188, 104, 84)
ROUX, ROUX1, ROUX2, ROUX3 = (104, 38, 16), (134, 56, 24), (76, 26, 13), (52, 18, 12)
VIN, VIN1 = (100, 18, 30), (66, 12, 24); FER = (112, 114, 128)
def meche(y, z, k=0):  # des meches qui ondulent en descendant
    q = (y + int(round(1.2 * math.sin((z + k) * .55)))) % 4
    return ROUX1 if q == 0 else ROUX2 if q == 2 else ROUX
def tete():  # boite 12 x 11 x 27 : le visage en haut, la chevelure tombe dans le dos
    v = V(12, 11, 27); g = lambda x, y, z: PEAU1 if x < 9 and (y + z) % 5 == 0 else PEAU
    for x in range(3, 10):                                              # le crane, de la taille des tetes du jeu
        for y in range(2, 9):
            for z in range(3, 11):
                a, b, c = (x - 6) / 3.6, (y - 5) / 3.6, (z - 6.4) / 4.6
                if abs(a) ** 3.4 + abs(b) ** 3.4 + abs(c) ** 3.4 <= 1.02: v.p(x, y, z, g(x, y, z))
    for y in (4, 5, 6): v.p(9, y, 10, PEAU1 if y != 5 else PEAU)          # menton fin
    for y in (3, 7):
        v.p(9, y, 6, (30, 92, 66)); v.p(9, y, 5, ROUX3); v.p(9, y, 8, PEAU2)
    for y in (2, 8): v.p(9, y, 6, (206, 200, 190)); 
    v.p(10, 5, 7, PEAU); v.p(9, 5, 8, PEAU1)
    for y in (4, 5, 6): v.p(9, y, 9, (146, 34, 36) if y == 5 else (150, 74, 60))
    for x in range(2, 10):                                              # la chevelure : raie au milieu, elle encadre le visage
        for y in range(1, 10):
            for z in range(2, 11):
                a, b, c = (x - 5.4) / 4.3, (y - 5) / 4.4, (z - 6.6) / 5.0
                dehors = abs(a) ** 2.8 + abs(b) ** 2.8 + abs(c) ** 2.8
                if dehors > 1.06 or (x, y, z) in v.d and x > 8: continue
                visage = x >= 8 and 2 <= y <= 8 and z >= 5
                if z <= 3 or x <= 4 or (abs(y - 5) >= 4 and x <= 8) or (x <= 8 and z == 4): 
                    if not visage: v.p(x, y, z, ROUX2 if y == 5 and z <= 3 else meche(y, z))
    for y, z in ((2, 4), (3, 4), (7, 4), (8, 4), (2, 5), (8, 5), (4, 3), (5, 3), (6, 3)): v.p(9, y, z, ROUX if (y + z) % 2 else ROUX1)
    for z in range(5, 27):                                              # la nappe dans le dos, jusqu'aux reins
        t = (z - 5) / 21; demi = 4.2 + .7 * math.sin(t * 3.0) - 3.2 * max(0, t - .62) ** 1.0 / .38
        vague = .8 * math.sin(z * .5)
        for y in range(11):
            if abs(y - 5 - .35 * vague) > demi: continue
            fond = 1.4 + .5 * math.cos((y - 5) * .5) + .5 * vague * (t > .2)
            for x in range(int(round(fond)) - 1, int(round(fond)) + (2 if t < .7 else 1)): v.p(max(0, x), y, z, meche(y, z, 1) if x <= fond else ROUX3)
    for cote, y0 in ((-1, 1), (1, 9)):                                  # deux longues meches devant les epaules
        for z in range(7, 20):
            x = 7 + (1 if z > 11 else 0) + (1 if 13 < z < 18 else 0); y = y0 - (cote if z > 12 else 0) * 0
            v.p(x, y, z, meche(y, z, 2)); 
            if z < 18: v.p(x - 1, y, z, ROUX2 if z % 3 else ROUX)
            if 9 < z < 17: v.p(x, y - cote, z, meche(y - cote, z, 3)) if (x, y - cote, z) not in v.d and z > 11 else None
    for y in range(1, 10):                                              # l'attifet : croissant de velours noir, lisere d'or et perles
        h = 1 + round(.11 * (y - 5) ** 2)
        for x in (5, 6): v.p(x, y, h, NOIR1 if x == 6 and y < 5 else NOIR)
        v.p(7, y, h, OR1 if y % 2 else OR); v.p(4, y, h + 1, NOIR2); v.p(6, y, h + 1, NOIR); v.p(7, y, h + 1, OR2)
    for y in (0, 10):
        for z in (4, 5, 6): v.p(6, y, z, OR if z == 6 else NOIR); v.p(7, y, z, OR2 if z == 6 else OR)
    return v.grain(.045, 7, garde=((30, 92, 66), (206, 200, 190), (146, 34, 36), (150, 74, 60)))
def corps():  # boite 22 x 17 x 26, le milieu a (10.5, 8.5)
    v = V(22, 17, 26); cx, cy = 10.5, 8.5
    def velours(x, y, z): return NOIR1 if (x * 3 + y * 2 + z) % 9 == 0 else NOIR2 if (y * 2 + z) % 7 == 0 else NOIR
    for z in range(13, 26):                                             # la jupe en cloche, a gros plis
        t = (z - 13) / 12; rx, ry = 3.1 + 2.7 * t ** .7, 3.7 + 3.4 * t ** .7
        for x in range(22):
            for y in range(17):
                a, b = (x + .5 - cx) / rx, (y + .5 - cy) / ry; d = a * a + b * b; an = math.atan2(b, a)
                pli = math.cos(an * 11)
                if d > 1 + .07 * pli: continue
                c = NOIR1 if pli > .55 and d > .6 else NOIR2 if pli < -.55 and d > .6 else NOIR
                ouvre = 1.1 + 1.6 * t                                                  # le devant s'ouvre sur un panneau de lin broche
                if x + .5 > cx and abs(y - 8) <= ouvre and d > .45:
                    c = LIN if (y + z) % 4 else LIN1
                    if (abs(y - 8) + z) % 5 == 0 and abs(y - 8) < ouvre - 1: c = OR
                    if abs(y - 8) > ouvre - 1: c = OR if z % 3 else OR1
                if z >= 24: c = OR if z == 24 else OR2
                v.p(x, y, z, c)
    for z in range(5, 14):                                              # le corsage, pince a la taille
        t = (z - 5) / 8; rx = 2.7 + .5 * math.exp(-((z - 7.5) / 1.6) ** 2) - .5 * t; ry = 4.1 - 1.2 * t ** .8
        for x in range(22):
            for y in range(17):
                a, b = (x + .5 - cx) / rx, (y + .5 - cy) / ry
                if abs(a) ** 2.4 + abs(b) ** 2.4 > 1: continue
                c = velours(x, y, z); avant = a > .45
                if avant and abs(y - 8) == 2 - (z > 9): c = OR2 if z % 2 else OR            # deux galons qui descendent en pointe
                if avant and y == 8: c = OR1 if z % 2 == 0 else NOIR2                       # les boutons
                v.p(x, y, z, c)
    for y in range(5, 12):                                              # les basques du pourpoint et la ceinture d'or
        for x in range(7, 14):
            a, b = (x + .5 - cx) / 3.3, (y + .5 - cy) / 3.8
            if a * a + b * b <= 1.02:
                v.p(x, y, 13, OR if (x + y) % 3 else OR1); v.p(x, y, 14, NOIR1 if (x + y) % 2 else NOIR)
    for z in range(13, 18): v.p(14 + (z > 15), 11, z, OR2 if z % 2 else OR)      # la chaine, puis le trousseau
    for y, z, c in ((10, 18, FER), (11, 18, OR1), (12, 18, FER), (10, 19, FER), (10, 20, FER), (11, 19, OR), (11, 20, OR), (11, 21, OR), (12, 19, FER), (12, 21, OR2)): v.p(16, y, z, c)
    for x in range(22):                                                 # la fraise, tuyautee
        for y in range(17):
            r = math.hypot(x + .5 - 10.4, y + .5 - 8.5); an = math.atan2(y + .5 - 8.5, x + .5 - 10.4); w = math.cos(an * 9)
            if r < 4.6 + .25 * w:
                v.p(x, y, 4, LIN if w > -.2 else LIN1)
                if r < 3.9: v.p(x, y, 5, LIN1 if w > 0 else LIN2)
            if r < 2.0: v.p(x, y, 3, PEAU1)
    def manche(x, y, z): return LIN if (x + 2 * y) % 5 == 0 else velours(x, y, z)      # les creves laissent voir la chemise
    # le bras droit s'avance, la paume ouverte sous l'ouroboros
    v.boule(10.5, 13.0, 7.2, 2.3, 2.1, 2.5, manche); v.tube((10.8, 13.6, 8.6), (12.2, 14.2, 10.2), 1.35, velours)
    v.tube((12.2, 14.2, 10.2), (16.6, 14.2, 8.8), 1.25, velours, 1.15)
    for y in range(12, 17):
        for z in range(7, 11):
            if math.hypot(y + .5 - 14.3, z + .5 - 8.9) < 1.9: v.p(17, y, z, LIN if (y + z) % 2 else LIN1)
    v.boite(18, 13, 8, 20, 15, 8, lambda x, y, z: PEAU if (x + y) % 3 else PEAU1); v.p(18, 12, 7, PEAU); v.p(21, 14, 8, PEAU1); v.p(19, 14, 9, PEAU1)
    # le bras gauche replie devant elle, un linge plie dessus
    v.boule(10.5, 4.0, 7.2, 2.3, 2.1, 2.5, manche); v.tube((10.6, 3.4, 8.6), (11.0, 2.9, 11.4), 1.35, velours)
    v.tube((11.0, 2.9, 11.4), (15.0, 5.2, 11.2), 1.25, velours)
    for y in range(4, 8):
        for z in range(10, 13): v.p(15, y, z, LIN if (y + z) % 2 else LIN1)
    v.boite(16, 5, 10, 16, 7, 11, PEAU); v.p(16, 7, 12, PEAU1); v.p(17, 6, 11, PEAU1)
    for x in range(12, 15):
        for z in range(9, 18):
            y = 2 + (x - 12) // 2
            if z == 9: v.p(x, y + 1, z, LIN); v.p(x, y + 2, z, LIN1); v.p(x, y, z, LIN)
            else:
                v.p(x, y - (z > 11) * 0, z, VIN if z == 15 else OR if z == 16 else LIN1 if x == 13 and z % 2 else LIN)
    return v.grain(.045, 5, garde=(OR1,))
def sept():  # un petit sept rouge tenu par un bout entre les dents, plus court que la rose du jeu (z : vers la joue, y : la hauteur)
    v = V(3, 4, 11)
    for z in range(5, 9):
        for y in (1, 2, 3): v.p(1, y, z, (226, 214, 186) if z < 8 and y < 3 else (198, 178, 142))
    for y, z in ((1, 6), (1, 7), (2, 7), (3, 6)): v.p(1, y, z, (180, 26, 34))
    return v
M = {"en_corps": corps(), "en_tete": tete(), "cs_dents": sept()}
for n, v in M.items(): v.ecrit(f"{JEU}/models/mod/{n}.vox"); print(n, v.s, len(v.d))
liste = f"{JEU}/models/models.txt"; t = open(liste, "rb").read().decode()
if "mod/cs_dents.vox" not in t: open(liste, "wb").write((t + "\nmodels/mod/cs_dents.vox").encode())
if PLANCHE:
    e = V(24, 19, 36); e.pose(M["en_corps"], 1, 1, 9); e.pose(M["en_tete"], 5, 4, 2)  # comme dans le jeu
    print(planche([vue(e, 14), vue(e, 14, True), vue(M["en_tete"], 14), vue(M["cs_dents"], 14)], PLANCHE, 1900))
