"""Icones refaites ou ajoutees : l'Arc-eventail, le sept entre les dents, l'effet Lucky Seventh.  usage : python dents_icones.py <jeu avec le mod> <jeu d'origine> [planche.png]"""
import sys, os, random
JEU, BASE, PLANCHE = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None
sys.argv = [sys.argv[0], JEU]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cs_icones as I, cartes as C
from PIL import Image
def dents():  # un vrai sept de coeur, bien droit : le chiffre dans le coin et un seul coeur, comme les cartes du jeu de cartes
    d = C.Dessin(18, 18); r = random.Random(4)
    for y in range(16):
        for x in range(12):
            if (x in (0, 11)) and (y in (0, 15)): continue
            q = r.random(); c = C.PAPIER[2] if q < .1 else C.PAPIER[1] if q > .9 else C.PAPIER[0]
            d.p(3 + x, 1 + y, C.OMBRE if x == 11 or y == 15 else (250, 240, 214) if x == 0 or y == 0 else c)
    T = {"1": C.ROUGE[0], "2": C.ROUGE[1], "3": C.ROUGE[2]}
    for x0, y0, forme in ((5, 3, ["11112", "11122", "...22", "..22.", "..23."]), (6, 9, [".12.22.", "1122222", "1222223", ".22223.", "..223..", "...3..."])):
        for y, l in enumerate(forme):
            for x, q in enumerate(l):
                if q in T: d.p(x0 + x, y0 + y, T[q])
    return I.contour(d.im)
def sept():  # le sept d'or des machines a sous
    d = C.Dessin(16, 16)
    forme = ["1111111111", "1222222223", "1222222233", "13333.2223", "....12223.", "...12223..", "...12223..", "..12223...", "..12223...", "..12223...", "..13333..."]
    T = {"1": C.OR[0], "2": C.OR[1], "3": C.OR[2]}
    for j, l in enumerate(forme):
        for i, q in enumerate(l):
            if q in T: d.p(3 + i, 2 + j, T[q])
    return I.contour(d.im)
def double(im): return im.resize((im.width * 2, im.height * 2), 0)
F = {"items/images/mod/cs_arc.png": I.arc(), "items/images/mod/cs_dents.png": dents(), "images/ui/mod/cs_sept.png": sept()}
for n, im in F.items(): double(im).save(f"{JEU}/{n}")
if PLANCHE:
    L = [f"{JEU}/{n}" for n in F] + [f"{BASE}/items/images/{n}.png" for n in ("Shortbow", "longbow", "mouthrose", "mouthknife", "Meat")] + [f"{BASE}/images/ui/HUD/statusfx/{n}.png" for n in ("regen_mp", "thorns", "resist_magic")] + [f"{JEU}/images/ui/mod/{n}.png" for n in ("cs_joker", "cs_pari")] + [f"{JEU}/items/images/mod/cs_paquet.png"]
    P = Image.new("RGB", (len(L) * 190 // 2 + 10, 460), (70, 60, 56))
    for i, p in enumerate(L):
        im = Image.open(p).convert("RGBA"); g = im.resize((im.width * 5, im.height * 5), 0); x, y = i % 7 * 190 // 1 % P.width, i // 7 * 230
        P.paste(g, (x + 5, y + 5), g); P.paste(im, (x + 5, y + 190), im)
    P.save(PLANCHE)
