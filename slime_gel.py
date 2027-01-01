"""Gelee de Predation et de Metamorphosis : trois cubes, du plus petit au plus gros, et une onde en trois images.
Peu de cases et des marches franches, comme un effet 8 bits ; les tons sont ceux du Slime (cs_slime.py). Le jeu n'ombre pas les voxels : le volume est peint.
usage : python slime_gel.py <dossier de destination> [planche.png]"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voxel import V, vue, planche
G = [(0, 44, 40), (0, 64, 44), (0, 76, 36), (0, 88, 36), (0, 104, 36), (0, 124, 24), (0, 144, 28), (0, 168, 4), (0, 188, 0), (24, 208, 0), (112, 252, 56)]

def cube(n, coupe):  # n cases de cote ; coupe : ce que les coins perdent, pour qu'il paraisse mou
    v = V(n, n, n); m = n - 1
    for x in range(n):
        for y in range(n):
            for z in range(n):
                bord = (x in (0, m)) + (y in (0, m)) + (z in (0, m))
                if bord > 3 - coupe: continue
                ton = 9 - round(5 * z / m)                                  # le haut prend la lumiere, le dessous reste froid
                if n > 2 and bord == 1 and 0 < z < m: ton -= 2              # le coeur de chaque face est plus profond : on voit dans la gelee
                v.p(x, y, z, G[max(0, ton)])
    return v
def petit():
    v = cube(2, 0); v.p(1, 0, 0, G[10]); v.p(0, 1, 1, G[3]); return v
def moyen():
    v = cube(3, 0); v.p(2, 0, 0, G[10]); v.p(0, 2, 2, G[1]); v.p(2, 2, 2, G[2]); return v
def gros():
    v = cube(5, 1)
    for k in ((4, 1, 1), (4, 1, 2), (3, 1, 0), (2, 1, 0)): v.p(*k, G[10])   # un seul reflet, a cheval sur l'arete du haut
    for k in ((2, 2, 4), (1, 2, 4), (2, 1, 4)): v.p(*k, G[1])
    return v
def onde(image):  # trente-deux cases de rayon : un bourrelet a douze bosses, le meme aminci, puis douze gouttes detachees
    R = 32; v = V(2 * R + 1, 2 * R + 1, 2)
    for x in range(2 * R + 1):
        for y in range(2 * R + 1):
            X, Y = 2 * ((x - R) // 2) + 1, 2 * ((y - R) // 2) + 1             # par pas de deux cases : des marches bien visibles
            q, a = math.hypot(X, Y), (math.atan2(Y, X) * 12 / (2 * math.pi)) % 1
            bosse = math.cos((a - .5) * math.pi)                              # 1 au milieu d'une bosse, 0 entre deux
            if q > R + .5: continue
            if image < 3:
                fond = R - (3 + 5 * bosse if image == 1 else 1.5 + 3 * bosse)
                if q < fond: continue
                ton = 9 if q > R - 2.5 else 5 if q < fond + 2 else 7
            else:
                if ((a - .5) * 2 * math.pi * R / 12 / 3.6) ** 2 + ((q - R + 2.6) / 2.9) ** 2 > 1: continue
                ton = 8 if q > R - 3 else 6
            v.p(x, y, 1, G[ton - 3]); v.p(x, y, 0, G[ton])
            if image < 3 and bosse > .93 and R - 4.5 < q < R - 1.5: v.p(x, y, 0, G[10])   # un reflet par bosse
    return v
def tout(): return {"gel_cube_1": petit(), "gel_cube_2": moyen(), "gel_cube_3": gros(), "gel_onde_1": onde(1), "gel_onde_2": onde(2), "gel_onde_3": onde(3)}
if __name__ == "__main__":
    os.makedirs(sys.argv[1] + "/models/mod", exist_ok=True); M = tout()
    for nom, v in M.items(): v.ecrit(f"{sys.argv[1]}/models/mod/{nom}.vox"); print(nom, v.s, len(v.d))
    if len(sys.argv) > 2: print(planche([vue(v, 24 if v.s[0] < 9 else 5) for v in M.values()], sys.argv[2]))
