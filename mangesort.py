"""Images du Hexeater : tenue, sort sous ses cinq formes, icones, bouton du sac, jauge et classe (apres images.py et assets.py).
usage : python mangesort.py <jeu d'origine (lecture seule)> <dossier du mod>"""
import math, os, runpy, sys
from PIL import Image, ImageDraw

SRC, DST = sys.argv[1], sys.argv[2]
sys.argv = ['models.py', SRC, DST]
G = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models.py'))
UI, sprite = G['UI'], G['sprite']
CS = DST + '/images/ui/Main Menus/Play/PlayerCreation/ClassSelection/ClassSelect_'
VANILLA = SRC + '/images/ui/Main Menus/Play/PlayerCreation/ClassSelection/ClassSelect_'
PAL = {'K': (14, 8, 20), 'a': (38, 18, 54), 'b': (66, 32, 92), 'c': (102, 54, 136), 'd': (146, 88, 182), 'r': (120, 16, 60), 'R': (180, 32, 88), 'p': (236, 72, 192), 'P': (255, 180, 236),
       'W': (252, 248, 226), 'w': (206, 192, 156), 'q': (150, 132, 104)}
rgba = {k: v + (255,) for k, v in PAL.items()}
dim = {k: tuple(int(24 + sum(v) / 3 * .24) for _ in range(3)) + (255,) for k, v in PAL.items()}
done = 0


def save(im, path, scale=2):
    global done
    os.makedirs(os.path.dirname(path), exist_ok=True)
    (im.resize((im.width * scale, im.height * scale), Image.NEAREST) if scale > 1 else im).save(path)
    done += 1


def lum(c): return (c[0] * 30 + c[1] * 59 + c[2] * 11) / 25500


def mix(stops, t):
    t = max(0, min(.9999, t)) * (len(stops) - 1)
    a, b, k = stops[int(t)], stops[int(t) + 1], t % 1
    return tuple(round(x + (y - x) * k) for x, y in zip(a, b))


class Art:
    def __init__(self, w, h): self.w, self.h, self.d = w, h, {}
    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h: self.d[x, y] = c
    def outline(self):
        for (x, y) in list(self.d):
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x + a, y + b) not in self.d and 0 <= x + a < self.w and 0 <= y + b < self.h: self.d[x + a, y + b] = 'K'
    def image(self, pal=rgba):
        im = Image.new('RGBA', (self.w, self.h))
        for (x, y), c in self.d.items(): im.putpixel((x, y), pal[c])
        return im


def maw(art, cx, cy, r, gape, eyes=1, look=1):
    """une gueule de profil, tournee vers la droite (look = 1) ou la gauche"""
    for y in range(int(cy - r) - 1, int(cy + r) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            dx, dy = (x - cx) * look, y - cy
            q = math.hypot(dx, dy)
            if q > r + .2: continue
            h = (dx + r * .5) * gape
            if h > 0 and abs(dy - .5) < h:
                if dx < r * .1: art.put(x, y, 'R' if abs(dy - .5) < h * .6 else 'r')
                continue
            edge = h > 0 and abs(dy - .5) < h + 1.1
            art.put(x, y, 'p' if edge else 'd' if dy < -r * .55 and dx < r * .4 else 'c' if dy < -r * .1 else 'b' if dy < r * .55 else 'a')
    n = max(2, int(r * .62))
    for i in range(n):                                                  # crocs
        dx = r * .02 + i * (r * .82) / max(1, n - 1)
        h = (dx + r * .5) * gape
        for sign in (-1, 1):
            for k in range(2 if r > 4 and i else 1):
                art.put(int(round(cx + look * dx)), int(round(cy + .5 + sign * (h - .4 - k))), 'W' if k == 0 else 'w')
    for i in range(eyes):
        art.put(int(round(cx + look * (r * .12 - i * 2))), int(round(cy - r * .58 - (i % 2) * .5)), 'P')


# --- le sort, une image par forme, 18 x 18 --------------------------------------------------------------------
def form(stage):
    art = Art(18, 18)
    if stage == 1:
        maw(art, 10, 9, 5.2, .75)
        for x, y in ((3, 7), (2, 9), (4, 9), (3, 11), (1, 9)): art.put(x, y, 'p')
    elif stage == 2:
        maw(art, 12, 4, 3.2, .8); maw(art, 12, 14, 3.2, .8); maw(art, 6, 9, 4.2, .8)
    elif stage == 3:                                                   # elle a trois yeux et tourne : elle piste
        maw(art, 11, 7, 5.6, .7, 3)
        for i in range(14):
            a = math.radians(95 + i * 13)
            art.put(int(round(10 + 7.6 * math.cos(a))), int(round(8.5 + 7.6 * math.sin(a))), 'P' if i < 4 else 'p')
    elif stage == 4:
        for i in range(12):
            a = i * math.pi / 6
            for k in range(6, 9 if i % 2 == 0 else 8): art.put(int(round(8.5 + k * math.cos(a))), int(round(8.5 + k * math.sin(a))), 'P' if k < 7 else 'p')
        maw(art, 8, 8, 5.0, .75, 2)
    else:                                                               # de face : la gueule finale
        for y in range(18):
            for x in range(18):
                q = math.hypot((x - 8.5) / 8.2, (y - 9) / 7.6)
                if q > 1: continue
                m = math.hypot((x - 8.5) / 6.4, (y - 10.6) / 4.6)
                art.put(x, y, 'K' if m < .52 else 'r' if m < .8 else 'p' if m < 1.02 else 'd' if y < 3 else 'c' if y < 6 else 'b')
        for x, long in ((4, 2), (6, 3), (8, 2), (9, 2), (11, 3), (13, 2)):
            top = 10.6 - 4.6 * math.sqrt(max(0, 1 - ((x - 8.5) / 6.4) ** 2)); low = 21.2 - top
            for k in range(long): art.put(x, int(round(top)) + k, 'W' if k < long - 1 else 'w')
            for k in range(long - 1): art.put(x, int(round(low)) - k, 'W' if k == 0 else 'w')
        for x in (5, 12): art.put(x, 4, 'P'); art.put(x, 3, 'P')
        for x, y in ((7, 3), (10, 3)): art.put(x, y, 'p')
        for side in (0, 17):
            for k in range(3): art.put(abs(side - 2) + (0 if k == 0 else (1 if side else -1)), 3 - k, 'w' if k < 2 else 'W')
    art.outline()
    return art


for i in range(1, 6): save(form(i).image(), DST + '/items/images/spells/hungry_hex%s.png' % ('' if i == 1 else '_%d' % i))
small = Art(11, 11); maw(small, 5, 5, 4.4, .75); small.outline()
save(small.image(), UI + '/hex_gueule.png'); save(small.image(dim), UI + '/hex_gueule_off.png')
full = Art(11, 11); maw(full, 5, 5, 4.4, .25); full.outline(); save(full.image(), UI + '/hex_ferme.png')

ICONS = {'hex_fourche': [(2, 7, 1.7), (7, 2, 1.7), (7, 8, 1.7)], }
three = Art(11, 11)
maw(three, 3, 5, 2.4, .8); maw(three, 8, 2, 1.8, .8); maw(three, 8, 8, 1.8, .8); three.outline(); save(three.image(), UI + '/hex_fourche.png')
hunt = Art(11, 11)
for i in range(24):
    a = i * math.pi / 12; hunt.put(int(round(5 + 4 * math.cos(a))), int(round(5 + 4 * math.sin(a))), 'p')
for k in (0, 1, 9, 10): hunt.put(5, k, 'P'); hunt.put(k, 5, 'P')
hunt.put(5, 5, 'W'); hunt.outline(); save(hunt.image(), UI + '/hex_piste.png')
boom = Art(11, 11)
for i in range(8):
    a = i * math.pi / 4
    for k in range(0, 5 if i % 2 == 0 else 4): boom.put(int(round(5 + k * math.cos(a))), int(round(5 + k * math.sin(a))), 'W' if k < 2 else 'P' if k < 3 else 'p')
boom.outline(); save(boom.image(), UI + '/hex_eclat.png')
jaws = Art(11, 11)
for x in range(1, 10):
    for y in (1, 2): jaws.put(x, y, 'c' if y == 1 else 'p'); jaws.put(x, 10 - y, 'b' if y == 1 else 'p')
for x in (1, 3, 5, 7, 9):
    for k in range(3 if x % 4 == 1 else 2): jaws.put(x, 3 + k, 'W' if k == 0 else 'w'); jaws.put(x, 7 - (k if k < 2 else 1), 'W' if k == 0 else 'w')
jaws.outline(); save(jaws.image(), UI + '/hex_devore.png')
curse = Art(11, 11)                                                     # un objet qui tourne mal : une epee entouree d'une volute
for k in range(8): curse.put(2 + k, 9 - k, 'w' if k > 2 else 'q'); curse.put(3 + k, 9 - k, 'q') if 2 < k < 7 else None
curse.put(3, 6, 'q'); curse.put(5, 8, 'q')
for x, y in ((8, 5), (9, 6), (8, 7), (7, 9), (9, 8), (2, 2), (3, 1), (1, 4), (3, 3)): curse.put(x, y, 'p')
curse.outline(); save(curse.image(), UI + '/hex_fletri.png')


# --- bouton du sac, 21 x 19 : eteint, pret, plein, enfonce ---------------------------------------------------
def button(face, light, edge, icon, sink=0):
    im = Image.new('RGBA', (21, 19)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 20, 18), 3, fill=(12, 8, 18, 255)); d.rounded_rectangle((1, 1, 19, 17), 2, fill=edge + (255,)); d.rounded_rectangle((2, 2, 18, 16), 2, fill=face + (255,))
    d.line((3, 1 + sink, 17, 1 + sink), fill=light + (255,))
    im.alpha_composite(icon, (5, 4 + sink)); return im


save(button((34, 30, 38), (70, 64, 76), (54, 50, 58), small.image(dim)), UI + '/devorer_off.png')
save(button((54, 22, 70), (206, 120, 222), (130, 62, 150), small.image()), UI + '/devorer_on.png')
save(button((90, 34, 104), (255, 190, 240), (220, 96, 206), full.image()), UI + '/devorer_plein.png')
save(button((38, 14, 50), (130, 62, 150), (96, 42, 112), full.image(), 1), UI + '/devorer_clic.png')

# --- objets, 18 x 18 -------------------------------------------------------------------------------------------
HOOD = """
........KKK.......
......KKdccK......
.....KdccccbK.....
....KdccccbbbK....
...KdccKKKKbbbK...
...KccKKKKKKbbK...
..KdcKWKwKWKKbK...
..KccKKKKKKKKbbK..
..KccKPpKKPpKbbK..
..KccKPpKKPpKbbK..
..KccKKKKKKKKbbK..
..KccWKWKWKWKbbK..
..KdcRrRrRrRbbaK..
.KdccbRRRRRbbbaK..
.KccbbbbbbbbbaaaK.
KdccbbaabbaabbaaK.
KcKbbKaabKKabKaaK.
.K.KK.KK...KK.KK..
"""
ROBE = """
...KKK......KKK...
..KdccKKKKKKcbbK..
.KdcccbRrrRbbbbbK.
KdccccWRrrRwbbbbaK
KccccbRrrrRWbbbbaK
KccKcbWRrrRwbbKaaK
KcK.KcRrrrRWbK.KaK
.K..KcWRrrRwbK..K.
....KcRrrrRWbK....
....KcWRrrRwbK....
....KRRRPPRRRK....
....KdcbRRbbaK....
...KdccbKKbbbaK...
...KccbbaabbbaK...
..KdcbbaabbabbaK..
..KccbKbbabKbbaK..
..KcK.KbaK.KbaaK..
...K...KK...KKK...
"""
for name, rows in (('hex_capuche', HOOD), ('hex_robe', ROBE)):
    r = rows.strip('\n').split('\n'); assert len(r) == 18 and all(len(q) == 18 for q in r), (name, [len(q) for q in r])
    save(sprite(rows, rgba, 1), DST + '/items/images/mod/%s.png' % name)


# --- jauge -----------------------------------------------------------------------------------------------------
def plate(w, h, edge, light, fill, gem):
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im); mid = h // 2
    d.rectangle((3, 1, w - 4, h - 2), fill=(12, 10, 16, 255)); d.rectangle((4, 2, w - 5, h - 3), fill=edge + (255,)); d.rectangle((5, 3, w - 6, h - 4), fill=fill + (235,)); d.line((4, 2, w - 5, 2), fill=light + (255,))
    for x0, s in ((0, 1), (w - 1, -1)):
        for i in range(5):
            for y in range(mid - i, mid + 1 + i):
                im.putpixel((x0 + s * i, y), (12, 10, 16, 255) if y in (mid - i, mid + i) or i == 0 else (gem if i in (2, 3) and abs(y - mid) < 2 else edge) + (255,))
    return im


save(plate(110, 20, (108, 52, 130), (222, 130, 226), (32, 18, 40), (255, 150, 230)), UI + '/jauge_mangesort.png')

# --- classe : la capuche dentee, de face, 27 x 27 ---------------------------------------------------------------
HALF = """
............KK
.........KKKdd
.......KKddccc
......Kddccccc
.....Kdcccccbb
....KdccccbbKK
...KdccccbKKKK
...KcccbKKKKKK
..KdcccKKWWKKK
..KcccbKKWwKWW
..KcccKKKwKKWw
.KdcccKKKKKKwK
.KcccbKKPPpKKK
.KcccbKPPPpKKK
.KcccbKKPppKKK
.KcccbKKKKKKKK
.KcccbKKwKKKwK
.KcccbKwWKKwWK
.KccccKWWKRWWR
.KcccccRRRRRRR
KdccccccRrrrrr
KcccccccbbRRRR
KccccccbbbbbbR
KccKcccbbabbba
KcK.KccbbaabbK
.K...KKbbK.KK.
.......KK.....
"""
half = HALF.strip('\n').split('\n'); assert len(half) == 27 and all(len(q) == 14 for q in half), [len(q) for q in half]
shade = {'d': 'c', 'c': 'b', 'b': 'a'}
face = sprite('\n'.join(r + ''.join(shade.get(c, c) for c in reversed(r[:-1])) for r in half), rgba, 1)
grey = face.copy()
for y in range(27):
    for x in range(27):
        c = face.getpixel((x, y))
        if c[3]:
            l = lum(c) * 100
            grey.putpixel((x, y), (int(14 + l * .32), int(14 + l * .33), int(18 + l * .37), 255))
save(face, CS + 'Icon_HexeaterOn_00.png'); save(grey, CS + 'Icon_Hexeater_00.png')
STOPS = [(44, 14, 54), (136, 50, 140), (250, 150, 226)]
for state in ('', 'High', 'Press'):
    im = Image.open(VANILLA + 'IconBGLegends%s_00.png' % state).convert('RGBA'); q = im.copy()
    for y in range(im.height):
        for x in range(im.width):
            c = im.getpixel((x, y))
            if c[3] and lum(c) > .02:
                v = mix(STOPS, min(1, max(0, (lum(c) - .2) / (.62 if state == 'High' else .42))))
                if state == 'High': v = tuple(min(255, int(p * 1.15 + 18)) for p in v)
                q.putpixel((x, y), v + (c[3],))
    d = ImageDraw.Draw(q)
    for cx, cy in ((4, 4), (46, 4), (4, 46), (46, 46)): d.rectangle((cx, cy, cx + 3, cy + 3), fill=(255, 130, 224, 255))
    save(q, CS + 'IconBGHexeater%s_00.png' % state, 1)
print('images du Hexeater :', done)
