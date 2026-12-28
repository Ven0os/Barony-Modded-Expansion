"""Voile d'ombre de la ruee (Assassin), dessine par-dessus la vue de celui qui se rue : une fumee douce au bord de l'image,
etiree le long des rayons, milieu libre. Le jeu l'agrandit pour la faire filer du centre vers les bords (mod_assassin.inl).
usage : python dash.py <dossier du jeu>"""
import sys
import numpy as np
from PIL import Image

W, H, SEED = 480, 270, 95


def noise(theta, along, lobes, seed):
    """bruit lisse, periodique autour du centre : lobes = motifs par tour, along = position le long du rayon"""
    grid = np.random.default_rng(seed).random((lobes, 64))
    a, b = (theta / (2 * np.pi) % 1.0) * lobes, along + 20.0
    i, j = np.floor(a).astype(int), np.floor(b).astype(int)
    a, b = smooth(a - i), smooth(b - j)
    at = lambda p, q: grid[p % lobes, q % 64]
    return (at(i, j) * (1 - a) + at(i + 1, j) * a) * (1 - b) + (at(i, j + 1) * (1 - a) + at(i + 1, j + 1) * a) * b


def smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def veil():
    y, x = np.mgrid[0:H, 0:W]
    u, v = (x + 0.5) / W * 2 - 1, (y + 0.5) / H * 2 - 1
    theta, r = np.arctan2(v, u * 16 / 9), np.hypot(u, v * 0.96)
    out = np.log(np.maximum(r, 0.05))
    warp = noise(theta, 2.0 * out, 9, SEED + 7) - 0.5
    theta = theta + 0.30 * warp
    n = 0.46 * noise(theta, 2.0 * out, 14, SEED) + 0.32 * noise(theta, 3.0 * (out + 0.1 * warp), 31, SEED + 1) + 0.22 * noise(theta, 5.0 * out, 67, SEED + 2)
    n = np.clip((n - n.mean()) / n.std(), -2, 2)
    alpha = smooth((r + 0.17 * n - 0.50) / 0.74)
    alpha *= 0.35 + 0.65 * smooth((np.abs(u) - 0.05) / 0.65)  # au-dessus et au-dessous du regard : presque rien
    alpha *= smooth((r - 0.42) / 0.25)  # le milieu reste libre
    return alpha


if __name__ == '__main__':
    pixels = np.full((H, W, 4), 255, np.uint8)
    pixels[..., 3] = np.round(veil() * 255)
    Image.fromarray(pixels).save(sys.argv[1] + '/images/ui/mod/dash_voile.png', optimize=True)
