"""Les images de cartes du Cardsharp : 52 cartes en deux tailles, dos, atouts, tapis de la table.
usage : python cartes.py <dossier images> [planche.png]     (un pixel d'art = 2 pixels d'image)"""
import os, random, sys
from PIL import Image
S7 = {  # couleurs en 7 x 7
 "s": "...#... ..###.. .#####. ####### ####### ##.#.## ..###..", "h": ".##.##. ####### ####### ####### .#####. ..###.. ...#...",
 "c": "..###.. ..###.. ##.#.## ####### ##.#.## ...#... ..###..", "d": "...#... ..###.. .#####. ####### .#####. ..###.. ...#..."}
S5 = {"s": "..#.. .###. ##### ##### ..#..", "h": ".#.#. ##### ##### .###. ..#..", "c": "..#.. .###. ##.## ##### ..#..", "d": "..#.. .###. ##### .###. ..#.."}
S13 = {
 "s": "......#...... .....###..... ....#####.... ...#######... ..#########.. .###########. ############# ############# ############# .####.#.####. ..##..#..##.. .....###..... ....#####....",
 "h": "..###...###.. .#####.#####. ############# ############# ############# ############# .###########. ..#########.. ...#######... ....#####.... .....###..... ......#......",
 "c": ".....###..... ....#####.... ...#######... ...#######... ....#####.... .###.###.###. ############# ############# ############# .###..#..###. ......#...... .....###..... ....#####....",
 "d": "......#...... .....###..... ....#####.... ...#######... ..#########.. .###########. ############# .###########. ..#########.. ...#######... ....#####.... .....###..... ......#......"}
COIFFES = {  # G or, C couleur de la carte, O pierre
 11: "..........W.. ........WWW.. .......WWW... ......WWCC... ....CCCWCCC.. ...CCCCCCCCC. ...CCCCCCCCC. ..GGGGGGGGGG. CCCCCCCCCCCCC .CCCCCCCCCCC.",
 12: "......O...... .....GGG..... ..O..GOG..O.. ..G..GGG..G.. O.GG.GGG.GG.O G.GGGGGGGGG.G GGGOGGCGGOGGG .GGGGGGGGGGG. ..CCCCCCCCC..",
 13: "......O...... O....GGG....O GG...GGG...GG GGG.GGGGG.GGG GGGGGGCGGGGGG GGGGGCCCGGGGG GGGGGGCGGGGGG CCCCCCCCCCCCC GOGGOGGGOGGOG GGGGGGGGGGGGG"}
CH5 = {"A": ".###. ##.## ##.## ##### ##.## ##.## ##.##", "2": "####. ...## ...## .###. ##... ##... #####", "3": "####. ...## ...## .###. ...## ...## ####.", "4": "##.## ##.## ##.## ##### ...## ...## ...##",
 "5": "##### ##... ##... ####. ...## ...## ####.", "6": ".#### ##... ##... ####. ##.## ##.## .###.", "7": "##### ...## ...## ..##. ..##. .##.. .##..", "8": ".###. ##.## ##.## .###. ##.## ##.## .###.",
 "9": ".###. ##.## ##.## .#### ...## ...## ####.", "10": "#.### #.#.# #.#.# #.#.# #.#.# #.#.# #.###", "J": "..### ...## ...## ...## ...## ##.## .###.", "Q": ".###. ##.## ##.## ##.## ##.## ##.#. .##.#", "K": "##..# ##.#. ####. ###.. ####. ##.#. ##..#"}
CH3 = {"A": ".#. #.# ### #.# #.#", "2": "##. ..# .#. #.. ###", "3": "##. ..# .#. ..# ##.", "4": "#.# #.# ### ..# ..#", "5": "### #.. ##. ..# ##.", "6": ".## #.. ### #.# ###", "7": "### ..# .#. .#. .#.", "8": "### #.# ### #.# ###",
 "9": "### #.# ### ..# ##.", "10": "#.### #.#.# #.#.# #.#.# #.###", "J": "..# ..# ..# #.# .#.", "Q": "### #.# #.# ### ..#", "K": "#.# #.# ##. #.# #.#"}
NOMS = {1: "A", 11: "J", 12: "Q", 13: "K", **{i: str(i) for i in range(2, 11)}}
PAPIER = [(236, 219, 184), (228, 208, 170), (243, 230, 200)]; BORD = (168, 132, 92); OMBRE = (188, 160, 124); NOIR = (0, 0, 0)
ROUGE = [(232, 74, 62), (184, 34, 44), (120, 18, 40)]; ENCRE = [(92, 86, 124), (46, 42, 66), (24, 20, 38)]
OR = [(255, 226, 120), (226, 168, 58), (150, 96, 36)]; PIERRE = {"r": [(120, 214, 236), (52, 140, 196)], "n": [(255, 120, 96), (204, 44, 52)]}
def grille(t): return t.split()
class Dessin:
    def __init__(s, l, h, graine=0): s.im = Image.new("RGBA", (l, h)); s.r = random.Random(graine)
    def p(s, x, y, c):
        if 0 <= x < s.im.width and 0 <= y < s.im.height: s.im.putpixel((x, y), tuple(c[:3]) + (255,))
    def fond(s, x0, y0, x1, y1, tons, taux=.16):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): q = s.r.random(); s.p(x, y, tons[1] if q < taux else tons[2] if q > 1 - taux * .7 else tons[0])
    def forme(s, t, x, y, tons, plat=False):  # volume : clair en haut a gauche, sombre en bas a droite
        g = grille(t); h, l = len(g), max(map(len, g))
        def plein(i, j): return 0 <= j < h and 0 <= i < len(g[j]) and g[j][i] != "."
        for j in range(h):
            for i in range(len(g[j])):
                if not plein(i, j): continue
                c = tons[1]
                if not plat:
                    if not plein(i + 1, j) or not plein(i, j + 1): c = tons[2]
                    elif not plein(i - 1, j) or not plein(i, j - 1): c = tons[0]
                s.p(x + i, y + j, c)
    def double(s): return s.im.resize((s.im.width * 2, s.im.height * 2), Image.NEAREST)
def carton(d, l, h, tons=PAPIER, bord=BORD, ombre=OMBRE):
    for y in range(h):
        for x in range(l):
            coin = (x in (0, l - 1)) and (y in (0, h - 1))
            if coin: continue
            if x in (0, l - 1) or y in (0, h - 1): d.p(x, y, NOIR)
    d.fond(1, 1, l - 2, h - 2, tons, .10)
    for y in range(1, h - 1): d.p(l - 2, y, ombre)
    for x in range(1, l - 1): d.p(x, h - 2, ombre)
def tons_de(c): return ROUGE if c in "hd" else ENCRE
def petite(c, v):
    d = Dessin(15, 20, v * 7 + ord(c)); carton(d, 15, 20); t = tons_de(c); n = NOMS[v]
    d.forme(CH3[n], 2, 2, [t[1]] * 3); d.forme(S7[c], 5, 10, t); return d
def grande(c, v):
    l, h = 27, 38; d = Dessin(l, h, v * 31 + ord(c)); carton(d, l, h); t = tons_de(c); n = NOMS[v]
    coin = Dessin(l, h); coin.forme(CH5[n], 3, 3, [t[1], t[1], t[2]]); coin.forme(S5[c], 3, 11, [t[1], t[1], t[2]])
    d.im.alpha_composite(coin.im); d.im.alpha_composite(coin.im.rotate(180))
    if v in COIFFES:
        g = grille(COIFFES[v]); y0 = 13 + (12 - len(g)) // 2 - 0; pierre = PIERRE["r" if c in "hd" else "n"]
        plein = lambda i, j: 0 <= j < len(g) and 0 <= i < 13 and g[j][i] != "."
        for j, ligne in enumerate(g):
            for i, q in enumerate(ligne):
                if q == ".": continue
                tt = {"G": OR, "C": t, "W": [(250, 244, 232), (214, 204, 200), (150, 138, 150)], "O": [pierre[0], pierre[0], pierre[1]]}[q]
                d.p(7 + i, y0 + j, tt[2] if not plein(i, j + 1) or not plein(i + 1, j) else tt[0] if not plein(i, j - 1) or not plein(i - 1, j) else tt[1])
        d.forme(S5[c], 11, y0 - 7, [t[0], t[1], t[2]])
    else: d.forme(S13[c], 7, 12, t)
    if v == 1:  # l'as : son signe est cerne d'or
        g = grille(S13[c]); plein = lambda i, j: 0 <= j < len(g) and 0 <= i < 13 and g[j][i] != "."
        for j in range(-1, len(g) + 1):
            for i in range(-1, 14):
                if not plein(i, j) and any(plein(i + a, j + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): d.p(7 + i, 12 + j, OR[1] if i + j < 12 else OR[2])
    return d
VERT = [(38, 82, 70), (32, 72, 62), (45, 92, 77)]; BRIQUE = [(122, 26, 44), (106, 20, 40), (140, 36, 50)]
def dos(l, h):
    d = Dessin(l, h, 5); carton(d, l, h); m = 2 if l < 20 else 3
    d.fond(m, m, l - 1 - m, h - 1 - m, BRIQUE)
    for y in range(m, h - m):
        for x in range(m, l - m):
            if x in (m, l - 1 - m) or y in (m, h - 1 - m): d.p(x, y, OR[1] if (x == m or y == m) else OR[2])
            elif (x + y - l // 2 - h // 2) % 6 == 0 or (x - y - l // 2 + h // 2) % 6 == 0: d.p(x, y, (168, 60, 58))
    if l > 20:
        cx, cy = l // 2, h // 2
        for y in range(-7, 8):
            for x in range(-7, 8):
                if abs(x) + abs(y) <= 7: d.p(cx + x, cy + y, NOIR if abs(x) + abs(y) == 7 else BRIQUE[1])
        d.forme(S7["d"], cx - 3, cy - 3, OR)
    else: d.forme(S5["d"], l // 2 - 2, h // 2 - 2, OR)
    return d
def vide(l, h):  # un emplacement marque dans le tapis
    d = Dessin(l, h)
    for y in range(h):
        for x in range(l):
            if x in (0, l - 1) and y in (0, h - 1): continue
            bord = x in (0, l - 1) or y in (0, h - 1)
            d.p(x, y, (20, 46, 42) if bord and (x == 0 or y == 0) else (62, 118, 96) if bord else (27, 61, 54))
    return d
def cadre(l, h, tons=OR):  # la carte choisie : lisere d'or autour
    d = Dessin(l + 4, h + 4)
    for y in range(h + 4):
        for x in range(l + 4):
            e = min(x, y, l + 3 - x, h + 3 - y)
            if (x in (0, l + 3)) and (y in (0, h + 3)): continue
            if e == 0: d.p(x, y, NOIR)
            elif e == 1: d.p(x, y, tons[0] if x == 1 or y == 1 else tons[2])
    return d
# les atouts : cadre d'or, fond de couleur, un grand signe
ATOUTS = {"s": ([(66, 60, 104), (54, 48, 90), (80, 74, 120)], [(236, 240, 252), (164, 172, 206), (98, 100, 146)]), "h": ([(118, 22, 40), (100, 16, 36), (138, 34, 46)], [(255, 168, 146), (240, 82, 74), (166, 28, 48)]),
 "c": ([(30, 84, 58), (24, 70, 50), (40, 100, 68)], [(206, 244, 150), (124, 196, 84), (56, 124, 66)]), "d": ([(28, 74, 118), (22, 62, 102), (38, 90, 136)], [(190, 246, 255), (88, 196, 240), (36, 112, 186)]),
 "w": ([(58, 40, 84), (48, 32, 72), (72, 52, 100)], OR)}
def atout(c):
    l, h = 27, 38; d = Dessin(l, h, ord(c)); carton(d, l, h, ATOUTS[c][0], bord=OR[1], ombre=OR[2])
    for y in range(1, h - 1):
        for x in range(1, l - 1):
            if x in (1, 2, l - 3, l - 2) or y in (1, 2, h - 3, h - 2): d.p(x, y, OR[0] if x == 1 or y == 1 else OR[2] if x == l - 2 or y == h - 2 else OR[1])
    for x, y in ((3, 3), (l - 4, 3), (3, h - 4), (l - 4, h - 4)): d.p(x, y, OR[1])
    ox = Dessin(l, h)
    if c == "w":  # quatre couleurs autour d'une etoile
        for s, x, y, t in (("s", 10, 8, [(200, 204, 226), (142, 146, 186), (90, 90, 134)]), ("h", 16, 15, ATOUTS["h"][1]), ("c", 10, 22, ATOUTS["c"][1]), ("d", 4, 15, ATOUTS["d"][1])): ox.forme(S7[s], x, y, t)
        ox.forme(".#. ### .#.", 12, 17, OR)
    else: ox.forme(S13[c], 7, 12, ATOUTS[c][1])
    b = Dessin(l, h)  # contour noir du signe
    for y in range(h):
        for x in range(l):
            if ox.im.getpixel((x, y))[3]:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): b.p(x + dx, y + dy, NOIR)
    d.im.alpha_composite(b.im); d.im.alpha_composite(ox.im); return d
def tourne(d, part):  # une carte qui pivote : on garde des colonnes entieres
    l, h = d.im.size; n = max(3, round(l * part)); out = Image.new("RGBA", (l, h))
    for i in range(n): out.paste(d.im.crop((round(i * (l - 1) / (n - 1)),) + (0,) + (round(i * (l - 1) / (n - 1)) + 1, h)), ((l - n) // 2 + i, 0))
    r = Dessin(l, h); r.im = out; return r

# la table : cadre des fenetres du jeu, feutre, tableau des mains, case de chaque carte
TL, TH = 344, 240
SORTS_XY = [(12 + 22 * (i % 2), 24 + 22 * (i // 2)) for i in range(10)]
MAIN_XY = [(68 + 31 * i, 40) for i in range(4)]
GRILLE_XY = lambda n: (12 + 16 * ((n - 1) % 13), 146 + 21 * ((n - 1) // 13))
PERMANENTES_XY = [(231 + 33 * (i % 3), 146 + 42 * (i // 3)) for i in range(6)]
INFINI = "..###...###.. .#...#.#...#. #.....#.....# #.....#.....# .#...#.#...#. ..###...###.."
TABLEAU = (204, 22, 332, 124)
def feutre(TL, TH, graine):                                                          # la table : cadre de bois borde d'orange, feutre vert
    d = Dessin(TL, TH, graine); bois = [(74, 46, 34), (62, 38, 30), (86, 54, 38)]
    for y in range(TH):
        for x in range(TL):
            e = min(x, y, TL - 1 - x, TH - 1 - y); coin = min(x, TL - 1 - x) + min(y, TH - 1 - y)
            if coin < 3: continue
            haut = y < x and y < TL - 1 - x if y < TH // 2 else False; clair = haut or (x < TL // 2 and e == min(x, TL - 1 - x) and x <= y)
            if e == 0 or coin == 3: d.p(x, y, NOIR)
            elif e in (1, 2): d.p(x, y, (188, 104, 20) if clair and e == 1 else (150, 78, 6) if clair else (112, 56, 6))
            elif e == 3 or e == 8: d.p(x, y, (26, 14, 12))
            elif e < 8: q = d.r.random(); d.p(x, y, bois[1] if (x if e == min(y, TH - 1 - y) else y) % 23 == 0 else bois[2] if e == 4 and clair else bois[1] if q < .16 else bois[2] if q > .92 else bois[0])
            else: q = d.r.random(); d.p(x, y, VERT[1] if q < .13 else VERT[2] if q > .93 else VERT[0])
    for x in range(9, TL - 9): d.p(x, 9, (22, 50, 45)); d.p(x, 10, (27, 61, 54))     # ombre du cadre sur le feutre
    for y in range(9, TH - 9): d.p(9, y, (22, 50, 45))
    return d

def creuse(d, x0, y0, x1, y1, fond, bord=(150, 78, 6), ombre=(112, 56, 6)):          # panneau du jeu : noir, orange, fond sombre
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            e = min(x - x0, y - y0, x1 - x, y1 - y); coin = min(x - x0, x1 - x) + min(y - y0, y1 - y)
            if coin == 0: continue
            d.p(x, y, NOIR if e == 0 or coin == 1 else (bord if x - x0 == 1 or y - y0 == 1 else ombre) if e == 1 else fond)

def ecusson(d, x0, x1):                                                              # celui du titre
    creuse(d, x0, 1, x1, 19, (58, 38, 31)); m = (x0 + x1) // 2
    for x in range(x0 + 4, x1 - 3): d.p(x, 4, (74, 48, 38))
    for x in range(m - 22, m + 23): d.p(x, 17, (188, 104, 20) if (x // 3) % 2 or m - 12 < x < m + 12 else (112, 56, 6))

def offre(L=300, H=170):                                                             # le choix d'une carte permanente : trois places sur le tapis
    d = feutre(L, H, 91); ecusson(d, 82, 218)
    for i in range(3):
        m = 150 + 93 * (i - 1)
        creuse(d, m - 43, 26, m + 42, 142, (34, 20, 17))
        for x in range(m - 34, m + 34): d.p(x, 80, (74, 46, 34) if abs(x - m) > 3 else (188, 104, 20))
        for a, b in ((-43, 26), (42, 26), (-43, 142), (42, 142)):                    # un clou d'or a chaque coin
            for k, (u, v) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))): d.p(m + a - (1 if a > 0 else 0) + u, b - (1 if b > 99 else 0) + v, OR[0] if k == 0 else OR[1] if k < 3 else OR[2])
    return d

def table():
    d = feutre(TL, TH, 77)
    def creux(*a, **k): creuse(d, *a, **k)
    # l'ecusson du titre
    creux(112, 1, 232, 19, (58, 38, 31))
    for x in range(116, 229): d.p(x, 4, (74, 48, 38))
    for x in range(150, 195): d.p(x, 17, (188, 104, 20) if (x // 3) % 2 or 160 < x < 184 else (112, 56, 6))
    for x, y in SORTS_XY: creux(x, y, x + 19, y + 19, (24, 29, 41))
    # la main : un arc brode et quatre emplacements
    for x in range(66, 191):
        for k, y in enumerate((36 - round(3 * (1 - ((x - 128) / 62) ** 2)), 80 + round(3 * (1 - ((x - 128) / 62) ** 2)))): d.p(x, y, (86, 140, 104)); d.p(x, y + 1, (27, 61, 54))
    for x, y in MAIN_XY: d.im.alpha_composite(vide(27, 38).im, (x, y))
    for i, (x, y) in enumerate(MAIN_XY):
        s = "shcd"[i]
        for j, l in enumerate(grille(S13[s])):
            for k, q in enumerate(l):
                if q != ".": d.p(x + 7 + k, y + 12 + j, (38, 82, 70))
    creux(*TABLEAU, (34, 20, 17))                                                    # le tableau des mains
    for k in range(1, 9):                                                            # neuf mains, une ligne de onze pixels chacune
        for x in range(TABLEAU[0] + 5, TABLEAU[2] - 4): d.p(x, TABLEAU[1] + 1 + 11 * k, (52, 32, 26))
    for n in range(1, 53):                                                           # une case par carte, son signe en creux
        x, y = GRILLE_XY(n); c, v = "shcd"[(n - 1) // 13], (n - 1) % 13 + 1; d.im.alpha_composite(vide(15, 20).im, (x, y))
        d.forme(CH3[NOMS[v]], x + 2, y + 2, [(52, 100, 82)] * 3); d.forme(S7[c], x + 5, y + 10, [(46, 92, 76)] * 3)
    for y in range(144, 230): d.p(225, y, (27, 61, 54)); d.p(226, y, (62, 118, 96))
    for x, y in PERMANENTES_XY:                                                      # les cartes permanentes : elles servent sans fin
        d.im.alpha_composite(vide(27, 38).im, (x, y))
        for a, b in ((1, 1), (25, 1), (1, 36), (25, 36)): d.p(x + a, y + b, OR[2])
        d.forme(INFINI, x + 7, y + 16, [(44, 88, 73)] * 3)
    return d
def ruban(l, h):  # la ligne allumee du tableau
    d = Dessin(l, h, 3)
    for y in range(h):
        for x in range(l): d.p(x, y, OR[1] if y == 0 else OR[2] if y == h - 1 else (112, 58, 14) if d.r.random() > .12 else (124, 68, 20))
    return d

def choix(n):  # cadre d'or autour du sort choisi, coins marques
    d = Dessin(n, n)
    for i in range(n):
        for a, b, c in ((i, 0, OR[0]), (0, i, OR[0]), (i, n - 1, OR[2]), (n - 1, i, OR[2])):
            if 0 < i < n - 1 or (a, b) not in ((0, 0), (n - 1, 0), (0, n - 1), (n - 1, n - 1)): d.p(a, b, c)
        for a, b, c in ((i, 1, OR[1]), (1, i, OR[1]), (i, n - 2, OR[1]), (n - 2, i, OR[1])):
            if 1 <= i <= 4 or n - 5 <= i <= n - 2: d.p(a, b, c)
    return d
if __name__ == "__main__":
    SORTIE = sys.argv[1]; os.makedirs(SORTIE, exist_ok=True)
    def garde(d, nom): d.double().save(f"{SORTIE}/{nom}.png")
    for i, c in enumerate("shcd"):
        for v in range(1, 14): garde(petite(c, v), f"carte_{i * 13 + v}"); garde(grande(c, v), f"grande_{i * 13 + v}")
    garde(dos(15, 20), "carte_dos"); garde(dos(27, 38), "grande_dos"); garde(vide(27, 38), "grande_vide"); garde(cadre(15, 20), "carte_cadre"); garde(cadre(27, 38), "grande_cadre")
    for k, p in enumerate((.72, .4, .12)): garde(tourne(dos(27, 38), p), f"grande_tourne{k + 1}")
    T = table(); garde(T, "table_cartes"); garde(offre(), "table_atouts")
    for k, (x, y) in enumerate(MAIN_XY): T2 = Dessin(27, 38); T2.im = T.im.crop((x, y, x + 27, y + 38)); garde(T2, f"table_case{k + 1}")
    T2 = Dessin(18, 18); x, y = SORTS_XY[0]; T2.im = T.im.crop((x + 1, y + 1, x + 19, y + 19)); garde(T2, "table_sort")
    b = Dessin(13, 13)                                                               # le bouton de fermeture : celui du jeu, avec sa croix
    for y in range(13):
        for x in range(13):
            e = min(x, y, 12 - x, 12 - y)
            if (x in (0, 12)) and (y in (0, 12)): continue
            b.p(x, y, NOIR if e == 0 else (196, 120, 24) if e == 1 and (y == 1 or x == 1) else (92, 44, 8) if e == 1 else (150, 82, 10) if y < 6 else (124, 62, 8))
    for i in range(5):
        for a, c in ((i, i), (i, 4 - i)): b.p(4 + a, 5 + c, (60, 26, 8)); b.p(4 + a, 4 + c, OR[0])
    garde(b, "table_fermer")
    for y in range(3, 10):                                                           # le meme bouton, avec un i : ce que donne chaque couleur
        for x in range(3, 10): b.p(x, y, (150, 82, 10) if y < 6 else (124, 62, 8))
    I = ((6, 3), (5, 5), (6, 5), (6, 6), (6, 7), (6, 8), (5, 9), (6, 9), (7, 9))
    for x, y in I: b.p(x + 1, y + 1, (60, 26, 8))
    for x, y in I: b.p(x, y, OR[0])
    garde(b, "table_info"); d = Dessin(185, 93); creuse(d, 0, 0, 184, 92, (34, 20, 17))
    for k in range(4):
        for x in range(5, 180): d.p(x, 15 + 18 * k, (52, 32, 26))
    garde(d, "table_couleurs"); garde(choix(22), "table_choix"); garde(ruban(122, 11), "table_ruban")
    if len(sys.argv) > 2:
        P = Image.new("RGBA", (1000, 620), (44, 88, 74, 255))
        for i, c in enumerate("shcd"):
            for v in range(1, 14): P.alpha_composite(petite(c, v).double(), (8 + (v - 1) * 34, 8 + i * 44))
        for i, c in enumerate("shcd"):
            for v in range(1, 14): P.alpha_composite(grande(c, v).double(), (8 + (v - 1) * 58, 190 + i * 80))
        for i, c in enumerate("shcdw"): P.alpha_composite(atout(c).double(), (470 + i * 60, 20))
        for i, d in enumerate((dos(27, 38), dos(15, 20), vide(27, 38), cadre(27, 38))): P.alpha_composite(d.double(), (780 + (i % 3) * 66, 20 + (i // 3) * 90))
        P.resize((P.width * 1, P.height * 1), 0).convert("RGB").save(sys.argv[2])
