"""Pose les titres, dessines sur la meme grille de pixels que l'illustration.
usage : python titres.py <police pixel> <carre.png> <large.png> <sortie vignette> <sortie banniere>"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FONT, SQ, WI, O1, O2 = sys.argv[1:6]
GOLD = ((255, 246, 190), (255, 208, 84), (222, 134, 28)); TEAL = ((222, 255, 246), (96, 234, 208), (26, 150, 146)); WHITE = ((255, 255, 255), (240, 236, 226), (196, 190, 184))
BLUE = ((224, 242, 255), (112, 186, 255), (40, 104, 196)); VIOLET = ((240, 224, 255), (184, 124, 255), (104, 54, 190)); STONE = ((255, 236, 206), (255, 176, 84), (176, 100, 44)); HEX = ((255, 226, 255), (232, 108, 224), (140, 44, 160)); RED = ((255, 224, 220), (255, 92, 92), (168, 28, 48)); PINK = ((255, 236, 246), (255, 148, 208), (190, 62, 140))

def word(t, size, cols, deep=2):
    """mot en pixels : degrade vertical, epaisseur sombre, contour noir"""
    f = ImageFont.truetype(FONT, size); x0, y0, x1, y1 = f.getbbox(t); m = Image.new('1', (x1 - x0 + 8, y1 - y0 + 8 + deep)); d = ImageDraw.Draw(m); d.fontmode = '1'; d.text((4 - x0, 4 - y0), t, font=f, fill=1)
    a = np.asarray(m).copy(); h, w = a.shape; g = np.linspace(0, 1, y1 - y0 + 1); out = np.zeros((h, w, 4), np.uint8)
    ext = a.copy()
    for k in range(1, deep + 1): ext[k:] |= a[:-k]
    o = ext.copy()
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1): o |= np.roll(np.roll(ext, dx, 1), dy, 0)
    o2 = o.copy()
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): o2 |= np.roll(np.roll(o, dx, 1), dy, 0)
    out[o2] = (10, 8, 16, 255); out[ext] = (*[int(q * .42) for q in cols[2]], 255)
    for y in range(h):
        t = min(max((y - 4) / max(1, y1 - y0), 0), 1); c = cols[0] if t < .3 else cols[1] if t < .68 else cols[2]; out[y][a[y]] = (*c, 255)
    return Image.fromarray(out)

def ribbon(w, h, c=(18, 128, 132)):
    im = Image.new('RGBA', (w + 28, h + 6)); d = ImageDraw.Draw(im); dk = tuple(int(q * .55) for q in c); lt = tuple(min(255, int(q * 1.35)) for q in c); K = (10, 8, 16)
    for s in (0, 1):  # pans replies
        X = lambda x: x if not s else w + 27 - x
        d.polygon([(X(0), 6), (X(20), 6), (X(20), h + 5), (X(0), h + 5), (X(6), h // 2 + 5)], fill=dk, outline=K)
    d.rectangle((13, 0, w + 14, h), fill=c, outline=K); d.line((14, 1, w + 13, 1), fill=lt); d.line((14, h - 1, w + 13, h - 1), fill=dk); return im

def lay(path, scale, items, shade):
    im = Image.open(path).convert('RGB'); W, H = im.width // scale, im.height // scale; ov = Image.new('RGBA', (W, H))
    a = np.asarray(im).astype(np.float32); y = np.linspace(0, 1, im.height)[:, None, None]; a *= 1 - np.clip((y - shade[0]) / (1 - shade[0]), 0, 1) ** .8 * shade[1]
    xx = np.linspace(-1, 1, im.width)[None, :, None]; a *= 1 - .3 * np.clip(np.abs(xx) - .55, 0, 1); im = Image.fromarray(a.astype(np.uint8))
    for i, cx, cy in items: ov.alpha_composite(i, (round(cx * W - i.width / 2), round(cy * H - i.height / 2)))
    im.paste(ov.resize(im.size, Image.NEAREST), (0, 0), ov.resize(im.size, Image.NEAREST)); return im

def tag(t, size):
    w = word(t, size, WHITE, 1); r = ribbon(w.width + 14, w.height); r.alpha_composite(w, ((r.width - w.width) // 2, 0)); return r

def title(big, small):  # le nom du mod, seul : rien a refaire quand une classe arrive
    a = word('BARONY', big, GOLD, 4); b = tag('MODDED EXPANSION', small); im = Image.new('RGBA', (max(a.width, b.width), a.height + b.height - 4)); im.alpha_composite(b, ((im.width - b.width) // 2, a.height - 4)); im.alpha_composite(a, ((im.width - a.width) // 2, 0)); return im

if __name__ == '__main__':
    lay(SQ, 3, [(title(128, 48), .5, .815)], (.6, .8)).save(O1, optimize=True)
    lay(WI, 4, [(title(128, 64), .5, .80)], (.6, .8)).save(O2, optimize=True)
