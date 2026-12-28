"""Banniere du menu principal : les heros de l'illustration. A lancer apres images.py.
usage : banniere_jeu.py <jeu modde> <illustration large, sans extension (scene.py affichemenu)>"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'illustration'))
from pixels import picture
J, BASE = sys.argv[1:3]; W, H = 472, 76  # les heros au milieu, le nom de chaque cote
full = picture(BASE, 1).convert('RGBA'); TOP = 56; strip = full.crop(((full.width - W) // 2, TOP, (full.width - W) // 2 + W, TOP + H))
for x in range(W):  # les bords s'assombrissent pour le nom
    k = min(.74, max(0, (abs(x - W / 2) - 60) / 70))
    if k: strip.paste(Image.blend(strip.crop((x, 0, x + 1, H)), Image.new('RGBA', (1, H), (10, 9, 16, 255)), k), (x, 0))


def text(im, cx, y, s, size, a, b):
    f = ImageFont.truetype(os.path.join(J, 'fonts', 'pixel_maz.ttf'), size); m = Image.new('L', im.size); d = ImageDraw.Draw(m); d.fontmode = '1'
    d.text((cx - d.textlength(s, font=f) // 2, y), s, font=f, fill=255); o = Image.new('L', im.size)
    for dx in (-2, 0, 2):
        for dy in (-2, 0, 2): o.paste(255, (dx, dy), m)
    im.paste((12, 10, 16, 255), (0, 0), o); box = m.getbbox(); col = Image.new('RGBA', im.size, a); dc = ImageDraw.Draw(col)
    for yy in range(box[1], box[3]):
        k = (yy - box[1]) / max(1, box[3] - box[1]); dc.line((0, yy, W, yy), fill=tuple(int(p + (q - p) * k) for p, q in zip(a, b)))
    im.paste(col, (0, 0), m)


for lang in ('en', 'fr'):
    for high in (False, True):
        im = strip.copy(); text(im, 82, 10, 'BARONY', 64, (255, 244, 190, 255), (236, 150, 40, 255)); text(im, 394, 5, 'MODDED', 48, (240, 255, 250, 255), (70, 214, 192, 255)); text(im, 394, 34, 'EXPANSION', 48, (240, 255, 250, 255), (70, 214, 192, 255)); d = ImageDraw.Draw(im)
        a, b = ((255, 236, 140, 255), (150, 255, 226, 255)) if high else ((176, 112, 20, 255), (32, 128, 118, 255))
        for i, c in ((0, None), (2, 1), (4, None)):  # meme cadre que les bannieres du jeu
            for x in range(i, W - i):
                k = x / W; col = tuple(int(p + (q - p) * k) for p, q in zip(a, b)) if c else (12, 10, 16, 255)
                d.rectangle((x, i, x, i + 1), fill=col); d.rectangle((x, H - 2 - i, x, H - 1 - i), fill=col)
                if x < i + 2 or x >= W - i - 2: d.line((x, i, x, H - 1 - i), fill=col)
        for x, y in ((0, 0), (W - 4, 0), (0, H - 4), (W - 4, H - 4)): im.paste((0, 0, 0, 0), (x, y, x + 4, y + 4))
        im.save(os.path.join(J, 'images', 'ui', 'mod', 'banniere_%s%s.png' % (lang, '_vive' if high else '')))
