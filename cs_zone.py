"""L'anneau au sol de la zone de Showdown : 97 x 97 x 2, un cercle net et un filet plus fin a l'interieur.
usage : python cs_zone.py <dossier du jeu avec le mod>   (models.py l'inscrit a la fin de models.txt)"""
import math, struct, sys
J = sys.argv[1]; N = 97; C = N // 2
source = open(J + '/models/mod/cs_onde_charge.vox', 'rb').read(); pal = bytearray(source[-768:])
TONS = [(124, 2, 4), (222, 8, 6), (255, 60, 30)]  # l'energie rouge des cartes lancees : ombre, milieu, lumiere
for i, c in enumerate(TONS): pal[3 * i:3 * i + 3] = bytes(v >> 2 for v in c)
cases = bytearray([255]) * (N * N * 2)
for x in range(N):
    for y in range(N):
        r = math.hypot(x - C, y - C)
        t = 0 if 46.8 <= r < 48.4 else 1 if 45 <= r < 46.8 else 2 if 44 <= r < 45 else 1 if 39.6 <= r < 40.6 else None
        if t is not None: cases[(x * N + y) * 2] = t
open(J + '/models/mod/cs_zone.vox', 'wb').write(struct.pack('<iii', N, N, 2) + cases + pal)
