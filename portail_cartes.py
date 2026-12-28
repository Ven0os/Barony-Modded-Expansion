"""Le portail de la House of Cards : quatre cartes qui font la ronde, et le tourbillon des portails du jeu.
usage : python portail_cartes.py <dossier du jeu avec le mod> [planche.png]"""
import math, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import cartes as C
from voxel import V, vue, planche
JEU = sys.argv[1]
PAPIER, PLI, ENCRE, ENCRE2, ROUGE, ROUGE2 = (204, 188, 152), (104, 70, 44), (34, 32, 52), (16, 14, 26), (196, 32, 38), (132, 18, 32)
OR, VIN, VIN1 = (228, 172, 60), (112, 20, 38), (150, 36, 50)
# les teintes du portail violet de Barony : coeur pale, violet vif, rose, puis l'ardoise du bord
PALE, LILAS, VIF, NUIT, ROSE, ARDOISE = (216, 204, 250), (150, 96, 255), (164, 0, 250), (88, 8, 214), (250, 60, 232), (70, 44, 108)
M = {}
def carte(c):  # 7 de large, 9 de haut : la face regarde la piece (+x), le dos lie-de-vin le mur
    v = V(2, 7, 9); g = [(i, j) for j, l in enumerate(C.S5[c].split()) for i, q in enumerate(l) if q != "."]; t = (ENCRE, ENCRE2) if c in "sc" else (ROUGE, ROUGE2)
    for y in range(7):
        for z in range(9):
            if y in (0, 6) and z in (0, 8): continue
            bord = y in (0, 6) or z in (0, 8)
            v.p(1, y, z, PLI if bord else PAPIER); v.p(0, y, z, PLI if bord else OR if y in (1, 5) or z in (1, 7) else VIN1 if (y + z) % 2 else VIN)
    for i, j in g: v.p(1, 1 + i, 2 + j, t[1] if (i, j + 1) not in g else t[0])
    return v
def tourbillon(k):  # deux bras qui s'enroulent, comme Portal1 a 4 ; quatre images font un demi-tour, la boucle est exacte
    v = V(1, 24, 24)
    for y in range(24):
        for z in range(24):
            dy, dz = y + .5 - 12, z + .5 - 12; r = math.hypot(dy, dz)
            if r > 12: continue
            w = (math.atan2(dz, dy) - k * math.pi / 4 + r * .42) % math.pi / math.pi  # 0 a 1 en travers d'un bras
            q = PALE if r < 2.2 else (LILAS if w < .6 else PALE) if r < 4 else (LILAS if w < .22 else VIF if w < .55 else NUIT if w < .8 else ARDOISE) if r < 8.5 else (ROSE if w < .28 else VIF if w < .6 else ARDOISE)
            v.p(0, y, z, q)
    return v
for c in "shcd": M["cs_ronde_" + c] = carte(c)
for k in range(4): M["cs_vide%d" % (k + 1)] = tourbillon(k)
for n, v in M.items(): v.ecrit(f"{JEU}/models/mod/{n}.vox")
liste = f"{JEU}/models/models.txt"; t = open(liste, "rb").read().decode()
for c in "shcd":
    if f"mod/cs_ronde_{c}.vox" not in t: t += f"\nmodels/mod/cs_ronde_{c}.vox"
open(liste, "wb").write(t.encode())
if len(sys.argv) > 2: print(planche([vue(v, 10) for v in M.values()], sys.argv[2], 1500))
