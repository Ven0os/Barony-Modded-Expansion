"""Le fusil du Gunslinger : un fusil d'assaut (poignee, chargeur courbe) taille comme un mousquet (long fut de noyer, platine a silex,
capucines de bronze, canon evase). Matieres relevees sur les armes de Barony : noyer et fer de l'arbalete, bronze de l'epee, bleu du cristal.
Repere : +x = devant, y = 0 a gauche, z = 0 en haut. Utilise par models.py ; seul : python fusil3d.py <dossier de sortie>."""

# du plus sombre au plus clair ; une lettre par ton, comme dans models.py. Plus sombres que ceux du jeu : sa lumiere les double pres d'une torche
WOOD, IRON, BRASS, GEM = 'ÀÁÂÃÄÅÆ', 'ÈÉÊËÌÍÎÏ', 'ÒÓÔÕÖØ', 'ÙÚÛÜ'
COLORS = dict(zip(WOOD + IRON + BRASS + GEM + 'Ñ', (
    (32, 16, 8), (44, 22, 12), (56, 28, 16), (68, 34, 20), (76, 38, 24), (84, 44, 28), (100, 54, 34),
    (12, 12, 16), (20, 20, 24), (28, 28, 34), (36, 38, 44), (44, 46, 54), (56, 58, 66), (72, 74, 84), (100, 102, 112),
    (44, 24, 8), (64, 38, 12), (84, 52, 18), (106, 68, 26), (128, 84, 34), (156, 108, 50),
    (12, 60, 120), (20, 92, 164), (28, 132, 208), (100, 204, 252),
    (4, 4, 6))))
BORE = 'Ñ'


def grain(x, y, z, run, salt=0):
    """moucheture reguliere : le meme voxel donne toujours le meme ton ; run = longueur des veines le long de l'arme"""
    q = (x + (y * 5 + z * 3) % run) // run
    h = (q * 73856093 ^ y * 19349663 ^ z * 83492791 ^ salt * 2654435761) & 0xffffffff
    h ^= h >> 13; h = h * 1274126177 & 0xffffffff
    return (h >> 16) % 8


class Sculpt:
    """des pieces posees l'une sur l'autre ; les tons viennent a la fin : dessus clair, dessous sombre, veines"""
    def __init__(self): self.d = {}

    def box(self, x0, x1, y0, y1, z0, z1, mat, lift=0): # lift : ton en plus ou en moins ; une chaine : ce ton exact, sans moucheture
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    if mat is None: self.d.pop((x, y, z), None)
                    else: self.d[x, y, z] = (mat, lift)

    def paint(self, Vox, size, move=(0, 0, 0)):
        v = Vox(*size)
        for (x, y, z), (mat, lift) in self.d.items():
            free = lambda a, b, c: (x + a, y + b, z + c) not in self.d
            up, down, side = free(0, 0, -1), free(0, 0, 1), free(0, -1, 0) or free(0, 1, 0)
            g = grain(x, y, z, {WOOD: 5, IRON: 3, BRASS: 2, GEM: 1}.get(mat, 1), len(mat))
            if mat == BORE: c = BORE
            elif isinstance(lift, str): c = lift
            else:
                if mat == WOOD: k = 4 + (-1 if g < 2 else 1 if g == 7 else 0) + (1 if up else -2 if down else 0)
                elif mat == IRON: k = 4 + (-1 if g < 2 else 1 if g > 6 else 0) + (1 if up else -2 if down else 0)
                elif mat == BRASS: k = 3 + (-1 if g < 2 else 1 if g > 6 else 0) + (1 if up else -1 if down else 0)
                else: k = 1 + (1 if up else 0) + (1 if g > 5 else 0)
                c = mat[max(0, min(len(mat) - 1, k + lift))]
            v.put(x + move[0], y + move[1], z + move[2], c)
        return v


def rifle(Vox, magazine=True, body=True):
    """a la premiere personne ; 52 de long"""
    s = Sculpt(); b = s.box
    if body:
        # crosse de mousquet : le busc descend vers le poignet, le talon s'evase
        top = {1: 6, 2: 6, 3: 6, 4: 6, 5: 6, 6: 6, 7: 6, 8: 7, 9: 7, 10: 7, 11: 6, 12: 5, 13: 5}
        low = {1: 14, 2: 14, 3: 13, 4: 13, 5: 12, 6: 12, 7: 11, 8: 11, 9: 10, 10: 10, 11: 10, 12: 10, 13: 10}
        for x in top: b(x, x, 4, 7, top[x], low[x], WOOD); b(x, x, 5, 6, low[x] + 1, low[x] + 1, WOOD) if x < 8 else None
        b(0, 0, 4, 7, 5, 15, BRASS); b(1, 1, 4, 7, 5, 5, BRASS); b(1, 2, 5, 6, 15, 15, BRASS)  # plaque de couche
        # corps de noyer, la culasse de fer couchee dedans, arrondie : une arete claire, les flancs dans l'ombre
        b(12, 28, 2, 9, 5, 9, WOOD); b(12, 28, 3, 8, 10, 10, WOOD)
        b(14, 28, 4, 7, 4, 5, IRON, -2); b(14, 28, 5, 6, 3, 3, IRON); b(11, 13, 5, 6, 4, 4, IRON)
        b(28, 28, 5, 6, 3, 3, BRASS); b(28, 28, 4, 7, 4, 4, BRASS)  # anneau de culasse
        b(24, 24, 4, 7, 3, 3, IRON); b(24, 24, 4, 4, 2, 2, IRON, 1); b(24, 24, 7, 7, 2, 2, IRON, 1)  # cran de mire
        # a gauche, la contre-platine de bronze et sa fleur de lys
        b(16, 25, 1, 1, 5, 9, IRON, -1); b(15, 15, 1, 1, 6, 8, IRON, -1); b(26, 26, 1, 1, 6, 8, IRON, -1)
        for dx, dz in ((2, 0), (0, 1), (2, 1), (4, 1), (0, 2), (1, 2), (2, 2), (3, 2), (4, 2), (2, 3), (1, 4), (2, 4), (3, 4)): b(18 + dx, 18 + dx, 1, 1, 5 + dz, 5 + dz, BRASS, 'Ö' if dz < 3 else 'Õ')
        # a droite, la platine : le chien arme et son silex de cristal, le bassinet, la batterie
        b(15, 26, 10, 10, 5, 8, IRON); b(14, 14, 10, 10, 6, 7, IRON); b(27, 27, 10, 10, 6, 7, IRON)
        b(16, 18, 9, 10, 4, 5, IRON, 1); b(15, 17, 9, 10, 3, 3, IRON); b(14, 16, 9, 10, 2, 2, IRON); b(14, 18, 9, 10, 1, 1, IRON, 1); b(13, 13, 10, 10, 0, 0, IRON, 2); b(14, 14, 10, 10, 0, 0, IRON, 1)
        b(16, 18, 9, 10, -1, -1, IRON, 1); b(16, 16, 9, 10, 0, 0, IRON); b(17, 20, 9, 10, 0, 0, GEM)
        b(21, 25, 8, 10, 4, 4, BRASS); b(24, 24, 8, 10, 0, 3, IRON, 1); b(23, 23, 8, 10, -1, 0, IRON, 2)
        # canon a pans, puis la gueule evasee
        b(29, 48, 4, 7, 4, 5, IRON, -2); b(29, 48, 5, 6, 3, 3, IRON); b(29, 48, 5, 6, 6, 6, IRON)
        b(48, 48, 4, 7, 3, 6, IRON); b(49, 51, 3, 8, 3, 6, IRON); b(49, 51, 4, 7, 2, 7, IRON); b(51, 51, 3, 8, 3, 6, BRASS); b(51, 51, 4, 7, 2, 7, BRASS)
        b(49, 50, 5, 6, 4, 5, BORE); b(51, 51, 4, 7, 3, 6, BORE)
        # garde-main de noyer, plus large que le canon, qui s'arrete aux deux tiers
        b(29, 39, 2, 9, 6, 8, WOOD); b(29, 38, 4, 7, 9, 9, WOOD); b(29, 39, 5, 6, 10, 10, WOOD, -2)
        b(40, 41, 2, 9, 5, 8, BRASS); b(40, 41, 4, 7, 9, 10, BRASS); b(40, 41, 3, 8, 4, 4, BRASS); b(40, 41, 4, 7, 3, 3, BRASS)  # embouchoir
        b(33, 33, 2, 9, 5, 9, BRASS); b(33, 33, 3, 8, 3, 4, BRASS); b(33, 33, 4, 7, 2, 2, BRASS); b(33, 33, 4, 7, 10, 10, BRASS)  # capucine
        b(45, 46, 5, 6, 2, 2, IRON, 1); b(46, 46, 5, 6, 1, 1, BRASS, 1)  # guidon
        b(42, 46, 5, 6, 7, 8, WOOD); b(47, 47, 5, 6, 7, 8, BRASS)  # baguette, juste sous le canon
        # poignee de pistolet d'arcon : le bois se resserre, un pommeau de bronze
        for z, x0, x1 in ((11, 11, 15), (12, 11, 15), (13, 10, 14), (14, 10, 13), (15, 9, 12)): b(x0, x1, 4, 7, z, z, WOOD)
        b(8, 12, 4, 7, 16, 17, BRASS); b(9, 11, 3, 8, 16, 17, BRASS); b(9, 11, 5, 6, 18, 18, BRASS)
        # pontet et detente
        b(15, 19, 5, 6, 13, 13, BRASS); b(16, 16, 5, 6, 11, 12, IRON, 1)
    if magazine:  # chargeur courbe en fer, une nervure, levres et semelle de bronze
        for z, x0 in ((11, 19), (12, 19), (13, 20), (14, 20), (15, 21), (16, 22)):
            b(x0, x0 + 5, 4, 7, z, z, IRON, -1); b(x0, x0, 4, 7, z, z, IRON, 1); b(x0 + 5, x0 + 5, 4, 7, z, z, IRON, -2)
        for z, x0 in ((12, 21), (13, 22), (14, 22), (15, 23)): b(x0, x0 + 1, 4, 4, z, z, IRON, 'Î'); b(x0, x0 + 1, 7, 7, z, z, IRON, 'Î')  # nervure
        b(22, 28, 3, 8, 17, 17, BRASS); b(18, 25, 4, 7, 11, 11, BRASS)
    return s


def outside(Vox):
    """vu de dehors : les memes pieces, deux fois plus petites ; 26 x 5 x 10"""
    s = Sculpt(); b = s.box
    for x, t, l in ((1, 3, 7), (2, 3, 6), (3, 3, 6), (4, 4, 5), (5, 4, 5)): b(x, x, 1, 3, t, l, WOOD)
    b(0, 0, 1, 3, 3, 7, BRASS)
    b(6, 13, 1, 3, 3, 5, WOOD); b(7, 13, 2, 2, 2, 2, IRON, 1)
    b(8, 12, 0, 0, 3, 4, IRON, -1); b(10, 10, 0, 0, 3, 4, BRASS, 1); b(8, 13, 4, 4, 3, 4, IRON)
    b(8, 8, 3, 4, 1, 2, IRON, 1); b(7, 7, 3, 4, 1, 1, IRON, 2); b(8, 9, 3, 4, 0, 0, IRON, 1); b(10, 10, 3, 4, 0, 0, GEM, 1); b(12, 12, 3, 4, 0, 2, IRON, 2); b(11, 11, 3, 4, 2, 2, BRASS)
    b(14, 23, 2, 2, 2, 3, IRON, 1); b(14, 18, 1, 3, 3, 4, WOOD); b(14, 18, 2, 2, 5, 5, WOOD, -2); b(19, 19, 1, 3, 2, 5, BRASS); b(20, 22, 2, 2, 4, 4, WOOD); b(16, 16, 1, 3, 2, 4, BRASS)
    b(22, 22, 2, 2, 1, 1, BRASS, 1); b(24, 24, 1, 3, 2, 3, IRON); b(24, 24, 2, 2, 1, 4, IRON); b(25, 25, 1, 3, 2, 3, BRASS); b(25, 25, 2, 2, 1, 4, BRASS); b(25, 25, 2, 2, 2, 3, BORE)  # gueule arrondie
    b(6, 7, 1, 3, 6, 6, WOOD); b(5, 6, 1, 3, 7, 7, WOOD); b(4, 6, 1, 3, 8, 8, BRASS)
    b(8, 8, 2, 2, 6, 6, BRASS)
    for z, x0 in ((6, 10), (7, 10), (8, 11)): b(x0, x0 + 3, 1, 3, z, z, IRON, -1); b(x0, x0, 1, 3, z, z, IRON, 1)
    b(11, 15, 1, 3, 9, 9, BRASS)
    return s


# le cadre place l'arme a l'ecran : le jeu la centre dessus. Vide derriere : elle avance ; vide dessus : elle descend
SIZE_FP, MOVE_FP, SIZE_OUT = (64, 12, 25), (12, 0, 6), (26, 5, 10)
