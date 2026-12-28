"""Meteor Card : le livre unique du Card Merchant, le sort et la boule de cartes en feu.
usage : python cs_meteore.py <jeu de base (lecture seule)> <jeu modde>   (models.py inscrit les modeles a la fin de models.txt)"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from voxel import V, lire
BASE, JEU = sys.argv[1:3]
VIN = [(52, 6, 20), (92, 10, 26), (140, 18, 32), (188, 32, 40), (226, 62, 54)]
OR = [(122, 72, 26), (176, 118, 38), (226, 168, 58), (255, 214, 104)]
PAPIER = [(188, 160, 124), (228, 208, 170), (240, 226, 194), (250, 240, 214)]
ROUGE, ENCRE = [(120, 18, 40), (200, 34, 44), (232, 74, 62)], [(24, 20, 38), (46, 42, 66), (92, 86, 124)]
lum = lambda c: (c[0] * 30 + c[1] * 59 + c[2] * 11) / 25500


def charge(nom): return Image.open(f"{BASE}/items/images/{nom}.png").convert("RGBA").resize((18, 18), Image.NEAREST)
def ton(rampe, l, a=0., b=1.): return rampe[max(0, min(len(rampe) - 1, int((l - a) / (b - a) * len(rampe))))]


def livre():
    """le livre du jeu : cuir lie-de-vin, coins dores, une carte a jouer sertie sur la couverture"""
    im = charge("SpellbookBlack"); pages = {(215, 191, 121), (195, 161, 99), (227, 213, 150), (170, 135, 90)}
    for y in range(18):
        for x in range(18):
            c = im.getpixel((x, y))
            if not c[3] or max(c[:3]) < 8 or c[:3] in pages: continue
            im.putpixel((x, y), ton(VIN, lum(c), .08, .72) + (255,))
    for x, y in ((4, 3), (5, 2), (14, 3), (14, 4), (13, 3), (2, 9), (2, 10), (3, 10), (10, 12), (11, 12), (11, 11), (2, 11), (11, 15), (10, 15)):
        if im.getpixel((x, y))[3] and max(im.getpixel((x, y))[:3]) > 8: im.putpixel((x, y), (OR[3] if x + y < 14 else OR[2]) + (255,))
    carte = ["..oooooo", ".oWWWWWo", ".oWrWrWo", "oWWrrrWo", "oWWWrWo.", "oWWWWWo.", "oooooo.."]
    for j, l in enumerate(carte):
        for i, q in enumerate(l):
            c = {"o": OR[2] if j < 4 else OR[1], "W": PAPIER[3] if j < 3 else PAPIER[2], "r": ROUGE[1] if j < 4 else ROUGE[0]}.get(q)
            if c: im.putpixel((4 + i, 4 + j), c + (255,))
    return im


def sort():
    """la comete du jeu, en feu rouge ; a sa tete, une carte"""
    im = charge("spells/meteor"); feu = [(110, 8, 14), (168, 20, 20), (222, 44, 24), (250, 104, 40), (255, 186, 84)]
    for y in range(18):
        for x in range(18):
            c = im.getpixel((x, y))
            if c[3] and max(c[:3]) > 8: im.putpixel((x, y), ton(feu, lum(c), .30, .88) + (255,))
    pose = Image.new("RGBA", (18, 18)); cx, cy, a = 6.2, 11.4, math.radians(45)
    for y in range(18):
        for x in range(18):
            dx, dy = x + .5 - cx, y + .5 - cy; u, v = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
            if abs(u) <= 3.6 and abs(v) <= 4.8 and not (abs(u) > 2.9 and abs(v) > 4.1): pose.putpixel((x, y), (PAPIER[0] if v > 3.9 or u > 2.8 else PAPIER[3] if v < -3.7 or u < -2.7 else PAPIER[1 + (x * 5 + y * 3) % 7 // 5]) + (255,))
    for y in range(18):
        for x in range(18):
            if not pose.getpixel((x, y))[3] and any(0 <= x + i < 18 and 0 <= y + j < 18 and pose.getpixel((x + i, y + j))[3] for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))): im.putpixel((x, y), (0, 0, 0, 255))
    im.alpha_composite(pose)
    for j, l in enumerate((".r.r.", "rrrrr", "rrrrr", ".rrr.", "..r..")):
        for i, q in enumerate(l):
            if q == "r": im.putpixel((4 + i, 9 + j), (ROUGE[2] if i + j < 2 else ROUGE[0] if i + j > 5 else ROUGE[1]) + (255,))
    return im


def boule():
    """des cartes serrees en boule autour d'une braise"""
    n, c = 17, 8.5; v = V(n, n, n); r = random.Random(7); points = []
    for i in range(26):
        z = 1 - (i + .5) * 2 / 26; a = i * 2.39996; q = math.sqrt(1 - z * z); points.append((q * math.cos(a), q * math.sin(a), z))
    for x in range(n):
        for y in range(n):
            for z in range(n):
                p = [k + .5 - c for k in (x, y, z)]; d = math.hypot(*p)
                if d > 7.9 or d < 5.4: continue
                u = [k / d for k in p]; i = max(range(26), key=lambda k: sum(a * b for a, b in zip(points[k], u))); m = points[i]
                e = (-m[1], m[0], 0) if abs(m[2]) < .95 else (1, 0, 0); s = math.hypot(*e); e = [k / s for k in e]
                f = (m[1] * e[2] - m[2] * e[1], m[2] * e[0] - m[0] * e[2], m[0] * e[1] - m[1] * e[0])
                g, h = sum(a * b for a, b in zip(p, e)), sum(a * b for a, b in zip(p, f))
                if abs(g) <= 1.7 and abs(h) <= 2.4 and d > 6.2:
                    v.p(x, y, z, (ROUGE[1] if i % 2 else ENCRE[1]) if abs(g) < .75 and abs(h) < .95 else PAPIER[0] if h > 1.6 else PAPIER[1 + r.randrange(3)])
                elif d <= 7.2: v.p(x, y, z, [(120, 8, 8), (196, 20, 10), (244, 60, 22), (255, 132, 48)][r.choice((0, 1, 1, 2, 2, 3))])
    return v


def relie(chemin):
    """un modele de livre du jeu (le noir, a ferrures), repeint"""
    v = lire(chemin); haut = v.s
    for k, c in list(v.d.items()):
        c = tuple(int(q) for q in c[:3]); r, g, b = c
        if r > 150 and g > 110 and b > 70 and r - b < 120: continue      # les pages
        v.d[k] = OR[3 if lum(c) > .55 else 2] if r > g * 1.15 and g > b * 1.6 and r > 110 else ton(VIN, lum(c), .05, .75)
    return v


def sertit(v, axe):
    """la carte et son coeur, sur le plat du livre ; axe : celui qui traverse le livre"""
    autres = [k for k in range(3) if k != axe]; w, h = v.s[autres[0]], v.s[autres[1]]
    motif = ["ooooo", "oWWWo", "orWro", "orrro", "oWrWo", "oWWWo", "ooooo"]
    if w > 12: motif = ["ooooooooo", "oWWWWWWWo", "oWrrWrrWo", "oWrrrrrWo", "oWrrrrrWo", "oWWrrrWWo", "oWWWrWWWo", "oWWWWWWWo", "ooooooooo"]
    teintes = {"o": OR[2], "W": PAPIER[3], "r": ROUGE[1]}
    for cote in ((min, max) if axe != 2 else (min,)):
        for j, l in enumerate(motif):
            for i, q in enumerate(l):
                a, b = (w - len(l)) // 2 + i, (h - len(motif)) // 2 + j
                pile = [k for k in v.d if k[autres[0]] == a and k[autres[1]] == b]
                if pile: v.d[cote(pile, key=lambda k: k[axe])] = teintes[q]
    return v


L = open(BASE + "/models/models.txt").read().split("\n")
for nom, im in (("livre_meteore", livre()),): im.resize((36, 36), 0).save(f"{JEU}/items/images/mod/{nom}.png")
sort().resize((36, 36), 0).save(f"{JEU}/items/images/spells/meteor_card.png")
M = {"cs_meteore": boule(), "cs_livre": sertit(relie(f"{BASE}/{L[71].strip()}"), 1), "cs_livre_fp": sertit(relie(f"{BASE}/{L[837].strip()}"), 2)}
for nom, v in M.items(): v.ecrit(f"{JEU}/models/mod/{nom}.vox"); print(nom, v.s, len(v.d))
