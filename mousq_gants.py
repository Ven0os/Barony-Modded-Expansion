"""Gants de mousquetaire du Gunslinger : icone, modele au sol, bras (deux poses) et main vue de ses yeux.
usage : python mousq_gants.py <dossier du jeu avec le mod>   (models.py les inscrit a la fin de models.txt)"""
import os, shutil, sys, tempfile, runpy
from PIL import Image

DST = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
tmp = tempfile.mkdtemp()
os.makedirs(tmp + '/models/mod')
sys.argv = ['models.py', DST, tmp]
G = runpy.run_path(os.path.join(HERE, 'models.py'))
game, paint = G['game'], G['paint']

# --- icone : la main du gant du jeu, et le large revers evase du mousquetaire ----------------------------------
ART = '''
..................
....##.##.........
....#ML#HH##......
....#MeMLDHH#.....
.....#MeMHDLd#....
......#eLHdLdD#...
......#eHHdHHd#...
......#LHHddDdD#..
...##.#LHddHDHd#..
..#LH#HeHdHDDHd#..
..#HMeeLHdHDDHd#..
...#HLLLdHHDDDd#..
....##WWWWYYY##...
...#TTTUUUUUVV#...
..#TTUUUWUUUVVV#..
..#UUUUUUUVVVVVD#.
..################
..................
'''.strip('\n').split('\n')
PAL = {'#': (0, 0, 0), 'e': (174, 120, 72), 'M': (156, 96, 48), 'L': (132, 78, 42), 'H': (102, 54, 24), 'd': (78, 42, 30), 'D': (48, 24, 18),
       'T': (216, 168, 108), 'U': (168, 114, 66), 'V': (114, 72, 42), 'W': (228, 186, 90), 'Y': (162, 108, 30)}
im = Image.new('RGBA', (18, 18), (0, 0, 0, 0))
for y, row in enumerate(ART):
    for x, c in enumerate(row[:18]):
        if c != '.': im.putpixel((x, y), PAL[c] + (255,))
im.resize((36, 36), Image.NEAREST).save(DST + '/items/images/mod/mousq_gants.png')

# --- modeles : cuir de noyer, revers clair qui deborde d'une case, clou de cuivre, manche du manteau bleu -----
leather = lambda l: '&' if l < .3 else '%' if l < .75 else '!'
cloth = lambda l: '"' if l < .3 else "'" if l < .75 else '`'


def flare(v, ring):
    """le revers depasse d'une case tout autour du poignet"""
    for x, y, z in ring:
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)):
            if (x + dx, y + dy, z + dz) not in v.d: v.put(x + dx, y + dy, z + dz, '(' if dx == 1 else '!')


def ground():
    v = game(26, 1)
    low = min(x for x, *_ in v.d)
    cuff = {k for k in v.d if k[0] <= low + 2}
    paint(v, lambda x, y, z, l: ('(' if x == low + 2 else '!' if l > .4 else '%') if (x, y, z) in cuff else leather(l))
    flare(v, [k for k in cuff if k[0] <= low + 1])
    return v


def arm(index):
    v = game(index, 1)
    hand = {k for k, c in v.rgb.items() if c[0] - c[1] >= 28}
    assert hand, index
    if index == 637: wrist = {k for k in v.d if k not in hand and k[2] >= 17}
    else: wrist = {k for k in v.d if k not in hand and any((k[0] + a, k[1] + b, k[2] + c) in hand for a in (-2, -1, 0, 1, 2) for b in (-1, 0, 1) for c in (-2, -1, 0, 1, 2))}
    lum = dict(v.lum)
    for k in list(v.d):
        l = lum[k]
        v.d[k] = leather(l) if k in hand else ('!' if l > .4 else '%') if k in wrist else cloth(l)
    if index != 637:
        flare(v, wrist)
        front = max(wrist, key=lambda k: (k[0], k[2]))
        v.d[front] = ')'
    return v


NAMES = {'mousq_gants': ground(), 'mousq_brasD': arm(132), 'mousq_brasG': arm(136), 'mousq_brasDplie': arm(134), 'mousq_brasGplie': arm(138), 'mousq_fp': arm(637)}
for name, v in NAMES.items():
    v.save(name)
    shutil.copy(tmp + '/models/mod/%s.vox' % name, DST + '/models/mod/%s.vox' % name)

# apercu : les modeles de face, pour controle
G['M'].update(NAMES)
sheet = Image.new('RGBA', (6 * 200, 220), (58, 52, 46, 255))
for i, name in enumerate(NAMES):
    sheet.alpha_composite(G['render']([(name, (0, 0, 0))], cell=8, size=(200, 220), center=(0, 0, 0)), (200 * i, 0))
if len(sys.argv) > 0 and os.environ.get('APERCU'): sheet.save(os.environ['APERCU'])
shutil.rmtree(tmp)
print('gants :', ', '.join('%s %s' % (n, v.s) for n, v in NAMES.items()))
