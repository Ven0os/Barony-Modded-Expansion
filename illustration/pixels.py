"""Du rendu brut a l'image dans le style des illustrations de Barony : gros pixels, contours noirs, lisere lumineux."""
import sys
import numpy as np
from PIL import Image, ImageFilter

def exr(p):
    return np.load(p[:-4] + '.npy')

def grow(m):
    g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]; return g

GLOW = {1: (255, 176, 60), 2: (70, 230, 205), 5: (40, 150, 140), 6: (40, 150, 140), 7: (120, 62, 18), 8: (120, 62, 18), 9: (96, 176, 255), 10: (176, 110, 255), 11: (255, 130, 200), 12: (190, 70, 140), 15: (232, 124, 48), 16: (226, 96, 220), 17: (236, 58, 66)}
MAGIC = (3, 4, 13, 14)  # sans contour noir
ORDER = (15, 16, 17, 6, 5, 12, 9, 11, 2, 10, 1, 8, 7)  # du fond vers l'avant

def picture(base, scale):
    a = exr(base + '.exr'); i = exr(base + '_id.exr'); grp = np.rint(i[:, :, 0] * 32).astype(int); part = np.rint(i[:, :, 1] * 64).astype(int)
    a = np.clip(a, 0, None); lum = a.max(2, keepdims=True); a = np.where(lum > .8, a * (.8 + .2 * (1 - np.exp(-(lum - .8) * 1.5))) / np.maximum(lum, 1e-6), a)
    c = np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055); c = np.clip(c, 0, 1)
    c = np.clip((c - .5) * 1.12 + .5, 0, 1); m = c.mean(2, keepdims=True); c = np.clip(m + (c - m) * 1.18, 0, 1)
    c8 = (c * 255).astype(np.uint8); c = np.zeros(c.shape, np.float32)
    for sel, n in [(grp == 0, 40)] + [(np.isin(grp, g), k) for g, k in (((1,), 64), ((2,), 56), ((3, 4), 16), ((5, 6), 28), ((7, 8), 20), ((9,), 56), ((10,), 56), ((11,), 56), ((15,), 48), ((16,), 56), ((17,), 56), ((12,), 24), ((13, 14), 16))]:  # une palette courte par personnage
        if sel.any(): c[sel] = np.asarray(Image.fromarray(c8[sel][None]).quantize(n, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB'))[0]
    c[np.isin(grp, (7, 8))] *= (.5, .44, .42)  # monstres du premier plan : silhouettes
    # traits fonces entre les pieces d'un meme personnage
    key = grp * 100 + part; edge = np.zeros(key.shape, bool); edge[1:] |= (key[1:] != key[:-1]) & (grp[1:] == grp[:-1]) & (grp[1:] > 0); edge[:, 1:] |= (key[:, 1:] != key[:, :-1]) & (grp[:, 1:] == grp[:, :-1]) & (grp[:, 1:] > 0)
    edge &= ~np.isin(grp, MAGIC); c[edge] *= .42
    # contour noir puis lisere, du fond vers l'avant
    rim = np.zeros(c.shape, np.float32)
    for n, g in enumerate(ORDER):
        me = grp == g; front = np.isin(grp, ORDER[n + 1:] + MAGIC)
        o1 = grow(me) & ~me & ~front; o2 = grow(grow(me)) & ~grow(me) & ~front; c[o2] = np.array(GLOW[g]) * (.7 if g in (5, 6, 12) else .8); rim[o2] = GLOW[g]; c[o1] = (9, 8, 14)
    out = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).resize((c.shape[1] * scale, c.shape[0] * scale), Image.NEAREST); f = np.asarray(out).astype(np.float32) / 255
    # halo doux autour de la magie, comme sur l'art officiel
    src = np.zeros(c.shape, np.float32); hot = (exr(base + '.exr').max(2) > .95) & np.isin(grp, (1, 2, 3, 4, 5, 6, 9, 10, 11, 12, 13, 15, 16, 17)) & (part > 0); src[hot] = c[hot]; src = np.maximum(src, rim * .35)
    for r, k in ((2.2, .55), (7, .55), (20, .45)):
        b = Image.fromarray(src.astype(np.uint8)).resize(out.size, Image.NEAREST).filter(ImageFilter.GaussianBlur(r * scale)); f = 1 - (1 - f) * (1 - np.clip(np.asarray(b).astype(np.float32) / 255 * k * (1.6 if r > 5 else 1), 0, 1))
    return Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8))

if __name__ == '__main__': picture(sys.argv[1], int(sys.argv[2])).save(sys.argv[3])
