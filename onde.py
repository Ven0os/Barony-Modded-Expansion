"""Degrade diagonal qui defile dans l'infobulle des objets purifies (periode 160 px, comme WAVE dans mod_classes.cpp).
usage : python onde.py <dossier images/ui/mod>"""
import math, sys
from PIL import Image
for name, low, high, strength in (('giga_onde.png', (120, 0, 10), (255, 104, 24), 120), ('or_onde.png', (150, 80, 0), (255, 214, 92), 90)):
    im = Image.new('RGBA', (960, 512))
    px = im.load()
    for y in range(512):
        for x in range(960):
            at = ((x // 2 * 2 + y // 2 * 2 // 2) % 160) / 160
            v = round((.5 - .5 * math.cos(2 * math.pi * at)) ** 1.6 * 10) / 10
            px[x, y] = tuple(round(a + (b - a) * v) for a, b in zip(low, high)) + (round(strength * v),)
    im.save(sys.argv[1] + '/' + name, optimize=True)
