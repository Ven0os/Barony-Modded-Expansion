"""Ring of Wealth : l'icone (18 x 18 pixels d'art) et le modele 3D. Un anneau d'acier uni, l'interieur dore ; la forme est celle d'un anneau du jeu.
usage : python anneau_or.py <dossier du jeu avec le mod complet> <dossier de sortie>"""
import colorsys, math, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from PIL import Image
from voxel import V, lire, vue
JEU, SORTIE = sys.argv[1:3]
OR = [(74, 38, 14), (134, 76, 18), (196, 128, 30), (236, 184, 62), (255, 236, 150)]
AC = [(40, 44, 66), (74, 84, 110), (112, 126, 148), (158, 174, 188), (214, 226, 230)]
def lum(c): return .3 * c[0] + .59 * c[1] + .11 * c[2]
def icone():
    s = Image.open(f"{JEU}/items/images/Ring5.png").convert("RGBA").resize((18, 18), Image.NEAREST); o = s.copy()
    P = [(x, y) for y in range(18) for x in range(18) if s.getpixel((x, y))[3] > 40 and max(s.getpixel((x, y))[:3]) > 26]
    tons = sorted({lum(s.getpixel(p)) for p in P})
    for p in P: o.putpixel(p, AC[min(4, int(tons.index(lum(s.getpixel(p))) / max(1, len(tons) - 1) * 5))] + (255,))
    for y in range(18):  # la face interieure, en bandes lisses
        for x in range(18):
            c = s.getpixel((x, y)); m = max(c[:3]); terne = colorsys.rgb_to_hsv(*[q / 255 for q in c[:3]])[1] < .25
            if c[3] > 40 and x + y > 16 and ((terne and m > 20) or (m > 26 and lum(c) < 34)):
                k = (x - 7.5) ** 2 + (y - 7.5) ** 2; o.putpixel((x, y), OR[0 if y < 6 or x < 7 else 1 if k < 20 else 2 if y < 9 or x < 9 else 3] + (255,))
    return o.resize((36, 36), Image.NEAREST)
def modele():  # debout et petit, comme l'anneau du jeu (3 cubes de large) : 5 cubes, acier dehors, or dedans
    v = V(5, 1, 5)
    for x in range(5):
        for z in range(5):
            if x in (0, 4) and z in (0, 4): continue
            if x in (0, 4) or z in (0, 4): c = AC[4] if x + z < 3 else AC[3] if x + z < 5 else AC[2] if x + z < 6 else AC[1]
            elif (x, z) == (2, 2): c = (40, 40, 40)
            else: c = OR[4] if x + z < 3 else OR[3] if x + z < 5 else OR[2]
            v.p(x, 0, z, c)
    return v
os.makedirs(SORTIE, exist_ok=True); icone().save(SORTIE + "/anneau_or.png"); modele().ecrit(SORTIE + "/anneau_or.vox")
o = Image.new("RGBA", (1240, 320), (58, 38, 32, 255)); o.alpha_composite(icone().resize((288, 288), 0), (10, 10))
for k, m in enumerate((vue(lire(f"{JEU}/models/items/Ring1.vox"), 24), vue(modele(), 24), vue(modele(), 24, True))): o.alpha_composite(m.convert("RGBA"), (330 + 300 * k, 20))
o.save(SORTIE + "/planche.png")
