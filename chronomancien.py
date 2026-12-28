"""Images du Chronomancien : baton, manteau, icones, jauge et classe (apres images.py, giga.py et assets.py).
usage : python chronomancien.py <jeu d'origine (lecture seule)> <dossier du mod> [planche.png]"""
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
rgba.update(K=(12, 10, 18, 255))
dim = {k: tuple(int(24 + sum(c[:3]) / 3 * .24) for _ in range(3)) + (255,) for k, c in rgba.items()}
dim['K'] = (12, 10, 16, 255)


def art(rows, w, h):
    r = rows.strip('\n').split('\n')
    assert len(r) == h and all(len(x) == w for x in r), (len(r), [len(x) for x in r])
    return rows


# --- le baton et le manteau dans le sac, 18x18 -----------------------------------------------------------
STAFF = art('''
................KK
...............KBK
..............KBBK
...........KKKBBK.
..........KBBKBK..
.........KBKKBKK..
.........KBKQHKBK.
.........KBKHKKBK.
........KKcBKKBcK.
.......KJKKcBBcK..
......KIiK.KKKK...
.....KJiK.........
....KBcK..........
...KIiK...........
.KKJiK............
KBKKK.............
KHBK..............
.KK...............
''', 18, 18)
MANTLE = art('''
.....KKKKKKKK.....
....KBcBccBcBK....
...KcBKKKKKKBcK...
..KJIKjjjjjjKIJK..
..KJIijjjjjjiIJK..
.KJIiIBBBBBBIiIJK.
.KJIiBIIQIIIBiIJK.
.KIIiBIIQIIIBiIIK.
.KIIiBIIQHHIBiIIK.
.KIIiBIIIIIIBiIIK.
.KIIiBIIIIIIBiIIK.
.KIhiIBBBBBBIihIK.
.KIiihIihIihIiiIK.
.KhIHiIHiIHiIHihK.
KIHiihIiHhIiihiHIK
KBcBcBcBcBcBcBcBcK
.KKcBcBcBcBcBcBKK.
...KKKKKKKKKKKK...
''', 18, 18)
save(sprite(STAFF, rgba, 1), DST + '/items/images/mod/baton.png')
save(sprite(MANTLE, rgba, 1), DST + '/items/images/mod/manteau.png')
REWIND = art('''
......KKKKKK......
....KKBBBBBBKK....
...KBBcKKKKcBBK...
.KKBcKKjjjjKKcBK..
.KBKKjjjQjjjjKcBK.
KBBKjjjjQjjjjjKBK.
KBBBKjjjQjjjjjKcBK
KBBBBKjjQjjjjjjKBK
KKKKKKjjQHHHjjjKBK
...KjjjjBBjjjjjKBK
KBKjjjjjjjjjjjjKBK
KBcKjjjjjjjjjjKcBK
.KBKjjjjjjjjjjKBK.
.KBcKjjjjjjjjKcBK.
..KBcKKjjjjKKcBK..
...KBBcKKKKcBBK...
....KKBBBBBBKK....
......KKKKKK......
''', 18, 18)
save(sprite(REWIND, rgba, 1), DST + '/items/images/spells/rewind.png')
# Time Rift : le cadran de Rewind, fendu par une dechirure claire
rgba_rift = dict(rgba); rgba_rift.update({'0': (0, 0, 0, 255), '1': (236, 255, 250, 255), '2': (110, 236, 214, 255), '3': (110, 80, 190, 255)})
crack = [list(row) for row in REWIND.strip().split('\n')]
for y, x, w in ((0, 11, 1), (1, 11, 1), (2, 10, 2), (3, 10, 2), (4, 9, 2), (5, 8, 3), (6, 8, 3), (7, 9, 3), (8, 9, 2), (9, 8, 3), (10, 7, 3), (11, 7, 2), (12, 6, 3), (13, 7, 2), (14, 6, 2), (15, 6, 2), (16, 5, 2), (17, 5, 1)):
    for i, c in enumerate('0' + ('2' if w == 1 else '21' if w == 2 else '213') + '0'):
        if 0 <= x - 1 + i < 18:
            crack[y][x - 1 + i] = c
save(sprite('\n'.join(''.join(r) for r in crack), rgba_rift, 1), DST + '/items/images/spells/time_rift.png')

# --- icones 11x11 : l'Echo (deux silhouettes decalees) et le retour ---------------------------------------
ICONS = {
'temps_echo': '''
...KKK.....
..KhhhKKK..
..KhhKBBBK.
..KhhKBBBK.
.KhKKKKBKK.
KhhKBBBBBBK
KhhKBKBBKBK
KKhKKKBBKKK
.KhhKKBBBK.
.KhKKBKKBK.
.KKKKKKKKK.
''', 'temps_echo_fort': '''
.K.KKK...K.
KQKHHHKKKQK
.KKHHKWWWK.
..KHHKWWWK.
.KHKKKKWKK.
KHHKWWWWWWK
KHHKWKWWKWK
KKHKKKWWKKK
.KHHKKWWWK.
KQHKKWKKWKK
.KKKKKKKKQK
''', 'temps_retour': '''
...KKKKK...
.KKBBBBBKK.
KBKBKKKBBK.
KBBKjQjKKBK
KBBBKQjjjBK
KKKKKQHHjBK
.KKjjjjjjBK
KBKjjjjjKBK
.KBKKKKKBK.
..KBBBBBK..
...KKKKK...
'''}
for name, rows in ICONS.items():
    save(sprite(art(rows, 11, 11), rgba, 1), UI + '/%s.png' % name)
save(sprite(ICONS['temps_retour'], dim, 1), UI + '/temps_retour_off.png')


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


save(plate('jauge', 110, 20, (92, 66, 140), (252, 216, 132), (22, 18, 44), (255, 150, 206)), UI + '/jauge_chronomancien.png')

# --- classe : un visage d'horloge sous un capuchon de nuit, et le sable qui s'ecoule ------------------------
CLOCK = '''
...........KKKKK...........
.........KKJJJJJKK.........
.......KKJIIIIIIIJKK.......
......KJIIiiiiiiiIIJK......
.....KJIiiiKKKKKiiiIJK.....
....KJIiiKKBBBBBKKiiIJK....
....KJIiKBBcQQQcBBKiIJK....
...KJIiKBcKKKQKKKcBKiIJK...
...KJIiKBKKKKQKKKKBKiIJK...
...KJIKBcKKKKQKKKKcBKIJK...
...KJIKBKKKKKQKKKKKBKIJK...
...KJIKBQKKKKQKKKKQBKIJK...
...KJIKBQQKKKWHHHQQBKIJK...
...KJIKBQKKKKKKHHKQBKIJK...
...KJIKBKKKKKKKKKKKBKIJK...
...KJIKBcKKKKKKKKKcBKIJK...
...KJIiKBKKKKKKKKKBKiIJK...
...KJIiKBcKKKQKKKcBKiIJK...
....KJIiKBBcQQQcBBKiIJK....
....KJIiiKKBBBBBKKiiIJK....
...KKJIIiiiKKKKKiiiIIJKK...
..KBKKJIIIiiiHiiiIIIJKKBK..
.KBcBKKJIIIIIBIIIIIJKKBcBK.
KBcKcBKKJJIIBHBIIJJKKBcKcBK
KcK.KcBKKKJJBBBJJKKKBcK.KcK
.K...KcBcKKKHBHKKKcBcK...K.
......KKKK..KKK..KKKK......
'''
rows = CLOCK.strip('\n').split('\n')
assert len(rows) == 27 and all(len(r) == 27 for r in rows), [len(r) for r in rows]
face = sprite(CLOCK, rgba, 1)
grey = face.copy()
for y in range(27):
    for x in range(27):
        c = face.getpixel((x, y))
        if c[3]:
            l = lum(c) * 100
            grey.putpixel((x, y), (int(14 + l * .30), int(14 + l * .31), int(18 + l * .36), 255))
save(face, CS + 'Icon_ChronomancerOn_00.png')
save(grey, CS + 'Icon_Chronomancer_00.png')
STOPS = [(26, 20, 60), (132, 70, 140), (255, 190, 170)]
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
        d.rectangle((cx, cy, cx + 3, cy + 3), fill=(252, 216, 132, 255))
    save(q, CS + 'IconBGChronomancer%s_00.png' % state, 1)

if SHEET:
    page = Image.new('RGBA', (1500, 1150), (60, 62, 72, 255))
    d = ImageDraw.Draw(page)
    x = y = 6
    row = 0
    items = [(n, i) for n, i in done] + [(n, G['render']([(n, (0, 0, 0))], cell=8, yaw=1.1, size=(200, 230), center=(0, 0, 0))) for n in ('baton', 'manteau', 'cadran', 'aiguille', 'sable')]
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
print('images du Chronomancien :', len(done))
