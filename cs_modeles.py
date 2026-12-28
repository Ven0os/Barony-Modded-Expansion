"""Modeles 3D du Cardsharp : cartes, arc-eventail, tenue, paquet.
usage : python cs_modeles.py <dossier du jeu avec le mod complet> [planche.png]"""
import math, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import cartes as C
from voxel import V, lire, vue, planche, melange
JEU = sys.argv[1]; PLANCHE = sys.argv[2] if len(sys.argv) > 2 else None
NOMS_JEU = [l.strip() for l in open(JEU + "/models/models.txt", encoding="latin1")]
def jeu(i): return lire(f"{JEU}/{NOMS_JEU[i]}")
M = {}
# le jeu eclaircit les modeles : tons plus sourds que sur les images
PAPIER, PLI, BORD = (214, 198, 164), (186, 166, 130), (146, 118, 84); ROUGE, ROUGE2 = (188, 34, 38), (120, 18, 32); ENCRE, ENCRE2 = (34, 32, 52), (16, 14, 26)
OR, OR1, OR2 = (228, 172, 60), (252, 220, 116), (140, 88, 28); VIN, VIN1, VIN2 = (112, 20, 38), (150, 36, 50), (64, 10, 28); LIN, LIN1 = (206, 200, 196), (158, 152, 164); NUIT, NUIT1 = (30, 28, 42), (52, 50, 72)
TON = {"s": (ENCRE, ENCRE2), "c": (ENCRE, ENCRE2), "h": (ROUGE, ROUGE2), "d": (ROUGE, ROUGE2)}
def motif(t): return [(i, j) for j, l in enumerate(t.split()) for i, q in enumerate(l) if q != "."]
def carte(c, n):  # 11 de large, 15 de haut, deux d'epaisseur : la face regarde vers l'arriere (celui qui lance), le dos vers l'avant
    v = V(2, 11, 15); a, b = TON[c]
    for y in range(11):
        for z in range(15):
            if y in (0, 10) and z in (0, 14): continue
            bord = y in (0, 10) or z in (0, 14)
            v.p(0, y, z, PLI if bord else PAPIER)
            v.p(1, y, z, PLI if bord else OR if y in (1, 9) or z in (1, 13) else VIN1 if (y + z) % 3 == 0 else VIN)
    # vue de derriere, la gauche du lanceur est en y petit
    for i, j in motif(C.CH3[C.NOMS[n]]): v.p(0, 1 + i, 1 + j, a)
    for i, j in motif(C.S7[c]): v.p(0, 3 + i if len(C.S7[c]) else 0, 7 + j, b if (i, j + 1) not in motif(C.S7[c]) else a)
    for i, j in motif(C.S5["d"]): v.p(1, 3 + i, 5 + j, OR1 if i + j < 4 else OR)
    return v
def carte_atout(k):
    v = V(2, 11, 15); c = "shcdw"[k]; fond = [melange(C.ATOUTS[c][0][0], (0, 0, 0), .15), C.ATOUTS[c][0][1]]; signe = C.ATOUTS[c][1]
    for y in range(11):
        for z in range(15):
            if y in (0, 10) and z in (0, 14): continue
            for x in (0, 1): v.p(x, y, z, OR if y in (0, 10) or z in (0, 14) else fond[(y + z) % 2])
    for x in (0, 1):
        for i, j in motif(C.S7["d" if c == "w" else c]): v.p(x, 2 + i, 4 + j, signe[0] if i + j < 5 else signe[1])
    return v
def carton(v, y, cx, cz, angle, l, h, signe, taille=5, face=1):  # une carte couchee dans le plan x-z, penchee de angle, une epaisseur
    a = math.radians(angle); ca, sa = math.cos(a), math.sin(a); t = TON[signe][0]; g = motif({5: C.S5, 7: C.S7, 3: {"s": ".#. ### .#.", "h": "#.# ### .#.", "c": ".#. ### #.#", "d": ".#. ### .#."}}[taille][signe]); m = taille // 2
    for x in range(v.s[0]):
        for z in range(v.s[2]):
            dx, dz = x + .5 - cx, z + .5 - cz; u, w = dx * ca + dz * sa, -dx * sa + dz * ca
            if abs(u) <= l / 2 and abs(w) <= h / 2:
                bord = abs(u) > l / 2 - 1 or abs(w) > h / 2 - 1; c = PLI if bord else PAPIER
                if (math.floor(u + .5) + m, math.floor(w + .5) + m) in g: c = t
                v.p(x, y, z, c)
TRANCHE = (132, 104, 70); NOIRCI, ROUGI = (20, 18, 28), (156, 18, 26)
def volet(v, cx, cy, cz, a, pente, l, h, s, motifs=C.S5, m=2):  # une carte tournee vers l'archer (-x), penchee dans son plan et couchee le long du bras de l'arc
    a = math.radians(a); ca, sa = math.cos(a), math.sin(a); g = motif(motifs[s]); t = NOIRCI if s in "sc" else ROUGI
    for i in range(-2 * l - 4, 2 * l + 5):
        for j in range(-2 * h - 4, 2 * h + 5):
            dy, dz = i / 2, j / 2; u, w = dy * ca + dz * sa, -dy * sa + dz * ca
            if abs(u) > l / 2 or abs(w) > h / 2: continue
            bord = abs(u) > l / 2 - 1 or abs(w) > h / 2 - 1; c = TRANCHE if bord else t if (math.floor(u + .5) + m, math.floor(w + .5) + m) in g else PAPIER
            x, y, z = cx + dz * math.sin(pente), cy + dy, cz + dz * math.cos(pente)
            v.p(x, y, z, c); v.p(x + 1, y, z, TRANCHE if bord else VIN1 if (i + j) % 3 == 0 else VIN)
S3 = {"s": ".#. ### #.#", "h": "#.# ### .#.", "c": ".#. #.# .#.", "d": ".#. ### .#."}
def arc_fp():  # fin comme les arcs du jeu : une rangee de cartes de cinq de large le long du bras, vues de face par l'archer
    v = V(20, 9, 46); courbe = lambda t: (3.5 + 9.5 * (1 - abs(t) ** 2.0), 23 + 20.5 * t)
    for i in range(-60, 61):                                                            # l'ame doree derriere les cartes
        x, z = courbe(i / 60)
        for y in (3, 4, 5): v.p(x + 2, y, z, OR if y == 4 else OR2)
        v.p(x + 3, 4, z, OR1)
    for k, (t, s) in enumerate(((-.90, "s"), (.90, "c"), (-.66, "h"), (.66, "d"), (-.44, "c"), (.44, "s"), (-.24, "d"), (.24, "h"))):   # chacune recouvre la precedente, penchee d'un cote puis de l'autre
        x, z = courbe(t); x1, z1 = courbe(t + .04); q = -1 if t < 0 else 1; cote = 1 if k // 2 % 2 else -1
        volet(v, x + (cote > 0) * -.6, 4.5 + .6 * cote, z, 11 * cote * q, math.atan2(x1 - x, z1 - z), 5, 8, s, S3, 1)
    for z in range(20, 27):                                                             # poignee : cuir rouge entre deux bagues d'or
        for x in range(12, 16):
            for y in range(3, 6): v.p(x, y, z, (OR1 if x < 14 else OR) if z in (20, 26) else (VIN1 if (x + y + z) % 3 == 0 else VIN2 if z % 3 == 0 else VIN))
    for z in range(3, 44): v.p(2 if 7 < z < 39 else 3, 4, z, (206, 192, 156) if z % 4 else (150, 130, 94))   # la corde
    return v.grain(.05, 3)
def arc():  # le meme, dans la main des autres
    v = V(9, 7, 20); courbe = lambda t: (1.8 + 4.6 * (1 - abs(t) ** 2), 9.5 + 8.2 * t)
    for i in range(-30, 31): x, z = courbe(i / 30); v.p(x + 1, 3, z, OR)
    for k, (t, s) in enumerate(((-.86, "s"), (.86, "d"), (-.58, "h"), (.58, "c"), (-.32, "c"), (.32, "h"))):
        x, z = courbe(t); q = 1 if k // 2 % 2 else -1; tt = NOIRCI if s in "sc" else ROUGI
        for i in range(-3, 4):
            for j in range(-2, 3):
                if abs(i) == 3 and abs(j) == 2: continue
                y = 3 + i * .84 - j * .2 * q
                v.p(x, y, z + j + i * .25 * q, TRANCHE if abs(i) == 3 or abs(j) == 2 else tt if abs(i) + abs(j) <= 1 else PAPIER); v.p(x + 1, y, z + j + i * .25 * q, VIN)
    v.boite(5, 2, 8, 7, 4, 11, lambda x, y, z: OR if z in (8, 11) else VIN)
    for z in range(2, 18): v.p(1, 3, z, (190, 176, 142))
    return v.grain(.05, 4)
def chapeau():  # haut-de-forme du jeu, rebati : calotte droite un peu evasee, bord releve sur les cotes, ruban et as de coeur
    pad = 2; v = V(10 + 2 * pad, 10 + pad, 9 + 2 * pad); cx, cz = 4.6 + pad, 4.5 + pad
    for x in range(v.s[0]):
        for z in range(v.s[2]):
            dx, dz = x + .5 - cx, z + .5 - cz; r = math.hypot(dx / 1.08, dz)
            haut = 9 + round(.055 * dx * dx * (dx > 0) - .05 * dz * dz)
            if r <= 5.6: v.p(x, haut, z, NUIT1 if r > 4.7 else NUIT)                     # le bord
            if r <= 5.6 and haut < 9: v.p(x, haut + 1, z, NUIT)
            for h in range(1, 9):
                q = 3.25 + .10 * h
                if r <= q and (r > q - 1.5 or h == 8): v.p(x, 9 - h, z, (VIN1 if (x + z) % 4 == 0 else VIN) if h in (2, 3) else NUIT1 if h == 8 and r > q - 1 else NUIT)
    for i in range(5):                                                                  # la carte glissee dans le ruban, sur le cote
        for j in range(7):
            x, y = int(cx) + i - 2, 1 + j; bord = i in (0, 4) or j in (0, 6); z = int(cz + 3.9 - (j < 3) * 0)
            v.p(x, y, z, PLI if bord else PAPIER); 
    for i, j in ((1, 2), (3, 2), (1, 3), (2, 3), (3, 3), (2, 4)): v.p(int(cx) + i - 2, 1 + j, int(cz + 3.9), ROUGE)
    return v.grain(.09, 5)
def gilet(source=504):  # 1447 : le meme, court
    b = jeu(source); v = b.copie(); mid, haut, bas = (v.s[1] - 1) // 2, min(k[2] for k in v.d), max(k[2] for k in v.d); front, dos = {}, {}
    for (x, y, z) in v.d: front[y, z] = max(x, front.get((y, z), -1)); dos[y, z] = min(x, dos.get((y, z), 99))
    for (x, y, z) in list(v.d):
        c, h, face = abs(y - mid), z - haut, x == front[y, z]
        if c >= 4: q = LIN if h != 4 else OR                                            # manches de chemise, brassard d'or
        elif h == 0: q = LIN if c <= 2 else VIN
        elif face and c + h <= 4: q = LIN if (h + c) % 3 else LIN1                       # plastron
        elif face and c + h == 5: q = VIN1                                               # revers
        elif not face and x == dos[y, z]: q = NUIT1 if h == 6 and c < 3 else VIN2        # dos de satin, une patte
        elif face and c == 0 and h % 2 == 0: q = OR1
        else: q = VIN
        v.d[x, y, z] = q
    for c in (-2, -1, 0, 1, 2):                                                          # noeud papillon
        x = front.get((mid + c, haut + 1), 0)
        for h in ((0, 1, 2) if abs(c) == 2 else (1,)):
            if (x, mid + c, haut + h) in v.d or h == 1: v.p(x, mid + c, haut + h, ENCRE if c else NUIT1)
    for y, z in ((mid + 1, haut + 7), (mid + 2, haut + 8), (mid + 3, haut + 7)):          # chaine de montre
        if (y, z) in front: v.p(front[y, z], y, z, OR)
    return v.grain(.08, 7)
def cape():  # la cape du jeu : x = largeur, y = profondeur, le dos en y grand
    b = jeu(28); v = V(b.s[0], b.s[1] + 1, b.s[2]); v.pose(b, 0, 0, 0); dos = {}
    for (x, y, z) in v.d: dos[x, z] = max(y, dos.get((x, z), -1))
    haut = min(k[2] for k in v.d); mid = (v.s[0] - 1) // 2
    for (x, y, z) in list(v.d):
        h = z - haut; v.d[x, y, z] = (OR if (x + y) % 3 else OR2) if h == 0 or y == 0 else VIN1 if h < 2 or abs(x - mid) in (3, 7) else VIN if y == dos[x, z] else NUIT
    n = 0
    for rang, z0 in enumerate((haut + 3, haut + 7, haut + 11)):                          # trois rangs de cartes cousues en ecailles, chacune sa couleur
        for x0 in range((0, -2, 0)[rang], b.s[0], 4):
            n += 1; t = ROUGE if n % 2 else ENCRE; bas = max((z for (x, z) in dos if x0 <= x < x0 + 3), default=0)
            for i in range(3):
                for j in range(5):
                    k = (x0 + i, z0 + j)
                    if k in dos and k[1] <= bas - 1 and not (j == 4 and i != 1 and rang < 2): v.p(k[0], dos[k] + 1, k[1], t if i == 1 and j in (1, 2) else PLI if j >= 3 or i == 2 else PAPIER)
    return v.grain(.07, 9)
def gants():
    v = jeu(NOMS_JEU.index("models/items/Gloves.vox")) if "models/items/Gloves.vox" in NOMS_JEU else lire(JEU + "/models/mod/bandes.vox")
    zs = [k[2] for k in v.d]; xs = [k[0] for k in v.d]
    for k in list(v.d): v.d[k] = VIN if k[0] == min(xs) else LIN
    return v.grain(.08, 11)
def manche(i):  # bras aux manches de chemise, poignet lie-de-vin a bouton d'or, gant blanc ; i : le bras gante du jeu dont il garde la forme
    v = jeu(i); lum = lambda c: (c[0] * 30 + c[1] * 59 + c[2] * 11) / 100; b = dict(v.d)
    main = {k for k, c in b.items() if c[0] - c[1] >= 28}; reste = set(b) - main
    if i == 637: poignet = {k for k in reste if k[2] >= 16}                             # vu de ses yeux : une longue manche, le poignet au ras de la main
    else: poignet = {k for k in reste if any((k[0] + a, k[1] + e, k[2] + f) in main for a in (-1, 0, 1) for e in (-1, 0, 1) for f in (-1, 0, 1))}
    for k, c in b.items():
        l = lum(c)
        if k in main: v.d[k] = melange((186, 180, 186), (232, 226, 214), max(0, min(1, (l - 44) / 40)))
        elif k in poignet: v.d[k] = OR if i == 637 and k[2] in (16, 19) else VIN1 if l > 56 else VIN
        else: v.d[k] = melange(LIN1, LIN, max(0, min(1, (l - 44) / 24)))
    if i != 637:
        k = max(poignet, key=lambda q: (q[0], q[2])); v.d[k] = OR
    return v.grain(.06, i)
def paquet():
    v = V(5, 7, 9)
    v.boite(0, 0, 0, 3, 6, 8, lambda x, y, z: (OR if y in (0, 6) or z in (0, 8) else VIN1 if (y + z) % 3 == 0 else VIN) if x == 0 else PLI if x == 2 else PAPIER)
    for y in range(7):
        for z in range(9): v.p(3, y, z, PLI if y in (0, 6) or z in (0, 8) else PAPIER)
    for i, j in motif(C.S5["s"]): v.p(3, 1 + i, 2 + j, ENCRE)
    for i, j in motif(".#. ### .#."): v.p(0, 2 + i, 3 + j, OR1)
    v.boite(4, 1, 3, 4, 6, 8, PAPIER); v.boite(4, 1, 3, 4, 1, 8, PLI); v.p(4, 3, 5, ROUGE); v.p(4, 4, 5, ROUGE); v.p(4, 3, 6, ROUGE); v.p(4, 4, 6, ROUGE)
    return v
def signe(c):  # le petit symbole qui monte quand une carte agit
    v = V(2, 7, 7); a, b = TON[c]; a = (88, 80, 124) if c in "sc" else (222, 62, 58)
    for i, j in motif(C.S7[c]):
        for x in (0, 1): v.p(x, i, j, a if (i, j + 1) in motif(C.S7[c]) else b)
    return v
def bout(c):  # morceau de carte
    v = V(1, 3, 4)
    for y in range(3):
        for z in range(4): v.p(0, y, z, c if (y, z) in ((1, 1), (1, 2), (0, 1)) else PLI if y == 2 or z == 3 else PAPIER)
    v.d.pop((0, 2, 0), None); return v
def marque():  # la carte marquee : une cible rouge
    v = V(2, 11, 15)
    for y in range(11):
        for z in range(15):
            if y in (0, 10) and z in (0, 14): continue
            r = math.hypot(y - 5, z - 7); c = ROUGE if 3.6 <= r < 5 or r < 1.3 or (y == 5 or z == 7) and 4 <= r < 6.4 else PLI if y in (0, 10) or z in (0, 14) else PAPIER
            for x in (0, 1): v.p(x, y, z, c)
    return v
def onde(a, b):  # un anneau de confettis au sol, une epaisseur
    v = V(33, 33, 2)
    for x in range(33):
        for y in range(33):
            r = math.hypot(x - 16, y - 16); k = math.atan2(y - 16, x - 16) * 9 / math.pi
            if 12.5 <= r <= 16 and (abs(k - round(k)) < .34 or r < 13.6): v.p(x, y, 0, a if r > 14 else b)
    return v
VIF_R, VIF_R1, VIF_R2 = (222, 8, 6), (255, 34, 14), (124, 2, 4)  # l energie rouge des cartes lancees
def charge():  # le lisere d'energie d'une carte lancee : un cadre rouge, clair en haut a gauche, avec des dents
    v = V(2, 15, 19)
    for y in range(15):
        for z in range(19):
            if y in (0, 14) and z in (0, 18): continue
            bord, dent = y in (1, 13) or z in (1, 17), y in (0, 14) and z % 4 == 1 or z in (0, 18) and y % 4 == 2
            if bord and not (y in (0, 14) or z in (0, 18)) or dent:
                for x in (0, 1): v.p(x, y, z, VIF_R2 if dent else VIF_R1 if y + z < 14 else VIF_R)
    return v
def etincelle():
    v = V(3, 3, 3)
    for x, y, z in ((1, 1, 1), (0, 1, 1), (2, 1, 1), (1, 0, 1), (1, 2, 1), (1, 1, 0), (1, 1, 2)): v.p(x, y, z, VIF_R1 if (x, y, z) == (1, 1, 0) else VIF_R)
    return v
def tout():
    for i, c in enumerate("shcd"):
        for n in range(1, 14): M[f"cs_carte{i * 13 + n}"] = carte(c, n)
    for k in range(5): M[f"cs_atout{k + 1}"] = carte_atout(k)
    M.update(cs_arc=arc(), cs_arc_fp=arc_fp(), cs_chapeau=chapeau(), cs_gilet=gilet(), cs_gilet_court=gilet(1447), cs_brasD=manche(132), cs_brasG=manche(136), cs_brasDplie=manche(134), cs_brasGplie=manche(138), cs_fp=manche(637), cs_cape=cape(), cs_gants=gants(), cs_paquet=paquet(), cs_marque=marque(), cs_charge=charge(), cs_onde_charge=onde(VIF_R, VIF_R1), cs_etincelle=etincelle(), cs_bout1=bout(ENCRE), cs_bout2=bout(ROUGE), cs_onde_noire=onde((52, 48, 76), PAPIER), cs_onde_rouge=onde(ROUGE, PAPIER))
    for i, c in enumerate("shcd"): M[f"cs_signe{i + 1}"] = signe(c)
if __name__ == "__main__":
    tout()
    for n, v in M.items(): v.ecrit(f"{JEU}/models/mod/{n}.vox")
    if PLANCHE:
        ims = [vue(M[n], 9, d) for n, d in (("cs_carte1", True), ("cs_carte25", True), ("cs_carte36", True), ("cs_carte50", False), ("cs_atout1", True), ("cs_atout5", True))] + [vue(M["cs_arc_fp"], 7, True), vue(M["cs_arc_fp"], 7), vue(M["cs_arc"], 9, True), vue(M["cs_chapeau"], 9), vue(M["cs_gilet"], 11), vue(M["cs_gilet_court"], 11), vue(M["cs_brasD"], 14), vue(M["cs_brasG"], 14), vue(M["cs_brasDplie"], 14), vue(M["cs_brasGplie"], 14), vue(M["cs_fp"], 7), vue(M["cs_cape"], 9), vue(jeu(28), 9), vue(M["cs_gants"], 10), vue(M["cs_paquet"], 10), vue(M["cs_paquet"], 10, True)]
        print(planche(ims, PLANCHE))
