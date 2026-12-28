"""Tenue du Chronomancer : chapeau, robe, gants, bottes. Icones (18 x 18) et modeles, dans le bleu nuit et le laiton de son manteau.
usage : python chrono_tenue.py <jeu d'origine (lecture seule)> <dossier du jeu avec le mod>   (models.py les inscrit a la fin de models.txt)"""
import os, shutil, sys, tempfile, runpy
from PIL import Image

SRC, DST = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
tmp = tempfile.mkdtemp()
os.makedirs(tmp + '/models/mod')
sys.argv = ['models.py', SRC, tmp]
G = runpy.run_path(os.path.join(HERE, 'models.py'))
game, paint = G['game'], G['paint']

# --- icones : les formes du jeu, reteintes ; un cadran sur le chapeau et sur la robe ----------------------------------------
NIGHT = [(20, 16, 44), (32, 28, 68), (48, 40, 100), (66, 58, 136), (92, 84, 176), (124, 116, 208)]
BRASS = [(92, 60, 36), (140, 92, 48), (192, 140, 68), (232, 188, 100), (252, 224, 148)]
lum = lambda c: (c[0] * 30 + c[1] * 59 + c[2] * 11) / 100


def load(name): return Image.open(SRC + '/items/images/%s.png' % name).convert('RGBA').resize((18, 18), Image.NEAREST)


def tint(im, pick):
    """chaque ton du jeu devient le ton de meme rang d'une palette : la lumiere et les plis ne bougent pas"""
    groups = {}
    for y in range(18):
        for x in range(18):
            c = im.getpixel((x, y))
            if c[3] and max(c[:3]) > 8: groups.setdefault(pick(x, y, c), []).append((lum(c), x, y))
    out = im.copy()
    for ramp, cells in groups.items():
        ramp = {'n': NIGHT, 'b': BRASS}[ramp]
        lo, hi = min(q[0] for q in cells), max(q[0] for q in cells)
        for l, x, y in cells: out.putpixel((x, y), ramp[min(len(ramp) - 1, int((l - lo) / max(1, hi - lo) * len(ramp)))] + (255,))
    return out


def stamp(im, x0, y0, rows):
    PAL = {'#': (0, 0, 0), 'B': BRASS[4], 'b': BRASS[3], 'c': BRASS[2], 'd': BRASS[1], 'k': (22, 18, 48), 'H': (252, 140, 200), 'W': (255, 244, 250)}
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != '.': im.putpixel((x0 + x, y0 + y), PAL[c] + (255,))
    return im


warm = lambda c: c[0] > c[2] * 1.25 and c[0] > c[1] * 1.15
hat = stamp(tint(load('HatWizard'), lambda x, y, c: 'b' if warm(c) or c[1] > c[2] else 'n'), 5, 7, ['.bBb.', 'bkWkb', 'BkHHc', 'ckkkd', '.cdd.'])
robe = tint(load('robe_wizard'), lambda x, y, c: 'b' if warm(c) or c[1] >= c[2] else 'n')
robe = stamp(robe, 6, 5, ['.bBb.', 'bkWkb', 'BkHHc', 'ckkkd', '.cdd.'])
gloves = tint(load('Gloves'), lambda x, y, c: 'b' if y in (14, 15) else 'n')
boots = tint(load('LeatherBoots'), lambda x, y, c: 'b' if y in (6, 7) or y == 15 else 'n')
for name, im in (('chapeau', hat), ('robe', robe), ('gants', gloves), ('bottes', boots)):
    im.resize((36, 36), Image.NEAREST).save(DST + '/items/images/mod/temps_%s.png' % name)

# --- modeles ---------------------------------------------------------------------------------------------------------------------
cloth = lambda l: 'j' if l < .28 else 'i' if l < .66 else 'I'
DIAL = ['.ccc.', 'cjQjc', 'cjHHc', 'cjjjc', '.ccc.']


def pointed_hat():
    """le chapeau de sorcier du jeu : x devant, y vers le bas, z la largeur"""
    v = game(202)
    band = {k for k, c in v.rgb.items() if c[0] > c[2] * 1.2}
    low = max(y for _, y, _ in v.d)
    paint(v, lambda x, y, z, l: ('B' if l > .5 else 'c') if (x, y, z) in band else cloth(l))
    brim = {(x, z) for (x, y, z) in v.d}
    for (x, y, z) in list(v.d):                                      # un galon tout au bord
        if y >= low - 2 and any((x + a, z + b) not in brim for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): v.d[x, y, z] = 'c'
    ys = sorted({k[1] for k in band}); top, mid = ys[0], round(sum(k[2] for k in band) / len(band))
    for dy, row in enumerate(['.B.', 'BQB', 'BHB', '.B.']):          # son petit cadran, sur le devant du ruban
        for dz, c in enumerate(row):
            y, z = top - 1 + dy - (len(ys) > 2), mid - 1 + dz
            xs = [x for (x, yy, zz) in v.d if yy == y and zz == z]
            if c != '.' and xs: v.d[max(xs), y, z] = c
    return v


def robe_model(short):
    v = game(1451 if short else 35)
    mid, low, front = (v.s[1] - 1) // 2, max(z for *_, z in v.d), {}
    for (x, y, z) in v.d: front[y, z] = max(x, front.get((y, z), -1))
    top = min(z for (y, z) in front if y == mid)
    belt = low - 2

    def fn(x, y, z, l):
        dy, dz = y - mid + 2, z - top - 1
        if x == front[y, z] and 0 <= dy < 5 and 0 <= dz < 5 and z < belt and DIAL[dz][dy] != '.': return DIAL[dz][dy]
        if z == belt: return 'B' if (y + x) % 3 == 0 else 'c'
        if z == low: return 'B' if (x + y) % 2 else 'c'
        if z <= top + 1 and abs(y - mid) <= 2: return 'c' if z == top else cloth(l)
        return cloth(l)
    return paint(v, fn)


def ground_gloves():
    v = game(26); low = min(x for x, *_ in v.d)
    return paint(v, lambda x, y, z, l: 'B' if x == low + 1 else 'c' if x == low else cloth(l))


def arm(index):
    v = game(index)
    hand = {k for k, c in v.rgb.items() if c[0] - c[1] >= 28}
    assert hand, index
    near = lambda k: any((k[0] + a, k[1] + b, k[2] + c) in hand for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1))
    wrist = {k for k in v.d if k not in hand and near(k)}
    if index == 637: low = min(k[2] for k in hand if k[2] > 15) if False else None
    return paint(v, lambda x, y, z, l: cloth(min(1, l + .1)) if (x, y, z) in hand else ('B' if l > .45 else 'c') if (x, y, z) in wrist else 'j' if l < .5 else 'i')


def boot(index):
    v = game(index)
    shoe = {k for k, c in v.rgb.items() if index == 32 or c[2] > 0}
    low = max(z for *_, z in v.d)
    cuff = low - (3 if index in (1463, 1464) else 4)
    return paint(v, lambda x, y, z, l: 'c' if z == low else 'B' if z == cuff else cloth(l) if z > cuff else 'j' if l < .6 else 'i')


NAMES = {'temps_chapeau': pointed_hat(), 'temps_robe': robe_model(False), 'temps_robe_courte': robe_model(True),
         'temps_gants': ground_gloves(), 'temps_brasD': arm(132), 'temps_brasG': arm(136), 'temps_brasDplie': arm(134), 'temps_brasGplie': arm(138), 'temps_fp': arm(637),
         'temps_bottes': boot(32), 'temps_D': boot(148), 'temps_G': boot(150), 'temps_courtes_D': boot(1463), 'temps_courtes_G': boot(1464)}
for name, v in NAMES.items():
    v.save(name)
    shutil.copy(tmp + '/models/mod/%s.vox' % name, DST + '/models/mod/%s.vox' % name)
shutil.rmtree(tmp)
print('tenue :', ', '.join('%s %s' % (n, v.s) for n, v in NAMES.items()))
