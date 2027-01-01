"""Plaques du slime (invite Predation et boutons de Metamorphose), dessinees comme celle du Backstab."""
import math, sys, os
from PIL import Image, ImageDraw
UI = os.path.join(sys.argv[1], 'images', 'ui', 'mod')
def plate(w, h, glow=True):
    edge, light, fill, gem = (36, 84, 32), (140, 210, 90), (14, 24, 16), (190, 240, 120)
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im); mid = h // 2
    d.rectangle((3, 1, w - 4, h - 2), fill=(12, 10, 16, 255))
    d.rectangle((4, 2, w - 5, h - 3), fill=edge + (255,))
    d.rectangle((5, 3, w - 6, h - 4), fill=fill + (235,))
    d.line((4, 2, w - 5, 2), fill=light + (255,))
    if glow:
        for x in range(30, w - 30):
            for y in range(4, h - 4):
                k = 1 - math.hypot((x - w / 2) / (w / 2 - 20), (y - mid) / (h / 2 - 1))
                if k > .2 and ((x + y) % 2 == 0 or k > .6):
                    im.putpixel((x, y), ((24, 50, 22) if k < .5 else (36, 78, 30)) + (240,))
    for x0, s in ((0, 1), (w - 1, -1)):
        for i in range(min(5, mid)):
            for y in range(mid - i, mid + 1 + i):
                im.putpixel((x0 + s * i, y), (12, 10, 16, 255) if y in (mid - i, mid + i) or i == 0 else (gem if i in (2, 3) and abs(y - mid) < 2 else edge) + (255,))
    return im
plate(118, 30).save(os.path.join(UI, 'predation_plaque.png'))
plate(138, 16, False).save(os.path.join(UI, 'predation_bouton.png'))
