# L'avant-bras du Croupier : du coude au poignet, dans la meme chemise que ses manches. usage : avant_bras.py <dossier du jeu>
import sys
sys.argv = sys.argv[:2]
import cs_maison as K
from cs_maison import V, LIN, LIN1, NUIT, OR, ombre
J = sys.argv[1]
def avant_bras():  # long de 36, etire ou tasse par le jeu selon la distance de la main
    v = V(36, 14, 14); toile = lambda x, y, z: LIN if (x + 2 * z + y) % 6 else ombre(LIN, .88)
    v.tube((5, 7, 7), (33, 7, 7), 5.7, toile, 4.9)
    v.tube((30, 7, 7), (34, 7, 7), 5.3, lambda x, y, z: LIN1 if x in (30, 34) else LIN)
    return v.grain(.05, 17)
v = avant_bras(); v.ecrit(f"{J}/models/mod/cs_avant_bras.vox"); print(v.s, len(v.d))
liste = f"{J}/models/models.txt"; t = open(liste, "rb").read().decode()
if "mod/cs_avant_bras.vox" not in t: open(liste, "wb").write((t.rstrip("\r\n") + "\nmodels/mod/cs_avant_bras.vox").encode())
