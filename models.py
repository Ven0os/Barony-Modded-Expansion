"""Sculpte les modeles 3D (voxels) et l'interface propres aux six classes.
usage : python models.py <jeu d'origine (lecture seule)> <dossier du mod> [apercu.png]
Repere du jeu : +x = devant, y = gauche/droite, z = 0 en haut. 255 = vide."""
import collections
import json, math, os, random, struct, sys
from PIL import Image

SRC, DST = sys.argv[1], sys.argv[2]
OUT = DST + '/models/mod'
os.makedirs(OUT, exist_ok=True)

COLORS = {
    # os / acier / ame
    'O': (236, 228, 196), 'o': (200, 188, 148), 'q': (148, 134, 98),
    'S': (108, 116, 136), 's': (72, 78, 98), 'k': (40, 42, 58), 'K': (16, 16, 24),
    'C': (188, 252, 236), 'T': (88, 224, 196), 't': (32, 156, 140), 'u': (16, 88, 88),
    'V': (112, 72, 156), 'v': (76, 46, 112), 'w': (48, 28, 74),
    # lumiere / or
    'W': (252, 252, 228), 'Y': (252, 224, 112), 'G': (236, 176, 48), 'g': (176, 112, 20), 'b': (112, 64, 12),
    'R': (188, 52, 48), 'r': (120, 28, 36), 'F': (252, 144, 36), 'f': (224, 84, 24),
    # lin et tissu noir
    'L': (236, 226, 200), 'l': (204, 188, 154), 'm': (150, 130, 100), 'N': (36, 32, 42), 'n': (60, 54, 70),
    # acier pale de l'armure du Sanctificateur
    'P': (184, 190, 212), 'p': (136, 144, 172), 'd': (88, 94, 124),
    # mana (toujours ajouter a la fin : les palettes en dependent)
    'X': (244, 252, 252), 'A': (124, 204, 252), 'a': (60, 124, 236), 'M': (184, 132, 252), 'e': (124, 64, 216), 'E': (68, 32, 132),
    # fusil : cuivre clair, moyen, sombre, puis bois
    '1': (244, 192, 112), '2': (200, 128, 64), '3': (128, 72, 40), '4': (124, 72, 44), '5': (76, 44, 32),
    # laiton, nuit et crepuscule du Chronomancien, puis glace
    'B': (252, 216, 132), 'c': (204, 152, 76), 'D': (124, 84, 48), 'J': (116, 108, 200), 'I': (72, 64, 144), 'i': (48, 40, 100), 'j': (32, 28, 64),
    'H': (252, 140, 200), 'h': (196, 88, 160), 'Q': (252, 220, 240), 'Z': (216, 248, 252), 'z': (132, 208, 252), 'U': (72, 140, 220),
    # dague de l'Assassin : acier blanc du tranchant a l'ombre, puis cuir sombre
    '6': (252, 252, 252), '7': (228, 230, 234), '8': (188, 192, 200), '9': (128, 134, 146), '0': (52, 44, 42), 'y': (92, 78, 70),
    # tenue noire de l'Assassin : tres sombre, le jeu eclaircit beaucoup les modeles
    '#': (4, 4, 4), '+': (8, 8, 8), '-': (16, 16, 18), '*': (32, 32, 36),
    # laser de la fleche de mana : bleus francs, la pleine lumiere les palit
    '<': (0, 44, 252), '>': (0, 104, 252),
    # fusil : acier bruni (ombre, corps, arete), noyer (ombre, corps, arete), cuivre (corps, arete)
    '|': (24, 26, 34), '=': (44, 48, 60), ':': (80, 88, 106), '&': (32, 14, 8), '%': (56, 26, 14), '!': (84, 42, 22), '(': (108, 56, 18), ')': (176, 106, 44),
    # Colosse : granit de l'ombre a la lumiere, mousse, braise des fissures ; sombres, le jeu eclaircit beaucoup les modeles (les images reprennent STONE_ART)
    '[': (24, 22, 26), ']': (40, 37, 41), '{': (58, 54, 56), '}': (78, 73, 71), '/': (104, 97, 90), ';': (52, 66, 30), ',': (34, 46, 24),
    '@': (244, 132, 24), '$': (196, 72, 12), '^': (255, 200, 96),
    # le creux de la capuche de l'Assassin : un noir que le jeu n'eclaircit pas
    '~': (0, 0, 0),
    # drap bleu du manteau de mousquetaire : pli, etoffe, arete
    '"': (14, 20, 40), "'": (26, 38, 70), '`': (46, 64, 106),
    # Hexeater : robe violette (ombre, etoffe, arete), chair de la gueule, lueur, coeur de lueur
    'α': (12, 5, 18), 'β': (26, 9, 36), 'γ': (50, 20, 66), 'ω': (110, 12, 48), 'λ': (236, 60, 188), 'μ': (255, 176, 236),
}
import fusil3d  # le fusil du Gunslinger : ses tons viennent apres tous les autres
COLORS.update(fusil3d.COLORS)
STONE_ART = {'[': (46, 43, 48), ']': (70, 66, 71), '{': (98, 93, 96), '}': (130, 122, 119), '/': (166, 157, 147), ';': (84, 104, 56), ',': (56, 74, 42),
             '@': (255, 176, 72), '$': (232, 116, 36), '^': (255, 228, 156)}
KEYS = list(COLORS)


class Vox:
    def __init__(self, x, y, z):
        self.s = (x, y, z)
        self.d = {}

    def put(self, x, y, z, c):
        x, y, z = int(x), int(y), int(z)
        if 0 <= x < self.s[0] and 0 <= y < self.s[1] and 0 <= z < self.s[2]:
            if c is None:
                self.d.pop((x, y, z), None)
            else:
                self.d[(x, y, z)] = c

    def box(self, x0, y0, z0, x1, y1, z1, c):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    self.put(x, y, z, c)

    def mirror(self):  # symetrie gauche/droite
        mid = (self.s[1] - 1) / 2
        half = {k: c for k, c in self.d.items() if k[1] <= mid}
        self.d = dict(half)
        for (x, y, z), c in half.items():
            self.put(x, self.s[1] - 1 - y, z, c)
        return self

    def flipped(self):
        v = Vox(*self.s)
        for (x, y, z), c in self.d.items():
            v.put(x, self.s[1] - 1 - y, z, c)
        return v

    def turned(self):  # un quart de tour : l'avant du modele passe a droite
        v = Vox(self.s[1], self.s[0], self.s[2])
        for (x, y, z), c in self.d.items():
            v.put(self.s[1] - 1 - y, x, z, c)
        return v

    def save(self, name):
        X, Y, Z = self.s
        data = bytearray(b'\xff' * (X * Y * Z))
        for (x, y, z), c in self.d.items():
            data[z + Z * (y + Y * x)] = KEYS.index(c)
        pal = bytearray(768)
        for i, k in enumerate(KEYS):
            pal[3 * i:3 * i + 3] = bytes(min(63, v // 4) for v in COLORS[k])
        open('%s/%s.vox' % (OUT, name), 'wb').write(struct.pack('<iii', X, Y, Z) + data + pal)


M = {}


def ring(name, r_out, r_in, z, cols, runes):
    n = 2 * r_out + 1
    v = Vox(n, n, z)
    for x in range(n):
        for y in range(n):
            r = math.hypot(x - r_out, y - r_out)
            if r_in <= r <= r_out + 0.3:
                e = min(r - r_in, r_out - r)
                v.box(x, y, 0, x, y, z - 1, cols[0] if e < 1 else cols[1])
    for i in range(runes):  # croix incrustees
        a = 2 * math.pi * i / runes
        cx, cy = r_out + (r_in - 3) * math.cos(a), r_out + (r_in - 3) * math.sin(a)
        for d in range(-2, 3):
            v.put(round(cx + d * math.cos(a)), round(cy + d * math.sin(a)), 0, cols[2])
            if abs(d) < 2:
                v.put(round(cx - d * math.sin(a)), round(cy + d * math.cos(a)), 0, cols[2])
    M[name] = v
    return v


# 0 onde du Jugement, 1 poing sacre, 2 aureole, 3 croix de lumiere
ring('jugement_onde', 22, 19, 2, 'GYW', 8)

v = Vox(9, 11, 15)  # poing dresse, croix au dos de la main
v.box(2, 1, 3, 6, 9, 8, 'G')
v.box(2, 1, 9, 6, 9, 10, 'g')
for y in (1, 3, 5, 7):  # phalanges
    v.box(2, y, 2, 7, y + 1, 5, 'Y')
    v.box(7, y + 1, 2, 7, y + 1, 5, 'g')
v.box(3, 8, 6, 8, 9, 7, 'Y')
v.box(5, 5, 8, 7, 8, 9, 'Y')
v.box(2, 5, 4, 2, 5, 10, 'W')
v.box(2, 3, 6, 2, 7, 6, 'W')
v.box(1, 1, 11, 7, 9, 12, 'W')
v.box(1, 2, 13, 7, 8, 14, 'R')
M['jugement_poing'] = v

ring('aureole', 5, 4, 1, 'YYW', 0)

v = Vox(3, 7, 9)
v.box(1, 3, 0, 1, 3, 8, 'Y')
v.box(1, 0, 3, 1, 6, 3, 'Y')
v.box(0, 3, 2, 2, 3, 4, 'W')
v.box(1, 2, 3, 1, 4, 3, 'W')
M['croix'] = v

# 4 ame (flamme au petit visage), 5 volute
v = Vox(7, 7, 12)
for x in range(7):
    for y in range(7):
        for z in range(12):
            r = 3.2 if z >= 6 else 3.2 * (z + 1) / 7
            cz = 1 if z < 9 else math.sqrt(max(0, 1 - ((z - 8.5) / 3.4) ** 2))
            d = math.hypot(x - 3, y - 3 - (0.8 * math.sin(z) if z < 5 else 0))
            if d <= r * cz:
                v.put(x, y, z, 'C' if d < r * 0.45 else 'T' if z > 3 else 't')
for y in (1, 2, 4, 5):
    v.put(6, y, 7, None); v.put(5, y, 7, 'K')
v.box(5, 2, 7, 5, 2, 8, 'K'); v.box(5, 4, 7, 5, 4, 8, 'K')
v.put(6, 2, 7, None); v.put(6, 4, 7, None); v.put(6, 2, 8, None); v.put(6, 4, 8, None)
v.put(6, 3, 10, None); v.put(5, 3, 10, 'K')
M['ame'] = v

v = Vox(3, 3, 3)
v.box(1, 1, 0, 1, 1, 2, 'T'); v.box(0, 1, 1, 2, 1, 1, 'T'); v.box(1, 0, 1, 1, 2, 1, 'T'); v.put(1, 1, 1, 'C')
M['volute'] = v


def sculpted(name):
    """modele Blender decoupe en voxels : partie -> Vox"""
    data = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blender', name + '.json')))
    out = {}
    for part, one in data.items():
        v = Vox(*one['taille'])
        for x, y, z, c in one['cases']:
            v.put(x, y, z, c)
        out[part] = v
    return out


# --- Gardien et Veilleur : sculptes dans Blender (blender/thanaturge.py), un modele par membre ----------
SERVANTS = sculpted('thanaturge')
for who in ('gardien', 'veilleur'):
    for part in ('tete', 'torse', 'brasD', 'brasDplie', 'jambe'):
        M['%s_%s' % (who, part)] = SERVANTS['%s_%s' % (who, part)]
    M[who + '_brasG'], M[who + '_brasGplie'] = M[who + '_brasD'].flipped(), M[who + '_brasDplie'].flipped()


GAME = open(SRC + '/models/models.txt', 'rb').read().decode('ascii').replace('\r\n', '\n').rstrip('\n').split('\n')
GAME = [m for m in GAME if not m.startswith('models/mod/')]  # si la source est deja moddee
assert len(GAME) == 2411, len(GAME)


def game(index, pad=0):
    """forme d'un modele du jeu, agrandie de pad des deux cotes ; lum = clarte d'origine 0..1"""
    b = open(SRC + '/' + GAME[index].strip(), 'rb').read()
    X, Y, Z = struct.unpack('<iii', b[:12])
    d, p = b[12:12 + X * Y * Z], b[12 + X * Y * Z:]
    v = Vox(X + 2 * pad, Y + 2 * pad, Z + 2 * pad)
    v.lum, v.rgb = {}, {}
    for x in range(X):
        for y in range(Y):
            for z in range(Z):
                c = d[z + Z * (y + Y * x)]
                if c != 255:
                    k = (x + pad, y + pad, z + pad)
                    v.rgb[k] = tuple(min(255, 4 * q) for q in p[3 * c:3 * c + 3])
                    v.lum[k] = sum(v.rgb[k]) / 765
                    v.d[k] = 'L'
    lo, hi = min(v.lum.values()), max(v.lum.values())
    v.lum = {k: (q - lo) / max(.01, hi - lo) for k, q in v.lum.items()}
    return v


def paint(v, fn):
    for (x, y, z) in list(v.d):
        v.d[x, y, z] = fn(x, y, z, v.lum[x, y, z])
    return v


def flames(v, seed, z0, z1, height, cols='WYFf'):
    """flammes qui lechent la surface entre z0 et z1 et filent vers le haut du modele"""
    rnd = random.Random(seed)
    shell = {}
    for (x, y, z) in list(v.d):
        if z0 <= z <= z1:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, y + dy)
                if (q[0], q[1], z) not in v.d:
                    shell[q] = max(shell.get(q, 0), z)
    for (x, y), base in shell.items():
        if rnd.random() < .5:
            h = rnd.randint(height // 2, height)
            for i in range(h):
                if (x, y, base - i) not in v.d:
                    v.put(x, y, base - i, cols[min(len(cols) - 1, i * len(cols) // h)])
    return v


def wraps(fine):
    k = 1 if fine else 4
    hand, cuff = (5, 3) if fine else (28, 23)

    def fn(x, y, z, l):
        if z < cuff - (1 if fine else 9):
            return 'r' if l < .5 else 'R'                      # manche de la tenue
        if z < cuff:
            return 'G' if z % (2 * k) < k else 'g'             # brassard dore
        if (z + (x + y) // 2) % (3 * k) < k:
            return 'm'                                         # croisement des bandes
        return 'l' if l < .45 else 'L'
    return fn


def holy(fine):
    hand = 4 if fine else 24

    def fn(x, y, z, l):
        if z < hand - (2 if fine else 14):
            return 'r' if l < .5 else 'R'
        if z < hand:
            return 'g' if l < .5 else 'G'
        return 'W' if (x * 3 + y * 5 + z * 2) % 7 < 2 else 'Y' if l > .3 else 'G'
    return fn


def bent(v):  # bras plie : la main est au bout des x, pas en bas
    top = max(x for x, _, _ in v.d)
    return lambda x: x >= top - 2


for tag, make in (('bandes', wraps), ('poings', holy)):
    for part, index in (('_brasD', 132), ('_brasG', 136), ('_brasDplie', 134), ('_brasGplie', 138)):
        v = game(index, 2 if tag == 'poings' else 0)
        o = 2 if tag == 'poings' else 0
        if 'plie' in part:
            on_hand = bent(v)
            sleeve_, glove = ('r', 'R'), (('l', 'L', 'm') if tag == 'bandes' else ('G', 'Y', 'W'))
            paint(v, lambda x, y, z, l: glove[2 if (x + z) % 3 == 0 else l > .3] if on_hand(x) else 'G' if z == o + 2 else sleeve_[l > .5])
            if tag == 'poings':
                flames(v, 7 + index, o + 2, 99, 3)
        else:
            fn = make(True)
            paint(v, lambda x, y, z, l: fn(x - o, y - o, z - o, l))
            if tag == 'poings':
                flames(v, 7 + index, o + 4, 99, 4)
        M[tag + part] = v
    v = game(637, 3 if tag == 'poings' else 0)
    o = 3 if tag == 'poings' else 0
    fn = make(False)
    paint(v, lambda x, y, z, l: fn(x - o, y - o, z - o, l))
    if tag == 'poings':
        flames(v, 5, o + 26, 99, 13)
    M[tag + '_fp'] = v
M['bandes'] = paint(game(26), lambda x, y, z, l: 'm' if (x + y + z) % 3 == 0 else 'l' if l < .45 else 'L')


def steel(l):
    return 'd' if l < .3 else 'p' if l < .62 else 'P'


def cuirass(short):
    """armure du Sanctificateur : plastron d'acier pale, croix d'or en relief, epaulieres a rayons, tabard rouge"""
    o = 1                                                       # une case de marge : le centre du modele ne bouge pas
    v = game(1454 if short else 37, o)
    X, Y, Z = v.s
    mid = (Y - 1) // 2
    low = max(z for *_, z in v.d)
    waist = o + (5 if short else 6)
    front, back, outer = {}, {}, {}
    for (x, y, z) in v.d:
        front[y, z], back[y, z] = max(x, front.get((y, z), -1)), min(x, back.get((y, z), 99))
        outer[z] = max(abs(y - mid), outer.get(z, 0))

    def fn(x, y, z, l):
        side, ahead, behind = abs(y - mid), x == front[y, z], x == back[y, z]
        if z < waist and side >= 5:                             # epaulieres
            if side == 5 or (x, y, z + 1) not in v.lum:
                return 'G' if l > .4 else 'g'                   # bord d'or
            return steel(l)
        if z <= o:
            return 'r' if l < .5 else 'R'                       # col de la tenue
        if waist <= z < waist + 2:                              # ceinture et sceau
            return ('W' if z == waist else 'Y') if ahead and side == 0 else 'Y' if ahead and side == 1 else 'N' if l < .4 else 'n'
        if z >= waist + 2:                                      # tabard rouge entre deux tassettes
            if side <= 1:
                return 'Y' if z >= low else 'R' if ahead else 'r'
            return 'G' if z >= low else steel(l)
        if ahead and side == 4:
            return 'g'
        return steel(l)
    paint(v, fn)
    for z in range(o + 1, waist):                               # croix en relief sur le plastron, anneau dans le dos
        if (mid, z) in front:
            v.put(front[mid, z] + 1, mid, z, 'W' if z == o + 2 else 'G')
    for side in (1, 2):
        for y in (mid - side, mid + side):
            v.put(front[y, o + 2] + 1, y, o + 2, 'G')
    for y in range(mid - 3, mid + 4):
        for z in range(o, waist + 1):
            if (y, z) in back and 1.6 < math.hypot(y - mid, z - o - 2.6) < 2.9:
                v.put(back[y, z], y, z, 'G')
    for way in (-1, 1):                                         # rayons du sceau au-dessus des epaules
        for x, n in ((o + 2, 1), (o + 4, 2), (o + 6, 1)):
            y = mid + way * (outer[o + 1] - 1)
            top = min((z for z in range(Z) if (x, y, z) in v.lum), default=None)
            for i in range(1, n + 1):
                if top is not None:
                    v.put(x, y, top - i, 'Y' if i == n else 'G')
        y = mid + way * outer[o + 2]
        for x in (o + 3, o + 4):                                # rubis au bout de l'epauliere
            if (x, y, o + 2) in v.lum:
                v.put(x, y, o + 2, 'R')
    return v


M['tenue'], M['tenue_courte'] = cuirass(False), cuirass(True)


def boot(index):
    """botte du Sanctificateur : la jambe du jeu, revers d'or evase, tige d'acier pale, bout ferre d'or, semelle sombre"""
    o = 1
    v = game(index, o)
    low = max(z for *_, z in v.d)
    cuff = low - 5 if low > 7 else low - 3                      # le revers, au-dessus de la cheville
    toe = max(x for x, *_ in v.d)

    def fn(x, y, z, l):
        if z < cuff:
            return 'r' if l < .45 else 'R'                      # le pantalon rouge de la tenue
        if z == cuff:
            return 'G'
        if z == low:
            return 'b' if x < toe else 'g'                      # semelle
        if x == toe:
            return 'G'                                          # bout ferre
        return 'p' if l < .35 else 'P'
    paint(v, fn)
    ring_ = [(x, y) for (x, y, z) in v.d if z == cuff]
    for x, y in ring_:                                          # le revers depasse d'une case tout autour
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy, cuff) not in v.d:
                v.put(x + dx, y + dy, cuff, 'Y' if dx == 1 else 'G')
    return v


def boots_pair():
    v = Vox(6, 9, 8)                                            # au sol : deux bottes cote a cote
    for y0 in (0, 5):
        v.box(0, y0, 0, 3, y0 + 3, 0, 'G')
        v.box(3, y0, 0, 3, y0 + 3, 0, 'Y')
        v.box(1, y0 + 1, 0, 2, y0 + 2, 0, None)
        v.box(1, y0 + 1, 1, 2, y0 + 2, 1, 'N')
        for z in range(1, 5):
            for x in range(4):
                for y in range(4):
                    if (x in (0, 3) or y in (0, 3)) and not (x in (0, 3) and y in (0, 3)):
                        v.put(x, y0 + y, z, 'P' if x == 3 or y in (0, 3) and x > 1 else 'p')
        v.box(1, y0 + 1, 4, 2, y0 + 2, 4, 'N')
        v.box(0, y0, 5, 4, y0 + 3, 6, 'P'); v.box(0, y0, 5, 0, y0 + 3, 6, 'p')
        v.box(5, y0, 6, 5, y0 + 3, 6, 'G'); v.box(5, y0 + 1, 5, 5, y0 + 2, 5, 'Y'); v.box(4, y0, 5, 4, y0, 5, None); v.box(4, y0 + 3, 5, 4, y0 + 3, 5, None)
        v.box(0, y0, 7, 5, y0 + 3, 7, 'b')
    return v


for part, tall_, short_ in (('D', 148, 1463), ('G', 150, 1464)):
    M['jambieres_' + part], M['jambieres_courtes_' + part] = boot(tall_), boot(short_)
M['jambieres'] = boots_pair()


def diadem():
    """diademe : cercle d'or, sceau au front, deux ailettes de lin ; couche dans son fichier comme les chapeaux (y = haut)"""
    o = 2
    v = game(1276, o)
    X, Y, Z = v.s
    mid = (Z - 1) // 2
    face = max(x for x, *_ in v.d)

    def fn(x, y, z, l):
        return 'g' if x < o + 3 else 'G' if (x + z) % 2 else 'Y'
    paint(v, fn)
    top = o - 1
    for z, h in ((mid, 2), (mid - 1, 1), (mid + 1, 1)):         # rayons au-dessus du front
        for i in range(h):
            v.put(face, top - i, z, 'Y' if i == h - 1 else 'G')
    v.box(face, top + 1, mid - 1, face, top + 2, mid + 1, 'G')
    v.put(face + 1, top + 1, mid, 'W'); v.put(face + 1, top + 2, mid, 'R'); v.put(face, top + 2, mid, 'R')
    for z in (o - 1, Z - o):                                    # ailettes qui filent vers l'arriere
        for i, (x, y, n) in enumerate(((o + 4, o + 1, 1), (o + 3, o, 2), (o + 2, o - 1, 2), (o + 1, o - 2, 2))):
            for k in range(n):
                v.put(x, y + k, z, 'l' if k else 'L')
    return v


M['diademe'] = diadem()


RELICS = sculpted('reliques')  # capuche, linceul et arc : blender/reliques.py
for part in ('arc', 'arc_fp', 'capuche', 'linceul'):
    M[part] = RELICS[part]

v = Vox(3, 9, 9)  # sceau en relief, qui tourne autour du Sanctificateur
for y in range(9):
    for z in range(9):
        q = math.hypot(y - 4, z - 4)
        if q <= 4.3:
            v.put(1, y, z, 'g' if q > 3.4 else 'G')
            if q > 3.4:
                v.box(0, y, z, 2, y, z, 'g')
            elif y == 4 or z == 4:
                v.box(0, y, z, 2, y, z, 'W' if q < 1.5 else 'Y')
M['sceau'] = v

v = Vox(4, 15, 18)  # Egide : un ecu d'or bombe, sa croix claire en relief
for y in range(15):
    for z in range(18):
        half = 7 if z < 9 else 7 - (z - 9) * .82  # droit en haut, en pointe en bas
        q = abs(y - 7)
        if q > half + .3:
            continue
        edge = q > half - 1 or z < 1 or z > 16
        x = 1 if q > 4 or z > 13 else 2  # bombe : le centre avance vers l'ennemi
        v.box(x - 1, y, z, x, y, z, 'b' if edge else 'g' if (y + z) % 5 else 'G')
        if edge:
            v.put(x, y, z, 'G')
        elif q <= 1 or 5 <= z <= 7:
            v.put(x + 1, y, z, 'W' if q <= 1 and 5 <= z <= 7 else 'Y')
M['egide'] = v

# fleche de mana : pointe de cristal, hampe de lumiere, quatre ailettes en flammes
v = Vox(19, 7, 7)
for x in range(19):
    if x >= 12:                      # pointe : un losange qui s'effile
        r = min(3.0, (18.4 - x) * .62) if x > 13 else 1.6 + (x - 12)
        for y in range(7):
            for z in range(7):
                d = abs(y - 3) + abs(z - 3)
                if d <= r:
                    v.put(x, y, z, 'X' if d < 1 or x >= 17 else '>' if d < 2 else '<')
    else:
        v.put(x, 3, 3, 'X' if x > 2 else '>')
        if x > 4:
            for dy, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x + (dy != 0)) % 3:
                    v.put(x, 3 + dy, 3 + dz, '>' if x > 8 else '<')
for i in range(3):                   # ailettes
    for dy, dz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        for x in range(0 + i, 6 - i):
            v.put(x - i + (i > 0), 3 + dy * (i + 1), 3 + dz * (i + 1), 'A' if i == 0 else '>' if i == 1 else '<')
M['fleche_mana'] = v

# la meme, encochee sur l'arc (toile de arrow_FP.vox : x 0-23, axe en y 2, z 21)
v = Vox(24, 5, 42)
for x in range(24):
    v.put(x, 2, 21, 'X' if x > 3 else '>')
for x in range(16, 23):
    for dy, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        v.put(x, 2 + dy, 21 + dz, '<' if x < 18 else '>')
for x in range(18, 21):
    for dy, dz in ((2, 0), (-2, 0), (0, 2), (0, -2), (1, 1), (-1, 1), (1, -1), (-1, -1)):
        v.put(x, 2 + dy, 21 + dz, '<')
for x in range(5, 16, 3):
    v.put(x, 2, 20, '<'); v.put(x + 1, 2, 22, '>')
for x in range(0, 4):
    for dy, dz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        v.put(x, 2 + dy, 21 + dz, '>' if x else '<')
M['fleche_mana_fp'] = v

# eclat de mana (traine, impacts)
v = Vox(3, 3, 5)
v.box(1, 1, 0, 1, 1, 4, 'A'); v.box(0, 1, 1, 2, 1, 3, 'a'); v.box(1, 0, 1, 1, 2, 3, 'a'); v.box(1, 1, 1, 1, 1, 3, 'X')
M['mana_eclat'] = v

# eclat brise : tourne autour d'une cible aux defenses magiques rompues
v = Vox(4, 5, 9)
for z in range(9):
    r = 2.2 - abs(z - 4) * .5
    for x in range(4):
        for y in range(5):
            d = abs(x - 1.5) + abs(y - 2)
            if d <= r + .4 and not (z == 4 + (y - 2)):   # une felure en biais le traverse
                v.put(x, y, z, 'X' if d < .8 and z in (2, 6) else 'M' if z < 4 + (y - 2) else 'e')
M['mana_brise'] = v

# rune dressee face au tir : double cercle, etoile a six branches
R = 11
v = Vox(1, 2 * R + 1, 2 * R + 1)
for y in range(2 * R + 1):
    for z in range(2 * R + 1):
        r = math.hypot(y - R, z - R)
        if R - .6 <= r <= R + .4: v.put(0, y, z, '>')
        elif R - 3.5 <= r <= R - 2.6: v.put(0, y, z, '<')
for tri in (0, 1):
    pts = [(R + (R - 3) * math.cos(math.pi * (2 * k / 3 + tri / 3 + .5)), R + (R - 3) * math.sin(math.pi * (2 * k / 3 + tri / 3 + .5))) for k in range(3)]
    for k in range(3):
        (y0, z0), (y1, z1) = pts[k], pts[(k + 1) % 3]
        for q in range(40):
            v.put(0, round(y0 + (y1 - y0) * q / 39), round(z0 + (z1 - z0) * q / 39), 'A' if tri else '>')
for k in range(12):
    a = math.pi * k / 6
    v.put(0, round(R + (R - 1.6) * math.cos(a)), round(R + (R - 1.6) * math.sin(a)), 'X')
M['mana_rune'] = v

# --- fusil du Fusilier : sculpte dans fusil3d.py -------------
def cropped(v):
    keys = list(v.d); low = [min(k[i] for k in keys) for i in range(3)]; high = [max(k[i] for k in keys) for i in range(3)]
    out = Vox(*[b - a + 1 for a, b in zip(low, high)])
    for (x, y, z), c in v.d.items(): out.put(x - low[0], y - low[1], z - low[2], c)
    return out


def rifle(**k): return fusil3d.rifle(Vox, **k).paint(Vox, fusil3d.SIZE_FP, fusil3d.MOVE_FP)


M['fusil_fp'], M['fusil_fp_vide'], M['chargeur'] = rifle(), rifle(magazine=False), cropped(rifle(body=False))
M['fusil'] = fusil3d.outside(Vox).paint(Vox, fusil3d.SIZE_OUT)
v = Vox(*[2 * q for q in fusil3d.SIZE_FP])
for (x, y, z), c in M['fusil_fp'].d.items(): v.box(2 * x, 2 * y, 2 * z, 2 * x + 1, 2 * y + 1, 2 * z + 1, c)
M['fusil_grand'] = v

def bullet(tip, mid, tail):  # balle de plasma, pointe vers les x
    v = Vox(11, 3, 3)
    v.box(2, 1, 1, 10, 1, 1, tip)
    for x in range(5, 10):
        for dy, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            v.put(x, 1 + dy, 1 + dz, mid)
    v.box(0, 1, 1, 1, 1, 1, tail)
    for x in range(2, 5):
        v.put(x, 1, 2 if x % 2 else 0, tail)
    return v


M['balle'], M['balle_feu'] = bullet('X', 'A', 'a'), bullet('Y', 'F', 'f')
v = Vox(2, 2, 2)  # etincelle : bouche du canon, impacts
v.box(0, 0, 0, 1, 1, 1, 'F'); v.put(0, 0, 0, 'Y'); v.put(1, 1, 1, 'Y')
M['etincelle'] = v
v = Vox(9, 3, 3)  # un segment d'eclair, en zigzag
for x, y, z in ((0, 1, 1), (1, 1, 0), (2, 1, 0), (3, 0, 1), (4, 1, 2), (5, 2, 2), (6, 2, 1), (7, 1, 1), (8, 1, 1)):
    v.put(x, y, z, 'X'); v.put(x, 1, 1, 'X' if x % 2 else 'A')
M['eclair'] = v

v = Vox(5, 2, 2)  # douille : laiton, culot sombre, bouche noire
v.box(0, 0, 0, 4, 1, 1, '1'); v.box(0, 0, 0, 0, 1, 1, '3'); v.box(1, 0, 1, 4, 1, 1, '2'); v.put(4, 0, 0, 'K'); v.put(4, 1, 1, 'K')
M['douille'] = v


def orb(size, r, fn, stretch=(1, 1, 1)):
    v = Vox(*size)
    for x in range(size[0]):
        for y in range(size[1]):
            for z in range(size[2]):
                p = [(q + .5 - n / 2) / k for q, n, k in zip((x, y, z), size, stretch)]
                d = math.hypot(*p) / r
                if d <= 1:
                    c = fn(d, x, y, z)
                    if c:
                        v.put(x, y, z, c)
    return v


# tir de plasma : un coeur blanc dans une gaine bleue, deux anneaux violets et une queue
v = orb((13, 7, 7), 3.3, lambda d, x, y, z: 'X' if d < .55 else 'A' if d < .85 else 'a', (1.35, 1, 1))
for x in (3, 8):
    for y in range(7):
        for z in range(7):
            q = math.hypot(y - 3, z - 3)
            if 2.6 <= q <= 3.4 and (y + z + x) % 3:
                v.put(x, y, z, 'M' if x == 8 else 'e')
v.box(0, 3, 3, 2, 3, 3, 'e'); v.box(11, 3, 3, 12, 3, 3, 'X')
M['plasma'] = v
# bombe de givre : noyau clair, coquille fendue, huit pointes
v = orb((11, 11, 11), 3.6, lambda d, x, y, z: 'Z' if d < .5 else 'U' if (x * 2 + y * 3 + z * 5) % 7 < 2 else 'z')
for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
    for k in range(3, 6):
        v.put(5 + dx * k, 5 + dy * k, 5 + dz * k, 'Z' if k == 5 else 'z')
for dx in (-1, 1):
    for dy in (-1, 1):
        for dz in (-1, 1):
            v.put(5 + 3 * dx, 5 + 3 * dy, 5 + 3 * dz, 'Z'); v.put(5 + 2 * dx, 5 + 2 * dy, 5 + 2 * dz, 'z')
M['bombe_givre'] = v
v = Vox(9, 3, 3)  # pic de glace, couche vers les x
v.box(0, 1, 1, 8, 1, 1, 'Z'); v.box(0, 0, 1, 4, 2, 1, 'z'); v.box(0, 1, 0, 5, 1, 2, 'z'); v.box(0, 0, 0, 1, 2, 2, 'U')
M['glace'] = v
v = Vox(9, 3, 3)  # un troncon du rayon : ame blanche, gaine de feu
v.box(0, 1, 1, 8, 1, 1, 'W')
for x in range(9):
    for y, z in ((0, 1), (2, 1), (1, 0), (1, 2)):
        v.put(x, y, z, 'Y' if (x + y + z) % 3 else 'F')
M['rayon'] = v

# Chronomancien : baton, cadran et aiguille viennent de Blender (blender/chronomancien.py)
TIME = sculpted('chronomancien')
for name in ('baton', 'baton_fp', 'cadran', 'aiguille'):
    M[name] = TIME[name]
v = Vox(2, 2, 2)  # grain de sable
v.box(0, 0, 0, 1, 1, 1, 'B'); v.put(0, 1, 0, 'Q'); v.put(1, 0, 1, 'H')
M['sable'] = v


def mantle():
    v = game(28)  # la cape du jeu : meme tombe, brodee d'un cadran dans le dos
    low, back = max(z for *_, z in v.d), {}  # dans son fichier : x = largeur, y croissant = vers l'exterieur du dos
    for (x, y, z) in v.d:
        back[x, z] = max(y, back.get((x, z), -1))

    def fn(x, y, z, l):
        if z >= low - 1:
            return 'B' if (y + z) % 2 else 'c'                  # galon de laiton
        if z >= low - 4 and (x + y * 2 + z) % 4 == 0:
            return 'H' if z >= low - 2 else 'h'                 # poussiere de crepuscule
        if z <= 1:
            return 'c' if (x + y) % 3 else 'B'                  # col
        return 'j' if l < .28 else 'i' if l < .62 else 'I'
    paint(v, fn)
    dial = TIME['broderie']
    for (_, y, z), c in dial.d.items():
        at = (y + (v.s[0] - dial.s[1]) // 2, z + 3)
        if at in back:
            v.put(at[0], back[at], at[1], c)
    return v


M['manteau'] = mantle()

# --- dague de l'ombre : un tranchant bien droit (x = 6), et de l'autre cote des dents dont la pointe regarde vers le bout -----
def dagger():
    v = Vox(10, 7, 30)
    TEETH = [6, 5, 4, 4, 5, 5, 3, 3, 4, 5, 2, 2, 3, 4, 2, 3]  # bord dentele, de la pointe a la garde : dehors d'un coup, puis retour en pente
    for k, x0 in enumerate(TEETH):
        z = 2 + k
        v.box(x0, 3, z, 6, 3, z, '7')
        v.box(min(6, x0 + 1), 2, z, 5, 4, z, '8') if x0 < 5 else None
        if k in (2, 6, 10, 14): v.box(x0, 3, z, 6, 3, z, '6')
        elif k > 2: v.put(x0, 3, z, '9')
        v.box(6, 3, z, 6, 3, z, '6')
        if 6 <= k <= 14: v.box(5, 2, z, 5, 4, z, '9')  # gouttiere le long du tranchant
    v.box(1, 2, 18, 8, 4, 18, ':'); v.box(3, 1, 18, 6, 5, 19, '='); v.box(1, 2, 17, 1, 4, 17, ':'); v.box(8, 2, 17, 8, 4, 17, ':')  # garde d'acier sombre
    for z in range(20, 26): v.box(4, 2, z, 5, 4, z, 'y' if z % 2 else '0')
    v.box(3, 2, 26, 6, 4, 27, '='); v.box(3, 2, 26, 6, 4, 26, ':')
    return v


v = Vox(5, 3, 15)  # vue de dehors : la meme, deux fois plus petite
for z, x0 in enumerate((3, 2, 3, 1, 2, 1, 2, 1, 2), 1): v.box(x0, 1, z, 3, 1, z, '7'); v.put(x0, 1, z, '8'); v.put(3, 1, z, '6')
v.box(0, 0, 9, 4, 2, 9, ':'); v.box(2, 1, 10, 2, 1, 12, '0'); v.put(2, 1, 11, 'y'); v.box(1, 0, 13, 3, 2, 13, ':'); v.put(2, 1, 14, '=')
DAGGER = {'dague': v, 'dague_fp': dagger()}
# les dents devant, donc vers le bas quand la lame se penche ; la main gauche est le reflet de la droite (mod_assassin.inl)
M['dague'], M['dague_fp'] = DAGGER['dague'].mirror().turned().turned(), DAGGER['dague_fp'].mirror().turned().turned()

v = Vox(1, 17, 17)  # entaille : un croissant de lame, dresse face au coup
for y in range(17):
    for z in range(17):
        a, b = math.hypot(y - 3, z - 13), math.hypot(y + 1, z - 17)
        if a <= 13.2 and b > 15.0 and y >= 2 and z <= 14:
            v.put(0, y, z, 'X' if b < 15.8 else 'R' if a < 12 else 'r')
M['entaille'] = v

v = Vox(2, 2, 3)  # goutte de sang
v.box(0, 0, 1, 1, 1, 2, 'R'); v.put(0, 0, 0, 'R'); v.put(1, 1, 2, 'r'); v.put(1, 0, 2, 'r')
M['goutte'] = v

v = Vox(5, 5, 5)  # bouffee d'ombre
for x in range(5):
    for y in range(5):
        for z in range(5):
            q = math.hypot(x - 2, y - 2, z - 2)
            if q <= 2.3 and (x * 3 + y * 5 + z * 7) % 6:
                v.put(x, y, z, 'v' if q < 1.2 else 'w' if (x + y + z) % 3 else 'N')
M['fumee'] = v


# --- tenue de l'Assassin : toute noire, coutures et bords en gris charbon ------------------------------
def night(l, x, y, z):
    return '#' if l < .3 else '+' if l < .72 or (x + 2 * y + z) % 5 else '-'


def night_hood():
    """une capuche profonde : le visage se perd dans l'ombre, il n'en reste que deux yeux.
    repere : x devant, y vers le bas, z la largeur (milieu 4). La tete occupe x 3..9, y 3..10, z 1..7 ; ses yeux sont a y 6"""
    pad, d = 3, {}          # la capuche du jeu fait 10 x 10 x 9 : trois cases de plus de chaque cote, le centre ne bouge pas
    # par etage, du sommet a l'ourlet : milieu, demi-longueur, demi-largeur ; le haut fuit vers l'arriere
    rows = [(3.0, 2.3, 1.3), (3.7, 3.8, 2.5), (4.5, 5.0, 3.5), (5.1, 5.8, 4.2), (5.1, 5.9, 4.5), (5.0, 5.6, 4.6), (4.9, 5.5, 4.6), (4.9, 5.5, 4.7), (4.8, 5.6, 5.0), (4.7, 5.7, 5.5), (4.6, 5.9, 6.1), (4.5, 6.0, 6.4)]
    HOLE = {4: 1, 5: 2, 6: 3, 7: 3, 8: 2}                          # l'ouverture : une ogive
    def hole(y, z): return y in HOLE and abs(z - 4) <= HOLE[y]
    solid = set()
    for y, (cx, a, b) in enumerate(rows):
        for x in range(-3, 13):
            for z in range(-3, 12):
                r = (abs(x - cx) / a) ** 2.5 + (abs(z - 4) / b) ** 2.5
                if r > 1 or (y == 11 and (r < .55 or math.sin(math.atan2(z - 4, x - cx) * 9) > .55)): continue   # l'ourlet, en vagues
                solid.add((x, y, z))
    solid |= {(-1, 2, 4), (-2, 3, 4), (-1, 3, 4), (-1, 8, 4)} | {(-2, y, 4) for y in (4, 5, 6)} | {(-1, y, z) for y in range(3, 8) for z in (3, 4, 5)}   # la pointe retombe dans le dos
    solid = {q for q in solid if not (q[0] >= 10 and hole(q[1], q[2]))} - {(11, 4, 4)} | {(11, 3, z) for z in (3, 4, 5)}   # le bord avance au-dessus du visage
    for x, y, z in solid:
        near = [(x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)]
        if all(q in solid for q in near): continue                  # seule la peau compte
        turn = abs(math.degrees(math.atan2(z - 4, x - rows[y][0])))
        rim = x >= 10 and any(hole(y + a, z + b) for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0)))
        c = '+'
        if x == 9 and hole(y, z): c = '~'
        elif rim: c = '*' if y < 6 else '-'                         # le bord de l'ogive prend la lumiere
        elif x < 0 and y < 9: c = '-' if z == 4 else '+'
        elif z == 4 and y < 3: c = '*' if y == 0 else '-'           # la couture du milieu
        elif y == 11 or (y == 10 and (x, 11, z) not in solid): c = '-'
        elif y >= 4 and x < 9 and int(turn + 7) // 11 % 4 == 0: c = '#'   # les plis descendent jusqu'aux epaules
        elif (x, y - 1, z) not in solid and y in (1, 3): c = '-'
        d[x, y, z] = c
    for z in (3, 5): d[9, 6, z] = '8'                               # deux yeux dans le noir
    v = Vox(10 + 2 * pad, 10 + 2 * pad, 9 + 2 * pad)
    for (x, y, z), c in d.items():
        v.put(x + pad, y + pad, z + pad, c)
    assert len(v.d) == len(d)
    return v


def night_vest(short):
    v = game(1451 if short else 35)
    Y, front, low = v.s[1], {}, max(z for *_, z in v.d)
    for (x, y, z) in v.d:
        front[y, z] = max(x, front.get((y, z), -1))

    def fn(x, y, z, l):
        if x == front[y, z] and (y - z) % 7 == 0 and z < low - 2:
            return '*'                                          # sangle en travers du torse
        if z == low - 2:
            return '-'                                          # ceinture
        return night(l, x, y, z)
    return paint(v, fn)


M['nuit_capuche'] = night_hood()
M['nuit_plastron'], M['nuit_plastron_court'] = night_vest(False), night_vest(True)
for part, index in (('nuit_gants', 26), ('nuit_brasD', 132), ('nuit_brasG', 136), ('nuit_brasDplie', 134), ('nuit_brasGplie', 138), ('nuit_bottes', 32),
                    ('nuit_D', 148), ('nuit_G', 150), ('nuit_courtes_D', 1463), ('nuit_courtes_G', 1464)):
    M[part] = paint(game(index), lambda x, y, z, l: night(l, x, y, z))
M['nuit_fp'] = paint(game(637), lambda x, y, z, l: '-' if z in (22, 23) else '#' if l < .35 else '+' if l < .8 else '-')
v = game(571)
low = max(z for *_, z in v.d)
M['nuit_cape'] = paint(v, lambda x, y, z, l: '-' if z in (0, low) else '#' if l < .4 or (x + z // 3) % 4 == 0 else '+')

# --- laser de la fleche de mana : un troncon (huit cases de long), puis l'onde dressee autour de lui --------
v = Vox(8, 5, 5)
for y in range(5):
    for z in range(5):
        if abs(y - 2) + abs(z - 2) < 4:                         # carre aux coins coupes : une ligne blanche entre deux bleues, de tous les cotes
            for x in range(8):
                v.put(x, y, z, 'X' if y == 2 or z == 2 else '>' if (x + y) % 8 == 0 else '<')
M['laser'] = v
v = Vox(1, 25, 25)
for y in range(25):
    for z in range(25):
        q = math.hypot(y - 12, z - 12)
        if 10.6 <= q <= 12.3:
            v.put(0, y, z, 'A' if q > 11.7 else '>' if q > 11.1 else '<')
M['laser_onde'] = v
v = Vox(16, 1, 1)  # la trainee d'une balle : un fil, queue orange, doree puis blanche a la pointe
for x in range(16):
    v.put(x, 0, 0, 'X' if x > 12 else 'Y' if x > 5 else 'F')
M['trace'] = v

# --- armes legendaires : trou de ver, pilier de lumiere, etoile filante, fendoir -------------------------
v = Vox(4, 27, 27)  # disque creuse, face aux x : coeur noir, bras de spirale, lisiere claire
for y in range(27):
    for z in range(27):
        r, a = math.hypot(y - 13, z - 13), math.atan2(z - 13, y - 13)
        if r > 13.2:
            continue
        arm = (a * 3 / (2 * math.pi) + r * .16) % 1
        if r < 3.4:
            c, x = 'K', 0
        elif r > 11.6:
            if arm > .72:
                continue                                        # bord dechire
            c, x = ('X' if arm < .2 else 'A' if arm < .45 else 'M'), 3
        else:
            c, x = ('X' if arm < .1 else 'M' if arm < .3 else 'e' if arm < .55 else 'E' if arm < .8 else 'K'), 1 if r < 7 else 2
        v.put(x, y, z, c)
M['trou_ver'] = v

v = Vox(9, 9, 60)  # colonne de lumiere, des filets qui montent autour d'un coeur blanc
for z in range(60):
    for x in range(9):
        for y in range(9):
            r = math.hypot(x - 4, y - 4)
            twist = (z + math.atan2(y - 4, x - 4) * 6) % 12
            if r < 2.3 or (r < 4.4 and twist < 3):
                v.put(x, y, z, 'W' if r < 2.3 or twist < 1 else 'Y')
M['pilier'] = v

for n, (heart, middle, tip) in {'etoile_filante': 'WYG', 'etoile_bleue': 'XAa', 'etoile_violette': 'WMe', 'etoile_rouge': 'WFf'}.items():
    v = Vox(3, 13, 13)  # etoile a quatre branches ; les trois dernieres sont ses confettis
    for y in range(13):
        for z in range(13):
            a, b = abs(y - 6), abs(z - 6)
            q = a * b * 1.5 + a + b
            if q <= 6.5:
                for x in range(3):
                    if x == 1 or q < 4:
                        v.put(x, y, z, heart if q < 3 else middle if q < 5 else tip)
    M[n] = v

v = Vox(2, 33, 33)  # fendoir : le grand croissant rouge et or
for y in range(33):
    for z in range(33):
        a, b = math.hypot(y - 5, z - 27), math.hypot(y + 4, z - 36)
        if a <= 26.5 and b > 30.5 and y >= 3 and z <= 29:
            c = 'W' if a > 25.2 else 'Y' if a > 23.8 else 'F' if a > 21.5 else 'f' if a > 18 else 'R' if b > 32 else 'r'
            v.put(0, y, z, c); v.put(1, y, z, c)
M['fendoir'] = v

# --- effets des sorts : peu de formes, nettes. Le bord d'attaque est plein, l'arriere se dentelle ; le fondu trame du jeu fait le reste ---
def wave(name, r, widths, cols, rays, sharp=1.0, twist=0.0):
    """onde a plat, une image par largeur : elle s'amincit en s'ouvrant"""
    n = 2 * r + 1
    for i, w in enumerate(widths, 1):
        v = Vox(n, n, 1)
        for x in range(n):
            for y in range(n):
                q, a = math.hypot(x - r, y - r), math.atan2(y - r, x - r)
                d = r + .4 - q
                spike = abs(((a + twist * d) * rays / (2 * math.pi)) % 1 - .5) * 2
                if 0 <= d <= w * (.3 + .7 * spike ** sharp):
                    v.put(x, y, 0, cols[min(len(cols) - 1, int(d / w * len(cols)))])
        M['%s_%d' % (name, i)] = v


wave('onde_or', 32, (8, 5, 2), 'WYG', 12, 1.2)
wave('onde_givre', 32, (7, 4, 2), 'XZz', 10, .8)
wave('onde_ombre', 24, (7, 5, 3), 'eE', 6, 1.0, .09)
wave('onde_feu', 16, (3, 2), 'WYF', 1)
wave('onde_plasma', 16, (4, 2), 'XMe', 1)

R = 32
v = Vox(2 * R + 1, 2 * R + 1, 1)  # sceau du Jugement, trace au sol : double cercle, huit croix, une croix pattee au centre
for x in range(2 * R + 1):
    for y in range(2 * R + 1):
        dx, dy = x - R, y - R
        q, c = math.hypot(dx, dy), None
        far, near = max(abs(dx), abs(dy)), min(abs(dx), abs(dy))
        if R - 1.4 <= q <= R + .4: c = 'Y'
        elif R - 4.4 <= q <= R - 3.4 or 17.6 <= q <= 18.6: c = 'G'
        elif far <= 14 and near <= .6 + max(0, far - 3) * .3: c = 'W' if near <= max(0, far - 3) * .3 - .9 or near == 0 else 'Y'
        for k in range(8):
            a = math.pi * (k + .5) / 4
            p, t = dx * math.cos(a) + dy * math.sin(a) - 23, -dx * math.sin(a) + dy * math.cos(a)
            if (abs(t) <= .75 and abs(p) <= 3.2) or (abs(p - .6) <= .75 and abs(t) <= 2.4): c = 'W'
        if c: v.put(x, y, 0, c)
M['sceau_sol'] = v

v = Vox(15, 17, 28)  # le poing leve : quatre doigts replies, le pouce en travers, une croix au dos de la main
for z in range(12, 20):  # paume, puis poignet
    half = 7 if z < 17 else 6 if z < 19 else 5
    for y in range(8 - half, 9 + half):
        side = abs(y - 8) == half
        for x in range(3 + side, 11 - side): v.put(x, y, z, 'g' if z > 18 else 'G' if side or z > 15 else 'Y')
for i in range(4):
    top = 1 if i in (0, 3) else 0
    for y in range(1 + 4 * i, 4 + 4 * i):
        side = y != 2 + 4 * i
        for z in range(top, 12):
            back, front = 3 + (z == top) + side, 12 - (z == top) * 2 - (z == top + 1) - (z > 9)
            for x in range(back, front + 1): v.put(x, y, z, 'W' if z == top or (x == front and z < top + 4 and not side) else 'G' if side or z > 9 else 'Y')
    if i < 3:
        for z in range(2, 12): v.box(4, 4 + 4 * i, z, 10, 4 + 4 * i, z, 'g')
for y in range(2, 13):  # pouce
    for z in range(12, 16):
        if (y == 12 and z in (12, 15)): continue
        v.box(10, y, z, 13 - (z in (12, 15)) - (y == 12), y, z, 'W' if z == 12 else 'g' if z == 15 else 'Y')
for z in range(20, 28):  # manchette
    half = 5 if z < 21 else 6
    for y in range(8 - half, 9 + half):
        side = abs(y - 8) == half
        for x in range(2 + 2 * side, 12 - 2 * side): v.put(x, y, z, 'W' if z in (21, 27) else 'g' if side else 'G')
v.box(11, 8, 22, 11, 8, 26, 'W'); v.box(11, 6, 23, 11, 10, 23, 'W')
v.box(2, 7, 3, 2, 9, 15, 'W'); v.box(2, 3, 6, 2, 13, 8, 'W')
M['poing_leve'] = v

v = Vox(16, 1, 1)  # ames des rayons : un fil blanc, bleute pour le mana et dore pour le rail
v.box(0, 0, 0, 15, 0, 0, 'X')
M['fil_mana'] = v
v = Vox(16, 1, 1)
v.box(0, 0, 0, 15, 0, 0, 'W')
M['fil_feu'] = v
for n, (light, deep) in {'gaine_mana': '>a', 'gaine_feu': 'Ff'}.items():  # leur halo : un tube ajoure, toujours dessine en trame
    v = Vox(16, 5, 5)
    for y in range(5):
        for z in range(5):
            d = math.hypot(y - 2, z - 2)
            if 1.2 <= d <= 2.4:
                for x in range(16): v.put(x, y, z, light if d < 1.8 else deep)
    M[n] = v

v = Vox(26, 5, 5)  # trait de plasma : une goutte blanche, suivie de deux filets violets qui s'enroulent
for x in range(26):
    if x >= 16:
        r = 2.4 * math.sqrt(max(0, 1 - ((x - 20.5) / 5.4) ** 2))
        for y in range(5):
            for z in range(5):
                d = math.hypot(y - 2, z - 2)
                if d <= r + .15: v.put(x, y, z, 'X' if d < 1.1 else 'A' if d < 1.9 else 'M')
    else:
        if x > 5 or x % 2: v.put(x, 2, 2, 'A' if x > 10 else 'M')
        for s in (0, math.pi):
            a, r = x * .8 + s, .5 + 1.4 * x / 16
            if x > 2: v.put(x, round(2 + r * math.cos(a)), round(2 + r * math.sin(a)), 'M' if x > 9 else 'e')
M['trait_plasma'] = v


def crystals(name, size, spikes):
    """bouquet de prismes : (x, y, hauteur, rayon, penche en x, penche en y), une face claire et une face a l'ombre"""
    v = Vox(*size)
    for cx, cy, h, r, lx, ly in spikes:
        for k in range(h):  # k = hauteur au-dessus du sol
            z = size[2] - 1 - k
            wide = r if k < h * .55 else r * (h - k) / (h * .45)
            ox, oy = cx + lx * k, cy + ly * k
            for x in range(size[0]):
                for y in range(size[1]):
                    dx, dy = x - ox, y - oy
                    if max(abs(dx), abs(dy) * .87 + abs(dx) * .5) <= wide + .2:
                        v.put(x, y, z, 'X' if abs(dx - dy * .3) < .5 and k > h * .2 or k > h * .86 else 'Z' if dy < -.4 else 'U' if dy > wide * .45 else 'z')
    M[name] = v


crystals('cristal_1', (13, 13, 24), ((6, 6, 23, 2.6, 0, 0), (3.6, 8, 14, 1.8, -.12, .1), (8.8, 4.4, 11, 1.6, .14, -.12)))
crystals('cristal_2', (11, 11, 15), ((5, 5, 14, 2.1, .06, 0), (7.6, 7, 8, 1.5, .14, .14)))
v = Vox(1, 11, 11)  # flocon a six branches
for k in range(6):
    a = math.pi * k / 3 + math.pi / 2
    for q in range(0, 11):
        r = q / 2
        v.put(0, round(5 + r * math.cos(a)), round(5 + r * math.sin(a)), 'X' if q < 4 else 'Z')
    for s in (-1, 1): v.put(0, round(5 + 3.4 * math.cos(a) + 1.5 * math.cos(a + s * 1.05)), round(5 + 3.4 * math.sin(a) + 1.5 * math.sin(a + s * 1.05)), 'z')
M['flocon'] = v

grain = random.Random(7)
for i, hole in enumerate((.12, .42, .7), 1):  # bouffee d'ombre : elle grossit et se troue, comme une vraie fumee
    v = Vox(11, 11, 9)
    for x in range(11):
        for y in range(11):
            for z in range(9):
                q = math.hypot((x - 5) / 5.2, (y - 5) / 5.2, (z - 4) / 4.3) + .16 * math.sin(x * 1.9 + z) * math.cos(y * 1.7 - z)
                if q <= .95 and grain.random() > hole * (.5 + q * .6):
                    v.put(x, y, z, 'E' if z < 3 else 'w' if q < .8 else 'N')
    M['ombre_%d' % i] = v

for i, (u0, u1) in enumerate(((-18, -5), (-18, 8), (-18, 18), (1, 18)), 1):  # la lame passe : le croissant s'ouvre de bout en bout, puis sa queue s'efface
    v = Vox(1, 37, 11)
    for y in range(37):
        u = y - 18
        if not u0 <= u <= u1: continue
        k = 1 - (u / 18.4) ** 2
        for z in range(11):
            out, deep = 9.4 - 9.0 * k, 9.4 - 9.0 * k + 5.2 * k ** 1.3
            if out - .5 <= z <= deep: v.put(0, y, z, 'X' if z - out < 1.0 else 'R' if z - out < 3.0 else 'r')
    M['coupe_%d' % i] = v

v = Vox(3, 3, 11)  # une heure du cadran : un fuseau de laiton, son coeur rose
v.box(1, 1, 0, 1, 1, 10, 'Q'); v.box(0, 1, 2, 2, 1, 8, 'c'); v.box(1, 0, 2, 1, 2, 8, 'c'); v.box(0, 0, 4, 2, 2, 6, 'H')
M['heure'] = v

v = Vox(9, 9, 16)  # ame : une flamme claire, deux yeux, une meche qui s'enroule
for z in range(16):
    k = 15 - z
    r = 3.9 * math.sqrt(max(0, 1 - ((z - 10.4) / 5.2) ** 2)) if z >= 9 else 3.7 * ((z + 1.0) / 10) ** 1.25
    cy, cx = 4 + 1.5 * math.sin((9 - z) * .55) * max(0, 9 - z) / 9, 4 - .12 * max(0, 9 - z)
    for x in range(9):
        for y in range(9):
            d = math.hypot(x - cx, y - cy)
            if d <= r + .1: v.put(x, y, z, 'C' if d < r - 1.4 or (z > 6 and x > 5) else 'T' if z > 3 else 't')
for y in (2, 3, 5, 6):
    for x in range(5, 9):
        for z in (10, 11):
            if (x, y, z) in v.d and (x + 1, y, z) not in v.d: v.put(x, y, z, 'u' if (z == 10 and y in (3, 5)) else 'K')
M['ame_vive'] = v

# --- Colosse : tout est taille dans le meme granit, fendu de braise ---------------------------------------
STONE = '[]{}/'


def grit(x, y, z, seed=0):
    """bruit fixe 0..1, par paquets de deux cases : la pierre a du grain sans fourmiller"""
    n = lambda a, b, c: (math.sin(a * 12.9898 + b * 78.233 + c * 37.719 + seed * 4.13) * 43758.5453) % 1
    return .6 * n(x // 2, y // 2, z // 2) + .4 * n(x, y, z)


def granite(v, seed=0, moss=0.0, rough=.13):
    """peint en pierre tout ce qui est 'L' : clair sur les aretes du haut, sombre sous les surplombs"""
    d = dict(v.d)
    for (x, y, z), c in d.items():
        if c != 'L':
            continue
        q = grit(x, y, z, seed)
        tone = 2 + ((x, y, z - 1) not in d) - ((x, y, z + 1) not in d) + (q > .92 - rough) - (q < .06 + rough)
        v.d[x, y, z] = STONE[max(0, min(4, tone))]
        if (x, y, z - 1) not in d and grit(x // 2, y // 2, 0, seed + 9) < moss:
            v.d[x, y, z] = ';'
            if (x, y, z + 1) in d and d[x, y, z + 1] == 'L' and q > .5:
                v.d[x, y, z + 1] = ','
    return v


def swollen(v, keep):
    """epaissit d'une case, a plat, ce que keep(x, z) designe"""
    for (x, y, z) in list(v.d):
        if keep(x, z):
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x + dx, y + dy, z) not in v.d:
                    v.put(x + dx, y + dy, z, 'L')
    return v


# Keystone : une clef de voute au bout d'un manche
v = Vox(5, 7, 14)
for z in range(5):
    half, thick = 3 if z < 3 else 2, 2 if z < 4 else 1
    v.box(2 - thick, 3 - half, z, 2 + thick, 3 + half, z, 'L')
for x in (0, 4):
    v.put(x, 0, 0, None); v.put(x, 6, 0, None)
    v.box(x, 3, 1, x, 3, 3, '@'); v.put(x, 3, 2, '^')
v.box(1, 2, 5, 3, 4, 5, 'D')
for z in range(6, 13): v.put(2, 3, z, '54'[z % 2])
v.put(2, 3, 13, 'D')
for x, y in ((1, 3), (3, 3), (2, 2), (2, 4)): v.put(x, y, 12, 'D')
M['clef'] = granite(v, 1, .1)

v = Vox(9, 13, 25)
for z in range(10):
    half, thick = (6, 6, 6, 5, 5, 5, 5, 4, 4, 4)[z], (3, 4, 4, 4, 4, 4, 4, 3, 3, 3)[z]
    v.box(4 - thick, 6 - half, z, 4 + thick, 6 + half, z, 'L')
    for x in (4 - thick, 4 + thick):
        for y in (6 - half, 6 + half): v.put(x, y, z, None)
for x, y, z in ((8, 1, 1), (8, 11, 2), (0, 11, 1), (8, 11, 1), (0, 1, 3), (8, 2, 6)): v.put(x, y, z, None)  # eclats
for way in (0, 1):  # la rainure de braise, creusee d'une case, et deux entailles
    for y, z in [(6, q) for q in range(1, 9)] + [(5, 3), (7, 3), (4, 2), (8, 2)]:
        out = max(x if way else -x for (x, b, c) in v.d if (b, c) == (y, z))
        v.put(out if way else -out, y, z, None)
        v.put(out - 1 if way else 1 - out, y, z, '^' if (y, z) in ((6, 3), (6, 4), (6, 5)) else '@' if y == 6 else '$')
v.box(2, 4, 10, 6, 8, 11, 'D'); v.box(3, 5, 12, 5, 7, 12, 'c'); v.box(6, 4, 10, 6, 8, 10, 'c')
for z in range(13, 23):
    for x in range(3, 6):
        for y in range(5, 8):
            if (x, y) not in ((3, 5), (5, 7), (3, 7), (5, 5)): v.put(x, y, z, '4' if (z + x + y) % 3 == 0 else '5')
v.box(2, 4, 22, 6, 8, 23, 'L'); v.box(3, 5, 24, 5, 7, 24, 'L'); v.box(3, 5, 22, 5, 7, 22, 'D')
M['clef_fp'] = granite(v, 2, .1)


def menhir(X, edge, rune, grip, seed):
    """une pierre levee : edge[z] = (premiere, derniere case en largeur), rune = cases creusees de braise"""
    v = Vox(X, max(b for _, b in edge) + 1, len(edge))
    for z, (a, b) in enumerate(edge):
        v.box(2, a, z, X - 1, b, z, 'L')
        for y in (a, b): v.put(X - 1, y, z, None); v.put(2, y, z, None)
    for y in range(v.s[1]):
        if (X - 1, y, 0) in v.d: v.put(X - 1, y, 0, None)
    for y, z in rune:
        v.put(X - 1, y, z, None); v.put(X - 2, y, z, '@')
    for y, z in grip: v.box(0, y, z, 1, y, z, '5'); v.put(1, y, z, None)
    v.box(1, grip[0][0], grip[0][1], 1, grip[0][0], grip[0][1], '4'); v.box(1, grip[-1][0], grip[-1][1], 1, grip[-1][0], grip[-1][1], '4')
    return granite(v, seed, .22)


M['menhir'] = menhir(6, [(3, 5), (2, 6), (1, 6), (1, 7), (1, 8), (0, 8), (0, 8), (0, 8), (0, 8), (0, 8), (0, 8), (1, 8), (1, 8), (1, 7), (2, 7)],
                     [(4, z) for z in range(5, 12)] + [(3, 6), (5, 6), (2, 5), (6, 5), (3, 10), (5, 10)], [(4, z) for z in range(5, 10)], 3)
big = [(7, 11), (6, 13), (5, 14), (4, 14), (3, 15), (3, 15), (2, 16), (2, 16), (1, 17), (1, 17), (1, 17), (0, 17), (0, 18), (0, 18), (0, 18), (0, 18), (0, 18), (0, 18), (1, 18), (1, 18),
       (1, 18), (1, 17), (1, 17), (2, 17), (2, 17), (2, 16), (3, 15)]
M['menhir_fp'] = menhir(6, big, [(9, z) for z in range(7, 22)] + [(9 + s * k, 11 - k) for s in (-1, 1) for k in range(1, 5)] + [(9 + s * k, 17 + k) for s in (-1, 1) for k in range(1, 4)]
                        + [(5, 14), (13, 14)], [(9, z) for z in range(9, 18)], 4)

# le visage d'idole : front plat, arcade lourde, long nez, orbites profondes ou couve une braise
v = Vox(11, 9, 12)
for z in range(12):
    side = 1 if z in (0, 11) else 0
    v.box(1 + (z == 0), 1 - (0 if z else 0) + side, z, 7 - (z == 0), 7 - side, z, 'L')
v.box(8, 1, 2, 8, 7, 3, 'L'); v.box(9, 1, 3, 9, 7, 4, 'L')                  # arcade
v.box(8, 1, 4, 8, 7, 10, 'L')                                              # joues
for y in (2, 3, 5, 6):                                                      # orbites
    v.put(9, y, 4, 'L'); v.put(8, y, 5, None); v.put(7, y, 5, '^' if y in (3, 5) else '@')
v.box(9, 4, 4, 9, 4, 8, 'L'); v.box(9, 3, 7, 9, 5, 8, 'L'); v.box(10, 4, 6, 10, 4, 8, 'L')  # nez
v.box(9, 2, 10, 9, 6, 10, 'L'); v.box(8, 2, 9, 8, 6, 9, '['); v.box(8, 2, 11, 9, 6, 11, 'L')  # levres serrees, menton
for y in (0, 8): v.box(3, y, 3, 5, y, 8, 'L'); v.put(4, y, 5, '[')           # longues oreilles
v.put(8, 1, 10, None); v.put(8, 7, 10, None)
for (x, y, z) in list(v.d):
    if v.d[x, y, z] == 'L':
        lone = (x + 1, y, z) not in v.d
        if z == 3 and x >= 8: v.d[x, y, z] = '/'
        elif z == 4 and x == 9: v.d[x, y, z] = '}' if y in (0, 8) else '{'
        elif y == 4 and x >= 9 and 4 <= z <= 8: v.d[x, y, z] = '/' if x == 10 or z < 6 else '}'
        elif x == 8 and lone and 6 <= z <= 8: v.d[x, y, z] = ']'
M['idole'] = granite(v, 5, .2, .04)


def basalt(short):
    """cuirasse : des dalles posees l'une sur l'autre, une braise au plexus, de la mousse aux epaules"""
    o = 1
    v = game(1454 if short else 37, o)
    mid = (v.s[1] - 1) // 2
    low, waist = max(z for *_, z in v.d), o + (5 if short else 6)
    front = {}
    for (x, y, z) in v.d: front[y, z] = max(x, front.get((y, z), -1))
    for (x, y, z) in list(v.d):
        side = abs(y - mid)
        if waist <= z < waist + 1: v.d[x, y, z] = '['                       # joint entre les dalles
        elif z < waist and side == 5: v.d[x, y, z] = '['
        elif z < waist and x == front[y, z] and side == 0 and z > o + 1: v.d[x, y, z] = '['
    tops = {}
    for (x, y, z) in v.d: tops[x, y] = min(z, tops.get((x, y), 99))
    for way in (-1, 1):                                                     # blocs dresses sur les epaules
        for x, side, h in ((3, 6, 1), (4, 6, 1), (4, 7, 1), (5, 7, 1), (5, 6, 1), (6, 7, 1)):
            y = mid + way * side
            if (x, y) in tops:
                for i in range(1, h + 1): v.put(x, y, tops[x, y] - i, 'L')
    for y, z, c in ((0, 3, '^'), (0, 2, '@'), (0, 4, '@'), (-1, 3, '@'), (1, 3, '@'), (-2, 2, '$'), (2, 4, '$'), (-3, 1, '$'), (3, 5, '$')):
        if (mid + y, o + z) in front and o + z < waist: v.put(front[mid + y, o + z], mid + y, o + z, c)
    return granite(v, 6, .16)


M['basalte'], M['basalte_court'] = basalt(False), basalt(True)

for part, index in (('pierre_brasD', 132), ('pierre_brasG', 136), ('pierre_brasDplie', 134), ('pierre_brasGplie', 138)):  # des poings comme des blocs
    v = game(index, 1)
    if 'plie' in part:
        far = max(x for x, *_ in v.d)
        swollen(v, lambda x, z: x >= far - 1)
        for (x, y, z) in list(v.d):
            if x == far - 2: v.d[x, y, z] = '['
    else:
        low = max(z for *_, z in v.d)
        swollen(v, lambda x, z: z >= low - 3)
        for (x, y, z) in list(v.d):
            if z == low - 4: v.d[x, y, z] = '[' if (x + y) % 3 else '$'
    M[part] = granite(v, index, .12)
v = game(637)
for (x, y, z) in list(v.d):
    crack = abs(((y * 1.3 + 2.2 * math.sin(z * .7)) % 9) - 4) < .55
    v.d[x, y, z] = '@' if crack and z % 9 < 5 else '[' if crack or z in (21, 22) else 'L'
M['pierre_fp'] = granite(v, 8)
for part, index in (('pierre_jambeD', 148), ('pierre_jambeG', 150), ('pierre_courteD', 1463), ('pierre_courteG', 1464)):
    v = game(index, 1)
    low = max(z for *_, z in v.d)
    for (x, y, z) in list(v.d):
        if z == low - 2: v.d[x, y, z] = '['
    swollen(v, lambda x, z: z >= low - 1)
    M[part] = granite(v, index)

for i, r in enumerate((2.6, 2.1, 1.6), 1):  # debris : des blocs casses, une face encore chaude
    n = int(2 * r) + 1
    v = Vox(n, n, n)
    for x in range(n):
        for y in range(n):
            for z in range(n):
                p = [q - (n - 1) / 2 for q in (x, y, z)]
                if max(abs(p[0]) + .5 * abs(p[1]), abs(p[1]) + .5 * abs(p[2]), abs(p[2]) + .5 * abs(p[0])) <= r + .5 * (grit(x, y, z, i) - .5): v.put(x, y, z, 'L')
    top = max(x for x, *_ in v.d)
    for (x, y, z) in list(v.d):
        if x == top and grit(0, y, z, i) > .74: v.d[x, y, z] = '$'
    M['bloc_%d' % i] = granite(v, 20 + i)
v = Vox(3, 2, 2)
v.box(0, 0, 0, 1, 1, 0, '}'); v.put(2, 0, 0, '/'); v.put(0, 0, 1, ']'); v.put(1, 0, 1, '{')
M['ecaille'] = v
for i, hole in enumerate((.1, .4, .7), 1):  # poussiere : elle gonfle, puis se troue
    v = Vox(11, 11, 9)
    for x in range(11):
        for y in range(11):
            for z in range(9):
                q = math.hypot((x - 5) / 5.2, (y - 5) / 5.2, (z - 4) / 4.3) + .17 * math.sin(x * 1.7 + z * 1.1) * math.cos(y * 1.9 - z)
                if q <= .95 and grain.random() > hole * (.5 + q * .6): v.put(x, y, z, '/' if z < 3 else '}' if q < .75 or z < 6 else '{')
    M['poussiere_%d' % i] = v
wave('onde_poussiere', 32, (7, 5, 3), '/}', 10, .8)

R = 28  # le sol fendu : sept failles qui partent du centre et se divisent, la braise au fond pres du coeur
v = Vox(2 * R + 1, 2 * R + 1, 1)
paths = []
for k in range(7):
    a, x, y, long = 2 * math.pi * k / 7 + .35 * math.sin(k * 5.1), R, R, 20 + 8 * grit(k, 0, 0, 31)
    for step in range(int(long)):
        a += 1.1 * (grit(k, step, 3, 32) - .5)
        x, y = x + math.cos(a), y + math.sin(a)
        paths.append((x, y, step / long, 1.7 * (1 - step / long) + .35))
        if step == 10:
            b, u, w = a + (.8 if (k + step) % 2 else -.8), x, y
            for q in range(int((long - step) * .6)):
                b += .9 * (grit(k, q, step, 33) - .5)
                u, w = u + math.cos(b), w + math.sin(b)
                paths.append((u, w, .5 + q / long, .5))
for x, y, far, wide in paths:
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            if math.hypot(dx, dy) <= wide: v.put(round(x) + dx, round(y) + dy, 0, '[')
for x, y, far, wide in paths:
    if far < .62: v.put(round(x), round(y), 0, '^' if far < .14 else '@' if far < .34 else '$')
M['faille'] = v

# l'ordre fait foi : il doit suivre l'enum ModModel de mod_classes.cpp

# --- le Gunslinger en mousquetaire : grand feutre a plume, manteau de drap ----------------------------------
def musketeer_hat():
    """x devant, y vers le bas, z la largeur (milieu 7), dans le repere du chapeau a plume du jeu (11 x 11 x 15).
    un large bord releve d'un cote, une calotte ronde, un ruban a boucle de cuivre et une longue plume blanche couchee vers l'arriere"""
    pad = 3
    v = Vox(11 + 2 * pad, 11 + 2 * pad, 15 + 2 * pad)
    def put(x, y, z, c): v.put(x + pad, y + pad, z + pad, c)
    def tilt(x): return 8.6 - .42 * (x - 3.5)                          # le devant se releve, comme le modele du jeu
    def brim(x, z):
        side = z - 7
        lift = .19 * max(0, side - 3.2) ** 2 + .05 * max(0, -side - 4.5) ** 2 + .10 * max(0, x - 8.2) ** 2    # releve cote plume et devant
        return tilt(x) - lift
    for x in range(-3, 14):
        for z in range(-3, 18):
            r = ((x - 4.7) / 7.0) ** 2 + ((z - 7) / 8.3) ** 2
            if r <= 1 and ((x - 5) / 2.9) ** 2 + ((z - 7) / 2.9) ** 2 > 1:
                y = int(round(brim(x, z)))
                put(x, y, z, '(' if r > .80 else '!' if (x + z) % 5 == 0 else '%')     # le bord prend un galon de cuir clair
                near = [int(round(brim(x + a, z + b))) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if ((x + a - 4.7) / 7.0) ** 2 + ((z + b - 7) / 8.3) ** 2 <= 1]
                for q in range(min(near + [y]) + 1, y): put(x, q, z, '%')              # pas de trou entre deux marches
    for x in range(0, 11):
        for z in range(3, 12):
            for h in range(0, 6):                                      # calotte : h etages au-dessus du bord, un ruban bleu a son pied
                wide = (3.6, 3.6, 3.6, 3.4, 3.1, 2.2)[h]
                r = ((x - 5) / wide) ** 2 + ((z - 7) / wide) ** 2
                if r > 1: continue
                y = int(round(tilt(x))) - h
                put(x, y, z, ("'" if (x + z) % 3 else '`') if h in (1, 2) else '(' if h == 5 and r > .5 else '!' if h >= 4 else '%')
    for x in (8, 9):                                                    # la boucle de cuivre, devant
        y = int(round(tilt(x)))
        for z, c in ((6, ')'), (7, '2'), (8, ')')):
            for h in (1, 2):
                if (x + 1 + pad, y - h + pad, z + pad) not in v.d and (x + pad, y - h + pad, z + pad) in v.d: put(x, y - h, z, c)
    # la plume : elle part du ruban, passe au-dessus de la calotte et retombe loin dans le dos ; mince, le bord en dents de scie
    path = [(8.4, 4.6, 10.4), (7.6, 3.0, 10.9), (6.4, 1.8, 11.2), (5.0, 1.0, 11.2), (3.4, .7, 11.0), (1.8, 1.0, 10.8), (.4, 1.8, 10.5), (-.8, 3.0, 10.2), (-1.7, 4.4, 9.9), (-2.2, 5.8, 9.6), (-2.3, 7.0, 9.3)]
    spots = []
    for (a, b) in zip(path, path[1:]):
        for i in range(4): spots.append(tuple(a[k] + (b[k] - a[k]) * i / 4 for k in range(3)))
    n = len(spots)
    for i, (x, y, z) in enumerate(spots):
        t = i / n
        wide = .4 + 1.9 * math.sin(math.pi * min(1, t * .92 + .1)) ** .8 - (.5 if i % 3 == 2 else 0)
        for a in range(-2, 3):
            if abs(a) > wide: continue
            c = 'm' if a == 0 and t < .8 else 'l' if a > 0 or i % 3 == 2 else 'W' if t > .75 else 'L'
            q = (int(round(x)) + pad, int(round(y + .35 * abs(a))) + pad, int(round(z)) + a + pad)
            if v.d.get(q, 'l') in 'ml': v.put(*q, c)
    return v


def musketeer_coat(short):
    """manteau de drap bleu : col et jabot clairs, boutons de cuivre, baudrier de cuir, basques ouvertes devant"""
    o = 2
    v = game(1451 if short else 35, o)
    mid, low, base = (v.s[1] - 1) // 2, max(z for *_, z in v.d), dict(v.d)
    front, tops = {}, {}
    for (x, y, z) in v.d: front[y, z] = max(x, front.get((y, z), -1)); tops[x, y] = min(z, tops.get((x, y), 99))
    belt = low - 2
    def fn(x, y, z, l):
        side, face = y - mid, x == front[y, z]
        if z == belt: return ')' if face and side == 0 else '&' if face and abs(side) == 1 else '%'
        if abs(side) >= 4:                                              # manches : parement clair en bas, galon en haut
            return "'" if l < .5 else '`'
        if face and z < belt:
            if z <= o + 1 and abs(side) <= 1: return 'L' if (side + z) % 2 == 0 else 'l'    # jabot
            if side == (z - o - 3): return '!'                          # baudrier, de l'epaule a la hanche
            if side in (-1, 1) and (z - o) % 2 == 1: return ')'         # deux rangs de boutons
            if side == 0: return '"'
        if z <= o and abs(side) <= 2: return 'l'                        # col
        return '"' if l < .35 or z > belt and side == 0 else "'" if l < .8 else '`'
    paint(v, fn)
    row = {(x, y) for (x, y, z) in base if z == belt + 1}
    xs = sorted(x for x, _ in row)
    for (x, y) in row:                                                  # basques : elles couvrent les hanches, ouvertes devant
        side = y - mid
        if x == front.get((y, belt + 1)) and abs(side) <= 1: continue
        for z in range(belt + 1, low + 3):
            c = '`' if z == low + 2 else '"' if abs(side) % 2 == 0 else "'"
            v.put(x, y, z, c)
    for (x, y, z) in base:                                              # epaulettes de cuivre
        side = abs(y - mid)
        if side in (4, 5) and z == tops[x, y]: v.d[x, y, z] = ')' if side == 5 else '('
    return v


M['mousquetaire'] = musketeer_hat()
M['manteau_drap'], M['manteau_drap_court'] = musketeer_coat(False), musketeer_coat(True)

# --- le Hexeater : une capuche qui a des dents, une robe qui a une gueule, et le sort lui-meme : une gueule volante -------
def hex_hood():
    v = night_hood()
    v.d = {q: {'+': 'β', '-': 'γ', '*': 'γ', '#': 'α', '8': 'μ'}.get(c, c) for q, c in v.d.items()}
    def put(x, y, z, c): v.put(x + 3, y + 3, z + 3, c)
    for z in (3, 5): put(9, 6, z, 'μ'); put(10, 6, z, 'λ')
    for z, long in ((2, 1), (3, 2), (5, 2), (6, 1)):                   # crocs du haut
        for y in range(long): put(11, 4 + (z in (2, 6)) + y - (long == 2), z, 'W' if y == 0 else 'O')
    for z in (1, 2, 4, 6, 7): put(11, 8 if z in (2, 4, 6) else 7, z, 'O' if z % 2 else 'W')   # crocs du bas
    for z in (2, 3, 4, 5, 6): put(10, 9, z, 'ω')
    return v


def hex_robe(short):
    """une robe en loques ; du col a la ceinture, une gueule verticale entr'ouverte"""
    o = 2
    v = game(1451 if short else 35, o)
    mid, low, base = (v.s[1] - 1) // 2, max(z for *_, z in v.d), dict(v.d)
    front = {}
    for (x, y, z) in v.d: front[y, z] = max(x, front.get((y, z), -1))
    belt = low - 2
    def fn(x, y, z, l):
        side, face = y - mid, x == front[y, z]
        if z == belt: return 'λ' if face and side == 0 else 'ω'
        if face and z < belt and z > o:
            if side == 0: return 'ω'
            if abs(side) == 1: return 'W' if (z + (side > 0)) % 2 else 'ω'
            if abs(side) == 2: return 'γ'
        return 'α' if l < .35 or (y + z) % 5 == 0 else 'β' if l < .8 else 'γ'
    paint(v, fn)
    for (x, y) in {(x, y) for (x, y, z) in base if z == belt + 1}:      # le bas pend, dechire
        side = y - mid
        if x == front.get((y, belt + 1)) and side == 0: continue
        for z in range(belt + 1, low + 2 + (x * 3 + y * 5) % 3):
            v.put(x, y, z, 'γ' if z == belt + 1 else 'α' if (x + y) % 2 else 'β')
    return v


def maw(r, gape, eyes, horns=False):
    """une gueule volante, tournee vers les x : z = 0 en haut"""
    n = 2 * int(r + 5) + 1
    v, c = Vox(n + 4, n, n), n // 2
    for x in range(n):
        for y in range(n):
            for z in range(n):
                dx, dy, dz = x - c, y - c, z - c
                q = math.hypot(dx, dy, dz)
                if q > r: continue
                inside = dx > -r * .35 and abs(dz - .3) < (dx + r * .35) * gape
                if inside: continue
                lip = dx > -r * .35 and abs(dz - .3) < (dx + r * .35) * gape + 1.3
                v.put(x + 4, y, z, 'ω' if lip and q < r - .9 else 'λ' if lip else 'α' if dz > r * .45 else 'γ' if dz < -r * .5 or (x * 3 + y * 5 + z * 7) % 6 == 0 else 'β')
    if gape:
        for a in range(-75, 76, max(14, int(150 / (r * .95)))):         # les crocs, en arc le long des levres
            x, y = c + (r - .6) * math.cos(math.radians(a)), c + (r - .6) * math.sin(math.radians(a))
            h = (x - c + r * .35) * gape
            for k in range(max(1, int(round(h * .52)))):
                for sign in (-1, 1): v.put(round(x) + 4, round(y), round(c + .3 + sign * (h - k)), 'W' if k == 0 else 'O')
        v.box(c + 1, c, c, c + 3, c, c, 'μ')                            # une braise au fond de la gorge
    for (ey, ez) in eyes:
        y, z = c + ey, c + ez
        x = max((q[0] for q in v.d if q[1] == y and q[2] == z), default=None)
        if x is not None: v.put(x, y, z, 'μ'); v.put(x - 1, y, z, 'λ')
    if horns:
        for side in (-1, 1):
            for k in range(4): v.put(c + 3 - k, c + side * (int(r) - 1 + (k > 1)), c - int(r) + 1 - k, 'o' if k < 2 else 'O')
    for y, z, long in ((0, 0, 5), (2, 1, 3), (-2, -1, 3), (1, -2, 2), (-1, 2, 2)):   # des lambeaux derriere
        for k in range(long): v.put(4 + c - int(r) - k, c + y, c + z, 'λ' if k < long - 1 else 'ω')
    return v


for i, (r, gape, eyes, horns) in enumerate(((3.4, .62, ((-1, -2), (1, -2)), False), (4.4, .66, ((-2, -3), (0, -4), (2, -3)), False), (5.6, .62, ((-3, -4), (3, -4), (-1, -5), (1, -5)), True)), 1):
    M['gueule_%d' % i], M['gueule_%d_close' % i] = maw(r, gape, eyes, horns), maw(r, .16, eyes, horns)


def jaw(upper):  # une demi-machoire, ouverte vers le bas ou vers le haut ; les deux se referment sur la proie
    v = Vox(21, 21, 9)
    for x in range(21):
        for y in range(21):
            q, a = math.hypot(x - 10, y - 10), math.degrees(math.atan2(y - 10, x - 10))
            if 7.2 <= q <= 9.6: v.box(x, y, 0, x, y, 2, 'ω' if q < 8.4 else 'γ' if (x + y) % 3 else 'β')
    for i in range(16):
        a = i * math.pi / 8 + (0 if upper else math.pi / 16)
        x, y = 10 + 8.3 * math.cos(a), 10 + 8.3 * math.sin(a)
        long = 5 if i % 2 == 0 else 3
        for k in range(long): v.put(round(x), round(y), 3 + k, 'W' if k < long - 1 else 'O')
        if long == 5:
            for b in (-.09, .09): v.put(round(10 + 8.3 * math.cos(a + b)), round(10 + 8.3 * math.sin(a + b)), 3, 'O')
    if not upper: v.d = {(x, y, 8 - z): c for (x, y, z), c in v.d.items()}
    return v


M['croc_haut'], M['croc_bas'] = jaw(True), jaw(False)
wave('onde_hex', 32, (6, 4, 2), 'μλω', 8, .8)
v = Vox(3, 2, 2); v.box(0, 0, 0, 2, 1, 1, 'λ'); v.put(2, 0, 0, 'μ'); v.put(0, 1, 1, 'ω')
M['eclat_hex'] = v
M['hex_capuche'] = hex_hood()
M['hex_robe'], M['hex_robe_courte'] = hex_robe(False), hex_robe(True)

# --- effets ramenes au dessin de Barony : une forme, deux ou trois tons, aucun motif perdu a l'ecran --------------------
def disc(r, thick, pick):
    v = Vox(thick, 2 * r + 1, 2 * r + 1)
    for y in range(2 * r + 1):
        for z in range(2 * r + 1):
            q = math.hypot(y - r, z - r)
            if q <= r + .4:
                c = pick(y - r, z - r, q)
                if c: v.put(c[1], y, z, c[0])
    return v


M['mana_rune'] = disc(11, 1, lambda y, z, q: ('>' if q > 9.6 else 'X' if abs(y) + abs(z) < 2 else 'A' if math.sqrt(abs(y)) + math.sqrt(abs(z)) <= 2.75 else None, 0) if q > 9.6 or math.sqrt(abs(y)) + math.sqrt(abs(z)) <= 2.75 else None)


def hole(y, z, q):
    arm = (math.atan2(z, y) / math.pi + q * .13) % 1                  # deux bras larges, un coeur noir
    return ('K', 0) if q < 4 else ('A' if arm < .5 else 'M', 3) if q > 11.4 else ('M' if arm < .42 else 'E', 1 if q < 7.5 else 2)


M['trou_ver'] = disc(13, 4, hole)
old = M['cadran']                                                    # le cadran du Chronomancien : un anneau, douze heures dont quatre longues, un moyeu
RIM, MARK = collections.Counter(old.d.values()).most_common(1)[0][0], max(set(old.d.values()), key=lambda c: min(COLORS[c]))
v, R = Vox(*old.s), (old.s[0] - 1) / 2
for x in range(old.s[0]):
    for y in range(old.s[1]):
        q, a = math.hypot(x - R, y - R), math.atan2(y - R, x - R)
        hour = abs((a * 6 / math.pi + .5) % 1 - .5) * math.pi / 6 * q
        long = abs((a * 2 / math.pi + .5) % 1 - .5) * math.pi / 2 * q
        c = RIM if R - 1.9 <= q <= R + .3 else MARK if (long <= .9 and R - 7 <= q <= R - 3) or (hour <= .5 and R - 4.6 <= q <= R - 3) else RIM if q <= 1.5 else None
        if c: v.put(x, y, 0, c)
M['cadran'] = v
R = 32
v = Vox(2 * R + 1, 2 * R + 1, 1)                                     # sceau du Jugement : un cercle, une croix pattee, quatre points
for x in range(2 * R + 1):
    for y in range(2 * R + 1):
        dx, dy = x - R, y - R
        q, far, near = math.hypot(dx, dy), max(abs(dx), abs(dy)), min(abs(dx), abs(dy))
        c = 'Y' if R - 2.4 <= q <= R + .4 else 'W' if far <= 17 and near <= 1.6 + max(0, far - 5) * .28 else 'G' if math.hypot(abs(dx) - 15, abs(dy) - 15) <= 2.3 else None
        if c: v.put(x, y, 0, c)
M['sceau_sol'] = v

def musketeer_boot(index):
    """botte a chaudron du Gunslinger : pantalon de drap bleu, revers de cuir evase, bride et boucle de cuivre"""
    v = game(index, 1)
    low, toe = max(z for *_, z in v.d), max(x for x, *_ in v.d)
    tall_ = low > 7
    cuff = 4 if tall_ else 3
    def fn(x, y, z, l):
        if z < cuff: return '"' if l < .3 else "'" if l < .75 else '`'
        if z == low: return '&'                                  # semelle
        if z == cuff + 1 and tall_: return '%' if l < .6 else '!'
        return '&' if l < .25 else '%' if l < .7 else '!'
    paint(v, fn)
    for x, y in {(x, y) for (x, y, z) in v.d if z == cuff}:      # le revers depasse d'une case tout autour
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy, cuff) not in v.d: v.put(x + dx, y + dy, cuff, '(' if dx == 1 else '!')
    step = low - 2                                               # la bride, au cou-de-pied
    for (x, y, z) in list(v.d):
        if z == step: v.d[x, y, z] = '&'
    ahead = [k for k in v.d if k[2] == step]
    if ahead:
        x = max(k[0] for k in ahead); row = sorted(k[1] for k in ahead if k[0] == x)
        v.d[x, row[len(row) // 2], step] = ')'
    return v


def basalt_greave(index, seed):
    """jambiere du Colosse : deux blocs de basalte empiles, genouillere en saillie, joint de braise"""
    v = game(index, 1)
    low = max(z for *_, z in v.d)
    knee, seam = (3, 5) if low > 7 else (2, 3)
    swollen(v, lambda x, z: z == knee or z >= low - 1)
    for (x, y, z) in list(v.d):
        if z == seam: v.d[x, y, z] = '['
    for z, c in ((knee, '@'), (seam, '$')):
        x = max(k[0] for k in v.d if k[2] == z)
        row = sorted(k[1] for k in v.d if k[2] == z and k[0] == x)
        v.d[x, row[len(row) // 2], z] = c
    return granite(v, seed, .16)


def pair_of(one, gap=1):
    """au sol : les deux jambes du modele, cote a cote"""
    a, b = M[one + '_D'], M[one + '_G']
    v = Vox(a.s[0], a.s[1] + b.s[1] - 2 + gap, a.s[2])
    for (x, y, z), c in a.d.items(): v.put(x, y, z, c)
    for (x, y, z), c in b.d.items(): v.put(x, y + a.s[1] - 2 + gap, z, c)
    return cropped(v)


for part, tall_, short_ in (('D', 148, 1463), ('G', 150, 1464)):
    M['mousq_bottes_' + part], M['mousq_courtes_' + part] = musketeer_boot(tall_), musketeer_boot(short_)
    M['basalte_bottes_' + part], M['basalte_courtes_' + part] = basalt_greave(tall_, tall_), basalt_greave(short_, short_)
M['mousq_bottes'], M['basalte_bottes'] = pair_of('mousq_bottes'), pair_of('basalte_bottes')

ORDER = ['jugement_onde', 'jugement_poing', 'aureole', 'croix', 'ame', 'volute']
for who in ('gardien', 'veilleur'):
    ORDER += [who + s for s in ('_tete', '_torse', '_brasD', '_brasDplie', '_brasG', '_brasGplie', '_jambe')]
RELICS = ['bandes', 'bandes_brasD', 'bandes_brasG', 'bandes_brasDplie', 'bandes_brasGplie', 'bandes_fp',
          'poings_brasD', 'poings_brasG', 'poings_brasDplie', 'poings_brasGplie', 'poings_fp',
          'tenue', 'tenue_courte', 'arc', 'arc_fp', 'capuche', 'linceul', 'sceau', 'egide',
          'jambieres', 'jambieres_D', 'jambieres_G', 'jambieres_courtes_D', 'jambieres_courtes_G', 'diademe']
ORDER += RELICS + ['fleche_mana', 'mana_eclat', 'mana_brise', 'mana_rune', 'fleche_mana_fp']
ORDER += ['fusil', 'fusil_fp', 'balle', 'balle_feu', 'etincelle', 'eclair']
ORDER += ['dague', 'dague_fp', 'entaille', 'goutte', 'fumee']
ORDER += ['fusil_fp_vide', 'chargeur', 'douille', 'plasma', 'bombe_givre', 'glace', 'rayon']
ORDER += ['baton', 'baton_fp', 'manteau', 'cadran', 'aiguille', 'sable']
# Gambanteinn et son Maelstrom : dessines par gambanteinn.py, ajoutes a la fin de models.txt
ORDER += ['nuit_capuche', 'nuit_plastron', 'nuit_plastron_court', 'nuit_gants', 'nuit_brasD', 'nuit_brasG', 'nuit_brasDplie', 'nuit_brasGplie', 'nuit_fp',
          'nuit_bottes', 'nuit_D', 'nuit_G', 'nuit_courtes_D', 'nuit_courtes_G', 'nuit_cape']
ORDER += ['trou_ver', 'pilier', 'etoile_filante', 'fendoir', 'laser', 'laser_onde', 'etoile_bleue', 'etoile_violette', 'etoile_rouge', 'trace']
ORDER += ['onde_or_1', 'onde_or_2', 'onde_or_3', 'onde_givre_1', 'onde_givre_2', 'onde_givre_3', 'onde_ombre_1', 'onde_ombre_2', 'onde_ombre_3', 'onde_feu_1', 'onde_feu_2', 'onde_plasma_1', 'onde_plasma_2',
          'sceau_sol', 'poing_leve', 'fil_mana', 'fil_feu', 'gaine_mana', 'gaine_feu', 'trait_plasma', 'cristal_1', 'cristal_2', 'flocon',
          'ombre_1', 'ombre_2', 'ombre_3', 'coupe_1', 'coupe_2', 'coupe_3', 'coupe_4', 'heure', 'ame_vive']
ORDER += ['clef', 'clef_fp', 'menhir', 'menhir_fp', 'idole', 'basalte', 'basalte_court', 'pierre_brasD', 'pierre_brasG', 'pierre_brasDplie', 'pierre_brasGplie', 'pierre_fp',
          'pierre_jambeD', 'pierre_jambeG', 'pierre_courteD', 'pierre_courteG', 'bloc_1', 'bloc_2', 'bloc_3', 'ecaille',
          'poussiere_1', 'poussiere_2', 'poussiere_3', 'onde_poussiere_1', 'onde_poussiere_2', 'onde_poussiere_3', 'faille']
ORDER += ['mousquetaire', 'manteau_drap', 'manteau_drap_court']
ORDER += ['hex_capuche', 'hex_robe', 'hex_robe_courte', 'gueule_1', 'gueule_1_close', 'gueule_2', 'gueule_2_close', 'gueule_3', 'gueule_3_close', 'croc_haut', 'croc_bas', 'onde_hex_1', 'onde_hex_2', 'onde_hex_3', 'eclat_hex']
ORDER += [who + s for who in ('mousq', 'basalte') for s in ('_bottes', '_bottes_D', '_bottes_G', '_courtes_D', '_courtes_G')]

# --- race Stone Golem : tete et torse de granit, main gauche du Colosse en miroir --------------------------
# la tete : un bloc a peine degrossi, arcade lourde, deux braises, une machoire large ; ni nez ni oreilles, a la difference du masque d'idole
v = Vox(10, 9, 10)
v.box(1, 1, 1, 7, 7, 8, "L"); v.box(2, 0, 3, 5, 8, 7, "L")     # bloc et tempes
v.box(2, 2, 0, 5, 6, 0, "L"); v.box(2, 3, 9, 7, 5, 9, "L")     # sommet bossele, menton
v.box(8, 1, 2, 8, 7, 3, "L")                                   # arcade
v.box(8, 1, 6, 8, 7, 8, "L")                                   # machoire
v.put(8, 1, 8, None); v.put(8, 7, 8, None); v.put(8, 7, 2, None); v.put(1, 1, 1, None); v.put(1, 7, 1, None); v.put(7, 1, 1, None)
for y in (2, 3, 5, 6): v.put(7, y, 4, "^" if y in (3, 5) else "@"); v.put(7, y, 5, "[")
v.box(8, 4, 4, 8, 4, 5, "L")
for y in (2, 3, 4, 5, 6): v.put(8, y, 7, "[")                  # bouche fermee
for x, y, z in ((3, 2, 0), (4, 3, 0), (6, 3, 1), (7, 2, 1), (8, 2, 2)): v.put(x, y, z, "[")   # une fente au front
M["golem_tete"] = granite(v, 11, .22, .06)

# le torse : celui de l'humain, epaissi aux epaules, une rune de braise fendue au coeur
v = game(106, 1); haut = min(z for *_, z in v.d)
swollen(v, lambda x, z: z <= haut + 4)
v = granite(v, 12, .2)
face = {}
for (x, y, z) in v.d: face[y, z] = max(x, face.get((y, z), -1))
mid = (v.s[1] - 1) // 2
for y, z, c in ((0, 2, "$"), (0, 3, "@"), (0, 4, "^"), (0, 5, "@"), (0, 6, "$"), (-1, 3, "$"), (1, 4, "@"), (2, 5, "$"), (-1, 5, "$")):
    if (mid + y, haut + z) in face: v.put(face[mid + y, haut + z], mid + y, haut + z, c)
M["golem_torse"] = v
main = M["pierre_fp"].flipped(); M["golem_main"] = main       # la main gauche, en miroir
ORDER += ['golem_tete', 'golem_torse', 'golem_main']
for n in ORDER:
    M[n].save(n)
# Cardsharp : ces modeles sont faits par cs_modeles.py et cs_maison.py ; l'ordre est celui de l'enumeration MODEL_CARD... de mod_classes.cpp
CARDS = ['cs_carte%d' % n for n in range(1, 53)] + ['cs_atout%d' % n for n in range(1, 6)] + ['cs_marque']
CARDS += ['cs_arc', 'cs_arc_fp', 'cs_chapeau', 'cs_gilet', 'cs_gilet_court', 'cs_gants', 'cs_brasD', 'cs_brasG', 'cs_brasDplie', 'cs_brasGplie', 'cs_fp', 'cs_cape', 'cs_paquet']
CARDS += ['cs_bout1', 'cs_bout2', 'cs_onde_noire', 'cs_onde_rouge', 'cs_signe1', 'cs_signe2', 'cs_signe3', 'cs_signe4']
CARDS += ['cs_soldat_%s_%s' % (c, pose) for c in 'shcd' for pose in ('repos', 'pas1', 'pas2', 'attaque', 'mort')]
CARDS += ['cs_battant_' + c for c in 'shcdb'] + ['cs_cadre', 'cs_vide1', 'cs_vide2', 'cs_vide3', 'cs_vide4', 'cs_buste', 'cs_tete_calme', 'cs_tete_rire', 'cs_tete_mal', 'cs_tete_or']
CARDS += ['cs_main_%s%s' % (pose, cote) for cote in ('', '_g') for pose in ('ouverte', 'poing', 'pointe', 'cartes')]
CARDS += ['cs_table1', 'cs_table2', 'cs_table3', 'cs_lame', 'cs_coeur', 'cs_rubis', 'cs_trefle', 'cs_de', 'cs_chateau', 'cs_roulette', 'cs_lampe', 'cs_socle', 'cs_jetons1', 'cs_jetons2', 'cs_jetons3', 'cs_coffre', 'cs_couvercle', 'cs_machine', 'cs_poteau', 'cs_corde', 'cs_tresor1', 'cs_tresor2', 'cs_lingots', 'cs_bague', 'cs_piece', 'cs_herse', 'cs_portail', 'cs_marchand_torse', 'cs_marchand_jambeD', 'cs_marchand_jambeG', 'cs_visiere', 'cs_amulette', 'en_corps', 'en_tete', 'en_ouroboros']
CARDS += ['cs_charge', 'cs_onde_charge', 'cs_etincelle']
CARDS += ['cs_eclat%d' % n for n in range(1, 11)] + ['cs_flamme1', 'cs_flamme2', 'cs_flamme3', 'cs_flamme4', 'cs_fumee1', 'cs_fumee2', 'cs_fumee3', 'cs_bouclier', 'cs_debris1', 'cs_debris2']  # cs_magie.py
CARDS += ['cs_j%s_%s' % (c, n) for c in 'sh' for n in ('tete', 'torse', 'brasD', 'brasG', 'brasDplie', 'brasGplie', 'fpD', 'fpG', 'jambeD', 'jambeG', 'courteD', 'courteG')]  # cs_joueur.py
CARDS += ['mousq_gants', 'mousq_brasD', 'mousq_brasG', 'mousq_brasDplie', 'mousq_brasGplie', 'mousq_fp']  # mousq_gants.py
CARDS += ['cs_zone']  # cs_zone.py
CARDS += ['temps_chapeau', 'temps_robe', 'temps_robe_courte', 'temps_gants', 'temps_brasD', 'temps_brasG', 'temps_brasDplie', 'temps_brasGplie', 'temps_fp', 'temps_bottes', 'temps_D', 'temps_G', 'temps_courtes_D', 'temps_courtes_G']  # chrono_tenue.py
CARDS += ['cs_meteore', 'cs_livre', 'cs_livre_fp']  # cs_meteore.py
CARDS += ['anneau_or']  # anneau_or.py
base = GAME
open(DST + '/models/models.txt', 'wb').write('\n'.join(base + ['models/mod/%s.vox' % n for n in ORDER + CARDS]).encode())
print('modeles d\'origine', len(base), '+', len(ORDER), 'du mod')


# --- rendu isometrique (apercu, icones, portraits) ---------------------------------------
def render(parts, cell=6, yaw=0.6, size=(160, 200), center=(0, 0, 5), bg=(0, 0, 0, 0)):
    """parts : (nom, decalage du centre) ; peintre du plus loin au plus proche"""
    im = Image.new('RGBA', size, bg)
    px = im.load()
    ca, sa = math.cos(yaw), math.sin(yaw)
    pts = []
    for name, (ox, oy, oz) in parts:
        v = M[name]
        for (x, y, z), c in v.d.items():
            X, Y, Z = x + .5 - v.s[0] / 2 + ox - center[0], y + .5 - v.s[1] / 2 + oy - center[1], z + .5 - v.s[2] / 2 + oz - center[2]
            depth, side = X * ca + Y * sa, -X * sa + Y * ca
            pts.append((depth - Z * .35, side, Z + depth * .35, c, (x, y, z - 1) in v.d))
    for d, a, b, c, covered in sorted(pts):
        col = COLORS[c]
        cx, cy = size[0] / 2 + a * cell, size[1] / 2 + b * cell
        h = cell * .62
        for i in range(int(cx - h), int(cx + h) + 1):
            for j in range(int(cy - h), int(cy + h) + 1):
                if 0 <= i < size[0] and 0 <= j < size[1]:
                    f = 1.0 if (j < cy - h * .3 and not covered) or c in 'CTWY' else .86 if i < cx + h * .4 else .68
                    px[i, j] = tuple(int(q * f) for q in col) + (255,)
    return im


def body(who):
    return [(who + '_jambe', (0, 1.5, 8.5)), (who + '_jambe', (0, -1.5, 8.5)), (who + '_torse', (0, 0, 0)),
            (who + '_brasD', (0, 4.4, 1.5)), (who + '_brasG', (0, -4.4, 1.5)), (who + '_tete', (0, 0, -7.5))]


UI = DST + '/images/ui/mod'
os.makedirs(UI, exist_ok=True)


def sprite(rows, pal, scale=2):
    rows = [r for r in rows.strip('\n').split('\n')]
    im = Image.new('RGBA', (max(map(len, rows)), len(rows)))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in pal:
                im.putpixel((x, y), pal[c])
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST)


SEAL = """
...KKKKK...
..KbgggbK..
.KbgGYGgbK.
KbgG.W.GgbK
KgG..W..GgK
KgYWWWWWYgK
KgG..W..GgK
KbgG.W.GgbK
.KbgGWGgbK.
..KbgggbK..
...KKKKK...
"""
SOUL = """
.....K.....
....KTK....
...KTTKK...
..KTCTTTK..
.KTCCCTTTK.
.KTCCCCTTK.
KTKKCCKKTTK
KTKKCCKKTTK
KTCCKKCCTtK
.KTCCCCTtK.
..KKTTTKK..
...KKKKK...
"""
AEGIS = """
..KKKKKKKKK..
.KGGGGYGGGGK.
KGgggGYGgggGK
KGgggGYGgggGK
KGgggGYGgggGK
KGGGGYWYGGGGK
KYYYYWWWYYYYK
KGGGGYWYGGGGK
KGgggGYGgggGK
KbggGGYGGggbK
.KbggGYGggbK.
.KbggGYGggbK.
..KbgGYGgbK..
...KbGYGbK...
....KbGbK....
.....KbK.....
......K......
"""
POWERS = {  # une icone par pouvoir des objets purifies, et une pour le Jugement
'ferveur': """
...........
.KKK...KKK.
KRRRK.KRRRK
KRWRRKRRRRK
KRRRRRRRRRK
KRRRRRRRRrK
.KRRRRRRrK.
..KRRRRrK..
...KRRrK...
....KrK....
.....K.....
""", 'aureole': """
.....Y.....
..Y.....Y..
...KKKKK...
.KKYYWYYKK.
KYYKKKKKYYK
KYK.....KYK
KYYKKKKKYYK
.KKGGGGGKK.
...KKKKK...
..G.....G..
.....G.....
""", 'rempart': """
KKK.KKK.KKK
KGK.KGK.KGK
KGKKKGKKKGK
KGGGGGGGGGK
KggggggggbK
.KgGgggGbK.
.KggggggbK.
.KggKKKgbK.
.KggKKKgbK.
.KggKKKgbK.
.KKKKKKKKK.
""", 'suaire': """
....KKK....
...KVVVK...
..KVvvvVK..
..KVKKKVK..
..KVKKKVK..
.KVVvKvVVK.
.KVvvvvvVK.
.KVvvvvvVK.
KVvvwvwvvVK
KVvwKvKwvVK
.KK..K..KK.
""", 'pelerin': """
..KKKKK....
..KOOOK....
..KoOOK....
..KoOOK....
..KoOOK....
..KoOOKKK..
.KoOOOOOOK.
.KoOOOOOOOK
.KKKKKKKKKK
.KbgbgbgbgK
..KKKKKKKK.
""", 'clarte': """
.....K.....
....KCK....
....KCK....
...KCTTK...
..KCTTTTK..
..KCTTTTK..
.KCTTTTTtK.
.KCWTTTTtK.
.KTCTTTttK.
..KTTTttK..
...KKKKK...
""", 'egide': """
.KKKKKKKKK.
KGGGGYGGGGK
KGgggYgggGK
KGgggYgggGK
KYYYYWYYYYK
KGgggYgggGK
KGgggYgggGK
.KGggYggGK.
..KGgYgGK..
...KGYGK...
....KKK....
""", 'moisson': """
..KKKKKK...
.KWWWWWWK..
KWOKKKKWWK.
KOK...KKbK.
.K....KbK..
.....KbK...
....KbK....
...KbK.....
..KbK......
.KbK.......
..K........
""", 'chatiment': """
....KKK....
....KYK....
.Y..KWK..Y.
.KKKKWKKKK.
.KYWWWWWYK.
.KKKKWKKKK.
....KWK....
.Y..KWK..Y.
....KWK....
....KYK....
....KKK....
""", 'verdict': """
..KKKKKKK..
.KOOOOOOOK.
KOWOOOOOOoK
KOKKKOKKKoK
KOKRKOKRKoK
KOOOOKOOOoK
.KOOOOOOoK.
..KOKOKOK..
..KOKOKoK..
...KKKKK...
...........
""", 'epines': """
.....K.....
.K..KGK..K.
.KGKGgGKGK.
..KGgggGK..
.KGgggggGK.
KGgggKgggGK
.KGgggggGK.
..KGgggGK..
.KGKGgGKGK.
.K..KGK..K.
.....K.....
""", 'purete': """
.....K.....
....KWK....
....KCK....
...KCWCK...
.KKCCWCCKK.
KWCWWWWWCWK
.KKCCWCCKK.
...KCWCK...
....KCK....
....KWK....
.....K.....
""", 'jugement': """
..f..F..f..
.fF.fYF.Ff.
.KKKKKKKKK.
KYGKYGKYGKK
KGgKGgKGgKK
KYYKYYKYGGK
KGGGGGGGGgK
.KGGGGGGgK.
..KgggggK..
..KRRRRrK..
..KKKKKKK..
"""}
POWERS.update({
'festin': """
....KKKK...
...KgggbK..
..KgGGggbK.
..KgGgggbK.
..KgggggbK.
..KbgggbbK.
...KbbbbK..
..KOKKKK...
.KOoK......
KOOoK......
.KKK.......
""", 'dime': """
...KKKKK...
..KYYYYYK..
.KYGGGGGgK.
KYGGWWGGGgK
KYGWGGGGGgK
KYGGWWGGGgK
KYGGGGWGGgK
KYGGWWGGGgK
.KGGGGGggK.
..KgggggK..
...KKKKK...
""", 'giga': """
.....K.....
....KWK....
....KFK....
KKKKFWFKKKK
KWFFWWWFFWK
.KfFWWWFfK.
..KfFWFfK..
..KFFfFFK..
.KFfKKKfFK.
.KfK...KfK.
.KK.....KK.
""", 'fleche': """
......KKKKK
.....KaAAXK
......KAXAK
.....KXXAAK
....KXAKKaK
...KXAK..KK
KKKMAK.....
KMKeK......
KeMKK......
KKeMK......
..KKK......
""", 'brise': """
.....K.....
....KXK....
...KMXK.K..
..KMMK.KMK.
.KMMK.KMMeK
KMMeKK.KMeK
KeMeMK.KeeK
.KeeK.KeeK.
..KeK.KeK..
...KK.KK...
...........
"""})
for n, art in POWERS.items():
    rows = art.strip('\n').split('\n')
    assert len(rows) == 11 and all(len(r) == 11 for r in rows), (n, [len(r) for r in rows])
rgba = {k: c + (255,) for k, c in COLORS.items()}
dim = {k: tuple(int(24 + sum(c) / 3 * .22) for _ in range(3)) + (255,) for k, c in COLORS.items()}
dim['K'] = (12, 12, 16, 255)
rgba['K'] = (12, 12, 16, 255)
hot = dict(rgba, g=(236, 176, 48, 255), G=(252, 224, 112, 255), Y=(252, 252, 228, 255), b=(176, 112, 20, 255))
sprite(SEAL, rgba).save(UI + '/sceau_on.png')
sprite(SEAL, dim).save(UI + '/sceau_off.png')
sprite(SEAL, hot).save(UI + '/sceau_plein.png')
sprite(AEGIS, rgba).save(UI + '/egide_on.png')
for n, art in POWERS.items():
    sprite(art, rgba).save(UI + '/pouvoir_%s.png' % n)
sprite(POWERS['fleche'], dict(rgba, A=(96, 196, 255, 255), a=(40, 120, 236, 255), X=(232, 248, 255, 255), M=(40, 120, 236, 255), e=(28, 72, 184, 255))).save(UI + '/pouvoir_fleche.png')  # bleue, comme le laser
sprite(POWERS['fleche'], dim).save(UI + '/pouvoir_fleche_off.png')
sprite(POWERS['suaire'], dim).save(UI + '/pouvoir_suaire_off.png')
sprite(POWERS['jugement'], dim).save(UI + '/pouvoir_eteint.png')
sprite(AEGIS, dim).save(UI + '/egide_off.png')
sprite(SOUL, rgba).save(UI + '/ame_on.png')
sprite(SOUL, dim).save(UI + '/ame_off.png')

for who in ('gardien', 'veilleur'):  # portraits des allies, au format de ceux du jeu
    w, h = Image.open(SRC + '/images/ui/HUD/allies/icons/summons/Icon_SkeletonWarrior_00.png').size
    im = render([(who + '_tete', (0, 0, 0))], cell=6, yaw=0.55, size=(64, 64), center=(0, 0, 0))
    im.crop(im.getbbox()).resize((w, h), Image.NEAREST).save(UI + '/portrait_%s.png' % who)

if len(sys.argv) > 3:
    sheet = Image.new('RGBA', (1240, 620), (52, 54, 66, 255))
    for i, who in enumerate(('gardien', 'veilleur')):
        for j, yaw in enumerate((0.0, 0.6, 2.4)):
            im = render(body(who), cell=9, yaw=yaw, size=(200, 300), center=(0, 0, 1))
            sheet.alpha_composite(im, (10 + 205 * (3 * i + j), 0))
    x = 10
    for n, c in (('jugement_onde', 6), ('jugement_poing', 10), ('aureole', 12), ('croix', 12), ('ame', 12), ('volute', 16), ('egide', 9)):
        w = 330 if n == 'jugement_onde' else 150
        sheet.alpha_composite(render([(n, (0, 0, 0))], cell=c, yaw=0.7, size=(w, 260), center=(0, 0, 0)), (x, 310)); x += w + 5
    x = 700
    for n, c in (('fleche_mana', 9), ('mana_eclat', 9), ('mana_brise', 9), ('mana_rune', 5)):
        sheet.alpha_composite(render([(n, (0, 0, 0))], cell=c, yaw=1.2 if n == 'fleche_mana' else .4, size=(200, 160), center=(0, 0, 0)), (x, 440)); x += 125
    x = 700
    for n in ('festin', 'dime', 'giga', 'fleche', 'fleche_off', 'brise', 'suaire_off'):
        im = Image.open(UI + '/pouvoir_%s.png' % n); sheet.alpha_composite(im.resize((44, 44), 0), (x, 572)); x += 52
    x = 10
    for n in ('sceau_off', 'sceau_on', 'sceau_plein', 'ame_off', 'ame_on', 'egide_off', 'egide_on', 'portrait_gardien', 'portrait_veilleur'):
        im = Image.open(UI + '/%s.png' % n).convert('RGBA'); sheet.alpha_composite(im, (x, 575)); x += im.width + 14
    sheet.convert('RGB').save(sys.argv[3])

# icone de la race : le visage du golem, 16 x 16 pixels en double taille
VISAGE = '''
................
....KKKKKKKK....
...K//}[}}}]K...
..K/}}}[{;;{]K..
..K}{{[{;;,{]K..
.K//}}}[}}}}}]K.
.K}{{{{{{{{{{]K.
.K{[@^[{{[^@[]K.
.K{[[[[{{[[[[]K.
.K}{{{{{]{{{{]K.
..K//}}}}}}}]K..
..K{[[[[[[[[]K..
..K}{{{{{{{]]K..
...K]{{{{]]]K...
....KKKKKKKK....
................
'''
_art = dict(COLORS, **STONE_ART); _art['K'] = (0, 0, 0)
_im = Image.new('RGBA', (16, 16))
for _y, _l in enumerate(VISAGE.strip('\n').split('\n')):
    for _x, _c in enumerate(_l):
        if _c != '.': _im.putpixel((_x, _y), tuple(_art[_c][:3]) + (255,))
_im.resize((32, 32), Image.NEAREST).save(UI + '/golem.png')
