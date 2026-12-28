"""Lit et ecrit les cartes de Barony (.lmp, version 3.2). Un objet = dict(s=sprite, x=, y=, d=[octets bruts des attributs])."""
import struct, sys
GENRE = {}
for g, l in {1: [71,70,62,48,36,35,30,27,10]+list(range(83,96))+[75,76,77,37]+list(range(78,83))+list(range(163,167))+[188,189]+list(range(193,198))+list(range(204,208))+[246,247], 2: [21], 3: [8], 4: [97], 5: [106], 6: [115], 7: [102,103,104,105], 8: [116], 9: [118], 10: [119], 11: [120],
             12: [121,122,123,124,125,60], 13: [127], 14: [130], 15: [131], 16: [132], 17: [133], 18: [161], 19: [59], 20: [162], 21: [2,3], 22: [19,20,113,114], 23: [1], 24: [169], 25: [177], 26: [178], 27: [179], 28: [185,186,187], 29: [33,34], 30: [208,209,210,211], 31: [212,213,214,215], 32: [217,218], 33: [220]}.items():
    for s in l: GENRE[s] = g
def taille(g, v):  # octets d'attributs selon le genre, pour la version v du format
    n = {2: 8 + 4 * (3 if v >= 29 else 2), 3: 4 * (6 if v >= 22 else 5), 4: 4 * (7 if v >= 29 else 6), 5: 8 + 12, 6: 4, 7: 12 if v >= 24 else 0, 8: 20, 9: 12, 10: 16 if v >= 28 else 4, 11: 20, 13: 12 + ((8 + (4 if v >= 32 else 0) + 52 * 4) if v >= 25 else 0),
         14: 20, 15: 28 + (4 if v >= 30 else 0), 16: 16 + 56 * 4, 17: 20 + (4 if v >= 29 else 0), 18: 24 + 32, 19: 12 if v >= 25 else 0, 20: 12 + 52, 21: 12 if v >= 26 else 0, 22: 4 if v >= 26 else 0, 23: 4 if v >= 26 else 0, 24: 8, 25: 8 + (8 if v >= 27 else 0), 26: 8, 27: 44, 28: 24, 29: 4 if v >= 29 else 0,
         30: 12 + (12 if v >= 31 else 0), 31: 8, 32: 16, 33: 4}
    return n.get(g, 0)
def lire(chemin, monstre=808):
    b = open(chemin, "rb").read(); tete = b[:14].decode("latin1")
    if tete[6:11] == " LMPV": v = {"2.0": 2}.get(tete[-3:]) or int(float(tete[-3:]) * 10 + .5); p = 14
    else: v = 1; p = 6
    nom = b[p:p+32].split(b"\0")[0].decode("latin1"); auteur = b[p+32:p+64].split(b"\0")[0].decode("latin1"); p += 64
    L, H = struct.unpack_from("<II", b, p); p += 8; ciel = 0; drap = [0] * 16
    if v >= 21: ciel, = struct.unpack_from("<I", b, p); p += 4
    if v >= 23: drap = list(struct.unpack_from("<16i", b, p)); p += 64
    n = L * H * 3; t = list(struct.unpack_from(f"<{n}i", b, p)); p += 4 * n; nb, = struct.unpack_from("<I", b, p); p += 4; objets = []
    for _ in range(nb):
        s, = struct.unpack_from("<i", b, p); p += 4; g = GENRE.get(s, 0)
        if v == 1: k = 0
        elif g == 1: k = monstre
        elif g == 12: k = 0 if (s == 60 and v < 25) else 4
        else: k = taille(g, v)
        d = b[p:p+k]; p += k; x, y = struct.unpack_from("<ii", b, p); p += 8; objets.append(dict(s=s, x=x, y=y, d=d))
    return dict(v=v, nom=nom, auteur=auteur, L=L, H=H, ciel=ciel, drapeaux=drap, t=t, objets=objets, reste=len(b) - p)
if __name__ == "__main__":
    for f in sys.argv[1:]:
        try: c = lire(f)
        except Exception as e: print(f, "erreur", e); continue
        print(f.split("/")[-1], c["v"], repr(c["nom"]), c["L"], "x", c["H"], "ciel", c["ciel"], "drapeaux", c["drapeaux"], len(c["objets"]), "objets, reste", c["reste"])
