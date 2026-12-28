"""Le nouveau logo et l'icone noire et rouge : usage : python logo.py <barony.ico d'origine> <jeu> <police> <dossier>"""
import os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ICO, G, FONT, OUT = sys.argv[1:5]
K = (10, 8, 12)

def paint(im, rim):
    """blason orange -> noir, lettres blanches -> rouge, lisere rouge"""
    a = np.asarray(im.convert('RGBA')).astype(np.float32); c = a[..., :3]; mx = c.max(2); mn = c.min(2)
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0); s = np.clip(s * 1.15, 0, 1)[..., None]; v = (mx / 255)[..., None]
    steel = v * np.array([238, 42, 48], np.float32)                      # lettres
    night = np.clip((v - .45) / .55, 0, 1) * np.array([34, 24, 32], np.float32) + v * np.array([18, 14, 20], np.float32)  # champ
    out = steel * (1 - s) + night * s
    shield = (s[..., 0] > .6) & (a[..., 3] > 200) & (mx > 90)
    grown = a[..., 3] < 120  # le lisere suit le tour du blason, pas celui des lettres
    for _ in range(rim * 2 + (1 if rim < 3 else 2)):
        g = grown.copy(); g[1:] |= grown[:-1]; g[:-1] |= grown[1:]; g[:, 1:] |= grown[:, :-1]; g[:, :-1] |= grown[:, 1:]; grown = g
    grown[:rim] = grown[:, :rim] = True; grown[-rim:] = grown[:, -rim:] = True
    r = shield & grown
    out[r] = np.where((v[..., 0] > .85)[r][:, None], np.array([226, 34, 40]), np.array([150, 14, 28]))
    a[..., :3] = out; return Image.fromarray(a.clip(0, 255).astype(np.uint8))

src = Image.open(ICO)
sizes = sorted(src.ico.sizes())
icons = {s[0]: paint(src.ico.getimage(s), max(1, round(s[0] / 36))) for s in sizes}
big = icons[256]
big.save(os.path.join(OUT, 'barony.ico'), format='ICO', sizes=sizes, append_images=[icons[n] for n in icons if n != 256])
big.save(os.path.join(OUT, 'ico_apres.png'))

def word(t, size, cols, deep):
    f = ImageFont.truetype(FONT, size); x0, y0, x1, y1 = f.getbbox(t); m = Image.new('1', (x1 - x0 + 8, y1 - y0 + 8 + deep)); d = ImageDraw.Draw(m); d.fontmode = '1'; d.text((4 - x0, 4 - y0), t, font=f, fill=1)
    a = np.asarray(m).copy(); h, w = a.shape; out = np.zeros((h, w, 4), np.uint8); ext = a.copy()
    for k in range(1, deep + 1): ext[k:] |= a[:-k]
    o = ext.copy()
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1): o |= np.roll(np.roll(ext, dx, 1), dy, 0)
    o2 = o.copy()
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): o2 |= np.roll(np.roll(o, dx, 1), dy, 0)
    out[o2] = (*K, 255); out[ext] = (*[int(q * .4) for q in cols[2]], 255)
    for y in range(h):
        t = min(max((y - 4) / max(1, y1 - y0), 0), 1); out[y][a[y]] = (*(cols[0] if t < .3 else cols[1] if t < .68 else cols[2]), 255)
    return Image.fromarray(out)

def backdrop(W=320):
    """mur de la mine du jeu, assombri, avec une lueur rouge derriere le blason"""
    rnd = random.Random(7)
    def tile(n):
        p = os.path.join(G, 'images', 'tiles', n + '.png'); return Image.open(p).convert('RGB').resize((64, 64), Image.NEAREST)
    im = Image.new('RGB', (W, W))
    for y in range(0, W, 64):
        for x in range(0, W, 64): im.paste(tile('Cobblestone'), (x, y))
    a = np.asarray(im).astype(np.float32); g = a.mean(2, keepdims=True); a = g * .7 + a * .3
    yy, xx = np.mgrid[0:W, 0:W].astype(np.float32); d = np.hypot(xx - W / 2, yy - W * .39) / W
    light = np.clip(1 - d * 1.55, 0, 1); steps = np.floor(light * 14 + .5) / 14  # lumiere par paliers, comme dans le jeu
    a = a * (.16 + .55 * steps[..., None]) * np.array([1.0, .82, .86], np.float32) + steps[..., None] ** 2 * np.array([130, 6, 16], np.float32)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')

def emblem(width):
    """le blason sur la grille de l'image : contour noir pur"""
    e = paint(src.ico.getimage((256, 256)), 9); e = e.crop(e.getbbox()); e = e.resize((width, round(e.height * width / e.width)), Image.NEAREST)
    a = np.asarray(e).copy(); a[..., 3] = np.where(a[..., 3] > 127, 255, 0); solid = a[..., 3] > 0
    p = np.pad(a, ((3, 3), (3, 3), (0, 0))); m = np.pad(solid, 3); g = m.copy()
    for _ in range(2):
        h = g.copy(); h[1:] |= g[:-1]; h[:-1] |= g[1:]; h[:, 1:] |= g[:, :-1]; h[:, :-1] |= g[:, 1:]; g = h
    p[g & ~m] = (*K, 255); return Image.fromarray(p)

def put(im, part, cx, cy): im.alpha_composite(part, (round(cx - part.width / 2), round(cy - part.height / 2)))

RED = ((255, 150, 140), (232, 44, 48), (138, 10, 30)); BONE = ((255, 255, 255), (232, 224, 216), (178, 168, 170))
logo = backdrop()
e = emblem(176); shadow = Image.new('RGBA', e.size); shadow.paste((0, 0, 0, 150), (0, 0), e); put(logo, shadow, 165, 131); put(logo, e, 160, 124)
title = word('BARONY', 48, RED, 3)
put(logo, title, 160, 248)
sub = word('MODDED EXPANSION', 16, BONE, 1)
band = Image.new('RGBA', (sub.width + 18, sub.height + 2)); d = ImageDraw.Draw(band); d.rectangle((0, 0, band.width - 1, band.height - 1), fill=(24, 18, 24), outline=K); d.line((1, 1, band.width - 2, 1), fill=(190, 24, 36)); d.line((1, band.height - 2, band.width - 2, band.height - 2), fill=(96, 8, 22))
band.alpha_composite(sub, (9, 1)); put(logo, band, 160, 292)
logo.convert('RGB').resize((960, 960), Image.NEAREST).save(os.path.join(OUT, 'vignette.png'), optimize=True)
print(title.size, sub.size, os.path.getsize(os.path.join(OUT, 'vignette.png')) // 1000, 'Ko')
