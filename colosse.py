"""Images du Colosse : objets, sort, icones, jauge, classe et voile de pierre (apres images.py, giga.py et assets.py).
usage : python colosse.py <jeu d'origine (lecture seule)> <dossier du mod> [planche.png]"""
import math, os, random, runpy, sys
from PIL import Image, ImageDraw

SRC, DST = sys.argv[1], sys.argv[2]
SHEET = sys.argv[3] if len(sys.argv) > 3 else None
sys.argv = ['models.py', SRC, DST]
G = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models.py'))
COLORS, UI, sprite = dict(G['COLORS'], **G['STONE_ART']), G['UI'], G['sprite']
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
rgba.update(K=(12, 10, 18, 255))
dim = {k: tuple(int(24 + sum(c[:3]) / 3 * .24) for _ in range(3)) + (255,) for k, c in rgba.items()}
dim['K'] = (12, 10, 16, 255)


def art(rows, w, h):
    r = rows.strip('\n').split('\n')
    assert len(r) == h and all(len(x) == w for x in r), (len(r), [len(x) for x in r])
    return rows


# --- objets du sac et sort, 18x18 --------------------------------------------------------------------------
STONE = '[]{}/'
MENHIR = art('''
......KKKKKK......
....KK//}/}}K.....
...K/}}}}{}}}K....
...K}}{{}}{{}]K...
..K/}{{{{{{}{]K...
..K}{@{{@{{@{]K...
..K}{{@{@{@{{]K...
..K}{{{@@@{{{]K...
.K;}}{{{@{{{{]]K..
.K;;}{{{^{{{{{]K..
.K;}{{{{^{{]{{]K..
.K}}{{{{@{{{]{]K..
.K}{{]{{@{{{{{]K..
.K}{{{@@@@@{{]]K..
.K}{]{{{{{{{]][K..
.K]{{]]{]]{]][[K..
..KK]][[][[[[KK...
....KKKKKKKKK.....
''', 18, 18)
IDOL = art('''
....KKKKKKKKKK....
...K//}/}}/}}}K...
...K/}}}}{}}}{K...
...K}}}{}}}{}{K...
..KK}{{}{{{}{]KK..
.K/}}}}}}/}}}}}]K.
.K}{{{{{}}{{{{{]K.
.K}K[[[[}{[[[[K]K.
.K}K@^@[/{@^@[K]K.
.K{K[$[[/{[$[[K]K.
..KK{]]{/{{]]{KK..
...K}{{/}{}{{]K...
...K}{}/{{{}{]K...
...K}{]KKKK]{]K...
...K}{{{{{{{{]K...
...K{[KKKKKK[]K...
...K;}{{{{{{]]K...
....KKKKKKKKKK....
''', 18, 18)
CUIRASS = art('''
..................
..KKKK......KKKK..
.K//}}KKKKKK}/}}K.
K;}}{{K[[[[K}}{;;K
K;;{{]K{}}{K{{{;]K
K}{{]K}}{{}}K{{]]K
.K{]K}{{@@{{{K]]K.
.KKK}{{@^^@{{]KKK.
...K}{@@^^@@{]K...
...K}{{@^^@{$]K...
...K}$${@@{{{]K...
...K{{{{{{{{]]K...
...KK[[[[[[[[KK...
...K}{{K}{K{{]K...
..K}}{{K}{K{{{]K..
..K{;;]K{]K;;]]K..
...KKKKKKKKKKKK...
..................
''', 18, 18)
STATUE = art('''
......KKKKKK......
.....K/}}}}{K.....
.....K}{{{{]K.....
.....K@K{K@]K.....
.....K}{}{{]K.....
...KKK{KKK{]KKK...
..K//}K[[[[K}}{K..
.K/}}{}{{{{{}{{]K.
.K}{{K}{@{{{]K{]K.
.K}{]K{{@@{{]K]]K.
.K{{{KKKK@{KKK{]K.
.K}{{{}}}K@}{{{]K.
..KK]{{{]K${{]KK..
....KKKKKK@KKK....
....K}{{K$K{{]K...
....K}{]K.K}{]K...
...K}{{]K.K}{{]K..
...KKKKKK.KKKKKK..
''', 18, 18)


def keystone():
    # la masse en travers de la case : u le long du manche, v en largeur
    grid = [['.'] * 18 for _ in range(18)]
    for y in range(18):
        for x in range(18):
            u, w = ((x - 1) + (16 - y)) / math.sqrt(2), ((x - 1) - (16 - y)) / math.sqrt(2)
            c = None
            if 9.4 <= u <= 16.8 and abs(w) <= 3.0 + (u - 9.4) * .24:
                c = '^' if abs(w) < .6 and 12 < u < 15 else '@' if abs(w) < .6 and 11 < u < 16.4 else '/' if u > 15.6 or w < -1.9 - (u - 9.4) * .24 else ']' if w > 1.6 + (u - 9.4) * .24 or u < 10.4 else '{' if (x * 7 + y * 5) % 6 else '}'
            elif 8.0 <= u < 9.4 and abs(w) <= 1.8: c = 'c' if w < 0 else 'D'
            elif 1.0 <= u < 8.0 and abs(w) <= .95: c = '4' if int(u * .7) % 2 else '5'
            elif -.8 <= u < 1.0 and abs(w) <= .95: c = 'D'
            if c: grid[y][x] = c
    full = [r[:] for r in grid]
    for y in range(18):
        for x in range(18):
            if grid[y][x] == '.' and any(0 <= x + a < 18 and 0 <= y + b < 18 and grid[y + b][x + a] != '.' for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): full[y][x] = 'K'
    return '\n'.join(''.join(r) for r in full)


for name, rows in (('clef', keystone()), ('menhir', MENHIR), ('idole', IDOL), ('basalte', CUIRASS)):
    save(sprite(rows, rgba, 1), DST + '/items/images/mod/%s.png' % name)
save(sprite(STATUE, rgba, 1), DST + '/items/images/spells/stone_form.png')

# --- icones 11x11 : l'idole qui veille, la pierre qui eclate, le monument ----------------------------------
ICONS = {
'pierre_prete': '''
..KKKKKKK..
.K//}}}}{K.
.K}}{{}{{K.
K}}}}}}}{]K
K}[@[}[@[]K
K}[[[}[[[]K
.K}{}}}{]K.
.K}{{{{{]K.
.K}[[[[[]K.
.K;}{{{]]K.
..KKKKKKK..
''', 'pierre_eclat': '''
.KK..K..KK.
K/}KK^KK{]K
K}K.K^K.K]K
.KK@@^@@KK.
..K@^W^@K..
KK^^WWW^^KK
..K@^W^@K..
.KK@@^@@KK.
K{K.K^K.K]K
K]}KK^KK{[K
.KK..K..KK.
''', 'monument': '''
....KKK....
...K/}{K...
..K/}}{]K..
..K}@{@]K..
..K}{{{]K..
..K}{@{]K..
..K}{@{]K..
.KK}{@{]KK.
K//}{{{{]]K
K}{{{]]][[K
.KKKKKKKKK.
'''}
ICONS['pierre_replique'] = '''
....KKKKK..
...K/}}{]K.
..K/}@^{{]K
..K}@^@{{]K
..K}{^@@]]K
...K{{]@]K.
..K4KKKKK..
.K4K.@.....
K4K.^..@...
K5K...^....
.K.........
'''
for name, rows in ICONS.items():
    save(sprite(art(rows, 11, 11), rgba, 1), UI + '/%s.png' % name)
save(sprite(ICONS['pierre_prete'], dim, 1), UI + '/pierre_prete_off.png')
hot = [list(r) for r in keystone().split('\n')]  # l'icone de l'effet : la masse, sa pierre fendue de feu
for y in range(18):
    for x in range(18):
        u, w = ((x - 1) + (16 - y)) / math.sqrt(2), ((x - 1) - (16 - y)) / math.sqrt(2)
        if u < 9.4: continue
        if hot[y][x] == 'K': hot[y][x] = '@'
        elif hot[y][x] in '}{]/' and (x * 5 + y * 3) % 8 == 0: hot[y][x] = '@'
save(sprite('\n'.join(''.join(r) for r in hot), rgba, 1), UI + '/effet_replique.png')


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


save(plate('jauge', 110, 20, (126, 84, 62), (240, 176, 122), (34, 28, 30), (255, 176, 72)), UI + '/jauge_colosse.png')

# --- classe : le visage de l'idole, de face ; une moitie, puis son reflet a l'ombre --------------------------
HALF = '''
..........KKKK
.......KKK////
......K//}}}}}
......K/}}}{}}
.....K/}}{{}}}
.....K/}{}}}{{
.....K}}{}}}}}
...KKK}}}}}}}}
..K/}}}/}}}}}/
..K}}}}}}}}}}}
..K}K]]]]]{}//
..K}K[[[[[[{//
..K}K[$@@@[{//
..K}K[@^^@[{//
..K{K[$@@$[{//
..K{K]][[[]}//
..K{K}}{{{{}//
...KK}{{{{}}//
....K}}{{{K}}/
....K/}}{{KKKK
....K}}}{{{{{}
....K}}{{KKKKK
....K}{{K[[[[[
....K}}{{KKKKK
....K;}}{{{}}}
.....K;;}}}}}}
......KKKKKKKK
'''
half = art(HALF, 14, 27).strip('\n').split('\n')
shade = {'/': '}', '}': '{', '{': ']', ']': '[', ';': ','}
rows = [r + ''.join(shade.get(c, c) for c in reversed(r[:-1])) for r in half]
face = sprite('\n'.join(rows), rgba, 1)
grey = face.copy()
for y in range(27):
    for x in range(27):
        c = face.getpixel((x, y))
        if c[3]:
            l = lum(c) * 100
            grey.putpixel((x, y), (int(14 + l * .32), int(14 + l * .33), int(18 + l * .37), 255))
save(face, CS + 'Icon_ColossusOn_00.png')
save(grey, CS + 'Icon_Colossus_00.png')
STOPS = [(50, 30, 28), (158, 82, 50), (255, 200, 128)]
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
        d.rectangle((cx, cy, cx + 3, cy + 3), fill=(255, 176, 72, 255))
    save(q, CS + 'IconBGColossus%s_00.png' % state, 1)

# --- voile de pierre a la premiere personne : des dalles se referment autour du regard ------------------------
W, H, STEP = 240, 135, 21
rnd = random.Random(11)
seeds = [((i + .5 + .74 * (rnd.random() - .5)) * STEP, (j + .5 + .74 * (rnd.random() - .5)) * STEP, rnd.random()) for i in range(-1, W // STEP + 2) for j in range(-1, H // STEP + 2)]


def closing(x, y):  # superieur a 1 : sous la pierre
    return (abs(x - W / 2) / (W * .455)) ** 2.6 + (abs(y - H / 2) / (H * .43)) ** 2.6


kept = {k for k, (x, y, _) in enumerate(seeds) if closing(x, y) > 1}
owner, crack = {}, {}
for y in range(H):
    for x in range(W):
        near = sorted((math.hypot(x - a, y - b), k) for k, (a, b, _) in enumerate(seeds) if abs(x - a) < 46 and abs(y - b) < 46)[:3]
        owner[x, y] = near[0][1]
        crack[x, y] = near[1][0] - near[0][0], near[1][1]
GRANITE = [COLORS[c] for c in STONE]


def slab(x, y):  # couleur d'une case de dalle : arete claire en haut a gauche, sombre en bas a droite
    k = owner[x, y]
    d, other = crack[x, y]
    n = math.sin(x * 12.9898 + y * 78.233) * 43758.5453 % 1
    m = math.sin((x // 3) * 7.13 + (y // 2) * 31.7) * 9341.7 % 1
    tone = 1.0 + 1.1 * seeds[k][2] + (.7 if m > .78 else -.6 if m < .2 else 0) + (.35 if n > .8 else 0)
    if d < 3.4:
        lit = (seeds[other][0] - x) + (seeds[other][1] - y) < 0
        tone += 1.2 if lit else -1.0
    c = GRANITE[max(0, min(4, int(tone)))]
    deep = min(1, .62 + .30 * max(0, 1.75 - closing(x, y)))                # plus sombre vers les bords : l'oeil reste au centre
    return tuple(int(q * deep) for q in c)


rim, ember = Image.new('RGBA', (W, H)), Image.new('RGBA', (W, H))
for y in range(H):
    for x in range(W):
        k = owner[x, y]
        d, other = crack[x, y]
        if k not in kept:
            if other in kept and d < 4.5: rim.putpixel((x, y), (8, 6, 8, int(130 * (1 - d / 4.5))))  # ombre portee sur la vue
            continue
        inner = other not in kept
        rim.putpixel((x, y), (GRANITE[0] if inner else (14, 11, 14)) + (255,) if d < 1.5 else slab(x, y) + (255,))
        q = closing(x, y)
        if not inner and d < 1.5: ember.putpixel((x, y), (COLORS['^'] if q < 1.35 else COLORS['@'] if q < 1.9 else COLORS['$']) + (255,))
        elif not inner and d < 4.0: ember.putpixel((x, y), COLORS['$'] + (int(120 * (1 - (d - 1.5) / 2.5)),))
        elif inner and d < 1.5: ember.putpixel((x, y), COLORS['$'] + (150,))
save(rim, UI + '/pierre_bord.png')
save(ember, UI + '/pierre_lueur.png')
for frame in range(1, 6):  # les dalles sautent vers l'exterieur, tournent un peu et tombent
    t = (frame - .4) / 5
    im = Image.new('RGBA', (W, H))
    moves = {}
    for k in kept:
        x, y, r = seeds[k]
        a = math.atan2((y - H / 2) * 1.3, x - W / 2)
        go = (6 + 16 * r) * t ** .8
        moves[k] = (go * math.cos(a), go * math.sin(a) + 34 * t * t, (r - .5) * 1.9 * t, 1 - .5 * t)
    for y in range(H):
        for x in range(W):
            for k, (mx, my, turn, size) in moves.items():
                sx, sy = seeds[k][0], seeds[k][1]
                u, w = x - sx - mx, y - sy - my
                if abs(u) > 24 or abs(w) > 24: continue
                u, w = u / size, w / size
                p = int(round(sx + u * math.cos(turn) + w * math.sin(turn))), int(round(sy - u * math.sin(turn) + w * math.cos(turn)))
                if p in owner and owner[p] == k:
                    d, other = crack[p]
                    im.putpixel((x, y), (tuple(int(a + (b - a) * t) for a, b in zip(COLORS['@'], (60, 30, 24))) if d < 1.5 else slab(*p)) + (255,))
                    break
    save(im, UI + '/pierre_bris_%d.png' % frame)

if SHEET:
    page = Image.new('RGBA', (1500, 1150), (60, 62, 72, 255))
    d = ImageDraw.Draw(page)
    x = y = 6
    row = 0
    items = [(n, i) for n, i in done] + [(n, G['render']([(n, (0, 0, 0))], cell=8, yaw=1.1, size=(200, 230), center=(0, 0, 0))) for n in ('clef_fp', 'menhir_fp', 'idole', 'basalte')]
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
print('images du Colosse :', len(done))
