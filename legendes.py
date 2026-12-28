"""Icones de la tenue noire de l'Assassin et des pouvoirs des armes legendaires.
usage : python legendes.py <jeu d'origine (lecture seule)> <dossier du mod> [planche.png]"""
import os, sys
from PIL import Image

SRC, DST = sys.argv[1], sys.argv[2]
ICONS, UI = DST + '/items/images/mod', DST + '/images/ui/mod'
C = {'K': (6, 6, 9), '#': (26, 26, 32), '+': (44, 44, 53), '-': (68, 68, 80), '*': (104, 104, 119), 'P': (214, 218, 230),
     'X': (240, 250, 252), 'A': (124, 204, 252), 'a': (60, 124, 236), 'M': (184, 132, 252), 'e': (124, 64, 216), 'E': (68, 32, 132),
     'W': (252, 252, 228), 'Y': (252, 224, 112), 'G': (236, 176, 48), 'g': (176, 112, 20), 'F': (252, 144, 36), 'f': (224, 84, 24), 'R': (188, 52, 48), 'r': (120, 28, 36)}


def draw(art, size, dim=False):
    rows = art.strip('\n').split('\n')
    assert len(rows) == size and all(len(r) == size for r in rows), [(i, len(r)) for i, r in enumerate(rows)]
    im = Image.new('RGBA', (size, size))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.':
                q = C[c]
                im.putpixel((x, y), (tuple(int(24 + sum(q) / 3 * .22) for _ in q) if dim and c != 'K' else q) + (255,))
    if size == 12:                                              # cerne noir, comme les autres petites icones
        for x, y in [(x, y) for x in range(12) for y in range(12) if not im.getpixel((x, y))[3]
                     and any(0 <= x + a < 12 and 0 <= y + b < 12 and rows[y + b][x + a] != '.' for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]:
            im.putpixel((x, y), (12, 12, 16, 255))
    return im.resize((size * 2, size * 2), Image.NEAREST)


NIGHT = {'capuche': """
..................
.......KKKK.......
.....KK*--+KK.....
....K*--+++#KK....
...K*-++####+#K...
...K*-+#KKKK#+K...
..K*-+#KKKKKK#+K..
..K*-+KKPKKPKK+K..
..K-++#KKKKKK#+K..
..K-++*-----+#+K..
..K-+#-*--+++##K..
.K*-+##-+++##+#+K.
.K*-++##++##++##K.
K*-++#+####+#++##K
K-+++#++++++#+++#K
K-++#K++##++K#++#K
.KKKK.KKKKKK.KKKK.
..................
""", 'plastron': """
..................
....KK......KK....
..KK**KKKKKK-+KK..
.K*--+#KKKK#++-+K.
K*-++#+####+#++-+K
K-++#K-+##++K#++#K
K-+#KK*-+++#KK#+#K
.KKK.K-*-++#K.KKK.
.....K--*-+#K.....
.....K-+-*-#K.....
.....K-++-*#K.....
.....K-+++-*K.....
.....K******K.....
.....K#+PP+#K.....
....K-++##++#K....
....K-+#KK#++K....
....KKKK..KKKK....
..................
"""}


def blacken(name):
    """la silhouette du jeu, teinte en noir : les contours restent noirs, les reflets gris charbon"""
    im = Image.open(SRC + '/items/images/' + name).convert('RGBA')
    w, h = im.size
    small = im.resize((w // 2, h // 2), Image.NEAREST)
    lum = [sum(p[:3]) / 3 for p in small.getdata() if p[3] and sum(p[:3]) > 60]
    lo, hi = min(lum), max(lum)
    out = Image.new('RGBA', small.size)
    out.putdata([(0, 0, 0, 0) if not p[3] else C['K'] + (255,) if sum(p[:3]) <= 60
                 else C['#+-*'[min(3, int(4 * ((sum(p[:3]) / 3 - lo) / max(1, hi - lo)) ** .9))]] + (255,) for p in small.getdata()])
    return out.resize((w, h), Image.NEAREST)


LEGENDS = {'gungnir': """
....AXXX....
..XAeMMeMA..
.XeeMXXXeeM.
.AMXeEEeXeM.
XeMEEKKEeXe.
XMXEKKKKEeMX
XMeEKKKKEXMX
.eXeEKKEEMeX
.MeXeEEeXMA.
.MeeXXXMeeX.
..AMeMMeAX..
....XXXA....
""", 'dyrnwyn': """
.....WW.....
....YWWY....
....YWWY....
.Y..YWWY..Y.
....YWWY....
....YWWY....
..Y.YWWY.Y..
....YWWY....
.F.YWWWWY.F.
fFYYWWWWYYFf
.fFFYWWYFFf.
...ffffff...
""", 'sharur': """
......XXXX..
.....XAAX...
....XAAX....
...XAAX.....
..XAAAXXX...
..XXXAAAX...
....XAAX..A.
...XAAX..A..
.A.XAX......
..AXX...A...
..XX..A.....
..X.........
""", 'parashu': """
...rRRRr....
..RfFFYWW...
.....RfFYW..
.......fFYW.
........FYW.
........fFYW
........fFYW
........FYW.
.......fFYW.
..R...RFYW..
.R.R.RfYW...
R....rR.....
""", 'khryselakatos': """
........Y..Y
.......G..Y.
..G...G..G..
.....G..G...
....GY.Y....
...YWWY..G..
.YYWWWYYG...
..YWWWWY....
...YWWWYY...
..YWYYWY....
..Y...YY....
......Y.....
"""}

done = []
for name, art in NIGHT.items():
    done.append((ICONS + '/nuit_%s.png' % name, draw(art, 18)))
for name, vanilla in (('gants', 'suedegloves.png'), ('bottes', 'LeatherBoots.png'), ('cape', 'cloak_silver.png')):
    done.append((ICONS + '/nuit_%s.png' % name, blacken(vanilla)))
for name, art in LEGENDS.items():
    done.append((UI + '/legende_%s.png' % name, draw(art, 12)))
    done.append((UI + '/legende_%s_off.png' % name, draw(art, 12, True)))
for path, im in done:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path)
if len(sys.argv) > 3:
    sheet, x = Image.new('RGB', (1400, 130), (52, 54, 66)), 6
    for path, im in done:
        im = im.resize((im.width * 3, im.height * 3), Image.NEAREST) if im.width < 30 else im.resize((im.width * 3 // 1, im.height * 3 // 1), Image.NEAREST)
        sheet.paste(im, (x, 6), im)
        x += im.width + 6
    sheet.save(sys.argv[3])
