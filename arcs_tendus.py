"""Les deux arcs du mod, corde tiree : le jeu montre le modele qui suit celui de l'arc quand le joueur bande sa corde.
usage : python arcs_tendus.py <dossier du jeu avec le mod>"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from voxel import V, lire
JEU = sys.argv[1]
def tendu(nom, decale, corde, haut, bas, y, tons):
    """decale : la poignee reste ou elle etait par rapport au milieu ; l'encoche recule jusqu'a la fleche, a douze voxels du milieu"""
    a = lire(f"{JEU}/models/mod/{nom}.vox"); v = V(24, a.s[1], a.s[2])
    for (x, yy, z), c in a.d.items():
        if not corde(x, z): v.p(x + decale, yy, z, c)
    milieu = a.s[2] / 2
    for z in range(haut[1], bas[1] + 1):
        t = (z + .5 - haut[1]) / (milieu - haut[1]) if z < milieu else (bas[1] + .5 - z) / (bas[1] + 1 - milieu)
        x = haut[0] * (1 - max(0, min(1, t)))
        v.p(x, y, z, tons[z % 3 == 0]); 
        if int(x) + 1 <= haut[0] and z % 4 == 1: v.p(x + 1, y, z, tons[1])
    v.ecrit(f"{JEU}/models/mod/{nom}_tendu.vox"); print(nom, v.s, len(v.d)); return v
a = lire(f"{JEU}/models/mod/arc_fp.vox"); y = next(k[1] for k in a.d if k[0] == 4 and k[2] == 24); ton = a.d[4, y, 24]
tendu("arc_fp", 0, lambda x, z: x == 4 and 8 < z < 41, (5, 8), (5, 41), y, (ton, tuple(int(v * .72) for v in ton)))
tendu("cs_arc_fp", 2, lambda x, z: x in (2, 3) and 3 <= z < 44 and not (x == 3 and (z < 5 or z > 41)), (5, 3), (5, 43), 4, ((206, 192, 156), (150, 130, 94)))
liste = f"{JEU}/models/models.txt"; t = open(liste, "rb").read().decode()
for n in ("arc_fp_tendu", "cs_arc_fp_tendu"):
    if f"mod/{n}.vox" not in t: t += f"\nmodels/mod/{n}.vox"
open(liste, "wb").write(t.encode())
