"""Petit atelier de voxels : couleurs libres, volumes, moucheture, vue isometrique.
Repere du jeu : +x devant, +y a droite, z vers le bas (0 en haut)."""
import math, random, struct
from PIL import Image, ImageDraw
def melange(a, b, k): return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))
class V:
    def __init__(s, x, y, z): s.s = (x, y, z); s.d = {}
    def p(s, x, y, z, c):
        k = (int(math.floor(x + 1e-6)), int(math.floor(y + 1e-6)), int(math.floor(z + 1e-6)))
        if all(0 <= k[i] < s.s[i] for i in range(3)):
            if c is None: s.d.pop(k, None)
            else: s.d[k] = tuple(c)
    def boite(s, x0, y0, z0, x1, y1, z1, c):
        for x in range(int(x0), int(x1) + 1):
            for y in range(int(y0), int(y1) + 1):
                for z in range(int(z0), int(z1) + 1): s.p(x, y, z, c(x, y, z) if callable(c) else c)
    def boule(s, cx, cy, cz, rx, ry, rz, c, si=None):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
                for z in range(int(cz - rz) - 1, int(cz + rz) + 2):
                    if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 + ((z + .5 - cz) / rz) ** 2 <= 1 and (si is None or si(x, y, z)): s.p(x, y, z, c(x, y, z) if callable(c) else c)
    def cylindre(s, cx, cy, z0, z1, r, c, r2=None):  # vertical ; r2 = rayon en bas
        for z in range(int(z0), int(z1) + 1):
            q = r if r2 is None else r + (r2 - r) * (z - z0) / max(1, z1 - z0)
            for x in range(int(cx - q) - 1, int(cx + q) + 2):
                for y in range(int(cy - q) - 1, int(cy + q) + 2):
                    if (x + .5 - cx) ** 2 + (y + .5 - cy) ** 2 <= q * q: s.p(x, y, z, c(x, y, z) if callable(c) else c)
    def tube(s, a, b, r, c, r2=None):  # d'un point a l'autre
        n = max(2, int(math.dist(a, b) * 2.5))
        for i in range(n + 1):
            t = i / n; q = r if r2 is None else r + (r2 - r) * t; x, y, z = (a[k] + (b[k] - a[k]) * t for k in range(3))
            for i1 in range(int(x - q) - 1, int(x + q) + 2):
                for j in range(int(y - q) - 1, int(y + q) + 2):
                    for k in range(int(z - q) - 1, int(z + q) + 2):
                        if (i1 + .5 - x) ** 2 + (j + .5 - y) ** 2 + (k + .5 - z) ** 2 <= q * q: s.p(i1, j, k, c(i1, j, k) if callable(c) else c)
    def pose(s, o, dx, dy, dz, dessus=True):
        for (x, y, z), c in o.d.items():
            if dessus or (x + dx, y + dy, z + dz) not in s.d: s.p(x + dx, y + dy, z + dz, c)
        return s
    def miroir(s):
        o = V(*s.s); o.d = {(x, s.s[1] - 1 - y, z): c for (x, y, z), c in s.d.items()}; return o
    def copie(s): o = V(*s.s); o.d = dict(s.d); return o
    def grain(s, force=.10, graine=1, garde=()):  # la matiere du jeu : chaque voxel varie un peu, le bas et les creux sont plus sombres
        r = random.Random(graine); d = dict(s.d)
        for k in sorted(d):
            c = d[k]
            if c in garde: continue
            q = 1 + (r.random() - .5) * 2 * force
            x, y, z = k
            if (x, y, z - 1) in d and (x + 1, y, z) in d and (x, y + 1, z) in d: q *= .92
            if (x, y, z - 1) not in d: q *= 1.07
            s.d[k] = tuple(max(0, min(255, v * q)) for v in c)
        return s
    def ecrit(s, chemin):
        X, Y, Z = s.s; pal, idx, data = [], {}, bytearray(b"\xff" * (X * Y * Z))
        teintes = {k: tuple(int(min(63, max(0, v / 4))) for v in c) for k, c in s.d.items()}
        pas = 1
        while len({tuple(v // pas for v in t) for t in teintes.values()}) > 254: pas += 1
        for (x, y, z), t in teintes.items():
            t = tuple(min(63, (v // pas) * pas + pas // 2) for v in t)
            if t not in idx: idx[t] = len(pal); pal.append(t)
            data[z + Z * (y + Y * x)] = idx[t]
        q = bytearray(768)
        for i, t in enumerate(pal): q[3 * i:3 * i + 3] = bytes(t)
        open(chemin, "wb").write(struct.pack("<iii", X, Y, Z) + data + q)
def lire(chemin):
    b = open(chemin, "rb").read(); X, Y, Z = struct.unpack("<iii", b[:12]); d, q = b[12:12 + X * Y * Z], b[12 + X * Y * Z:]; v = V(X, Y, Z)
    for x in range(X):
        for y in range(Y):
            for z in range(Z):
                c = d[z + Z * (y + Y * x)]
                if c != 255: v.d[x, y, z] = tuple(min(255, 4 * w) for w in q[3 * c:3 * c + 3])
    return v
def vue(v, c=4, dos=False, marge=6):  # isometrique : on voit l'avant (+x), un cote et le dessus
    d = v.d if not dos else {(v.s[0] - 1 - x, v.s[1] - 1 - y, z): q for (x, y, z), q in v.d.items()}
    if not d: return Image.new("RGBA", (8, 8))
    f = lambda x, y, z: ((y - x) * c, (x + y) * c / 2 + z * c)
    P = [f(x + a, y + b, z + e) for x, y, z in d for a in (0, 1) for b in (0, 1) for e in (0, 1)]
    x0, y0 = min(p[0] for p in P), min(p[1] for p in P); W, H = int(max(p[0] for p in P) - x0) + 2 * marge, int(max(p[1] for p in P) - y0) + 2 * marge
    im = Image.new("RGBA", (W, H)); dr = ImageDraw.Draw(im); g = lambda *k: (f(*k)[0] - x0 + marge, f(*k)[1] - y0 + marge)
    for (x, y, z), q in sorted(d.items(), key=lambda t: t[0][0] + t[0][1] - t[0][2]):
        for libre, coins, k in (((x, y, z - 1) not in d, ((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)), 1.0), ((x + 1, y, z) not in d, ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)), .84), ((x, y + 1, z) not in d, ((0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)), .62)):
            if libre: dr.polygon([g(x + a, y + b, z + e) for a, b, e in coins], fill=tuple(int(w * k) for w in q) + (255,))
    return im
def planche(ims, chemin, larg=1500, fond=(64, 58, 66, 255)):
    x = y = 8; h = 0; pos = []
    for im in ims:
        if x + im.width > larg - 8 and x > 8: x = 8; y += h + 8; h = 0
        pos.append((x, y)); x += im.width + 10; h = max(h, im.height)
    P = Image.new("RGBA", (larg, y + h + 8), fond)
    for im, q in zip(ims, pos): P.alpha_composite(im, q)
    P.convert("RGB").save(chemin); return P.size
