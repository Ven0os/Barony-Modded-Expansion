"""Giga : tout ce qui est dore chez un objet purifie existe aussi en rouge (apres images.py).
usage : python giga.py <dossier du mod>"""
import os, sys
from PIL import Image

UI = sys.argv[1] + '/images/ui/mod/'
OTHERS = {'purifie_case.png': 'giga_case.png', 'purifie_barre.png': 'giga_barre.png', 'bandeau_purifie.png': 'bandeau_giga.png'}


def red(c):
    r, g, b, a = c
    return r, min(255, int(g * .24 + max(0, b - 120) * .9)), min(255, int(b * .30 + max(0, b - 120) * .8)), a


for name in sorted(os.listdir(UI)):
    twin = 'giga_' + name[3:] if name.startswith('or_') else OTHERS.get(name)
    if twin:
        im = Image.open(UI + name).convert('RGBA')
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                px[x, y] = red(px[x, y])
        im.save(UI + twin)
        print(twin)
