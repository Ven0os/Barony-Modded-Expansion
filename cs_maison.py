"""Modeles 3D de la House of Cards : soldats-cartes, croupier geant, table, portes et decor.
usage : python cs_maison.py <dossier du jeu avec le mod complet> [planche.png]"""
import math, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); 
import cartes as C
import cs_modeles as K
from cs_modeles import PAPIER, PLI, BORD, ROUGE, ROUGE2, ENCRE, ENCRE2, OR, OR1, OR2, VIN, VIN1, VIN2, LIN, LIN1, NUIT, NUIT1, TON, motif
from voxel import V, lire, vue, planche, melange
JEU = sys.argv[1]; PLANCHE = sys.argv[2] if len(sys.argv) > 2 else None
M = {}
ACIER, ACIER1, ACIER2 = (142, 148, 166), (206, 212, 222), (84, 88, 108); TAPIS, TAPIS1, TAPIS2 = (26, 92, 58), (38, 116, 72), (16, 62, 42); BOIS, BOIS1, BOIS2 = (86, 48, 28), (120, 72, 40), (54, 28, 18)
OS, OS1, OS2 = (204, 190, 158), (228, 216, 184), (150, 128, 100); BRAISE, BRAISE1 = (240, 120, 24), (255, 216, 96); VISIERE, VISIERE1, VISIERE2 = (34, 128, 66), (72, 176, 96), (18, 82, 46); VIDE, VIDE1, VIDE2 = (26, 12, 46), (58, 26, 92), (118, 62, 168)
def signe(c, u, v):  # la couleur dans un carre de -1 a 1, v vers le haut
    if c == "d": return abs(u) / .78 + abs(v) <= 1
    if c == "h": return (abs(u) - .47) ** 2 + (v - .42) ** 2 <= .27 or (v <= .5 and abs(u) <= .92 * (v + 1) / 1.28 and v >= -1)
    if c == "s": return signe("h", u, -(v - .14) * 1.08) or (-1 <= v < -.2 and abs(u) <= .10 + .5 * max(0, -v - .55))
    return u * u + (v - .5) ** 2 <= .21 or (abs(u) - .5) ** 2 + (v + .16) ** 2 <= .21 or u * u + (v - .06) ** 2 <= .08 or (-1 <= v < 0 and abs(u) <= .10 + .5 * max(0, -v - .55))
def tons(c): return (ENCRE, NUIT1, ENCRE2) if c in "sc" else (ROUGE, (222, 62, 58), ROUGE2)
def ombre(c, k): return tuple(q * k for q in c)
# ------------------------------------------------------------ les soldats
T, CX, CY, SOL = (52, 34, 44), 22, 17, 39
def arme(c):  # (le long du manche, en travers, en epaisseur, teinte) ; le manche monte de 0
    L = []
    if c == "s":  # vouge a lame de pique
        for u in range(0, 21): L += [(u, 0, 0, BOIS1 if u % 4 else OR2), (u, 1, 0, BOIS)]
        for u in range(20, 32):
            for w in range(-5, 7):
                a, b = (w - .5) / 5.4, (u - 25.6) / 5.8
                if signe("s", a, b): bord = not signe("s", a * 1.22, b * 1.14 if b > 0 else b); L += [(u, w, e, ACIER1 if bord else ACIER if (u + w) % 3 else ACIER2) for e in ((0,) if bord else (0, 1))]
        L += [(20, w, e, OR) for w in (-1, 0, 1, 2) for e in (0, 1)]
    elif c == "h":  # masse a coeur d'email
        for u in range(0, 15): L += [(u, 0, 0, OR if u % 5 == 0 else BOIS1), (u, 1, 0, BOIS)]
        for u in range(14, 25):
            for w in range(-5, 7):
                a, b = (w - .5) / 5.6, (u - 19.4) / 5.4
                if signe("h", a, b): bord = not signe("h", a * 1.25, b * 1.2); L += [(u, w, e, OR if bord else (222, 62, 58) if w < 0 and u > 19 else ROUGE if (u + w) % 4 else ROUGE2) for e in ((0, 1) if bord else (-1, 0, 1, 2))]
    elif c == "c":  # gourdin a trefle
        for u in range(0, 16): L += [(u, w, e, (BOIS1 if w == 0 else BOIS) if u > 3 else VIN2) for w in (0, 1) for e in (0, 1)]
        for a0, b0 in ((18, -3), (18, 4), (23, .5)):
            for u in range(12, 30):
                for w in range(-8, 9):
                    for e in range(-3, 5):
                        q = (u - a0) ** 2 + (w - b0) ** 2 + (e - .5) ** 2
                        if q <= 10.6: L.append((u, w, e, NUIT1 if w < b0 and u > a0 and q > 6 else ACIER2 if q > 9.4 and (u + w + e) % 4 == 0 else NUIT))
        L += [(16, w, e, OR) for w in (-1, 0, 1, 2) for e in (-1, 0, 1, 2)]
    else:  # lance a pointe de rubis
        for u in range(0, 23): L += [(u, 0, 0, OR2 if u % 6 == 0 else BOIS1), (u, 1, 0, BOIS)]
        for u in range(22, 33):
            for w in range(-3, 5):
                for e in range(-2, 4):
                    q = abs(w - .5) / 3.6 + abs(u - 27) / 5.6 + abs(e - .5) / 2.6
                    if q <= 1: L.append((u, w, e, (232, 84, 74) if w - e < -1 else ROUGE2 if w - e > 2 else ROUGE))
        L += [(22, w, e, OR) for w in (-1, 0, 1, 2) for e in (-1, 0, 1, 2)]
    return L
def soldat(c, pose):
    v = V(*T); a, clair, sombre = tons(c); g = {"repos": 0, "pas1": 3, "pas2": -3, "attaque": 3, "mort": 0}[pose]; pench = {"attaque": .16, "pas1": .05, "pas2": .05}.get(pose, 0); saut = 1 if pose in ("pas1", "pas2") else 0
    bas = SOL - 8 - saut; haut = bas - 17
    axe = lambda z: CX + round((bas - z) * pench)
    for s, d in ((1, g), (-1, -g)):                                                      # jambes : chausses rayees, poulaines
        y = CY + (2 if s > 0 else -4)
        for z in range(bas, SOL):
            x = CX - 1 + round(d * (z - bas) / 7); v.boite(x, y, z, x + 1, y + 1, z, clair if (z - bas) % 4 < 2 else PAPIER)
        x = CX - 1 + d; v.boite(x - 1, y, SOL - 2, x + 3, y + 1, SOL - 1, sombre); v.p(x + 4, y, SOL - 2, sombre); v.p(x + 4, y + 1, SOL - 2, sombre); v.p(x + 4, y, SOL - 3, OR); v.p(x + 4, y + 1, SOL - 3, OR)
    for y in range(CY - 7, CY + 7):                                                      # le corps : une carte de quatorze sur dix-huit
        for z in range(haut, bas + 1):
            i, j = y - CY + .5, z - haut
            if abs(i) > 6 and j in (0, 17): continue
            x = axe(z); lisere = abs(i) > 6 or j in (0, 17)
            v.p(x - 1, y, z, PLI if lisere else OR if abs(i) > 5 or j in (1, 16) else VIN1 if (y + z) % 3 == 0 else VIN)
            v.p(x, y, z, PLI); f = PLI if lisere else PAPIER
            if not lisere:
                u, w = i / 4.9, (10.5 - j) / 5.2
                if signe(c, u, w): f = clair if u < 0 and w > .2 else a
                elif j in (2, 3) and i in (-5.5, -4.5) and (i, j) != (-5.5, 3) or j in (14, 15) and i in (5.5, 4.5): f = a
            v.p(x + 1, y, z, f)
    x = axe(haut); hz = haut - 6                                                         # la tete : capuchon de couleur, visage dans l'ombre
    v.boule(x + .5, CY, hz + 4.2, 4.2, 4.3, 4.6, lambda *k: a if (sum(k)) % 5 else clair)
    v.boite(x + 3, CY - 3, hz + 2, x + 4, CY + 2, hz + 7, lambda i, j, k: OS if k > hz + 4 else OS2)
    for y in (CY - 4, CY + 3): v.boite(x + 1, y, hz + 2, x + 3, y, hz + 8, a)
    v.boite(x + 2, CY - 4, hz + 1, x + 4, CY + 3, hz + 1, OR); v.boite(x + 4, CY - 3, hz + 3, x + 4, CY + 2, hz + 4, ENCRE2)
    for y in (CY - 2, CY + 1): v.p(x + 4, y, hz + 4, BRAISE1); 
    for i, q in enumerate(((0, 0), (-1, 0), (0, -1), (-1, -1))): v.p(x, CY + q[0], hz - 1 + q[1], OR1 if q[1] else OR)
    lx = axe(haut + 5)
    def bras(cote, main, coude):                                                         # une manche rayee et un gant blanc
        y0 = CY + (7 if cote > 0 else -8); ep = (lx, y0 + .5, haut + 4.5); v.tube(ep, coude, 1.5, lambda i, j, k: clair if (i + k) % 4 < 2 else PAPIER); v.tube(coude, main, 1.4, lambda i, j, k: clair if (i + k) % 4 < 2 else PAPIER); v.boule(*main, 2.1, 1.9, 2.1, lambda i, j, k: LIN if (i + j + k) % 5 else LIN1)
    A = arme(c); yd = CY + 9
    if pose == "attaque":
        m = (lx + 9, yd + .5, haut + 4.5); bras(1, m, (lx + 4, yd, haut + 7)); bras(-1, (lx + 7, CY - 7.5, haut + 8), (lx + 3, CY - 8, haut + 9))
        for u, w, e, q in A:                                                             # la lame plonge a 50 degres : a plat, elle traversait la camera du joueur vise
            for k in (0, .5):
                d = u - 7 + k; v.p(round(m[0] + d * .64 - w * .77), yd + e, round(m[2] + d * .77 - w * .64), q)
    else:
        q0 = -g * .5; m = (lx + 5 + q0, yd + .5, haut + 11.5); bras(1, m, (lx + 1 + q0 / 2, yd, haut + 9)); bras(-1, (lx + 2 - q0, CY - 8.5, haut + 13), (lx - q0 / 2, CY - 8.5, haut + 9))
        cale = {"s": 9, "h": 5, "c": 5, "d": 10}[c]
        for u, w, e, q in A: v.p(m[0] - .5 - w, yd + e, m[2] + cale - u, q)
    if pose == "mort":  # la carte tombe a plat
        o = V(*T)
        for (x, y, z), q in v.d.items(): o.p(CX + (z - 24), y, SOL - 2 + (x - CX), q)
        v = o
    return v.grain(.07, ord(c))
# ------------------------------------------------------------ le croupier
def buste():
    v = V(44, 66, 46); cx, cy = 20, 33
    for z in range(8, 46):                                                               # torse : epaules larges, taille prise
        t = (z - 8) / 37; ry = 21.5 * min(1, .62 + 2.6 * t) if t < .15 else 21.5 - 8.5 * min(1, (t - .15) / .6); rx = 7.5 + 3.2 * math.sin(min(1, t * 1.5 + .15) * math.pi * .8)
        for x in range(4, 40):
            for y in range(6, 60):
                d, e = (x + .5 - cx) / rx, (y + .5 - cy) / ry
                if abs(d) ** 2.4 + abs(e) ** 2.6 > 1: continue
                c = abs(y + .5 - cy); h = z - 8; devant = x + .5 > cx
                if c > 15.5: q = LIN if (x + z) % 5 else LIN1
                elif devant and c + h * .42 < 11: q = LIN if (h % 4 or c > 8) else LIN1                    # plastron plisse
                elif devant and c + h * .42 < 14: q = NUIT1 if (z + y) % 4 else NUIT                      # revers de satin noir
                elif devant: q = VIN1 if (y % 5 == 0) else VIN
                else: q = NUIT if c < 2 else VIN2 if (y % 5 == 0) else VIN                               # dos
                v.p(x, y, z, q)
    front = {}
    for (x, y, z) in v.d: front[y, z] = max(x, front.get((y, z), -1))
    for z in (34, 38, 42):                                                               # boutons d'or
        for y in (32, 33):
            for k in (0, 1): v.p(front.get((y, z + k), 28) + 1, y, z + k, OR1 if k == 0 and y == 32 else OR)
    for i in range(17):                                                                  # chaine de montre
        y = 34 + i; z = 38 + round(3.2 * math.sin(i / 16 * math.pi)); 
        if (y, z) in front: v.p(front[y, z] + 1, y, z, OR if i % 2 else OR1)
    for c, y0, z0 in (("s", 16, 20), ("h", 16, 29), ("d", 46, 20), ("c", 46, 29)):       # quatre broches, une par couleur
        for i in range(6):
            for j in range(6):
                if signe(c, (i - 2.5) / 3, (2.5 - j) / 3) and (y0 + i, z0 + j) in front: v.p(front[y0 + i, z0 + j] + 1, y0 + i, z0 + j, ROUGE if c in "hd" else ENCRE2)
    for s in (-1, 1):                                                                    # bras : chemise, elastique noir, manchette qui flotte
        a, b = (19, cy + s * 20, 16), (23, cy + s * 27, 34); v.tube(a, b, 6.6, lambda x, y, z: LIN if (x + 2 * z + y) % 6 else ombre(LIN, .88), 5.4)
        m = tuple(a[k] + (b[k] - a[k]) * .55 for k in range(3)); n = tuple(a[k] + (b[k] - a[k]) * .68 for k in range(3)); v.tube(m, n, 6.7, lambda x, y, z: OR if (x + y + z) % 9 == 0 else NUIT)
    v.cylindre(cx + 1, cy, 3, 9, 7, lambda x, y, z: LIN if z > 3 else LIN1)               # col casse
    for y in range(cy - 8, cy + 8):                                                      # noeud papillon
        c = abs(y + .5 - cy)
        for z in range(5, 15):
            if abs(z - 9.5) <= (1.6 if c < 2 else 1.2 + c * .46): v.boite(cx + 8, y, z, cx + 10 + (c < 2), y, z, OR if c < 1.5 and z in (8, 11) else NUIT1 if z < 8 or c < 2 else NUIT)
    return v.grain(.06, 21)
def tete(humeur):
    v = V(40, 34, 38); cx, cy, cz = 14, 17, 21
    v.boule(cx, cy, cz, 10, 9.4, 12, lambda x, y, z: OS if (x + y * 2 + z) % 7 else OS1)
    v.boule(cx + 1, cy, cz + 8, 8.4, 7, 6.4, lambda x, y, z: OS if (x + y + z) % 6 else OS2)      # machoire
    v.boule(cx - 2, cy, cz - 3, 10.2, 10, 11.4, lambda x, y, z: NUIT if (y + z) % 4 else NUIT1, lambda x, y, z: x < cx + 4 and z < cz + 4 or z < cz - 5)   # cheveux gomines
    for s in (-1, 1):                                                                    # favoris et oreilles
        y = cy + (9 if s > 0 else -10); v.boite(cx - 1, y, cz - 1, cx + 1, y, cz + 3, OS2); v.boite(cx + 3, cy + (8 if s > 0 else -9), cz - 3, cx + 4, cy + (8 if s > 0 else -9), cz + 6, NUIT)
    front = {}
    for (x, y, z) in v.d: front[y, z] = max(x, front.get((y, z), -1))
    f = lambda y, z, q, a=0: v.p(front.get((y, z), cx + 8) + a, y, z, q)
    for y in range(cy - 8, cy + 8):                                                      # l'ombre de la visiere, ou brulent deux yeux
        for z in range(cz - 6, cz + 1):
            if (y, z) in front: f(y, z, ENCRE2 if z < cz - 1 else ombre(OS2, .55))
    feu, coeur = ((214, 40, 30), (255, 150, 60)) if humeur == "or" else (BRAISE, BRAISE1)
    for s in (-1, 1):
        for i in range(4):
            for j in range(3):
                y = cy + (2 + i if s > 0 else -3 - i); z = cz - 4 + j
                if humeur == "mal":
                    if (i + j) % 2 == 0 or i in (0, 3) and j == 1: f(y, z, feu if j != 1 else coeur)
                elif humeur == "rire":
                    if j == 1 and i in (0, 3) or j == 0 and i in (1, 2) or j == 1 and i in (1, 2): f(y, z, coeur if j == 0 else feu)
                elif not (i == 0 and j == 0) and not (i == 3 and j == 2): f(y, z, coeur if i in (1, 2) and j == 1 else feu, 0)
    v.boule(cx + 10.5, cy, cz + 1.5, 2.6, 1.9, 3, lambda x, y, z: OS1 if z < cz + 2 else OS)       # nez
    grand = humeur == "rire"; z0 = cz + 6
    for y in range(cy - 7, cy + 7):                                                      # le sourire, dents serrees
        c = abs(y + .5 - cy); h0 = z0 - round((c / 7) ** 2 * 3); h1 = z0 + (6 if grand else 2) - round((c / 7) ** 2 * (6 if grand else 4))
        for z in range(h0, h1 + 1): f(y, z, ENCRE2 if c > 5.5 else ROUGE2 if grand and h0 + 2 <= z <= h1 - 1 else (236, 228, 204) if (y % 2 or humeur == "mal") else (196, 184, 156))
    for y in range(cy - 10, cy + 10):                                                    # moustache en croc
        c = abs(y + .5 - cy); z = z0 - 2 - (0 if c < 5 else round((c - 5) * .9)); e = 2 if c < 5 else 1
        for k in range(e): f(y, z + k - (c > 8), NUIT1 if k == 0 else ENCRE2, 1)
        if c < 4: f(y, z, NUIT1, 2)
    for x in range(0, 40):                                                               # visiere : verre vert, bandeau d'or
        for y in range(34):
            for z in (cz - 8, cz - 7):
                d = math.hypot((x + .5 - cx) / 10.8, (y + .5 - cy) / 10.6)
                if .84 <= d <= 1.02: v.p(x, y, z, OR if (x + y) % 5 else OR1); v.p(x, y, z - 1, OR2)
            r = math.hypot((x + .5 - cx - 2) / 20, (y + .5 - cy) / 13.5)
            if r <= 1 and x > cx + 4 and math.hypot((x + .5 - cx) / 10.8, (y + .5 - cy) / 10.6) > .9:
                z = cz - 8 + round(.012 * (x - cx - 4) ** 2 + .028 * (y + .5 - cy) ** 2 * .6)
                v.p(x, y, z, OR if r > .93 else VISIERE1 if (x + y) % 9 == 0 or (x - y) % 13 == 0 else VISIERE if r < .8 else VISIERE2)
    return v.grain(.05, 23, garde=(feu, coeur))
def main(geste):  # main droite gantee, paume vers le bas, doigts vers l'avant (+x) ; le poignet flotte
    v = V(34, 26, 26); cy, cz = 13, 13; gant = lambda x, y, z: LIN if (x + 2 * y + z) % 7 else ombre(LIN, .9); doigt = lambda a, b, r=2.3, r2=2.0: v.tube(a, b, r, gant, r2)
    v.tube((3, cy, cz), (6, cy, cz), 5.6, lambda x, y, z: LIN1 if x in (2, 7) else LIN); v.boite(4, cy - 1, cz - 7, 5, cy, cz - 6, OR1); v.boite(0, cy - 6, cz - 5, 1, cy + 5, cz + 4, lambda x, y, z: NUIT if math.hypot(y + .5 - cy, z + .5 - cz) < 6 else None)
    v.boule(13, cy, cz, 7, 7.4, 4, gant)
    ys = (-5.4, -1.8, 1.8, 5.2)
    if geste == "ouverte":
        for y, l in zip(ys, (28, 31, 30.5, 27)): doigt((17, cy + y, cz), (l - 5, cy + y * 1.25, cz - .5)); doigt((l - 5, cy + y * 1.25, cz - .5), (l, cy + y * 1.35, cz + 1.5), 2.0, 1.8)
        doigt((11, cy - 6.5, cz + 1), (17, cy - 11, cz + 2), 2.4, 2.0)
    elif geste == "poing":
        for y in ys: doigt((17, cy + y, cz - 1.5), (21.5, cy + y, cz + 1), 2.5, 2.5); doigt((21.5, cy + y, cz + 1), (16, cy + y, cz + 4.6), 2.4, 2.2)
        doigt((12, cy - 7, cz + 2), (19, cy - 4, cz + 5.6), 2.4, 2.2)
    elif geste == "pointe":
        doigt((17, cy - 5.4, cz - 1), (31, cy - 5.6, cz - 1), 2.4, 1.9)
        for y in ys[1:]: doigt((17, cy + y, cz - 1), (21, cy + y, cz + 1), 2.5, 2.4); doigt((21, cy + y, cz + 1), (15, cy + y, cz + 4.4), 2.3, 2.1)
        doigt((12, cy - 7, cz + 2), (18, cy - 3, cz + 5.4), 2.4, 2.2)
    else:  # un eventail de cartes entre le pouce et les doigts, faces vers le croupier
        for i, s in enumerate("shdcs"):
            a = math.radians(-52 + 26 * i); ca, sa = math.cos(a), math.sin(a); t = TON[s][0]
            for y in range(26):
                for z in range(26):
                    dy, dz = y + .5 - cy, z + .5 - (cz + 5); u, w = dy * ca + dz * sa, -dy * sa + dz * ca
                    if abs(u) <= 3.6 and -17 <= w <= -3:
                        b = abs(u) > 2.7 or w < -16 or w > -4; v.p(18 + (i % 2), y, z, PLI if b else t if signe(s, u / 2.4, -(w + 11) / 2.8) else PAPIER); v.p(20 + (i % 2), y, z, PLI if b else VIN1 if (y + z) % 3 == 0 else VIN)
        for y in ys: doigt((16, cy + y * .9, cz + 2), (22.5, cy + y * .8, cz + 4), 2.2, 2.0); doigt((22.5, cy + y * .8, cz + 4), (22.5, cy + y * .7, cz - .5), 2.0, 1.7)
        doigt((12, cy - 6, cz + 2), (17, cy - 1, cz - 1), 2.3, 1.9)
    return v.grain(.05, 31)
# ------------------------------------------------------------ la table et le decor
def table():  # demi-lune : le creux pour le croupier, le bord vers les joueurs ; rendue en trois morceaux
    X, Y, Z = 48, 96, 26; v = V(X, Y, Z)
    for x in range(X):
        for y in range(Y):
            r = math.hypot((x + .5 + 2) / 1.0, (y + .5 - 48) / 1.02); a = math.atan2(y + .5 - 48, x + 2.5)
            if not 15 <= r <= 46: continue
            if r > 41.5 or r < 18: v.boite(x, y, 0, x, y, 2, lambda i, j, k: OR if r > 45 and k == 1 or 41.5 < r < 42.6 and k == 0 else BOIS1 if k == 0 and (i + j) % 4 else BOIS)
            else:                                                                        # le tapis et ses cases
                q = TAPIS1 if (x * 3 + y * 5) % 11 == 0 else TAPIS; secteur = (a / math.pi * 180 + 90) / 30
                if 37.6 < r < 38.6 or 27.4 < r < 28.4: q = (188, 160, 84)
                elif 28.4 < r < 37.6 and abs(secteur - round(secteur)) * math.pi / 6 * r < .55: q = (188, 160, 84)
                elif 28.4 < r < 37.6:
                    b = (math.floor(secteur) + .5) * math.pi / 6 - math.pi / 2; dx, dy = (x + 2.5) - 33 * math.cos(b), (y + .5 - 48) - 33 * math.sin(b); u, w = -dx * math.sin(b) + dy * math.cos(b), dx * math.cos(b) + dy * math.sin(b)
                    if signe("shdcsh"[int(math.floor(secteur)) % 6], u / 3.4, -w / 3.4): q = ROUGE if "shdcsh"[int(math.floor(secteur)) % 6] in "hd" else ENCRE
                v.p(x, y, 1, q); v.p(x, y, 2, TAPIS2)
            if 38.5 < r <= 42.6:                                                         # le tablier de bois : montants clairs, panneaux en creux, moulures d'or
                p = (a / math.pi * 180 + 90) / 18; m = abs(p - round(p)) * math.pi / 10 * r
                for z in range(3, 24):
                    plein = m < 1.8 or z in (3, 4, 22, 23)
                    if r > 41.4 and not plein: continue
                    v.p(x, y, z, OR if z in (4, 22) else BOIS1 if plein else BOIS2 if z in (5, 21) or 1.8 <= m < 2.8 else BOIS if (x + y + z) % 5 else BOIS2)
    f = {}
    for (x, y, z) in v.d:
        if z > 5: f[y, z] = max(x, f.get((y, z), -1))
    for i in range(5):                                                                   # les quatre couleurs incrustees dans les panneaux
        y0 = (14, 28, 48, 68, 82)[i]; s = "hs dc"[i]
        if s == " ": continue
        for y in range(y0 - 5, y0 + 5):
            for z in range(8, 20):
                if (y, z) in f and signe(s, (y + .5 - y0) / 4.2, (13.5 - z) / 5): v.p(f[y, z], y, z, OR if (y + z) % 4 else OR1)
    v.grain(.06, 41); m = []
    for a, b in ((0, 31), (32, 63), (64, 95)):
        o = V(X, 32, Z); o.d = {(x, y - a, z): q for (x, y, z), q in v.d.items() if a <= y <= b}; m.append(o)
    return m
def grande(c, l=22, h=29, ep=3):  # la carte geante : battant de porte ; c = couleur, « b » = dos
    v = V(ep, l, h)
    for y in range(l):
        for z in range(h):
            i, j = min(y, l - 1 - y), min(z, h - 1 - z)
            if i + j < 1: continue
            for x in range(ep):
                bord = i == 0 or j == 0; q = PLI if bord else PAPIER
                if (c == "b" or 0 < x < ep - 1) and not bord:
                    u, w = (y + .5 - l / 2) / 6.4, (h / 2 - z - .5) / 8.4; k = abs(u) + abs(w)
                    q = OR if i == 1 or j == 1 else VIN2 if i == 2 or j == 2 else OR1 if k < .34 else OR if k < 1 and k > .78 or signe("d", u * 2.4, w * 2.4) else VIN if k < 1 else VIN1 if (y + z) % 4 == 0 or (y - z) % 4 == 0 else VIN
                elif not bord:
                    u, w = (y + .5 - l / 2) / (l * .33), (h / 2 - z - .5) / (h * .29); t = tons(c)
                    if signe(c, u, w): q = t[1] if u < -.1 and w > .25 else t[2] if u > .35 or w < -.6 else t[0]
                    elif i == 2 and 2 <= j <= 22 or j == 2 and i >= 2: q = (196, 170, 118)
                    for a, b in ((y - 3, z - 3), (l - 4 - y, h - 4 - z)):
                        if 0 <= a < 3 and 0 <= b < 5 and C.CH3["A"].split()[b][a] != ".": q = t[0]
                v.p(x, y, z, q)
    return v.grain(.05, 51)
def cadre():  # l'encadrement : deux colonnes d'or et de velours, un fronton ; il remplit une case
    v = V(8, 32, 32)
    for y in range(32):
        for z in range(32):
            i = min(y, 31 - y)
            if i < 5 or z < 3:
                for x in range(8):
                    if i in (0,) and x in (0, 7) and z > 2: continue
                    q = VIN1 if (y + z) % 4 == 0 else VIN
                    if i in (0, 4) and z >= 3 or z in (2,) or z in (3, 28, 31): q = OR if (y + z + x) % 5 else OR1
                    if z == 0 or i == 4 and x in (0, 7): q = OR2
                    if x not in (0, 7) and 0 < i < 4 and z > 4: q = VIN2
                    v.p(x, y, z, q)
    for y in range(32):                                                                  # l'etoile a quatre branches au fronton
        for z in range(0, 7):
            if abs(y + .5 - 16) / 3.4 + abs(z + .5 - 3.5) / 3.6 <= 1:
                for x in (-0, 7): v.p(x, y, z, OR1 if y + z < 19 else OR)
    for z0 in (9, 16, 23):
        for s, y0 in ((("s", "h", "d")[(z0 - 9) // 7], 2), (("c", "d", "s")[(z0 - 9) // 7], 29)):
            for a, b in ((0, -1), (-1, 0), (0, 0), (1, 0), (0, 1)): v.p(7, y0 + a, z0 + b, OR); v.p(0, y0 + a, z0 + b, OR)
    return v.grain(.06, 53)
def vide(k):  # le passage : un tourbillon de nuit violette
    v = V(1, 22, 29)
    for y in range(22):
        for z in range(29):
            dy, dz = y + .5 - 11, (z + .5 - 14.5) * .76; r = math.hypot(dy, dz); a = math.atan2(dz, dy); w = math.sin(3 * a + r * .75 + k * math.pi / 2)
            v.p(0, y, z, OR1 if r < 1.6 else (214, 160, 240) if r < 3 else VIDE2 if w > .55 else VIDE1 if w > -.2 else VIDE)
    return v
def lame():  # la lame de pique, pointe en bas
    v = V(5, 24, 32)
    for y in range(24):
        for z in range(32):
            u, w = (y + .5 - 12) / 11.6, (z + .5 - 16) / 15.6
            if signe("s", u, w):
                bord = not signe("s", u * 1.16, w * 1.08 if w > 0 else w); dos = abs(u) < .1
                for x in ((2,) if bord else (1, 2, 3)): v.p(x, y, z, ACIER1 if bord else ACIER1 if dos else ACIER if (y + z) % 5 else ACIER2)
    for z in range(0, 9): v.boite(1, 11, z, 3, 12, z, OR if z % 3 == 0 else VIN)
    return v.grain(.06, 61)
def coeur():
    v = V(16, 26, 26)
    for x in range(16):
        e = 1 - ((x + .5 - 8) / 8) ** 2
        for y in range(26):
            for z in range(26):
                k = .42 + .58 * math.sqrt(max(0, e)); u, w = (y + .5 - 13) / (12.6 * k), (13 - z - .5) / (12.4 * k)
                if signe("h", u, w): v.p(x, y, z, (232, 84, 74) if u < -.25 and w > .3 and (y + z) % 3 else ROUGE2 if u > .5 or w < -.55 else ROUGE)
    surf = {}
    for (x, y, z) in v.d: surf.setdefault((y, z), []).append(x)
    for a in range(5):                                                                   # veines d'or
        y, z = 13.0, 6.0; an = math.pi / 2 + (a - 2) * .62
        for i in range(22):
            y += math.cos(an + .5 * math.sin(i * .7 + a)); z += math.sin(an + .5 * math.sin(i * .7 + a)); k = (int(y), int(z))
            if k in surf: v.p(max(surf[k]), *k, OR if i % 4 else OR1); v.p(min(surf[k]), *k, OR)
    v.cylindre(8, 13, 0, 3, 2.4, OR2); return v.grain(.06, 63)
def rubis():
    v = V(16, 16, 24)
    for x in range(16):
        for y in range(16):
            for z in range(24):
                a, b, c = abs(x + .5 - 8), abs(y + .5 - 8), z + .5
                r = 7.6 * min(1, (c + 2) / 9) if c < 7 else 7.6 * (24 - c) / 17
                if max(a, b) + .45 * min(a, b) <= r: v.p(x, y, z, (244, 128, 112) if c < 2 or (x < 5 and c < 8) else (222, 62, 58) if x + y < 14 else ROUGE if (x + y + z) % 6 else ROUGE2)
    return v.grain(.05, 65)
def trefle():  # le grand trefle, tronc et trois feuillages
    v = V(18, 30, 32); f = lambda x, y, z: (30, 84, 40) if (x * 3 + y * 5 + z * 7) % 6 else (52, 118, 52) if z < 14 else (18, 56, 34)
    v.cylindre(9, 15, 16, 31, 2.2, lambda x, y, z: BOIS if (y + z) % 3 else BOIS1, 3.6)
    for b, c in ((15, 7.4), (7.4, 17), (22.6, 17)): v.boule(9, b, c, 6.4, 7.2, 7.2, f)
    return v.grain(.1, 67)
def jetons(k):  # des piles de jetons
    v = V(18, 18, 14); teintes = (ROUGE, (40, 74, 140), (38, 104, 62), ENCRE, OR)
    for n, (x, y, h) in enumerate((((5, 5, 9), (12, 6, 5), (8, 12.5, 12)), ((9, 9, 13), (3.6, 12, 4)), ((5, 9, 3), (12, 4.6, 7), (13, 12.6, 4)))[k]):
        for i in range(h):
            q = teintes[(n * 2 + i // 3 + k) % 5]
            for a in range(18):
                for b in range(18):
                    r = math.hypot(a + .5 - x, b + .5 - y); an = math.atan2(b + .5 - y, a + .5 - x)
                    if r <= 3.6: v.p(a, b, 13 - i, PAPIER if r > 2.6 and math.cos(4 * an) > .55 else OR if r < 1.2 and i == h - 1 else q if i % 2 == 0 or r < 3 else ombre(q, .72))
    return v.grain(.05, 71 + k)
def de():
    v = V(11, 11, 11)
    for x in range(11):
        for y in range(11):
            for z in range(11):
                b = sum(q in (0, 10) for q in (x, y, z))
                if b and b < 3: v.p(x, y, z, PLI if b == 2 else PAPIER)
    P = {1: ((5, 5),), 2: ((2, 2), (8, 8)), 3: ((2, 2), (5, 5), (8, 8)), 4: ((2, 2), (2, 8), (8, 2), (8, 8)), 5: ((2, 2), (2, 8), (8, 2), (8, 8), (5, 5)), 6: ((2, 2), (2, 5), (2, 8), (8, 2), (8, 5), (8, 8))}
    for n, f in ((1, lambda a, b: (a, b, 0)), (6, lambda a, b: (a, b, 10)), (3, lambda a, b: (10, a, b)), (4, lambda a, b: (0, a, b)), (2, lambda a, b: (a, 10, b)), (5, lambda a, b: (a, 0, b))):
        for a, b in P[n]:
            for i in (0, 1):
                for j in (0, 1): v.p(*f(a - (a > 5) + i, b - (b > 5) + j), ROUGE if n in (1, 4) else ENCRE)
    return v.grain(.04, 73)
def chateau():  # le chateau de cartes : trois etages en equilibre
    v = V(16, 58, 46); n = 0
    def pli(y0, z0, s):                                                                  # une carte debout, penchee
        nonlocal n; n += 1; c = "shdc"[n % 4]
        for j in range(15):
            y = y0 + s * j * .42
            for x in range(3, 14):
                b = x in (3, 13) or j in (0, 14); t = PLI if b else TON[c][0] if signe(c, (x - 8) / 3.4, (7 - j) / 4) else PAPIER
                v.p(x, y, z0 - j, t if s > 0 else (PLI if b else VIN1 if (x + j) % 3 == 0 else VIN)); v.p(x, y + 1, z0 - j, (PLI if b else VIN1 if (x + j) % 3 == 0 else VIN) if s > 0 else t)
    for e, k in enumerate((4, 3, 2)):
        z = 45 - e * 15; g = 29 - k * 7
        for i in range(k): pli(g + 14 * i, z, 1); pli(g + 13 + 14 * i, z, -1)
        if k > 1:
            for y in range(int(g) + 5, int(g) + 14 * k - 5): v.boite(3, y, z - 15, 13, y, z - 15, lambda x, b, c: PLI if (b - int(g)) % 14 in (5, 4) or x in (3, 13) else PAPIER)
    return v.grain(.05, 77)
def roulette():
    v = V(40, 40, 14); 
    for x in range(40):
        for y in range(40):
            r = math.hypot(x + .5 - 20, y + .5 - 20); a = int((math.atan2(y + .5 - 20, x + .5 - 20) + math.pi) / (2 * math.pi) * 24)
            if r > 19.6: continue
            if r > 16.4: v.boite(x, y, 6, x, y, 12, lambda i, j, k: OR if k == 6 and r > 18.6 else BOIS1 if k < 8 else BOIS)
            elif r > 10: v.boite(x, y, 9, x, y, 11, OR if 15.4 < r else ((38, 104, 62) if a == 0 else ROUGE if a % 2 else ENCRE) if r > 11 else OR2)
            else: z = 8 - int((10 - r) * .35); v.boite(x, y, z, x, y, 11, OR1 if r < 2.4 else BOIS1 if (a % 6) else OR)
    v.cylindre(20, 20, 0, 5, 1.6, OR); v.boule(20, 20, 2, 2.6, 2.6, 2.2, OR1); v.boite(20, 12, 1, 20, 27, 1, OR); v.boite(12, 20, 1, 27, 20, 1, OR); v.p(31, 26, 8, LIN); v.p(32, 26, 8, LIN)
    return v.grain(.05, 79)
def lampe():  # suspension de tripot : une chaine, un abat-jour vert, l'ampoule
    v = V(24, 24, 22); v.boite(11, 11, 0, 12, 12, 9, lambda x, y, z: OR2 if z % 3 else OR)
    for z in range(9, 19): 
        r = 2.5 + (z - 9) * 1.05
        for x in range(24):
            for y in range(24):
                q = math.hypot(x + .5 - 12, y + .5 - 12)
                if r - 1.4 <= q <= r: v.p(x, y, z, OR if z == 18 else VISIERE1 if (x + y) % 7 == 0 else VISIERE)
    v.boule(12, 12, 18, 3.4, 3.4, 3.4, (255, 236, 160)); return v
def socle():  # socle d'or des cartes d'atout
    v = V(18, 18, 14); v.cylindre(9, 9, 0, 1, 8.6, lambda x, y, z: OR if (x + y) % 4 else OR1); v.cylindre(9, 9, 2, 10, 5.4, lambda x, y, z: VIN if (x + y) % 3 else VIN1); v.cylindre(9, 9, 11, 13, 7.6, lambda x, y, z: OR2 if z == 13 else OR); return v.grain(.06, 81)
# ------------------------------------------------------------ les chambres fortes
def coffre(piece):  # le coffre du jeu, laque et dore : meme taille, meme charniere
    v = lire(f"{JEU}/models/decorations/{'ChestTrunk' if piece == 0 else 'ChestLid'}.vox"); f = v.copie(); X, Y, Z = v.s
    for (x, y, z), c in v.d.items():
        gris = max(c) - min(c) < 26; k = sum(c) / 3
        if gris: q = melange(OR2, OR1, max(0, min(1, (k - 34) / 110)))
        elif k < 22: q = (22, 40, 30) if (x + y) % 3 else (28, 52, 38)                  # l'interieur, garni de feutre
        else: q = melange((52, 10, 22), (150, 34, 46), max(0, min(1, (k - 18) / 46)))
        f.d[x, y, z] = q
    devant = max(x for x, y, z in v.d)
    if piece == 0:                                                                       # la plaque, avec un as
        for y, z, c in [(a, b, OR) for a in range(7, 10) for b in range(2, 7)] + [(8, 3, ENCRE), (7, 4, ENCRE), (8, 4, ENCRE), (9, 4, ENCRE), (8, 5, ENCRE)]: f.p(devant, y, z, c)
        for y0, c in ((3, ROUGE), (13, ROUGE)):
            for a, b in ((0, 0), (-1, 1), (0, 1), (1, 1), (0, 2)):
                x = max([x for x in range(X) if (x, y0 + a, 3 + b) in v.d] or [0]); f.p(x, y0 + a, 3 + b, OR1 if (a, b) == (0, 0) else OR)
    return f
def machine():  # la machine a sous : trois sevens, un levier, un bac a pieces
    v = V(18, 22, 36); noyer = lambda x, y, z: BOIS1 if (y * 3 + z) % 5 == 0 else BOIS
    v.boite(1, 2, 8, 14, 18, 35, noyer); v.boite(0, 1, 33, 16, 19, 35, OR2)
    for x in range(1, 15):                                                               # le fronton arrondi
        for y in range(2, 19):
            for z in range(0, 9):
                if ((y + .5 - 10.5) / 8.6) ** 2 + ((z - 9) / 8.6) ** 2 <= 1: v.p(x, y, z, VIN1 if (y + z) % 4 == 0 else VIN); 
    for y in range(2, 19):
        for z in range(0, 10):
            r = ((y + .5 - 10.5) / 8.6) ** 2 + ((z - 9) / 8.6) ** 2
            if .74 < r <= 1: v.p(14, y, z, OR1 if (y + z) % 3 == 0 else OR); v.p(15, y, z, OR)
    for y in range(4, 17):                                                               # l'enseigne : un as entre deux ampoules
        for z in range(2, 9):
            if signe("d", (y + .5 - 10.5) / 3.2, (5.5 - z - .5) / 3.4): v.p(15, y, z, ROUGE if y + z < 16 else ROUGE2)
    for y, z in ((5, 7), (15, 7)): v.p(15, y, z, (255, 236, 160))
    v.boite(14, 3, 11, 15, 17, 20, OR); v.boite(15, 4, 12, 15, 16, 19, PAPIER)
    for y0 in (4, 8, 12):
        v.boite(15, y0 + 4, 12, 15, y0 + 4, 19, OR2)
        for b, l in enumerate(("###", "..#", ".#.", ".#.")):
            for a, q in enumerate(l):
                if q == "#": v.p(15, y0 + a + (1 if y0 == 12 else 0), 14 + b, ROUGE)
    v.boite(14, 3, 22, 15, 17, 23, OR2); v.boite(14, 4, 26, 16, 16, 31, OR2); v.boite(15, 5, 27, 16, 15, 30, (30, 16, 14))
    for y in range(5, 16):
        for x in (15, 16):
            if (x * 5 + y * 3) % 7 < 5: v.p(x, y, 30, OR1 if (x + y) % 3 == 0 else OR)
            if (x + y * 2) % 5 == 0: v.p(x, y, 29, OR)
    v.boite(7, 19, 16, 9, 19, 19, OR2); v.tube((8.5, 20.5, 18), (8.5, 20.5, 8), .9, ACIER1); v.boule(8.5, 20.5, 6.5, 2, 1.6, 2, ROUGE)
    return v.grain(.06, 91)
def poteau():  # le poteau des files d'attente
    v = V(9, 9, 17); v.cylindre(4.5, 4.5, 15, 16, 4.4, lambda x, y, z: OR2 if z == 16 else OR); v.cylindre(4.5, 4.5, 3, 14, 1.2, lambda x, y, z: OR1 if x + y < 8 else OR); v.cylindre(4.5, 4.5, 3, 5, 2, OR2); v.boule(4.5, 4.5, 1.8, 2, 2, 1.8, OR1); return v.grain(.06, 93)
def corde():  # la corde de velours, d'axe en axe de deux poteaux distants de 32 unites (ROPE_SPAN) ; ses bouts : un crochet dans la bague du poteau, puis un embout d'or
    v = V(3, 64, 12)
    for y in range(64):
        b = min(y, 63 - y); z = 1.5 + 8.2 * (1 - ((max(b, 3) - 31.5) / 28.5) ** 2)
        for x in range(3):
            for k in range(-1, 2):
                if abs(x - 1) + abs(k) < (1 if b < 3 else 2): v.p(x, y, z + k, OR1 if b < 3 or b == 6 else OR if b < 6 else SANG1 if (y + k + x) % 4 == 0 else ROUGE if k < 0 else ROUGE2)
    return v.grain(.05, 95)
SANG1 = (212, 66, 60)
def tresor(k):  # un tas de pieces, quelques gemmes
    v = V(26, 26, 12); r = __import__("random").Random(97 + k)
    for x in range(26):
        for y in range(26):
            q = math.hypot(x + .5 - 13, y + .5 - 13) / (12.4 + 1.6 * math.sin(3 * math.atan2(y - 13, x - 13) + k)); h = 10.5 * (1 - q) ** .8 if q < 1 else 0
            if h > 0:
                for z in range(int(h + r.random() * 1.4) + 1): v.p(x, y, 11 - z, OR1 if r.random() < .22 else OR2 if r.random() < .3 else OR)
    for _ in range(26):                                                                  # des pieces posees de travers
        x, y = r.randint(3, 22), r.randint(3, 22); haut = min([z for (a, b, z) in v.d if (a, b) == (x, y)] or [11])
        for a in (0, 1): v.p(x + a, y, haut - 1, OR1); v.p(x + a, y + 1, haut - 1, OR)
    for c, x, y in ((ROUGE, 9, 12), ((60, 140, 220), 16, 9), ((70, 180, 90), 14, 17)):
        haut = min([z for (a, b, z) in v.d if (a, b) == (x, y)] or [11]); v.boite(x, y, haut - 2, x + 1, y + 1, haut - 1, c); v.p(x, y, haut - 2, melange(c, (255, 255, 255), .5))
    return v.grain(.06, 99 + k)
def lingots():  # une pyramide de lingots
    v = V(20, 22, 11)
    for e, n in enumerate((3, 2, 1)):
        for i in range(n):
            y0 = 1 + 7 * i + 3.5 * e; z0 = 7 - 3 * e if e else 7
            for x in range(2, 18):
                for y in range(6):
                    for z in range(4 if e == 0 else 3):
                        if z == 0 and y in (0, 5): continue
                        v.p(x, y0 + y, z0 + z, OR1 if z == 0 and x in (2, 3) or (z == 0 and y == 1) else OR2 if y == 5 or x == 17 else OR)
    return v.grain(.05, 103)
def bague():  # l'anneau du jeu, dore, un de pour pierre
    v = V(11, 11, 6)
    for x in range(11):
        for y in range(11):
            q = math.hypot(x + .5 - 5, y + .5 - 5.5)
            if 2.6 <= q <= 4.4: v.p(x, y, 3, OR1 if x + y < 8 else OR); v.p(x, y, 4, OR2 if x + y > 11 else OR)
    v.boite(7, 3, 1, 10, 7, 5, PAPIER); v.boite(7, 3, 5, 10, 7, 5, PLI)
    for y, z in ((4, 2), (6, 2), (5, 3), (4, 4), (6, 4)): v.p(10, y, z, ROUGE)
    for x, y in ((8, 4), (9, 6)): v.p(x, y, 1, ENCRE)
    return v.grain(.04, 105)
SOIE, SOIE1, SOIE2 = (222, 218, 212), (244, 240, 232), (176, 172, 176); CUIR, CUIR1, CUIR2 = (34, 30, 40), (62, 56, 70), (20, 17, 26)
def herse():  # la herse du jeu, en or : cinq barreaux torsades, deux traverses, et un ecusson qui porte un pique
    v = V(4, 18, 30)
    for y0 in (0, 4, 8, 12, 16):
        for z in range(0, 30):
            fin = z - 26  # la pointe, sous la derniere traverse
            for y in range(y0, y0 + 2):
                if fin >= 2 and (y - y0) != (0 if fin == 3 else y - y0): continue
                torse = (z + (y - y0) * 2) % 6
                v.boite(1, y, z, 2, y, z, OR1 if torse == 0 else OR if torse == 1 else OR2 if torse < 5 else BOIS1)
        for y in (y0 - 1, y0 + 2):
            for z in (25, 26): v.boite(1, y, z, 2, y, z, OR if y < y0 else OR2)
    for z0 in (3, 22):
        for y in range(18):
            v.boite(1, y, z0, 2, y, z0, OR1); v.boite(1, y, z0 + 1, 2, y, z0 + 1, VIN2)
            for x in (0, 3): v.p(x, y, z0, OR if y % 4 else OR1); v.p(x, y, z0 + 1, OR2)
    for y in range(18):  # l'ecusson, sur les deux faces
        for z in range(5, 23):
            a, b = (y + .5 - 9) / 6.2, (z + .5 - 13) / 7.6; q = abs(a) ** 1.7 + abs(b) ** 1.7
            if q > 1: continue
            bord = q > .66; pique = signe("s", (y + .5 - 9) / 3.7, (13 - z - .5) / 4.5)
            c = (OR1 if a + b < -.3 else OR2 if a + b > .55 else OR) if bord else PAPIER if pique else VIN1 if (y + z) % 3 == 0 else VIN
            for x in (0, 3): v.p(x, y, z, c)
            v.boite(1, y, z, 2, y, z, OR2)
    return v.grain(.05, 111)
def portail():  # l'arche des herses : piliers d'acajou canneles, chapiteaux d'or, un linteau de velours et ses quatre couleurs
    v = V(18, 32, 32)
    for y in range(32):
        i = min(y, 31 - y)
        for z in range(32):
            for x in range(18):
                k = min(x, 17 - x); q = None
                if z < 6:                                                                # le linteau
                    if z in (0, 5): q = OR1 if z == 0 and k == 0 else OR
                    elif k == 0: continue
                    else: q = VIN1 if (y + z) % 4 == 0 else VIN
                elif i < 7:
                    if z < 9 or z > 28:                                                  # chapiteau, base
                        if z in (6, 29) and (k == 0 or i == 6): continue
                        q = OR1 if z in (6, 30) else OR if z in (7, 29) else OR2
                    elif k > 0 and i < 6:
                        creux = (y if k == 1 else x) % 3 == 0 and (k == 1 or i == 5)
                        q = BOIS2 if creux else BOIS1 if (z * 7 + y * 3 + x) % 11 < 3 else BOIS
                        if z in (18, 19): q = OR if z == 18 else OR2
                if q: v.p(x, y, z, q)
    for x in (0, 17):
        for c, y0 in zip("shcd" if x else "dchs", (4, 12, 20, 28)):                       # les enseignes, d'or sur le velours
            for dy in range(-2, 3):
                for dz in range(-2, 2 + 1):
                    if signe(c, dy / 2.4, -dz / 2.4) or dz == 2 and c in "sc" and dy == 0:
                        z = 3 + dz
                        if 1 <= z <= 4: v.p(x, y0 - (0 if x else 0), z, OR1 if dy + dz < 0 else OR) if dy == 0 else v.p(x, y0 + dy, z, OR1 if dy + dz < 0 else OR)
    return v.grain(.06, 113)
def lire_jeu(n): return lire(f"{JEU}/models/creatures/shopkeeper/shopkeeper_{n}.vox")
def peau(c): return c[0] > 150 and c[0] - c[2] > 45
def marchand_torse():  # le marchand du jeu en croupier : chemise blanche, gilet lie-de-vin, noeud papillon
    v = lire_jeu("torso"); f = v.copie(); X, Y, Z = v.s; devant = {}
    for (x, y, z) in v.d: devant[y, z] = max(devant.get((y, z), -1), x)
    for (x, y, z), c in v.d.items():
        if peau(c) and z < 3: continue
        k = sum(c) / 3; clair = max(-.25, min(.25, (k - 150) / 260)); t = (x + 2 * y + 3 * z) % 7
        manche = y < 2 or y > 8
        q = (SOIE1 if t < 2 else SOIE if t < 6 else SOIE2) if manche or z < 1 else (VIN1 if t == 0 else VIN2 if t == 5 else VIN)
        if not manche and z >= Z - 2: q = CUIR if t else CUIR1
        f.d[x, y, z] = tuple(max(0, min(255, a * (1 + clair * .5))) for a in q)
    m = Y // 2
    def pose(y, z, c):
        if (y, z) in devant: f.d[devant[y, z], y, z] = c
    for z in range(1, 6):
        for y in range(m - max(0, 2 - z // 2), m + max(0, 2 - z // 2) + 1): pose(y, z, SOIE1 if (y + z) % 2 else SOIE)
    for y, c in ((m - 1, CUIR), (m, CUIR1), (m + 1, CUIR)): pose(y, 2, c)
    for z in (6, 8): pose(m, z, OR1)
    pose(m, Z - 2, OR1); pose(m, Z - 1, OR)
    return f
def marchand_jambe(n):  # pantalon noir a galon d'or, souliers vernis
    v = lire_jeu(n); f = v.copie(); X, Y, Z = v.s; dehors = 0 if n == "legleft" else Y - 1
    for (x, y, z), c in v.d.items():
        vert = c[1] > c[0]; t = (x * 3 + y + z * 2) % 5
        f.d[x, y, z] = (CUIR1 if t == 0 else CUIR) if vert or z < 5 else (CUIR1 if x == X - 1 and z == Z - 2 else CUIR2)
        if (vert or z < 5) and y == dehors and x == X // 2: f.d[x, y, z] = OR
    return f
def visiere():  # dans la boite de la tete du marchand, elargie de trois : le bandeau, et la visiere verte
    v = V(13, 13, 8); tete = lire_jeu("head")
    plein = {(x + 3, y + 3, z) for x, y, z in tete.d}
    for z in (1, 2):
        for x in range(13):
            for y in range(13):
                if (x, y, z) not in plein and any((x + a, y + b, z) in plein for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): v.p(x, y, z, VISIERE2 if z == 2 else VISIERE)
    av = max(x for x, y, z in plein if z == 2)
    for x in range(av + 1, 13):
        for y in range(2, 11):
            if abs(y - 6) + max(0, x - av - 1) * 1.1 <= 5: v.p(x, y, 2 if x < av + 3 else 3, VISIERE1 if (y < 5 or x == av + 1) and abs(y - 6) < 4 else VISIERE)
    return v
def amulette():  # l'amulette au sol : le cordon de cuir du jeu, un as de pique aux coins d'or
    v = V(3, 11, 17)
    for z in range(0, 7):
        w = [2, 4, 5, 5, 4, 3, 2][z]
        for y in (5 - w, 5 + w): v.p(1, y, z, BOIS1 if (y + z) % 3 == 0 else BOIS2)
        if z == 0: v.boite(1, 4, 0, 1, 6, 0, BOIS1)
    v.boite(1, 4, 6, 1, 6, 6, OR); v.p(1, 5, 5, OR1)
    for y in range(1, 10):
        for z in range(7, 17):
            coin = y in (1, 9) and z in (7, 16)
            for x in range(3): v.p(x, y, z, (OR1 if z < 9 else OR2) if coin else PLI if x == 1 else PAPIER)
    pique = "....1.... ...111... ..12111.. .1211111. .1111111. ....1.... ...111...".split()
    for j, l in enumerate(pique):
        for i, q in enumerate(l):
            if q != ".":
                for x in (0, 2): v.p(x, i + 1, j + 8, NUIT1 if q == "2" else ENCRE)
    return v
def piece():  # une piece d'or, posee sur la tranche
    v = V(5, 5, 1)
    for x in range(5):
        for y in range(5):
            if abs(x - 2) + abs(y - 2) < 4: v.p(x, y, 0, OR1 if (x, y) in ((1, 0), (0, 1), (1, 1)) else OR2 if x + y > 5 or (x, y) == (2, 2) else OR)
    return v
POSES = ("repos", "pas1", "pas2", "attaque", "mort")
def tout():
    for c in "shcd":
        for q in POSES: M[f"cs_soldat_{c}_{q}"] = soldat(c, q)
        M["cs_battant_" + c] = grande(c)
    M["cs_buste"] = buste()
    for h in ("calme", "rire", "mal", "or"): M["cs_tete_" + h] = tete(h)
    for g in ("ouverte", "poing", "pointe", "cartes"): m = main(g); M["cs_main_" + g] = m; M["cs_main_" + g + "_g"] = m.miroir()
    for i, m in enumerate(table()): M[f"cs_table{i + 1}"] = m
    M.update(cs_battant_b=grande("b"), cs_cadre=cadre(), cs_vide1=vide(0), cs_vide2=vide(1), cs_vide3=vide(2), cs_vide4=vide(3), cs_lame=lame(), cs_coeur=coeur(), cs_rubis=rubis(), cs_trefle=trefle(), cs_de=de(), cs_chateau=chateau(), cs_roulette=roulette(), cs_lampe=lampe(), cs_socle=socle())
    for k in range(3): M[f"cs_jetons{k + 1}"] = jetons(k)
    M.update(cs_coffre=coffre(0), cs_couvercle=coffre(1), cs_machine=machine(), cs_poteau=poteau(), cs_corde=corde(), cs_tresor1=tresor(0), cs_tresor2=tresor(1), cs_lingots=lingots(), cs_bague=bague(), cs_piece=piece(), cs_herse=herse(), cs_portail=portail(), cs_marchand_torse=marchand_torse(), cs_marchand_jambeD=marchand_jambe("legright"), cs_marchand_jambeG=marchand_jambe("legleft"), cs_visiere=visiere(), cs_amulette=amulette())
if __name__ == "__main__":
    tout()
    for n, v in M.items(): v.ecrit(f"{JEU}/models/mod/{n}.vox")
    print(len(M), "modeles")
    if PLANCHE:
        assemble = V(48, 96, 26)
        for i in range(3): assemble.pose(M[f"cs_table{i + 1}"], 0, 32 * i, 0)
        porte = V(8, 32, 32).pose(M["cs_cadre"], 0, 0, 0).pose(M["cs_battant_b"], 3, 5, 3); ouverte = V(8, 32, 32).pose(M["cs_cadre"], 0, 0, 0).pose(M["cs_vide1"], 3, 5, 3)
        boss = V(110, 110, 100)
        boss.pose(M["cs_buste"], 10, 22, 34); boss.pose(M["cs_tete_calme"], 14, 38, 6); boss.pose(M["cs_main_cartes_g"], 44, 14, 46); boss.pose(M["cs_main_ouverte"], 46, 70, 50); boss.pose(assemble, 32, 7, 74)
        a = [vue(M[f"cs_soldat_{c}_repos"], 6) for c in "shcd"] + [vue(M["cs_soldat_s_attaque"], 6), vue(M["cs_soldat_d_pas1"], 6), vue(M["cs_soldat_h_repos"], 6, True), vue(M["cs_soldat_c_mort"], 5)]
        b = [vue(boss, 5), vue(M["cs_tete_rire"], 7), vue(M["cs_tete_mal"], 7)] + [vue(M["cs_main_" + g], 5) for g in ("ouverte", "poing", "pointe", "cartes")]
        d = [vue(porte, 6), vue(ouverte, 6)] + [vue(M["cs_battant_" + c], 6) for c in "shcd"] + [vue(M["cs_" + n], 5) for n in ("lame", "coeur", "rubis", "trefle", "jetons1", "jetons2", "jetons3", "de", "chateau", "roulette", "lampe", "socle")]
        e = [vue(M["cs_" + n], 8) for n in ("coffre", "couvercle", "machine", "poteau", "corde", "tresor1", "tresor2", "lingots", "bague", "marchand_torse", "marchand_jambeD", "marchand_jambeG", "visiere", "amulette")]
        fermee = V(18, 32, 34).pose(M["cs_portail"], 0, 0, 0).pose(M["cs_herse"], 7, 7, 2); homme = V(13, 13, 30).pose(lire_jeu("head"), 3, 3, 0).pose(M["cs_visiere"], 0, 0, 0)
        g = [vue(fermee, 9), vue(fermee, 9, True), vue(M["cs_herse"], 9), vue(homme, 12), vue(homme, 12, True), vue(M["cs_marchand_torse"], 12), vue(M["cs_amulette"], 12)]
        racine = PLANCHE[:-4]
        for k, l in enumerate((a, b, d, e, g)): print(planche(l, f"{racine}{k + 1}.png", 1560))
