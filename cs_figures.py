"""House of Cards : les faces des cartes geantes, 64 x 96 pixels (deux blocs sur trois). Rois, dames, valets, as et points.
Les figures sont dessinees a la main, moitie gauche seulement : le jeu de cartes est symetrique, et la moitie du bas est celle du haut retournee.
usage, pour voir seulement : python cs_figures.py <dossier du jeu> planche.png"""
import math, sys
from PIL import Image
from cs_geantes import Toile, carton, signe, PAPIER, ENCRE, RUBIS, CHAIR, LIN, NOIR
from cs_tuiles import OR, NUIT, GRENAT, FEUTRE, AMBRE, ACAJOU, VIN
BLOND = [(70, 40, 18), (116, 72, 28), (160, 108, 44), (200, 146, 66), (230, 188, 104)]
ROUX = [(46, 18, 12), (82, 32, 18), (120, 52, 26), (158, 78, 36), (194, 112, 56)]
GRIS = [(58, 54, 66), (96, 90, 102), (138, 132, 142), (176, 170, 176), (212, 206, 206)]
PETITS = {"h": ".##...##. ####.#### ######### ######### .#######. ..#####.. ...###... ....#....", "s": "....#.... ...###... ..#####.. .#######. ######### ######### .##.#.##. ....#.... ...###...",
    "c": "...###... ..#####.. ...###... .##.#.##. ######### ######### .##.#.##. ....#.... ...###...", "d": "....#.... ...###... ..#####.. .#######. ..#####.. ...###... ....#...."}
JOKER = """
...................
......ooo..........
.....oGGgo....ooooo
.....oGggo.ooo11111
......ooooo11111111
.....o1111111111111
....o11112222111111
....o122ooo22211111
.....oo....o2221111
...........o2221111
............o222111
..........oGGGGGGGG
.........ooggRggRgg
........oooooooooooo
.......oWWWWWWWWWWW
......oWWWWWWWWWWWW
.....ooWWoooooWWWWW
.....oWWWWWeeWWWWWW
.....oWWWRWeeWWWWWW
.....owWRRRWWWWWvWW
.....owwWRWWWWWWvvW
.....oowwWWWWWWWWWv
.....omowwWWWWWWWWW
......ommooWWWWWWWW
.......ommWoooooooo
.......ovmmWeWWeWWe
........ovmmmmWeWWe
.........oovmmmmmmm
...oo...ooovwwwwwww
..oWWoooWWooovvvvvv
.oWWWWoWWWWoooooooo
.owWWwwWWwwoWWWooWW
..owwwowwwwoWWWWoWW
...ooo.owwwowwwwwww
........ooooowwwoww
.............ooo.oo"""
CHIFFRES = {"A": "..##.. ..##.. .####. .#..#. ##..## ##..## ###### ##..## ##..##", "K": "##..## ##.##. ####.. ###... ###... ####.. ##.##. ##..## ##..##", "Q": ".####. ##..## ##..## ##..## ##..## ##.### ##..## .####. ...###", "J": "..#### ...##. ...##. ...##. ...##. ##.##. ##.##. ##.##. .###..",
    "10": "#..### ##.#.# .#.#.# .#.#.# .#.#.# .#.#.# .#.#.# .#.#.# .#.###", "7": "###### ###### ....## ...##. ...##. ..##.. ..##.. .##... .##...", "9": ".####. ##..## ##..## ##..## .##### ....## ....## ...##. .###.."}
# . papier ou fond ; o trait ; G g d or clair, moyen, sombre ; S s k peau ; H h j cheveux ; W w v barbe et hermine ; e oeil ; m bouche ; R rubis ; 1 2 3 la couleur de la robe ; 4 5 6 la seconde
ROI = """
..................o
.................oG
.........o.......oG
........oGo.....ogG
..o.....oGgo....ogg
.oGo...oGggo...oGgg
.oGgo..oGgggo.oGggR
.oGggooGggggooGgggR
.oGgggggggggggggggg
.oGgggggdggggggdggg
.oooooooooooooooooo
.oGGGGGGGGGGGGGGGGG
.ogggRRggg55gggRRgg
.ogggRRggg55gggRRgg
.oddddddddddddddddd
..ooooooooooooooooo
..oHhhjkksssssssSSS
.oHhhjhjksssssSSSSS
.oHhjhhjksoooossSSS
.oHhhjhjkSsWeessSSS
.oHhjhhjksSssssksSS
.oHhhjhjkssSSSsksSS
..oHhhjhjkssSSSkkss
..oHhjhhjkwWWWwwkkk
.oHhhjhjhWWwwwwWWww
.oHhjhhjWWwwvwwwwmm
.oHhhjhjWwwvwwvwwwm
..oHhjhjWwvwwwvwwww
..oohhjoWwvwwvwwwvw
....ooooWwwvwwvwwvw
.......oWvwwvwwvwww
........ovwwvwwvwwv
.........ovwwvwvwwv
..........oovwwvwwv
............oovvwvv
..............ooovo"""
DAME = """
...................
..................o
.........o.......oG
...o....oGo.....oGg
..oGo..oGggo...oGgR
..oGgooGgggooooGggR
...oGggggggggGggggg
...oGGGGGGGGGGGGGGG
...ogg5gggRgggg5ggg
...oddddddddddddddd
..oohhoooooooooooooo
.oHHhhhjjkkkkkkkkkk
oHHhhhjjksssssssSSS
oHhhhjjksssjjjjSSSS
oHhhjjksssSSSSSSSSS
oHhhjjkssoooooSSSSS
oHhhjjksssWeeWSSSSS
oHhhhjjkssWeeWSSSSS
oHHhhhjksssssSSSkSS
.oHhhhjjkRRSSSSSSkk
.oHHhhhjkRRSSSSSSSS
..oHhhhjjkssSSSSSmm
..oHHhhhjjkssSSSSSm
...oHhhhhjjkksSSSSS
..oHHhhhhhjjokkssss
.oHHhhhhhhhjjokkkkk
.oHhhhhhhhhhjjoksss
.oHhhhhhhhhhhjoksSS
.oHhhhhhhhhhjoksSSS
..oHhhhhhhhjoksSSSS
...oohhhhhooksSSSSS
.....oooooGooksSSSS
........oGgGgooksss
.........ooGgGgoooG
...........ooGgGgGg
.............oooGgR"""
VALET = """
...................
........oooo.......
......oo1111oooo...
....oo11111111112oo
...o11111111122222o
..o1111111112222222
..o1111111222222222
.oGGGGGGGGGGGGGGGGG
.ogggggggRRggggggRR
.oddddddddddddddddd
..oooooooooooooooooo
..oHhhhjksssssssSSS
..oHhhjhjkssssSSSSS
..oHhjhhjksooossSSS
..oHhhjhjkSWeessSSS
..oHhjhhjksSssssksS
..oHhhjhjkssSSSsksS
..oHhjhhjkssSSSSkks
..oHhhjhjkkssjjjjkk
..oHhjhhjhkssssSSmm
..oHhhjhjhkkssSSSSm
...oHhhjhjhkkssSSSS
...oHhjhhjhjokksSSS
....oHhhjhhjooookkk
.....oohhjjo.oWWooo
.......oooo.oWwwWww
...........oWwwvWww
..........oWwwvoWww
...........oovo.oww
.............o...oo"""
def grille(t): return [l for l in t.strip("\n").split("\n")]
def robe(t, x0, y0, l, h, un, deux, motif, genre):  # les epaules et la robe : une etole au milieu, des bandes brodees de part et d'autre
    for y in range(h):
        bord = {"roi": max(0, 7 - y * 1.3), "dame": max(0, 8 - y * 1.1), "valet": max(0, 9 - y * 1.2), "joker": max(0, 8 - y * 1.2)}[genre]
        for x in range(l):
            u = min(x, l - 1 - x); gauche = x < l / 2; c = l / 2 - .5 - u
            if u < bord: continue
            if u < bord + 1: t.p(x0 + x, y0 + y, NOIR, 0); continue
            if c < 4.2: q = (OR, 2.9 if (x + y) % 4 else 1.7) if c < 1 else (deux, 2.4 if gauche else 1.5)
            elif c < 5.2: q = (OR, 3.0 if gauche else 1.6)
            elif c < 12: q = (un, (2.7 if (x + y) % 6 < 3 else 1.9) - (0 if gauche else .8))
            elif c < 13: q = (OR, 2.8 if gauche else 1.4)
            else: q = (deux, (2.2 if y % 5 else .8) - (0 if gauche else .6))
            t.p(x0 + x, y0 + y, *q)
def hermine(t, x0, y0, l):  # le col blanc mouchete
    for x in range(l):
        u = min(x, l - 1 - x)
        for y in range(3 + int(u > 6) + int(u > 12), 9 + (u > 4) + int((u / 4) % 2 < 1)):
            if u < 2 or (u < 5 and y < 5): continue
            t.p(x0 + x, y0 + y, LIN, 3.4 - (1.4 if y > 8 else 0) - .6 * (x > l / 2)); 
            if (x * 2 + y * 5) % 13 == 0: t.p(x0 + x, y0 + y, ENCRE, 1)
def figure(genre, c, graine, cheveux, peau=CHAIR):
    im = Toile(38, 42, graine, PAPIER, 3.0); rouge = c in "hd"
    un, deux = {"s": (NUIT, GRENAT), "h": (RUBIS, NUIT), "c": (FEUTRE, GRENAT), "d": (AMBRE, RUBIS)}[c]
    bas = {"roi": 24, "dame": 27, "valet": 25, "joker": 28}[genre]; robe(im, 0, bas, 38, 42 - bas, un, deux, c, genre)
    if genre == "roi": hermine(im, 0, 22, 38)
    sens = {"o": (NOIR, 0), "G": (OR, 3.9), "g": (OR, 2.8), "d": (OR, 1.3), "S": (peau, 3.5), "s": (peau, 2.6), "k": (peau, 1.5), "H": (cheveux, 3.4), "h": (cheveux, 2.4), "j": (cheveux, 1.2), "W": (cheveux if genre == "roi" else LIN, 3.9), "w": (cheveux if genre == "roi" else LIN, 3.1), "v": (cheveux if genre == "roi" else LIN, 2.0),
            "e": (ENCRE, .6), "m": (RUBIS, 1.8), "R": (RUBIS, 2.9), "1": (un, 3.0), "2": (un, 1.9), "3": (un, .8), "4": (deux, 3), "5": (NUIT, 3.4), "6": (deux, 1)}
    for j, ligne in enumerate(grille({"roi": ROI, "dame": DAME, "valet": VALET, "joker": JOKER}[genre])):
        for i, q in enumerate(ligne[:19]):
            if q == ".": continue
            tons, v = sens[q]; im.p(i, j + 1, tons, v); im.p(37 - i, j + 1, deux if genre == "joker" and q in "123" else tons, v - (.7 if tons in (OR, cheveux, peau, un) else 0))   # le cote droit est a l'ombre
    return im
def plume(t, un):  # la plume du valet
    for k in range(13):
        x = 29 + int(5 * math.sin(k * .16)); y = 10 - k // 1
        for d in range(-2, 3):
            if abs(d) <= 2 - (k > 9): t.p(x + d + k // 4, y + 1, LIN, 3.4 - .7 * abs(d) - .2 * (k % 3))
def index(t, x0, y0, n, c, retourne=False):  # le chiffre et sa couleur, dans le coin
    tons = RUBIS if c in "hd" else ENCRE; g = CHIFFRES[n].split()
    for j, l in enumerate(g):
        for i, q in enumerate(l):
            if q == "#": t.p(x0 + i, y0 + j, tons, 2.6 if j < 4 else 1.9)
    petit(t, x0 - 1, y0 + 11, c, tons)
def petit(t, x0, y0, c, tons):
    g = PETITS[c].split()
    for j, l in enumerate(g):
        for i, q in enumerate(l):
            if q == "#": t.p(x0 + i, y0 + j, tons, 3.2 if not (j and i and g[j - 1][i] == "#" and l[i - 1] == "#") else 1.7)
def retourne(t, source, x0, y0, x1, y1):  # la moitie du bas est celle du haut, tete en bas
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1): t.p(63 - x, 95 - y, source.t[y][x], source.v[y][x])
def face(n, c, graine, genre=None, cheveux=None, peau=CHAIR):
    t = Toile(64, 96, graine, NOIR, 0); carton(t, 1, 1, 62, 94, 4); rouge = c in "hd"; tons = RUBIS if rouge else ENCRE
    if genre:
        f = figure(genre, c, graine, cheveux, peau)
        if genre == "valet": plume(f, None)
        for y in range(42):
            for x in range(38): t.p(13 + x, 6 + y, f.t[y][x], f.v[y][x]) if not (f.t[y][x] is PAPIER) else None
        for y in range(5, 48):                                                          # le filet du cadre
            for x in (12, 51): t.p(x, y, tons, 2.4)
        for x in range(12, 52): t.p(x, 5, tons, 2.4)
        for x in range(13, 51): t.p(x, 47, OR, 2.6); t.p(x, 46, NOIR, 0)
    elif n == "A":
        L, H = (42, 50) if c == "h" else (46, 54); t.relief(c, 32, 47, L, H, tons, 2.1, None, 1.5)
        for k, (r, v) in enumerate(((.66, 3.0), (.60, .6))):                              # un filet grave dans la masse, puis une petite couleur au coeur
            for y in range(16, 80):
                for x in range(6, 58):
                    d = lambda a, b: signe(c, (a + .5 - 32) / (L / 2 * r), (47 - b - .5) / (H / 2 * r))
                    if d(x, y) and not (d(x - 1, y) and d(x + 1, y) and d(x, y - 1) and d(x, y + 1)): t.p(x, y, OR if k == 0 else tons, v)
        t.relief(c, 32, 45, 14, 16, OR, 2.6, NOIR)
    else:
        place = {"10": [(x, y) for x in (22.5, 43.5) for y in (15, 37)] + [(33, 26), ], "9": [(x, y) for x in (22.5, 43.5) for y in (15, 37)], "7": [(x, y) for x in (22, 42) for y in (20, )] + [(32, 33), ]}[n]
        for x, y in place: t.relief(c, x, y, *((14, 15) if n == "7" else (13, 14)), tons, 2.3)
        if n == "7":
            for x in (22, 42): t.relief(c, x, 47.5, 14, 15, tons, 2.3)
    if n == "JOKER":
        for k, l in enumerate(("..# ..# ..# #.# .#.", ".#. #.# #.# #.# .#.", "#.# #.# ##. #.# #.#", "### #.. ##. #.. ###", "##. #.# ##. #.# #.#")):
            for j, r in enumerate(l.split()):
                for i, q in enumerate(r):
                    if q == "#": t.p(6 + i, 7 + 7 * k + j, tons, 2.4)
    else: index(t, 5, 6, n, c)
    if genre or n in "10 9 7": retourne(t, t, 4, 4, 59, 47 if genre else 46 if n != "7" else 39)
    else: retourne(t, t, 4, 5, 12, 25)
    if n == "9": t.relief(c, 32, 47.5, 13, 14, tons, 2.3)
    return t.image(.34)
def figures():
    return [("roi_pique", face("K", "s", 401, "roi", GRIS)), ("dame_coeur", face("Q", "h", 402, "dame", BLOND)), ("valet_trefle", face("J", "c", 403, "valet", ROUX)), ("roi_carreau", face("K", "d", 404, "roi", ROUX)),
            ("as_pique", face("A", "s", 405)), ("dix_coeur", face("10", "h", 406)), ("sept_carreau", face("7", "d", 407)), ("joker", face("JOKER", "h", 409, "joker", GRIS))]
if __name__ == "__main__":
    F = figures(); k = 6; P = Image.new("RGB", (4 * (64 * k + 8), 2 * (96 * k + 8)), (70, 30, 36))
    for i, (n, im) in enumerate(F): P.paste(im.convert("RGB").resize((64 * k, 96 * k), 0), ((i % 4) * (64 * k + 8), (i // 4) * (96 * k + 8)))
    P.save(sys.argv[2]); print(P.size)
