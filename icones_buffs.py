"""Icones des buffs de Showdown : forces du jeu (CharSheet) et deux dessins tires de l'epee du mod.
usage : python icones_buffs.py <dossier images/ui/mod> <dossier images/ui/CharSheet du jeu>"""
import sys
from PIL import Image
MOD, GAME = sys.argv[1], sys.argv[2]
BLACK = (0, 0, 0, 255)

def load(name): return Image.open(f"{MOD}/{name}.png").convert("RGBA")

def grid(img): return [[img.getpixel((x, y)) for x in range(0, img.width, 2)] for y in range(0, img.height, 2)]

def save(g, name):
    n = len(g)
    out = Image.new("RGBA", (n, n))
    for y in range(n):
        for x in range(n):
            out.putpixel((x, y), g[y][x])
    out.resize((n * 2, n * 2), Image.NEAREST).save(f"{MOD}/{name}.png")

def stroke(g, points, colors):
    n = len(g)
    for (x, y), c in zip(points, colors):
        g[y][x] = c
    for x, y in points:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = x + dx, y + dy
            if 0 <= a < n and 0 <= b < n and g[b][a][3] == 0:
                g[b][a] = BLACK

def speed(src, name, lines):
    g = grid(load(src))
    white, shade = (252, 250, 246, 255), (150, 190, 232, 255)
    for line in lines:
        stroke(g, line, [shade] + [white] * (len(line) - 1))
    save(g, name)

def broken(src, name, cut):
    g = grid(load(src))
    n = len(g)
    # lame ternie : violet gris, puis une cassure en travers
    dull = {(252, 250, 246): (190, 178, 204), (206, 206, 216): (142, 128, 162), (150, 150, 168): (94, 80, 118),
            (255, 226, 120): (170, 140, 190), (226, 168, 58): (122, 92, 146)}
    for y in range(n):
        for x in range(n):
            p = g[y][x]
            if p[3] and p[:3] in dull:
                g[y][x] = dull[p[:3]] + (255,)
    tip = {(x, y): g[y][x] for y in range(n) for x in range(n) if x - y > cut and g[y][x][3]}
    for x, y in tip:
        g[y][x] = (0, 0, 0, 0)
    for y in range(n):          # contour de la cassure
        for x in range(n):
            if g[y][x][3] and g[y][x] != BLACK and x - y >= cut - 1:
                g[y][x] = BLACK
    for (x, y), c in tip.items():   # la pointe tombe d'un cran vers le bas
        a, b = min(n - 1, x + 1), min(n - 1, y + 2)
        if g[b][a][3] == 0 or c != BLACK:
            g[b][a] = c
    save(g, name)

speed("cs_epee", "cs_vitesse", [[(1, 5), (2, 4), (3, 3), (4, 2), (5, 1)], [(8, 13), (9, 12), (10, 11), (11, 10), (12, 9)]])
speed("cs_petit_epee", "cs_petit_vitesse", [[(1, 3), (2, 2), (3, 1)], [(6, 8), (7, 7), (8, 6)]])
broken("cs_epee", "cs_affaibli", 3)
broken("cs_petit_epee", "cs_petit_affaibli", 2)

for name, stat in (("force", "STR"), ("dexterite", "DEX"), ("esprit", "INT")):
    icon = Image.open(f"{GAME}/HUD_CharSheet_{stat}_00.png").convert("RGBA")
    big = Image.new("RGBA", (32, 32)); big.alpha_composite(icon, (4, 4)); big.save(f"{MOD}/cs_{name}.png")
    box = icon.getbbox()    # 24 -> 22 : on retire le bord le plus vide
    left = 2 if box[0] >= 2 else (0 if box[2] <= 22 else 1)
    top = 2 if box[1] >= 2 else (0 if box[3] <= 22 else 1)
    icon.crop((left, top, left + 22, top + 22)).save(f"{MOD}/cs_petit_{name}.png")
print("ok")
