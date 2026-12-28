"""Icones, cadres, jauges et banniere du mod (apres models.py, dont il reprend le rendu 3D).
usage : python images.py <jeu d'origine (lecture seule)> <dossier du mod> [planche.png]"""
import os, runpy, sys
from PIL import Image, ImageDraw, ImageFont

SRC, DST = sys.argv[1], sys.argv[2]
SHEET = sys.argv[3] if len(sys.argv) > 3 else None
sys.argv = ['models.py', SRC, DST]
G = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models.py'))
M, COLORS, UI = G['M'], G['COLORS'], G['UI']
CS = 'images/ui/Main Menus/Play/PlayerCreation/ClassSelection/'
done = []


def src(p):  # dessin du jeu ramene a sa vraie grille (les pixels y sont doubles)
    im = Image.open(SRC + '/' + p).convert('RGBA')
    return im.resize((im.width // 2, im.height // 2), Image.NEAREST)


def out(im, p, scale=2):
    p = DST + '/' + p
    os.makedirs(os.path.dirname(p), exist_ok=True)
    im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    im.save(p)
    done.append((os.path.basename(p), im))
    return im


def lum(c):
    return (c[0] * 30 + c[1] * 59 + c[2] * 11) / 25500


def ramp(c, cols, lo=0.0, hi=1.0):
    t = min(.999, max(0, (lum(c) - lo) / (hi - lo)))
    return COLORS[cols[int(t * len(cols))]] + (255,)


def recolor(im, fn):
    im = im.copy()
    for y in range(im.height):
        for x in range(im.width):
            c = im.getpixel((x, y))
            if c[3] and lum(c) > .02:
                im.putpixel((x, y), fn(x, y, c))
    return im


def put(im, pts, col):
    for x, y in pts:
        if 0 <= x < im.width and 0 <= y < im.height:
            im.putpixel((x, y), COLORS[col] + (255,))


# --- icones d'objets -------------------------------------------------------------------
g = recolor(src('items/images/Gloves.png'), lambda x, y, c:
            ramp(c, 'mlLL', .08, .5) if y < 13 and (x + y) % 4 else ramp(c, 'mm', .1, .5) if y < 13
            else ramp(c, 'gGY', .08, .45) if y < 15 else ramp(c, 'rR', .08, .4))
out(g, 'items/images/mod/bandes.png')

ARMOR = {  # armure du Sanctificateur, dessinee a la main (18x18, une lettre par couleur de models.py)
'tenue': """
...K..........K...
..KYK.KKKKKK.KYK..
..KGKKRrrrrRKKGK..
.KGPPKRRrrRRKPPGK.
KGPPpGPRRRRPGpPPGK
KGPpdGPPYYPPGdpPGK
KRPdgGPPYYPPGgdPRK
KGgdKGYYWWYYGKdgGK
.KKKKGYYWWYYGKKKK.
....KgPPYYPPgK....
....KgpPYYPpgK....
....KgpdYYdpgK....
.....KNNWWNNK.....
....KPPKRRKPPK....
...KPppKRRKppPK...
...KpddKRrKddpK...
...KGGGKYYKGGGK...
....KKKKKKKKKK....
""", 'jambieres': """
..................
..KKKKKKKKKK......
.KYYYGGGGGGgK.....
.KGGGggggggbK.....
..KPPPPppppdK.....
..KPWPpRRppdK.....
..KPPpRYYRpdK.....
..KPPppRRppdK.....
..KPPpppppddK.....
..KGYYGGGGggK.....
..KPPPppppddKK....
..KPPPPppppdppKK..
..KPPPPPPpppppPYK.
..KpPPPPPppppPYYGK
..KdppppppppdGGGgK
..KbbggggggggggbbK
...KKKKKKKKKKKKKK.
..................
""", 'diademe': """
..................
........KK........
.KK....KYYK....KK.
KLLK...KYYK...KLLK
KLlLK.KGYYGK.KLlLK
KLllLKKGWWGKKLllLK
.KLllKGWRRWGKllLK.
.KLllKGRRRRGKllLK.
..KLKGGRrrRGGKLK..
..KKYGgGRRGgGYKK..
.KYGgKKgGGgKKgGYK.
.KGgK..KKKK..KgGK.
.KGgK........KgGK.
.KgGGKK....KKGGgK.
..KgbGGKKKKGGbgK..
...KKgbbbbbbgKK...
.....KKKKKKKK.....
..................
"""}
LIGHT = {'K': (8, 8, 12), 'P': (232, 234, 242), 'p': (184, 190, 208), 'd': (128, 134, 158)}  # sans l'eclairage du jeu, l'acier doit etre plus clair
for name, art in ARMOR.items():
    rows = art.strip('\n').split('\n')
    assert len(rows) == 18 and all(len(r) == 18 for r in rows), (name, [len(r) for r in rows])
    t = Image.new('RGBA', (18, 18))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.':
                t.putpixel((x, y), LIGHT.get(c, COLORS[c]) + (255,))
    out(t, 'items/images/mod/%s.png' % name)


def bow(x, y, c):
    r, gg, b = c[:3]
    if b > r:
        return COLORS['T'] + (255,)
    if r > 150:
        return ramp(c, 'oO', .4, .8)
    return COLORS['C' if (x + y) % 3 else 'T'] + (255,) if x - y > -7 and x > 4 and y < 14 else ramp(c, 'vV', .05, .4)


a = recolor(src('items/images/bone_shortbow.png'), bow)
put(a, [(1, 0), (0, 1)], 'T'), put(a, [(17, 16), (16, 17)], 'T')
out(a, 'items/images/mod/arc.png')

h = recolor(src('items/images/HoodPurple.png'), lambda x, y, c: ramp(c, 'KwwvvVV', .0, .5))
for y in range(8, 17):  # ourlet luisant et deux braises dans l'ombre
    xs = [x for x in range(18) if h.getpixel((x, y))[3] and lum(h.getpixel((x, y))) > .06]
    if xs:
        put(h, [(xs[0], y), (xs[-1], y)], 't' if y % 3 else 'T')
put(h, [(9, 0), (9, 1)], 'T'), put(h, [(7, 11), (11, 11)], 'C'), put(h, [(7, 12), (11, 12)], 't')
for y, row in enumerate(['..OOOOO..', '.OOOOOOO.', 'qOCKOKCOq', '.oOOqOOo.', '..O.O.O..']):  # le crane qui sert de front, et ses cornes
    for x, c in enumerate(row):
        if c != '.':
            put(h, [(x + 5, y + 5)], c)
put(h, [(4, 6), (3, 5), (14, 6), (15, 5)], 'q'), put(h, [(3, 4), (15, 4)], 'o')
out(h, 'items/images/mod/capuche.png')

SHROUD = '''
..................
.....KKKKKKKK.....
....KVOKwwKOVK....
...KVVwKwwKwVVK...
...KvvwwOOwwvvK...
..KvVvOOooOOvVvK..
..KvvOvwOOwvOvvK..
..KvVvOOooOOvVvK..
..KvvOvwOOwvOvvK..
..KvVvOOooOOvVvK..
.KwvvOvwOOwvOvvwK.
.KwvVvvOooOvvVvwK.
.KwvvvvwOOwvvvvwK.
.KtwvtwwCCwwtvwtK.
.KTtwTtwttwtTwtTK.
.KCKTCTKTTKTCTKCK.
..K.KKCKKKKCKK.K..
......K....K......
'''.strip('\n').split('\n')  # le dos : colonne et cotes brodees, le bas brule
l = Image.new('RGBA', (18, 18))
for y, row in enumerate(SHROUD):
    assert len(row) == 18, row
    for x, c in enumerate(row):
        if c != '.':
            l.putpixel((x, y), LIGHT.get(c, COLORS[c]) + (255,))
out(l, 'items/images/mod/linceul.png')

# --- icone du sort : un poing qui s'enflamme --------------------------------------------
FIST = """
........f.........
...f...fF.........
...Ff..fF..f......
..fFF.fFYf.Ff.....
..fFYffYYFfFf..f..
.fFYYFFYWYFYFffF..
.fFKKKKKKKKKYFfF..
.fYKYGKYGKYGKKFFf.
fFWKYGKYGKYGKGKYf.
fFWKGGKGGKGGKGKYFf
fFYKGgKGgKGgKGKYFf
.FYKKKKKKKKGGgKYF.
.fFKYYYGGGGGGgKYf.
..FKGGWGGGGGgKYFf.
..fFKGgggggggKFf..
...fKKRRRRRrKFf...
....KRRYRRYrK.....
....KKKKKKKKK.....
"""
rows = FIST.strip('\n').split('\n')
s = Image.new('RGBA', (18, 18))
for y, row in enumerate(rows):
    assert len(row) == 18, (y, len(row))
    for x, c in enumerate(row):
        if c != '.':
            s.putpixel((x, y), COLORS[c] + (255,))
out(s, 'items/images/spells/pugilist_judgement.png')

# --- cadres : case d'un objet purifie, boutons des deux classes ----------------------------
for p, name in (('images/ui/Inventory/HUD_Inventory_Item_Bless00B.png', 'purifie_case'),
                ('images/ui/HUD/hotbar/HUD_Quickbar_Slot_Box_Overlay_Bless01.png', 'purifie_barre')):
    im = Image.open(SRC + '/' + p).convert('RGBA')
    q = im.copy()
    vals = sorted({lum(c) for _, c in im.getcolors(4096) if c[3]})
    for y in range(im.height):
        for x in range(im.width):
            c = im.getpixel((x, y))
            if c[3]:
                k = vals.index(lum(c)) / max(1, len(vals) - 1)
                dark, light = (84, 48, 8), (252, 206, 84)
                q.putpixel((x, y), tuple(int(a + (b - a) * k ** 1.5) for a, b in zip(dark, light)) + (max(c[3], 150 if k < .5 else 235),))
    d = ImageDraw.Draw(q)
    W, H = q.size
    for cx, cy in ((4, 4), (W - 6, 4), (4, H - 6), (W - 6, H - 6)):  # une croix par coin
        d.rectangle((cx, cy - 2, cx + 1, cy + 3), fill=(255, 246, 196, 255))
        d.rectangle((cx - 2, cy, cx + 3, cy + 1), fill=(255, 246, 196, 255))
    q.save(UI + '/%s.png' % name)
    done.append((name, q))

for who, stops in (('Sanctifier', [(64, 34, 8), (176, 112, 20), (252, 214, 96)]), ('Thanaturge', [(20, 18, 44), (28, 126, 122), (124, 246, 214)])):
    for state in ('', 'High', 'Press'):
        im = Image.open(SRC + '/' + CS + 'ClassSelect_IconBGLegends%s_00.png' % state).convert('RGBA')
        q = im.copy()
        for y in range(im.height):
            for x in range(im.width):
                c = im.getpixel((x, y))
                if c[3] and lum(c) > .02:
                    k = min(1, max(0, (lum(c) - .2) / (.62 if state == 'High' else .42)))
                    lo, hi = (stops[0], stops[1]) if k < .5 else (stops[1], stops[2])
                    u = (k * 2) % 1 if k < 1 else 1
                    v = [int(p + (r - p) * u) for p, r in zip(lo, hi)]
                    if state == 'High':
                        v = [min(255, int(p * 1.15 + 18)) for p in v]
                    q.putpixel((x, y), tuple(v) + (c[3],))
        d = ImageDraw.Draw(q)
        for cx, cy in ((4, 4), (46, 4), (4, 46), (46, 46)):      # rivets : le signe des classes du mod
            d.rectangle((cx, cy, cx + 3, cy + 3), fill=(255, 252, 226, 255))
        q.save(DST + '/' + CS + 'ClassSelect_IconBG%s%s_00.png' % (who, state))
        done.append((who + state, q))


# --- jauges : une plaque gravee derriere les sceaux ou les ames ---------------------------
def plate(name, w, edge, light, fill, gem):
    im = Image.new('RGBA', (w, 20))
    d = ImageDraw.Draw(im)
    d.rectangle((3, 1, w - 4, 18), fill=(12, 10, 16, 255))
    d.rectangle((4, 2, w - 5, 17), fill=edge + (255,))
    d.rectangle((5, 3, w - 6, 16), fill=fill + (235,))
    d.line((4, 2, w - 5, 2), fill=light + (255,))
    for x0, s in ((0, 1), (w - 1, -1)):  # pointes laterales serties
        for i in range(5):
            for y in range(10 - i, 11 + i):
                im.putpixel((x0 + s * i, y), (12, 10, 16, 255) if y in (10 - i, 10 + i) or i == 0 else (gem if i in (2, 3) and abs(y - 10) < 2 else edge) + (255,))
    out(im, 'images/ui/mod/%s.png' % name)


plate('jauge_sanctificateur', 112, (150, 94, 18), (252, 224, 112), (44, 22, 18), (188, 52, 48))
plate('jauge_thanaturge', 48, (32, 128, 118), (150, 250, 224), (24, 18, 40), (188, 252, 236))

# --- rarete « purifie » : cadre dore de l'infobulle, dessine en neuf morceaux comme celui du jeu --------------
def gold_frame(kind, size, side):  # kind : haut, milieu, bas ; side : -1 gauche, 0 centre, 1 droite
    w, h = size[0] // 2, size[1] // 2
    im = Image.new('RGBA', (w, h))
    top, low = {'haut': ((204, 146, 44), (150, 98, 26)), 'milieu': ((112, 74, 20), (74, 46, 12)), 'bas': ((44, 27, 9), (32, 19, 6))}[kind]
    for y in range(h):
        k = y / max(1, h - 1)
        fill = tuple(int(a + (b - a) * k) for a, b in zip(top, low))
        for x in range(w):
            edge = min(x if side < 0 else 99, w - 1 - x if side > 0 else 99, y if kind == 'haut' else 99, h - 1 - y if kind == 'bas' else 99)
            im.putpixel((x, y), ((34, 18, 6) if edge == 0 else (252, 212, 96) if edge == 1 else (150, 96, 22) if edge == 2 else fill) + (255,))
    if kind == 'haut':
        for x in range(w):  # filet clair sous le titre
            if im.getpixel((x, h - 1))[:3] not in ((34, 18, 6), (252, 212, 96)):
                im.putpixel((x, h - 1), (236, 186, 72, 255))
    if side and kind != 'milieu':  # un eclat dans chaque coin, comme sur la case d'inventaire
        cx, cy = (3 if side < 0 else w - 4), (3 if kind == 'haut' else h - 4)
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2)):
            if 0 <= cx + dx < w and 0 <= cy + dy < h:
                im.putpixel((cx + dx, cy + dy), (255, 246, 196, 255))
        im.putpixel((0 if side < 0 else w - 1, 0 if kind == 'haut' else h - 1), (0, 0, 0, 0))
    return im


BRONZE = {(34, 18, 6): (16, 9, 6, 255), (252, 212, 96): (150, 92, 42, 255), (150, 96, 22): (76, 44, 24, 255), (255, 246, 196): (222, 158, 88, 255), (236, 186, 72): (120, 72, 36, 255)}
for kind, names in (('haut', ('TL00', 'T00', 'TR00')), ('haut', ('TL00_2x', 'T00_2x', 'TR00_2x')), ('milieu', ('L00', 'C00', 'R00')),
                    ('bas', ('BL01', 'B00', 'BR01')), ('bas', ('BL01_NoPrompt', 'B00_NoPrompt', 'BR01_NoPrompt'))):
    for side, name in zip((-1, 0, 1), names):
        size = Image.open(SRC + '/images/ui/Inventory/tooltips/Hover_%s.png' % name).size
        im = gold_frame(kind, size, side)
        if 'NoPrompt' in name:  # sans la barre de touche, le bas prolonge le milieu
            for y in range(im.height):
                for x in range(im.width):
                    if im.getpixel((x, y))[:3] not in ((34, 18, 6), (252, 212, 96), (150, 96, 22), (255, 246, 196), (0, 0, 0)):
                        im.putpixel((x, y), (74, 46, 12, 255))
        out(im, 'images/ui/mod/or_%s.png' % name)
        for y in range(im.height):  # le meme cadre en brun et bronze pour le fusil evolutif
            for x in range(im.width):
                r, g, b, o = im.getpixel((x, y))
                if o: im.putpixel((x, y), BRONZE.get((r, g, b)) or (tuple(int(q * k) for q, k in zip((r, g, b), (.62, .52, .95))) if kind == 'haut' else (46, 29, 20) if kind == 'milieu' or 'NoPrompt' in name else (32, 20, 14)) + (o,))
        out(im, 'images/ui/mod/brun_%s.png' % name)

# --- annonces en jeu : bandeau « PURIFIE » et plaque d'un effet qui se declenche ----------------
def fade(x, w, soft):  # bords fondus
    return min(1, (x + 1) / soft, (w - x) / soft)


w, h = 320, 54
im = Image.new('RGBA', (w, h))
for x in range(w):
    k = fade(x, w, 70)
    for y in range(h):
        if y in (0, h - 1):
            c = (12, 10, 16, int(230 * k))
        elif y in (1, h - 2):
            c = (176, 112, 20, int(255 * k))
        elif y in (2, h - 3):
            c = (252, 224, 112, int(255 * k))
        else:
            glow = max(0, 1 - abs(y - h / 2) / (h / 2))
            c = (int(26 + 34 * glow), int(16 + 18 * glow), int(18 + 4 * glow), int(225 * k))
        im.putpixel((x, y), c)
out(im, 'images/ui/mod/bandeau_purifie.png')

w, h = 105, 14
im = Image.new('RGBA', (w, h))
for x in range(w):
    k = 1 if x < 60 else max(0, 1 - (x - 60) / 45)
    for y in range(h):
        im.putpixel((x, y), (252, 224, 112, 255) if x == 0 else (176, 112, 20, 255) if x == 1 else (14, 11, 18, int(200 * k)))
out(im, 'images/ui/mod/plaque_effet.png')

# --- banniere de l'ecran titre ----------------------------------------------------------
render, game = G['render'], G['game']


def raw(index):  # modele du jeu avec ses propres couleurs, pour les portraits seulement
    v = game(index)
    for k, rgb in v.rgb.items():
        key = 'x%d' % (hash(rgb) & 0xffffff)
        COLORS[key] = rgb
        v.d[k] = key
    return v


names = G['GAME']
M['_tete'] = raw(next(i for i, n in enumerate(names) if n.strip().endswith('MaleHead1.vox') or n.strip().endswith('human/MaleHead01.vox')) if any('MaleHead' in n for n in names) else 113)
HERO = {
    'sanct': [('_tete', (0, 0, -8)), ('tenue', (0, 0, 0)), ('poings_brasDplie', (2.5, 5.2, 0)), ('poings_brasGplie', (2.5, -5.2, 0)), ('aureole', (0, 0, -15))],
    'thana': [('linceul', (-3.5, 0, 3)), ('_tete', (0, 0, -8)), ('tenue', (0, 0, 0)), ('arc', (6, 5, 0))],
}


def text(im, xy, s, size, fill, outline=(12, 10, 16, 255), center=False, shade=None):
    f = ImageFont.truetype(DST + '/fonts/pixel_maz.ttf', size)
    m = Image.new('L', (im.width, im.height))
    d = ImageDraw.Draw(m)
    d.fontmode = '1'
    x, y = xy
    if center:
        x -= int(d.textlength(s, font=f)) // 2
    d.text((x, y), s, font=f, fill=255)
    o = Image.new('L', m.size)
    for dx in (-2, 0, 2):
        for dy in (-2, 0, 2, 4):
            o.paste(255, (dx, dy), m)
    im.paste(outline, (0, 0), o)
    box = m.getbbox()
    col = Image.new('RGBA', m.size, fill)
    if shade and box:
        dc = ImageDraw.Draw(col)
        for yy in range(box[1], box[3]):
            k = (yy - box[1]) / max(1, box[3] - box[1])
            dc.line((0, yy, im.width, yy), fill=tuple(int(a + (b - a) * k) for a, b in zip(fill, shade)))
    im.paste(col, (0, 0), m)


def banner(lang, high):
    W, H = 236, 38
    im = Image.new('RGBA', (W, H))
    for x in range(W):
        for y in range(H):
            k = x / (W - 1)
            a, b = (70, 30, 16), (18, 40, 56)
            n = ((x * 7 + y * 13) ^ (x * y)) % 11 < 2
            glow = max(0, 1 - abs(y - 19) / 22) * .5 + .5
            im.putpixel((x, y), tuple(int((p + (q - p) * k) * glow * (.82 if n else 1)) for p, q in zip(a, b)) + (255,))
    im = im.resize((W * 2, H * 2), Image.NEAREST)

    def bust(parts, x, yaw, cell=4, cz=-4):
        r = render(parts, cell=cell, yaw=yaw, size=(130, 110), center=(0, 0, cz))
        im.alpha_composite(r.crop((0, 18, 130, 94)), (x, 0))
    bust(HERO['sanct'], 2, .45)
    bust([(n.replace('X', 'gardien'), o) for n, o in (('X_torse', (0, 0, 0)), ('X_brasD', (0, 4.4, 1.5)), ('X_brasG', (0, -4.4, 1.5)), ('X_tete', (0, 0, -7.5)))], 342, -.45)
    bust([(n.replace('X', 'veilleur'), o) for n, o in (('X_torse', (0, 0, 0)), ('X_brasD', (0, 4.4, 1.5)), ('X_brasG', (0, -4.4, 1.5)), ('X_tete', (0, 0, -7.5)))], 292, -.45, 3, -3)
    top, mid, sub = {'fr': ('SANCTIFICATEUR', '& THANATURGE', 'Mod non officiel : 2 nouvelles classes'),
                     'en': ('SANCTIFIER', '& THANATURGE', 'Unofficial mod: 2 new classes')}[lang]
    text(im, (222, 4), top, 32, (255, 244, 190, 255), center=True, shade=(236, 150, 40, 255))
    text(im, (222, 24), mid, 32, (200, 255, 240, 255), center=True, shade=(40, 170, 150, 255))
    text(im, (222, 50), sub, 16, (255, 255, 255, 255), center=True)
    d = ImageDraw.Draw(im)
    a, b = ((255, 236, 140, 255), (150, 255, 226, 255)) if high else ((176, 112, 20, 255), (32, 128, 118, 255))
    for i, c in ((0, None), (2, 1), (4, None)):
        for x in range(i, W * 2 - i):
            k = x / (W * 2)
            col = tuple(int(p + (q - p) * k) for p, q in zip(a, b)) if c else (12, 10, 16, 255)
            d.rectangle((x, i, x, i + 1), fill=col), d.rectangle((x, H * 2 - 2 - i, x, H * 2 - 1 - i), fill=col)
            if x < i + 2 or x >= W * 2 - i - 2:
                d.line((x, i, x, H * 2 - 1 - i), fill=col)
    for x, y in ((0, 0), (W * 2 - 4, 0), (0, H * 2 - 4), (W * 2 - 4, H * 2 - 4)):
        im.paste((0, 0, 0, 0), (x, y, x + 4, y + 4))
    name = 'banniere_%s%s' % (lang, '_vive' if high else '')
    im.save(UI + '/%s.png' % name)
    done.append((name, im))


for lang in ('fr', 'en'):
    for high in (False, True):
        banner(lang, high)

if SHEET:
    sheet = Image.new('RGBA', (1500, 900), (60, 62, 72, 255))
    d = ImageDraw.Draw(sheet)
    x = y = 6
    row = 0
    for name, im in done:
        k = 1 if im.width > 400 else 2 if im.width > 90 else 4 if im.width < 40 else 3
        b = im.convert('RGBA').resize((im.width * k, im.height * k), Image.NEAREST)
        if x + b.width > 1490:
            x, y, row = 6, y + row + 20, 0
        sheet.alpha_composite(b, (x, y + 12))
        d.text((x, y), name[:24], fill=(255, 255, 255, 255))
        x, row = x + max(b.width, 110) + 8, max(row, b.height)
    sheet.convert('RGB').save(SHEET)
print('images du mod :', len(done))
