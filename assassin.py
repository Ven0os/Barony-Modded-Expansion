"""Images de l'Assassin : dague, icones, voile d'ombre, invite du Backstab, jauge et classe (apres images.py, giga.py et assets.py).
usage : python assassin.py <jeu d'origine (lecture seule)> <dossier du mod> [planche.png]"""
import math, os, runpy, sys
from PIL import Image, ImageDraw

SRC, DST = sys.argv[1], sys.argv[2]
SHEET = sys.argv[3] if len(sys.argv) > 3 else None
sys.argv = ['models.py', SRC, DST]
G = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models.py'))
COLORS, UI, sprite = G['COLORS'], G['UI'], G['sprite']
CS = DST + '/images/ui/Main Menus/Play/PlayerCreation/ClassSelection/ClassSelect_'
VANILLA = SRC + '/images/ui/Main Menus/Play/PlayerCreation/ClassSelection/ClassSelect_'
done = []


def save(im, path, scale=2):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im = im.resize((im.width * scale, im.height * scale), Image.NEAREST) if scale > 1 else im
    im.save(path)
    done.append((os.path.basename(path), im))
    return im


def lum(c):
    return (c[0] * 30 + c[1] * 59 + c[2] * 11) / 25500


def mix(stops, t):
    t = max(0, min(.9999, t)) * (len(stops) - 1)
    a, b, k = stops[int(t)], stops[int(t) + 1], t % 1
    return tuple(round(x + (y - x) * k) for x, y in zip(a, b))


rgba = {k: c + (255,) for k, c in COLORS.items()}
rgba.update(K=(12, 10, 16, 255), s=(84, 90, 112, 255), S=(128, 136, 160, 255), P=(206, 212, 232, 255), D=(150, 104, 208, 255), x=(255, 236, 226, 255))
dim = {k: tuple(int(24 + sum(c[:3]) / 3 * .24) for _ in range(3)) + (255,) for k, c in rgba.items()}
dim['K'] = (12, 10, 16, 255)


def art(rows, w, h):
    r = rows.strip('\n').split('\n')
    assert len(r) == h and all(len(x) == w for x in r), (len(r), [len(x) for x in r])
    return rows


# --- la dague dans le sac, 18x18 : lame courte et large, petite garde, manche presque aussi long ------------
STEEL = {'K': (0, 0, 0, 255), 'W': (255, 255, 255, 255), 'P': (228, 234, 244, 255), 'p': (184, 194, 212, 255), 'd': (134, 144, 168, 255), 's': (92, 100, 124, 255),
         'm': (108, 92, 84, 255), 'n': (70, 58, 54, 255), 'N': (42, 35, 34, 255)}
DAGGER = art("""
................KK
..............KKWK
...........KKKWWWK
...........KWWPWWK
........KKKKPPdWK.
........KWWPPdWWK.
.....KKKKPPPdWWK..
.....KWWPPPdWWK...
......KPPPdWWK....
...KK.KPPdWWKK....
...KdKKpdWWKdK....
....KsdKWWKsK.....
.....KssdKsK......
....KnmKssK.......
...KmnK.KK........
.KKnmK............
.KsdK.............
..KKK.............
""", 18, 18)
save(sprite(DAGGER, STEEL, 1), DST + '/items/images/mod/dague.png')

# --- icones 11x11 ---------------------------------------------------------------------------------------
ICONS = {
'ombre_pret': """
...KKKKK...
..KwwwwwK..
.KwvvvvvwK.
.KwvKKKvwK.
KwvKKKKKvwK
KwvKMKMKvwK
KwvKKKKKvwK
KwvvKKKvvwK
.KwvvKvvwK.
..KwwKwwK..
...KKKKK...
""", 'ombre_cache': """
...KKKKK...
..KDDDDDK..
.KDVVVVVDK.
.KDVKKKVDK.
KDVKKKKKVDK
KDVKXKXKVDK
KDVKKKKKVDK
KDVVKKKVVDK
.KDVVKVVDK.
..KDDKDDK..
...KKKKK...
""", 'ombre_vu': """
...........
...KKKKK...
..KRRRRRK..
.KRxxxxxRK.
KRxxRRRxxRK
KRxxRKRxxRK
KRxxRRRxxRK
.KRxxxxxRK.
..KRRRRRK..
...KKKKK...
...........
""", 'dash_on': """
...........
..KKK.KKK..
..KDXKKDXK.
KKKKDXKKDXK
KVVKKDXKKDX
KKKDKKDXKKD
KVVKKDXKKDX
KKKKDXKKDXK
..KDXKKDXK.
..KKK.KKK..
...........
""", 'dash_crit': """
.....K.....
..K.KFK.K..
.KFKKYKKFK.
..KYFYFYK..
.KKFYXYFKK.
KFYYXXXYYFK
.KKFYXYFKK.
..KYFYFYK..
.KFKKYKKFK.
..K.KFK.K..
.....K.....
"""}
for name, rows in ICONS.items():
    save(sprite(art(rows, 11, 11), rgba, 1), UI + '/%s.png' % name)
save(sprite(ICONS['ombre_pret'], dim, 1), UI + '/ombre_off.png')
save(sprite(ICONS['dash_on'], dim, 1), UI + '/dash_off.png')

# --- le sort Shadow Dash, 18x18 : il file, capuche en avant, et l'ombre s'etire derriere lui -----------------
DASHER = art("""
..................
..........KKKKK...
.........KVDDDDK..
..VV....KvVDKKKKK.
........KvVKxKxK..
VVDD..KKKvVKKKK...
....KKvvVVvvKK....
..KKvvvVVVVvKKKKK.
.KvvvvKVVvvKVVDDK.
..KKKKKVvvK.KKKK..
VVV..KvVvvK.......
....KvVvvvvK......
DDD.KvvKKvVvK.....
...KvvK..KvVvK....
VV.KvK....KvvK....
..KvvK.....KvvKK..
..KKKK......KKKK..
..................
""", 18, 18)
save(sprite(DASHER, rgba, 1), DST + '/items/images/spells/shadow_dash.png')

# infobulle : la dague neuve, 12x12. W, P, d : l'acier ; m, n : le cuir ; + : les traits de vitesse
WHITE = {'K': (0, 0, 0, 0), 'W': (255, 255, 255, 255), 'P': (214, 222, 236, 255), 'd': (146, 156, 180, 255), 's': (92, 100, 124, 255), 'm': (108, 92, 84, 255), 'n': (70, 58, 54, 255), '+': (150, 104, 208, 255)}
FAST = art("""
..........WW
.......WWPWW
........PdW.
++++.WWPdWW.
......PPdW..
..++WWPdWW..
.....PPWW...
+++.sPWW....
.....msss...
....nm......
...nm.......
...n........
""", 12, 12)
PAIR = art("""
W..........W
WW........WW
WPW......WPW
.WPW....WPW.
.dPPW..WPPd.
..dPPWWPPd..
...dPWWPd...
....dPPd....
...ddmmdd...
...dm..md...
..mn....nm..
..n......n..
""", 12, 12)
for name, rows in (('vitesse', FAST), ('paire', PAIR)):  # l'acier blanc et le cuir sombre de la dague, cernes de noir
    im = sprite(rows, dict(WHITE), 1)
    dark = [(x, y) for x in range(12) for y in range(12) if not im.getpixel((x, y))[3] and any(0 <= x + a < 12 and 0 <= y + b < 12 and im.getpixel((x + a, y + b))[3] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for at in dark:
        im.putpixel(at, (12, 10, 16, 255))
    save(im, UI + '/dague_%s.png' % name)

# --- le Backstab : la dague plantee dans un dos, 22x22 ------------------------------------------------------
STAB = Image.new('RGBA', (22, 22))
d = ImageDraw.Draw(STAB)
d.polygon([(2, 21), (3, 15), (7, 12), (14, 12), (18, 15), (19, 21)], fill=(54, 34, 46, 255), outline=(12, 10, 16, 255))  # epaules
d.rectangle((7, 6, 13, 12), fill=(76, 50, 60, 255), outline=(12, 10, 16, 255))  # tete, de dos
d.line((8, 7, 12, 7), fill=(112, 76, 84, 255))
d.line((4, 16, 6, 14), fill=(96, 62, 74, 255))
blade = sprite(DAGGER, STEEL, 1).transpose(Image.FLIP_TOP_BOTTOM).transpose(Image.FLIP_LEFT_RIGHT).crop((0, 0, 18, 18))
STAB.alpha_composite(blade, (4, 0))
for x, y, c in ((5, 17, 'R'), (4, 18, 'R'), (6, 18, 'R'), (3, 19, 'r'), (5, 19, 'R'), (7, 17, 'r'), (5, 20, 'r'), (8, 19, 'r'), (3, 17, 'F'), (6, 16, 'x')):
    STAB.putpixel((x, y), rgba[c])
save(STAB, UI + '/backstab.png')

# --- plaques ---------------------------------------------------------------------------------------------------
def plate(name, w, h, edge, light, fill, gem):
    im = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(im)
    mid = h // 2
    d.rectangle((3, 1, w - 4, h - 2), fill=(12, 10, 16, 255))
    d.rectangle((4, 2, w - 5, h - 3), fill=edge + (255,))
    d.rectangle((5, 3, w - 6, h - 4), fill=fill + (235,))
    d.line((4, 2, w - 5, 2), fill=light + (255,))
    for x0, s in ((0, 1), (w - 1, -1)):
        for i in range(5):
            for y in range(mid - i, mid + 1 + i):
                im.putpixel((x0 + s * i, y), (12, 10, 16, 255) if y in (mid - i, mid + i) or i == 0 else (gem if i in (2, 3) and abs(y - mid) < 2 else edge) + (255,))
    return im


save(plate('jauge', 110, 20, (70, 44, 104), (150, 104, 208), (18, 14, 26), (216, 60, 56)), UI + '/jauge_assassin.png')
p = plate('invite', 118, 30, (104, 28, 36), (216, 84, 72), (24, 12, 18), (150, 104, 208))
d = ImageDraw.Draw(p)
for x in range(30, 88):  # lueur de sang, en trames
    for y in range(4, 26):
        k = 1 - math.hypot((x - 58) / 40, (y - 15) / 14)
        if k > .2 and ((x + y) % 2 == 0 or k > .6):
            p.putpixel((x, y), mix([(24, 12, 18), (58, 18, 28), (84, 24, 32)], k) + (240,))
d.line((29, 5, 29, 24), fill=(70, 24, 34, 255))
d.line((90, 5, 90, 24), fill=(70, 24, 34, 255))
save(p, UI + '/backstab_plaque.png')

# --- le voile : l'ombre gagne les bords, en trames de gros pixels ----------------------------------------------
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
for name, dark, glow in (('ombre_voile', (10, 6, 18), (64, 36, 104)), ('ombre_voile_vu', (18, 5, 8), (132, 26, 32))):
    w, h = 320, 180
    im = Image.new('RGBA', (w, h))
    for x in range(w):
        for y in range(h):
            q = max(0, math.hypot((x + .5 - w / 2) / (w / 2), (y + .5 - h / 2) / (h / 2)) * .82 + .05 * math.sin(x * .09) * math.cos(y * .13) - .46)
            level = min(6, q * 11 + (BAYER[y % 4][x % 4] / 16 - .5))
            step = max(0, int(level))
            if step:
                edge = min(x, y, w - 1 - x, h - 1 - y)
                im.putpixel((x, y), (glow if step <= 2 else dark) + (min(216, 34 * step + (10 if edge < 6 else 0)),))
    save(im, UI + '/%s.png' % name)

# --- classe : capuche, deux yeux, deux lames croisees --------------------------------------------------------------
ROGUE = """
...........................
...........KKKKK...........
.........KKNnnnNKK.........
........KNnvvvvvnNK........
.......KNnvVVVVVvnNK.......
......KNnvVVVVVVVvnNK......
......KNvVVVwwwVVVvNK......
.....KNnvVwKKKKKwVvnNK.....
.....KNvVwKKKKKKKwVvNK.....
.....KNvVKKKKKKKKKVvNK.....
.....KNvVKxDKKKDxKVvNK.....
.....KNvVKDxKKKxDKVvNK.....
.....KNvVwKKKKKKKwVvNK.....
.....KNnvVwRRRRRwVvnNK.....
......KNvVRrrRrrRVvNK......
.K....KNnvRRrRrRRvnNK....K.
KPK....KNnRrRRRrRnNK....KPK
KSPK..KKNNNRrRrRNNNKK..KPSK
.KSPKKNnnvvnRRRnvvnnNKKPSK.
..KSPKNnvVVvnRnvVVvnNKPSK..
...KSPKnvVVVvnvVVVvnKPSK...
....KSPKvVVVVvVVVVvKPSK....
.....KSPKvVVVVVVVvKPSK.....
....K.KSPKKvvvvvKKPSK.K....
...KgK.KSPKKKKKKKPSK.KgK...
....KgKKKsK.....KsKKKgK....
.....KGGKK.......KKGGK.....
"""
rows = ROGUE.strip('\n').split('\n')
assert len(rows) == 27 and all(len(r) == 27 for r in rows), [len(r) for r in rows]
# la tenue nocturne : capuche et foulard noirs, seuls les yeux et les lames ressortent
night = dict(rgba, N=(14, 14, 18, 255), n=(26, 26, 32, 255), v=(42, 42, 50, 255), V=(60, 60, 70, 255), w=(104, 104, 120, 255), r=(34, 34, 40, 255), R=(50, 50, 58, 255), S=(255, 255, 255, 255), g=(70, 58, 54, 255), G=(108, 92, 84, 255))
face = sprite(ROGUE, night, 1)
grey = face.copy()
for y in range(27):
    for x in range(27):
        c = face.getpixel((x, y))
        if c[3]:
            l = lum(c) * 100
            grey.putpixel((x, y), (int(14 + l * .30), int(14 + l * .31), int(18 + l * .36), 255))
save(face, CS + 'Icon_AssassinOn_00.png')
save(grey, CS + 'Icon_Assassin_00.png')
STOPS = [(20, 12, 34), (84, 34, 78), (212, 72, 72)]
for state in ('', 'High', 'Press'):
    im = Image.open(VANILLA + 'IconBGLegends%s_00.png' % state).convert('RGBA')
    q = im.copy()
    for y in range(im.height):
        for x in range(im.width):
            c = im.getpixel((x, y))
            if c[3] and lum(c) > .02:
                v = mix(STOPS, min(1, max(0, (lum(c) - .2) / (.62 if state == 'High' else .42))))
                if state == 'High':
                    v = tuple(min(255, int(p * 1.15 + 18)) for p in v)
                q.putpixel((x, y), v + (c[3],))
    d = ImageDraw.Draw(q)
    for cx, cy in ((4, 4), (46, 4), (4, 46), (46, 46)):
        d.rectangle((cx, cy, cx + 3, cy + 3), fill=(188, 148, 244, 255))
    save(q, CS + 'IconBGAssassin%s_00.png' % state, 1)

if SHEET:
    page = Image.new('RGBA', (1500, 1150), (60, 62, 72, 255))
    d = ImageDraw.Draw(page)
    x = y = 6
    row = 0
    items = [(n, i) for n, i in done] + [(n, G['render']([(n, (0, 0, 0))], cell=8, yaw=1.1, size=(200, 230), center=(0, 0, 0))) for n in ('dague', 'dague_fp', 'entaille', 'goutte', 'fumee')]
    for name, im in items:
        k = 1 if im.width > 150 else 4 if im.width < 60 else 2
        b = im.convert('RGBA').resize((im.width * k, im.height * k), Image.NEAREST)
        if b.width > 640:
            b = b.resize((480, 270))
        if x + b.width > 1490:
            x, y, row = 6, y + row + 18, 0
        page.alpha_composite(b, (x, y + 12))
        d.text((x, y), name[:22], fill=(255, 255, 255, 255))
        x, row = x + max(b.width, 90) + 8, max(row, b.height)
    page.convert('RGB').save(SHEET)
print('images de l\'Assassin :', len(done))
