"""Modeles 3D de la race Card Soldier, jouable : tete, torse, bras, mains et jambes, en pique (homme) et en coeur (femme).
usage : python cs_joueur.py <dossier du jeu avec le mod complet> [planche.png]"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import cartes as C
import cs_modeles as K
from cs_modeles import PAPIER, PLI, ROUGE, ROUGE2, ENCRE, ENCRE2, OR, OR1, OR2, VIN, VIN1, LIN, LIN1, NUIT1, motif, jeu
from voxel import V, vue, planche, melange
JEU = sys.argv[1]; PLANCHE = sys.argv[2] if len(sys.argv) > 2 else None
OS, OS2 = (204, 190, 158), (150, 128, 100); BRAISE, BRAISE1 = (240, 120, 24), (255, 216, 96)
M = {}
def tons(c): return (ENCRE, NUIT1, ENCRE2) if c in "sc" else (ROUGE, (222, 62, 58), ROUGE2)
def marge(v, n=1):  # la meme forme dans une boite plus grande : le modele garde son centre
    o = V(*(q + 2 * n for q in v.s)); o.d = {(x + n, y + n, z + n): c for (x, y, z), c in v.d.items()}; return o
def clarte(c): return (c[0] * 30 + c[1] * 59 + c[2] * 11) / 100
def tete(c):  # un capuchon de couleur borde d'or ; dessous, un visage de bois clair dans l'ombre, deux braises
    a, clair, sombre = tons(c); v = V(9, 9, 10)
    v.boite(0, 1, 1, 6, 7, 8, a); v.boite(1, 0, 2, 6, 8, 8, a); v.boite(1, 2, 0, 5, 6, 0, a); v.boite(0, 2, 9, 5, 6, 9, a)
    for y in (1, 7):
        for z in (1, 8): v.p(0, y, z, None)
    v.boite(6, 2, 2, 8, 6, 8, None); v.boite(6, 2, 3, 7, 6, 8, lambda x, y, z: OS2 if z < 5 else OS); v.boite(7, 3, 6, 7, 5, 6, OS)
    v.boite(7, 2, 3, 7, 6, 5, sombre)                                              # l'ombre du capuchon
    for y in (2, 6): v.p(7, y, 8, None)
    for y in (3, 5): v.p(7, y, 4, BRAISE1); v.p(7, y, 5, BRAISE)
    v.boite(7, 3, 7, 7, 5, 7, ENCRE2)                                             # la bouche, un trait
    for z in range(2, 9):
        for y in (1, 7): v.p(7, y, z, OR if z < 8 else OR2)
    for y in range(2, 7): v.p(7, y, 2, OR1 if y < 4 else OR); v.p(7, y, 1, a)
    for x, y, z in list(v.d):                                                     # un pli clair en haut a gauche
        if v.d[x, y, z] == a and (y <= 3 and z <= 2 or x * 3 + y * 5 + z * 2 == 24): v.d[x, y, z] = clair
    for i, j in motif("#.# ### .#."): v.p(3 - 0 * j, 3 + i, 0, OR if j else OR1)  # trois pointes d'or au sommet
    return v.grain(.05, ord(c), garde=(BRAISE1, BRAISE))
def torse(c):  # le corps : une carte de onze sur quatorze ; le haut a la hauteur des epaules
    a, clair, sombre = tons(c); v = V(6, 11, 17); h = 3; S = motif(C.S7[c])
    for y in range(11):
        for j in range(14):
            if y in (0, 10) and j in (0, 13): continue
            bord = y in (0, 10) or j in (0, 13); cadre = not bord and (y in (1, 9) or j in (1, 12))
            v.p(1, y, h + j, PLI if bord else OR if cadre else VIN1 if (y + j) % 3 == 0 else VIN)
            v.p(2, y, h + j, PLI); v.p(3, y, h + j, PLI); v.p(4, y, h + j, PLI if bord else PAPIER)
    for i, j in motif("..#.. .###. ..#.."): v.p(1, 3 + i, h + 5 + j, OR1)          # une croix d'or au dos
    for i, j in S: v.p(4, 2 + i, h + 4 + j, clair if j < 3 and i < 3 else a)
    for y, j in ((1, 1), (2, 1), (1, 2), (9, 12), (8, 12), (9, 11)): v.p(4, y, h + j, a)  # l'index, dans deux coins
    return v.grain(.05, ord(c) + 1)
def raye(c, haut, clair, k): return clair if (k - haut) % 4 < 2 else PAPIER
def bras(c, i):  # la forme du bras gante du jeu : manche rayee, gant blanc
    a, clair, sombre = tons(c); v = jeu(i); b = dict(v.d); main = {k for k, q in b.items() if q[0] - q[1] >= 28}
    long_ = i in (134, 138)
    for k, q in b.items():
        l = clarte(q); m = max(0, min(1, (l - 44) / 40))
        if k in main: v.d[k] = melange(LIN1, (232, 226, 214), m)
        elif i == 637:
            p = k[2]; v.d[k] = OR if p in (17, 18) else melange(ombre(raye(c, 0, clair, p // 2), .8), raye(c, 0, clair, p // 2), m)
        else: v.d[k] = raye(c, 0, clair, k[0] if long_ else k[2])
    return v.grain(.06, i + ord(c))
def ombre(c, k): return tuple(q * k for q in c)
def jambe(c, i):  # chausses rayees, soulier sombre a bout pointu et dore
    a, clair, sombre = tons(c); v = marge(jeu(i)); bas = max(k[2] for k in v.d); haut = min(k[2] for k in v.d)
    for k in list(v.d): v.d[k] = sombre if k[2] >= bas - 1 else raye(c, haut, clair, k[2])
    ys = sorted({k[1] for k in v.d if k[2] == bas}); nez = max(k[0] for k in v.d if k[2] == bas); m = ys[len(ys) // 2]
    if nez + 1 < v.s[0]: v.p(nez + 1, m, bas - 1, OR); v.p(nez + 1, m, bas, sombre)
    v.p(nez, m, bas - 2, None)
    return v.grain(.05, i + ord(c))
NOMS = [("tete", None), ("torse", None), ("brasD", 132), ("brasG", 136), ("brasDplie", 134), ("brasGplie", 138), ("fpD", 637), ("fpG", None), ("jambeD", 148), ("jambeG", 150), ("courteD", 1463), ("courteG", 1464)]
def tout():
    for c in "sh":
        for n, i in NOMS:
            M[f"cs_j{c}_{n}"] = tete(c) if n == "tete" else torse(c) if n == "torse" else M[f"cs_j{c}_fpD"].miroir() if n == "fpG" else jambe(c, i) if n[0] in "jc" else bras(c, i)
if __name__ == "__main__":
    tout()
    for n, v in M.items(): v.ecrit(f"{JEU}/models/mod/{n}.vox")
    print(len(M), "modeles")
    if PLANCHE:
        def debout(p, dy=0):  # le personnage monte comme dans le jeu, au voxel pres
            o = V(16, 24, 32); poser = lambda m, x, y, z: o.pose(m, round(x - m.s[0] / 2), round(y - m.s[1] / 2), round(z - m.s[2] / 2))
            t, u, g, d, jg, jd = p; poser(jd, 8, 14.5, 24.5); poser(jg, 8, 9.5, 24.5); poser(u, 8, 12, 15.5); poser(g, 8, 4.5, 15); poser(d, 8, 19.5, 15); poser(t, 8, 12, 6); return o
        a = [debout([M[f"cs_j{c}_{n}"] for n in ("tete", "torse", "brasG", "brasD", "jambeG", "jambeD")]) for c in "sh"] + [debout([jeu(n) for n in (113, 106, 110, 109, 108, 107)])]
        ims = [vue(x, 9, d) for x in a for d in (False, True)] + [vue(M[f"cs_j{c}_{n}"], 9) for c in "sh" for n in ("tete", "torse", "brasD", "brasDplie", "jambeD", "courteD")] + [vue(M[f"cs_j{c}_{n}"], 5) for c in "sh" for n in ("fpD", "fpG")]
        print(planche(ims, PLANCHE))
