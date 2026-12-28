"""La magie rouge du Gambler et le bouclier du Dealer : l'explosion et le feu du jeu, repeints en rouge.
usage : python cs_magie.py <jeu de base> <jeu modde> [planche.png]   (l'ordre est celui de MODEL_RED_BLAST... dans mod_classes.cpp)"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from voxel import V, lire
BASE, JEU = sys.argv[1:3]; M = {}
RAMPE = [(0, (34, 0, 0)), (.22, (92, 2, 3)), (.45, (172, 5, 5)), (.66, (226, 12, 6)), (.86, (255, 26, 8)), (1, (255, 104, 52))]  # sans bleu : la lumiere du jeu tire le rouge vers le rose
def rouge(k):
    for (a, c), (b, d) in zip(RAMPE, RAMPE[1:]):
        if k <= b: return tuple(c[i] + (d[i] - c[i]) * (k - a) / (b - a) for i in range(3))
    return RAMPE[-1][1]
def chaleur(c): # jaune clair : le coeur ; rouge sombre : le bord ; gris : la fumee
    r, g, b = (q / 255 for q in c[:3])
    return .10 + .12 * r if max(r, g, b) - min(r, g, b) < .16 and r < .8 else min(1, .34 * r + .46 * g + .32 * b)
for n in range(10): # les dix images de l'explosion du jeu
    im = Image.open(f"{BASE}/images/sprites/explode{n + 1}.png").convert("RGBA"); v = V(1, 32, 32)
    for y in range(32):
        for z in range(32):
            c = im.getpixel((y, z))
            if c[3] > 100: v.p(0, y, z, rouge(chaleur(c)))
    M[f"cs_eclat{n + 1}"] = v
for n in range(4): # quatre images de flamme : une langue de feu large en bas, qui se tord
    v = V(9, 11, 18)
    for z in range(18):
        h = 1 - z / 17; wide = 4.6 * (1 - h) ** .55 * (1 if h > .12 else .8); sway = 1.7 * h * math.sin(n * math.pi / 2 + h * 5)
        for x in range(9):
            for y in range(11):
                r = math.hypot((x - 4) * 1.15, y - 5 - sway) + .5 * math.sin(3 * math.atan2(y - 5, x - 4) + n * 1.6 + z * .7)
                if r <= wide: v.p(x, y, z, rouge(max(.36, min(1, 1.12 - .5 * r / max(wide, .1) - .38 * h))))
    M[f"cs_flamme{n + 1}"] = v
for n in range(3): # la fumee : pleine, trouee, puis en lambeaux
    r = random.Random(3); v = V(15, 15, 13)
    for k in range(9):
        a, d = k * 2.4, 3.4 * (k > 0); v.boule(7.5 + d * math.cos(a), 7.5 + d * math.sin(a), 6.5 + 1.8 * math.sin(k * 1.9), 3.6, 3.6, 3.2, lambda x, y, z: rouge(.26 - .012 * z + .05 * r.random()))
    for p in list(v.d):
        if r.random() < (0, .3, .62)[n]: del v.d[p]
    M[f"cs_fumee{n + 1}"] = v
def bouclier(): # un grand ecu : email rouge a losanges, bord d'or, un pique d'ivoire au milieu
    L, H = 68, 68; v = V(5, L, H); OR, OR1, OR2 = (214, 158, 52), (252, 214, 112), (132, 84, 26)
    def demi(z): return 32 if z < 34 else 32 * math.sqrt(max(0, 1 - ((z - 34) / 33.5) ** 2)) ** 1.15
    def dedans(y, z): return 2 <= z < H - 1 and abs(y + .5 - L / 2) <= demi(z) and not (z < 6 and 8 < abs(y + .5 - L / 2) < 24 and z < 5)
    def pique(y, z):
        a, b = abs(y + .5 - L / 2), z - 16
        if b < 0 or b > 32: return False
        return a <= b * .62 if b < 19 else (3 < a < 12.2 and (a - 6.4) ** 2 + (b - 19) ** 2 < 34) or a < 4 and b < 25 or 23 <= b and a <= 1.6 + (b - 23) * .55
    for y in range(L):
        for z in range(H):
            if not dedans(y, z): continue
            bord = min((d for d in range(1, 5) if any(not dedans(y + i * d, z + j * d) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1), (.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7)))), default=5)
            haut = y + z < 64
            if bord == 1: c = OR2
            elif bord <= 3: c = OR1 if haut and bord == 2 else OR
            elif bord == 4: c = (70, 8, 18)
            elif pique(y, z): c = (246, 236, 216) if pique(y + 1, z + 1) else (188, 168, 148)
            else: c = (212, 34, 42) if (y + z) % 12 in (0, 1) or (y - z) % 12 in (0, 1) else (164, 18, 32) if haut else (134, 12, 28)
            epais = 5 if bord <= 3 else 4 if pique(y, z) and bord > 4 else 3 # bord et pique en relief ; la face regarde le joueur (+x)
            for x in range(epais): v.p(x, y, z, c)
    return v.grain(.05)
M["cs_bouclier"] = bouclier()
def morceau(c, d):
    v = V(3, 7, 7)
    for y in range(7):
        for z in range(7):
            if y + z >= 4 and y <= 6 - z // 3: 
                for x in range(3): v.p(x, y, z, d if y + z == 4 else c)
    return v
M["cs_debris1"] = morceau((176, 20, 34), (232, 60, 56)); M["cs_debris2"] = morceau((206, 150, 48), (252, 214, 112))
for n, v in M.items(): v.ecrit(f"{JEU}/models/mod/{n}.vox")
liste = f"{JEU}/models/models.txt"; lignes = open(liste).read().split("\n"); lignes = [l for l in lignes if l.strip()]
neufs = [f"models/mod/{n}.vox" for n in M]
if neufs[0] not in lignes:
    texte = "\n".join(lignes + neufs); os.remove(liste); open(liste, "wb").write(texte.encode())
print(len(M), "modeles :", " ".join(M))
if len(sys.argv) > 3:
    o = Image.new("RGBA", (10 * 100, 620), (52, 52, 58, 255)); x = y = 0
    for n, v in M.items():
        X, Y, Z = v.s; im = Image.new("RGBA", (Y, Z))
        for (a, b, c), q in sorted(v.d.items()): im.putpixel((b, c), tuple(int(k) for k in q) + (255,))
        k = 4 if n == "cs_bouclier" else 3; im = im.resize((Y * k, Z * k), 0)
        if x + im.width > 1000: x = 0; y += 110
        o.alpha_composite(im, (x, y)); x += im.width + 4
    o.save(sys.argv[3])
