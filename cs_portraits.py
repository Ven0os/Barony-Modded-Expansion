"""Portraits de la race Card Soldier, 16 x 16 pixels en double taille : pique (homme) et coeur (femme).
usage : python cs_portraits.py <dossier images/ui/mod>"""
import sys
from PIL import Image
FACE = '''
.....K.K.K......
....KoKoKoK.....
...KKOOOOOKK....
..KccaaaabbbK...
.KccaaaaaabbbK..
.KcaOOOOOOObbbK.
KcaOnnnnnnnobbK.
KaaOnyYnnyYnobbK
KaaOnyenneynobbK
KaaOnnnnnnnnobbK
KaaOpppqppqqobbK
KabopnnnnnnqobK.
.Kbopppqqqqrob K
.KbboqqqqrroKK..
..KKKooooooK....
.....KKKKKK.....
'''.replace(' K\n', 'K\n')
COMMUN = {'K': (0, 0, 0), 'O': (246, 200, 92), 'o': (176, 116, 40), 'y': (255, 226, 120), 'Y': (240, 128, 32), 'e': (170, 62, 20), 'p': (226, 212, 176), 'q': (190, 170, 130), 'r': (142, 118, 92)}
TONS = {'pique': {'c': (104, 100, 146), 'a': (64, 60, 98), 'b': (38, 34, 64), 'n': (20, 16, 32)}, 'coeur': {'c': (240, 104, 88), 'a': (200, 42, 44), 'b': (134, 20, 40), 'n': (44, 8, 22)}}
for nom, tons in TONS.items():
    pal = dict(COMMUN, **tons); im = Image.new('RGBA', (16, 16))
    for y, l in enumerate(FACE.strip('\n').split('\n')):
        for x, c in enumerate(l[:16]):
            if c not in '. ': im.putpixel((x, y), pal[c] + (255,))
    im.resize((32, 32), Image.NEAREST).save('%s/soldat_%s.png' % (sys.argv[1], nom))
