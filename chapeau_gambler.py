"""Haut-de-forme du Gambler : la forme et la taille exactes de celui du jeu (sinon il s'enfonce dans la tete), ses couleurs, un ruban rouge et une petite carte.
usage : python chapeau_gambler.py <dossier du jeu de base> <dossier ou ecrire> [planche.png]"""
import glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voxel import V, lire, vue, planche
G, OUT = sys.argv[1], sys.argv[2]
NUIT, NUIT1 = (30, 28, 42), (52, 50, 72); VIN, VIN1 = (112, 20, 38), (150, 36, 50); PAPIER, PLI, ROUGE = (214, 198, 164), (186, 166, 130), (188, 34, 38)
a = lire(glob.glob(G + "/models/**/hat_stovepipe.vox", recursive=True)[0])
v = a.copie()
rangs = {}
for (x, y, z) in v.d: rangs.setdefault(y, []).append((x, z))
bord = max(rangs, key=lambda y: len(rangs[y]))  # la rangee la plus large : le bord
for (x, y, z), c in list(v.d.items()):
    clair = sum(c) > 150 if not isinstance(c, int) else False
    v.d[x, y, z] = NUIT1 if clair or y == min(rangs) and (x + z) % 3 == 0 else NUIT
for (x, z) in rangs.get(bord - 1, []): v.d[x, bord - 1, z] = VIN1 if (x + z) % 4 == 0 else VIN
# la carte glissee dans le ruban, sur le cote : deux de large, trois de haut, dans le volume d'origine
cote = max(z for x, z in rangs[bord - 1]); cx = sorted(x for x, z in rangs[bord - 1] if z == cote)
x0 = cx[len(cx) // 2] - 1
for i in (0, 1):
    for j in (1, 2, 3):
        y = bord - j
        if y >= 0: v.p(x0 + i, y, min(v.s[2] - 1, cote + (1 if cote + 1 < v.s[2] else 0)), ROUGE if (i, j) == (0, 2) else PAPIER if j > 1 else PLI)
v = v.grain(.06, 5)
print(a.s, v.s, "bord", bord)
v.ecrit(OUT + "/cs_chapeau.vox")
if len(sys.argv) > 3:
    def debout(m):
        w = V(m.s[0], m.s[2], m.s[1])
        for (x, y, z), c in m.d.items(): w.p(x, z, y, c)
        return w
    planche([vue(debout(a), 12, True), vue(debout(a), 12, False), vue(debout(v), 12, True), vue(debout(v), 12, False)], sys.argv[3])
