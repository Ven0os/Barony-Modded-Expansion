"""Images du Fusilier : icones, infobulle du fusil, atelier des ameliorations, bouton et classe (apres images.py, giga.py et assets.py).
usage : python fusilier.py <jeu d'origine (lecture seule)> <dossier du mod> [planche.png]"""
import math, os, runpy, sys
from PIL import Image, ImageDraw

SRC, DST = sys.argv[1], sys.argv[2]
SHEET = sys.argv[3] if len(sys.argv) > 3 else None
sys.argv = ['models.py', SRC, DST]
G = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models.py'))
M, COLORS, UI, sprite, render = G['M'], G['COLORS'], G['UI'], G['sprite'], G['render']
CS = DST + '/images/ui/Main Menus/Play/PlayerCreation/ClassSelection/ClassSelect_'
VANILLA = SRC + '/images/ui/Main Menus/Play/PlayerCreation/ClassSelection/ClassSelect_'
done = []


def save(im, path, scale=2):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im = im.resize((im.width * scale, im.height * scale), Image.NEAREST) if scale > 1 else im
    im.save(path)
    done.append((os.path.basename(path), im))
    return im


def lum(c):
    return (c[0] * 30 + c[1] * 59 + c[2] * 11) / 25500


def mix(stops, t):
    t = max(0, min(.9999, t)) * (len(stops) - 1)
    a, b, k = stops[int(t)], stops[int(t) + 1], t % 1
    return tuple(round(x + (y - x) * k) for x, y in zip(a, b))


# --- icones 11x11 : trois ameliorations, quinze effets, la roue de l'atelier ------------------------
ICONS = {
'degats': """
.....K.....
....KYK....
.K..KFK..K.
KFKKFYFKKFK
.KfFYWYFfK.
..KFWWWFK..
.KfFYWYFfK.
KFKKFYFKKFK
.K..KFK..K.
....KYK....
.....K.....
""", 'cadence': """
...KKKKK...
.KK22222KK.
.K2XXXXX2K.
K2XXXKXXX2K
K2XXXKXXX2K
K2XXXKKKX2K
K2XXXXXXX2K
K2XXXXXXX2K
.K2XXXXX2K.
.KK22222KK.
...KKKKK...
""", 'balles': """
...KKKKK...
..KXAAAKK..
..KK1112AK.
.K2KKKKK2K.
.K23K22K2K.
.K23K22K2K.
.K123K22K2K
..K23K22K2K
..K123K2K2K
...K122222K
....KKKKKK.
""", 'feu': """
.....K.....
....KFK....
...KFFK.K..
..KFFYKKFK.
..KFYYFFFK.
.KFFYWYFFfK
.KFYWWWYFfK
.KFYWWWYFfK
.KfFYWYFfK.
..KKfFfKK..
....KKK....
""", 'tesla': """
......KKKK.
.....KXXK..
....KXAK...
...KXAK....
..KXAKKKK..
.KXXXXXAK..
..KKKXAK...
...KXAK....
..KXAK.....
.KAKK......
.KK........
""", 'ricochet': """
KKK........
KSsK.......
KSsKK...KKK
KSsKAK.KXXK
KSsKKAKXAXK
KSsKKXXAKKK
KSsKXAKK...
KSsKKAK....
KSsKKKAK...
KSsK..KAK..
KKK....KK..
""", 'givre': """
.....K.....
..K.KXK.K..
.KXKKAKKXK.
..KAKXKAK..
.KKKXXXKKK.
KXAXXWXXAXK
.KKKXXXKKK.
..KAKXKAK..
.KXKKAKKXK.
..K.KXK.K..
.....K.....
""", 'perce': """
..KKK.KKK..
..KSK.KSK..
..KSK.KSK..
KKKSKKKSKK.
KaAAXAAXXXK
KXXXXXXXWWW
KaAAXAAXXXK
KKKSKKKSKK.
..KSK.KSK..
..KSK.KSK..
..KKK.KKK..
""", 'explosion': """
.K...K...K.
KYK.KFK.KYK
.KFKFYFKFK.
..KFYWYFK..
.KFYWWWYFK.
KFYWWKWWYFK
.KFYWWWYFK.
..KFYWYFK..
.KFKFYFKFK.
KYK.KFK.KYK
.K...K...K.
""", 'acide': """
.....K.....
....KCK....
....KTK....
...KCTK....
...KTTTK...
..KCTTTtK..
.KCTTKTTtK.
.KTTKTTTtK.
.KTTTTKTtK.
..KtTTttK..
...KKKKK...
""", 'reparation': """
.KK.....KK.
K1XK...KXXK
.K1XK.KXXK.
..K1KKKXK..
...K111K...
...K121K...
..K1KKK2K..
.K1XK.K22K.
K1XK...K22K
.KK.....K2K
.........K.
""", 'atelier': """
....KKK....
.KKK121KKK.
.K1K121K1K.
.KK11111KK.
KK11KKK11KK
K121KAK121K
KK11KKK11KK
.KK11111KK.
.K1K121K1K.
.KKK121KKK.
....KKK....
""", 'vampire': """
...........
.KKK...KKK.
KRrRK.KRRRK
KRWRRKRRWRK
KRRRRRRRRRK
KRWWRRRWWRK
.KWRRRRRWK.
..KRRRRRK..
...KRRRK...
....KRK....
.....K.....
""", 'guide': """
....KKK....
..KKAKAKK..
.KA.K.K.AK.
.K...K...K.
KAK.KYK.KAK
KKKKYWYKKKK
KAK.KYK.KAK
.K...K...K.
.KA.K.K.AK.
..KKAKAKK..
....KKK....
""", 'achever': """
..KKKKKKK..
.KOOOOOOOK.
KOOOOOOOOOK
KOKKKOKKKOK
KOKRKOKRKOK
KOOKOOOKOOK
.KOOOKOOOK.
..KOOOOOK..
..KoKoKoK..
..KoKoKoK..
...KKKKK...
""", 'critique': """
.....K.....
....KYK....
....KYK....
.KKKYWYKKK.
KYYYWWWYYYK
.KKYWWWYKK.
..KYWWWYK..
.KFYYKYYFK.
.KFYK.KYFK.
KFKK...KKFK
.K.......K.
""", 'impact': """
...KK...KKK
...KSK..KpK
KKKKSSK.KpK
KSSSSSSKKpK
KSpppppSKpK
KSSppppSKpK
KSSSSSSKKpK
KKKKSSK.KpK
...KSK..KpK
...KK...KpK
........KKK
""", 'choc': """
..K.....K..
.KYK...KYK.
..KKKKKKK..
.KK11111KK.
K1WW1K1WW1K
K1WK1K1KW1K
K111111111K
.KK1KKK1KK.
..KKKKKKK..
.KYK...KYK.
..K.....K..
""", 'tambour': """
...KKKKK...
.KKsSSSsKK.
.KS1KSK1SK.
KsSKSSSKSsK
KSSSK2KSSSK
KS1S222S1SK
KSSSK2KSSSK
KsSKSSSKSsK
.KS1KSK1SK.
.KKsSSSsKK.
...KKKKK...
""", 'choix': """
....KKKKK..
...KY111YK.
..K1WKKK1YK
..K1KKKK11K
..KKK.KK12K
.....K112K.
....K122K..
....K22K...
....KKKK...
....K12K...
....KKKK...
""", 'objets': """
.......KKKK
.......K45K
KKKK..FK45K
K12XK.YK4KK
KG12XKWWK.K
KG12XKWWK.K
K12XK.YK4KK
KKKK..FK45K
.......K45K
.......K45K
.......KKKK
""", 'breche': """
F..KKKKK..F
.YK45454KY.
..K4YFY5K..
.K4YWWWY5K.
.K5FWXWF4K.
.K4YWWWY5K.
..K5FYF4K..
.KK4545GKK.
.YK5K4K5KY.
F.K4K.K4K.F
..KKK.KKK..
""", 'rivet': """
...KKKKK...
..KSSSSpK..
..KSKKKpK..
..KSK.KpK..
.KKKKKKKKK.
.K1122223K.
.K12KKK23K.
.K122K223K.
.K122K223K.
.K2222333K.
.KKKKKKKKK.
""", 'serrure': """
...KKKKK...
..KSSSSpK..
..KSKKKpK..
..KSK.KpK..
.KKKKKKKKK.
.K1122223K.
.K12KKK23K.
.K122K223K.
.K122K223K.
.K2222333K.
.KKKKKKKKK.
"""}
rgba = {k: c + (255,) for k, c in COLORS.items()}
rgba['K'] = (12, 12, 16, 255)
rgba['X'] = (214, 240, 255, 255)
dim = {k: tuple(int(24 + sum(c) / 3 * .22) for _ in range(3)) + (255,) for k, c in COLORS.items()}
dim['K'] = (12, 12, 16, 255)
for name, art in ICONS.items():
    rows = art.strip('\n').split('\n')
    assert len(rows) == 11 and all(len(r) == 11 for r in rows), (name, [len(r) for r in rows])
    save(sprite(art, rgba, 1), UI + '/fusil_%s.png' % name)

# --- sa tenue, 18x18 : le feutre a plume et le manteau de drap (n, u, t : le drap bleu, de l'ombre a la lumiere) ---
HAT = """
..................
.........KKKKKK...
...KKKKKKLLLLLLK..
..K!!!!KLLLLLLLLK.
.K!!%%KLLLmmmmLLLK
.K!%%%KLLmKKKKKLLK
.K!%%KLLmK%%&&KlLK
.K!%%KLLmK%%&&KKWK
.KttuKLmKuuunnK.K.
.KKtuKmKuuuunnK...
KKK!K)2)K%%&&KKKK.
K((!K)2)K%%%&!!!(K
K(!!!KKK%%%%%!!!(K
.K(!!!%%%%%%!!!(K.
..KK((!!!!!!((KK..
....KKKK((KKKK....
........KK........
..................
"""
COAT = """
.....KKKKKKKK.....
..KKKKlLLLLlKKKK..
.K)))(KlLLlK)))(K.
K))((unKWLKnu(((K.
Ktuuun%KLlKntuuunK
Ktuunnu%KKuntuuunK
KuuunK)u%u)nKuunnK
.KunKKtuu%unKKnnK.
..KK.K)uun%)K.KK..
.....Ktuuun%K.....
.....K)uunu)K.....
.....K%%)2%&K.....
....Ktuu&&unnK....
....KtuuKunnnK....
...KtuunKnuunnK...
...KttunKnutnnK...
...KtuunKnuunnK...
...KKKKKKKKKKKK...
"""
tenue = dict(rgba, n=(30, 40, 72, 255), u=(48, 68, 118, 255), t=(80, 108, 166, 255))
tenue.update({'&': (50, 28, 20, 255), '%': (86, 48, 30, 255), '!': (120, 70, 40, 255), '(': (160, 92, 42, 255), ')': (224, 152, 72, 255)})
for name, rows in (('mousquetaire', HAT), ('manteau_drap', COAT)):
    lines = rows.strip('\n').split('\n')
    assert len(lines) == 18 and all(len(r) == 18 for r in lines), (name, [len(r) for r in lines])
    save(sprite(rows, tenue, 1), DST + '/items/images/mod/%s.png' % name)

# --- le fusil : vue de cote en relief, aux couleurs du cuivre et de la pile bleue --------------------
TONES = dict(COLORS, s=(92, 100, 124), k=(52, 56, 76), S=(140, 150, 172), K=(16, 16, 24))
TONES['1'], TONES['2'], TONES['3'] = (255, 214, 132), (220, 146, 74), (142, 82, 44)
TONES['4'], TONES['5'] = (140, 80, 48), (88, 50, 36)


def side_view(v, glow=False):
    """projection de cote ; la lumiere vient d'en haut, le premier plan est plus clair"""
    X, Y, Z = v.s
    im = Image.new('RGBA', (X + 2, Z + 2))
    for x in range(X):
        for z in range(Z):
            col = [y for y in range(Y) if (x, y, z) in v.d]
            if not col:
                continue
            y = col[0]
            c = v.d[(x, y, z)]
            if glow:
                if c in 'AXa':
                    im.putpixel((x + 1, z + 1), (190, 235, 255, 255))
                continue
            top = (x, y, z - 1) not in v.d
            low = (x, y, z + 1) not in v.d
            edge = (x - 1, y, z) not in v.d
            f = (1.32 if top else .70 if low else 1.0) * (1.10 if edge else 1) * (1.12 - .035 * (y - 2))
            if c in 'AX':
                f = 1.05
            im.putpixel((x + 1, z + 1), tuple(min(255, int(q * f)) for q in TONES[c]) + (255,))
    if not glow:  # contour sombre d'un pixel, comme les dessins du jeu
        px = im.copy()
        for x in range(im.width):
            for y in range(im.height):
                if not px.getpixel((x, y))[3] and any(0 <= x + a < im.width and 0 <= y + b < im.height and px.getpixel((x + a, y + b))[3] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    im.putpixel((x, y), (8, 12, 24, 255))
    return im


big = side_view(M['fusil_grand'])
save(big, UI + '/fusil_grand.png')
halo = side_view(M['fusil_grand'], True)
soft = Image.new('RGBA', halo.size)
for x in range(halo.width):
    for y in range(halo.height):
        near = min((math.hypot(a, b) for a in range(-3, 4) for b in range(-3, 4) if 0 <= x + a < halo.width and 0 <= y + b < halo.height and halo.getpixel((x + a, y + b))[3]), default=9)
        if near < 3.6:
            soft.putpixel((x, y), (120, 205, 255, int(210 * (1 - near / 3.8))))
save(soft, UI + '/fusil_lueur.png')

# icone du sac : le fusil en diagonale, 18x18
BAG = '''
................KK
...............KLP
..............KPPK
.............KPPSK
........KKK.KPPSK.
.......KXXYKPPSsK.
......KXAAcCPSsWK.
.....KYAAbCCSsWWK.
.....KCcbPSSSKWK..
.....KYPPSSSsKK...
....KYCPSSSsAK....
...KBWCCSSsKSAK...
..KBBWwCsKKKSSAK..
.KBBWwKKWWKKKSSCK.
KBBWwK.KWwK..KCCK.
KBWwK...KWwK..KK..
KWwK.....KK.......
.KK...............
'''.strip('\n').split('\n')
INK = {'K': (0, 0, 0), 's': (24, 28, 38), 'S': (66, 74, 94), 'P': (128, 140, 166), 'L': (196, 208, 226), 'w': (58, 28, 18), 'W': (106, 56, 32), 'B': (156, 88, 48), 'c': (150, 82, 30), 'C': (226, 148, 62), 'Y': (255, 212, 120), 'b': (30, 92, 190), 'A': (70, 176, 255), 'X': (206, 244, 255)}
turned = Image.new('RGBA', (18, 18))
for y, row in enumerate(BAG):
    assert len(row) == 18, row
    for x, c in enumerate(row):
        if c != '.':
            turned.putpixel((x, y), INK[c] + (255,))
save(turned, DST + '/items/images/mod/fusil.png')

# --- infobulle, fenetre et cartes : les vraies pieces du jeu (pierre sombre, bruns, cuivre) ----------
COPPER = [(44, 24, 16), (103, 55, 12), (165, 112, 7), (252, 212, 96)]
BROWN, DARK, INSET, RIM = (59, 40, 31), (29, 16, 11), (16, 21, 33), (8, 10, 16)


def piece(path, box=None):
    im = Image.open(SRC + '/images/ui/' + path).convert('RGBA')
    im = im.crop(box) if box else im
    return im.resize((im.width // 2, im.height // 2), Image.NEAREST)


def warm(im, w, h, ox=0, oy=0):
    """lisere gris de l'infobulle du jeu -> cuivre, sans toucher au fond"""
    for x in range(im.width):
        for y in range(im.height):
            c = im.getpixel((x, y))
            e = min(x + ox, y + oy, w - 1 - x - ox, h - 1 - y - oy)
            if c[3] and e in (1, 2) and lum(c) > .10:
                im.putpixel((x, y), (mix(COPPER, .62 if e == 1 else .36) if lum(c) < .34 else mix(COPPER, .9)) + (255,))
    return im


def tooltip(w, h):
    """l'infobulle du jeu, assemblee avec ses neuf images"""
    t = 'Inventory/tooltips/Hover_%s.png'
    p = {k: piece(t % k) for k in ('TL00', 'T00', 'TR00', 'L00', 'C00', 'R00', 'BL01', 'B00', 'BR01')}
    top, low = p['T00'].height, p['B00'].height
    im = Image.new('RGBA', (w, h))
    for names, y, tall in ((('TL00', 'T00', 'TR00'), 0, top), (('L00', 'C00', 'R00'), top, h - top - low), (('BL01', 'B00', 'BR01'), h - low, low)):
        l, c, r = (p[n] for n in names)
        im.paste(c.resize((w - l.width - r.width, tall), Image.NEAREST), (l.width, y))
        im.paste(l.resize((l.width, tall), Image.NEAREST), (0, y))
        im.paste(r.resize((r.width, tall), Image.NEAREST), (w - r.width, y))
    return warm(im, w, h)


def stretch(im, w, h, l, r, t, b):  # neuf zones : coins intacts, bords etires
    out = Image.new('RGBA', (w, h))
    xs = ((0, l, 0, l), (l, im.width - r, l, w - r), (im.width - r, im.width, w - r, w))
    ys = ((0, t, 0, t), (t, im.height - b, t, h - b), (im.height - b, im.height, h - b, h))
    for x0, x1, u0, u1 in xs:
        for y0, y1, v0, v1 in ys:
            out.paste(im.crop((x0, y0, x1, y1)).resize((u1 - u0, v1 - v0), Image.NEAREST), (u0, v0))
    return out


note = piece('AssistShrine/Assist_Notification_00.png')  # cadre bleu nuit a fermoirs dores
border = piece('Inventory/tooltips/SpellBorder_00.png')  # case de sort
mid = note.height // 2
clasp = note.crop((0, mid - 8, 8, mid + 8))


def inset(w, h):
    side = note.copy()  # sans les fermoirs, remis au milieu une fois etire
    for x in (0, note.width - 8):
        for y in range(mid - 9, mid + 9):
            side.paste(note.crop((x, 10, x + 8, 11)), (x, y))
    im = stretch(side, w, h, 10, 10, 10, 10)
    im.paste(clasp, (0, h // 2 - 8))
    im.paste(clasp.transpose(Image.FLIP_LEFT_RIGHT), (w - 8, h // 2 - 8))
    return im


W, H = 190, 196  # infobulle du fusil (moitie de sa taille a l'ecran)
plan = tooltip(W, H)
d = ImageDraw.Draw(plan)
case = inset(178, 48)
for x in range(8, 170):  # lumiere d'atelier derriere le fusil, en trames comme les fonds du jeu
    for y in range(5, 43):
        k = 1 - math.hypot((x - 89) / 84, (y - 26) / 30)
        if k > .12 and (k > .5 or (x + y) % 2 == 0 or k > .34 and x % 2):
            case.putpixel((x, y), mix([INSET, (26, 34, 54), (36, 46, 72)], k) + (255,))
plan.alpha_composite(case, (6, 29))
for y in (110, 147, 164):  # filets de separation du jeu
    d.line((7, y, W - 8, y), fill=(49, 53, 61, 255))
save(plan, UI + '/fusil_plan.png')

panel = piece('AssistShrine/AssistShrine_Panel00.png', (0, 44, 266, 334))
pw, ph = panel.size
orn = panel.crop((32, 0, 101, 17))


def window(w, h):
    clean = panel.copy()
    for y in range(24, ph - 34):  # les quatre cases vides disparaissent
        for x in range(4, pw - 4):
            clean.putpixel((x, y), DARK + (255,))
    clean.paste(clean.crop((24, 0, 25, 17)).resize((69, 17), Image.NEAREST), (32, 0))
    im = stretch(clean, w, h, 12, 12, 24, 34)
    im.paste(orn, ((w - 69) // 2, 0))
    return im


save(window(310, 178), UI + '/fusil_atelier.png'), save(window(410, 178), UI + '/fusil_atelier_large.png')

# la case du logo : celle des sorts du jeu, agrandie de cinq pixels d'art
slot = stretch(border.crop((0, 0, 23, 23)), 28, 28, 6, 6, 6, 6)
for name, edge, fill, glow in (('carte', (103, 55, 12), (18, 9, 6), (29, 16, 11)), ('carte_vive', (222, 160, 40), (44, 26, 16), (92, 58, 34))):
    w, h = 94, 112
    im = Image.new('RGBA', (w, h))
    for x in range(w):
        for y in range(h):
            e = min(x, y, w - 1 - x, h - 1 - y)
            if e == 0 and min(x, w - 1 - x) + min(y, h - 1 - y) < 2:
                continue
            k = 1 - math.hypot((x - w / 2) / 50, (y - 26) / 44)
            c = mix([fill, glow], .99) if k > .45 or k > .1 and (x + y) % 2 == 0 else fill
            im.putpixel((x, y), ([(12, 8, 8), edge, (12, 8, 8)][e] if e < 3 else c) + (255,))
    d = ImageDraw.Draw(im)
    for cx, sx in ((1, 1), (w - 2, -1)):  # coins dores, comme les cadres du jeu
        for cy, sy in ((1, 1), (h - 2, -1)):
            for a, b in ((0, 0), (1, 0), (2, 0), (3, 0), (0, 1), (0, 2), (0, 3), (1, 1)):
                im.putpixel((cx + sx * a, cy + sy * b), ((252, 212, 96) if name == 'carte_vive' else (165, 112, 7)) + (255,))
    im.alpha_composite(slot, ((w - slot.width) // 2, 7))
    d.line((12, 54, w - 13, 54), fill=(60, 38, 24, 255) if name == 'carte' else (140, 92, 40, 255))
    save(im, UI + '/fusil_%s.png' % name)

save(border.crop((0, 0, 23, 23)), UI + '/fusil_socle.png')

seg = Image.new('RGBA', (9, 6), (12, 8, 8, 255))
on = seg.copy()
for x in range(1, 8):
    for y in range(1, 5):
        seg.putpixel((x, y), (40, 30, 28, 255) if y > 1 else (28, 20, 20, 255))
        on.putpixel((x, y), [(255, 240, 180), (250, 190, 84), (214, 128, 42), (150, 78, 24)][y - 1] + (255,))
save(seg, UI + '/fusil_cran_off.png'), save(on, UI + '/fusil_cran_on.png')


# cartouches de la jauge, 5x9, et case de sort encore vide, 12x12
ROUND = '''
..K..
.KAK.
.KAK.
K1Y1K
K121K
K121K
K223K
K333K
.KKK.
'''
save(sprite(ROUND, rgba, 1), UI + '/cartouche_on.png')
save(sprite(ROUND, {k: (c[0] * 2 // 3, c[1] * 2 // 3, c[2] * 2 // 3, 150) for k, c in dim.items()}, 1), UI + '/cartouche_off.png')
hole = Image.new('RGBA', (12, 12), (12, 14, 22, 255))
for i in range(12):
    for x, y in ((i, 0), (i, 11), (0, i), (11, i)):
        hole.putpixel((x, y), (60, 52, 46, 255) if (x + y) % 3 else (12, 14, 22, 0))
for x, y in ((5, 4), (6, 4), (5, 7), (6, 7), (4, 5), (7, 5), (4, 6), (7, 6)):
    hole.putpixel((x, y), (66, 74, 96, 255))
save(hole, UI + '/fusil_sort_vide.png')

# --- icones des trois sorts, 18x18, dans la maniere de ceux du jeu ---------------------------------------
SPELLS = {'plasma_burst': '''
..................
...........KKKK...
.........KKaAAaKK.
........KaAAXXAAaK
......KKKAXXWWXAaK
.....eMKaAXWWWXAaK
....eeKKaAXXWXXAaK
..........KAAXXAAK
.KKKK......KaAAaK.
KaAAaKK.....KKKK..
KAXXAAaK..........
KAXWWXAKMe...KKK..
KAXWXXAKKeeeKaAaK.
KaAXXAaK...KKAXAaK
.KaAAaK...eMKXWXAK
..KKKK.....eKAXAaK
.............KaaK.
..............KK..
''', 'scorching_railgun': '''
..............KKK.
.............KYWYK
.........f..KYWWWK
......F....KYWWWYK
.....fFf..KYWWWYK.
......F..KYWWWYK..
...f....KYWWWYKF..
.......KYWWWYKFFf.
......KYWWWYK.fF..
.....KYWWWYK......
..F.KYWWWYK..f....
.fFKYWWWYK........
..KYWWWYK..F......
.KFYWWYK..fFf.....
KFFYYYK....F......
KrFFFK............
KrrFK.............
.KKK..............
''', 'frost_bomb': '''
........K.........
.......KZK........
..K....KZK....K...
.KZK..KKZKK..KZK..
..KZKKzzZzzKKZK...
...KZzzZZZzzZK....
...KzzZWWZZzzK....
..KzzZWWWWZZzzK...
.KKzUZWWWZZUzzKK..
KZZZZUZZZZUzZZZZK.
.KKzzzUZZUzzzzKK..
..KUzzzUUzzzzUK...
...KUzzUzUzzUK....
...KZUUzzzUUZK....
..KZKKUUUUUKKZK...
.KZK..KKZKK..KZK..
..K....KZK....K...
........K.........
'''}
for name, art in SPELLS.items():
    rows = art.strip('\n').split('\n')
    assert len(rows) == 18 and all(len(r) == 18 for r in rows), (name, len(rows), [len(r) for r in rows])
    save(sprite(art, rgba, 1), DST + '/items/images/spells/%s.png' % name)


# --- plaque de la jauge en jeu --------------------------------------------------------------------------
def plate(name, w, edge, light, fill, gem):
    im = Image.new('RGBA', (w, 20))
    d = ImageDraw.Draw(im)
    d.rectangle((3, 1, w - 4, 18), fill=(12, 10, 16, 255))
    d.rectangle((4, 2, w - 5, 17), fill=edge + (255,))
    d.rectangle((5, 3, w - 6, 16), fill=fill + (235,))
    d.line((4, 2, w - 5, 2), fill=light + (255,))
    for x0, s in ((0, 1), (w - 1, -1)):
        for i in range(5):
            for y in range(10 - i, 11 + i):
                im.putpixel((x0 + s * i, y), (12, 10, 16, 255) if y in (10 - i, 10 + i) or i == 0 else (gem if i in (2, 3) and abs(y - 10) < 2 else edge) + (255,))
    save(im, UI + '/%s.png' % name)


plate('jauge_fusilier', 150, (116, 55, 0), (200, 128, 44), (24, 16, 14), (108, 196, 255))

# --- bouton du sac -----------------------------------------------------------------------------------------
GREY = [(18, 16, 20), (58, 54, 60), (104, 98, 100), (150, 144, 140)]
BLUE = [(29, 16, 11), (103, 55, 12), (190, 112, 44), (255, 206, 130)]  # cuivre
HOT = [(59, 34, 20), (150, 88, 30), (236, 164, 72), (255, 240, 190)]
gear = {'on': sprite(ICONS['atelier'], rgba, 1), 'off': sprite(ICONS['atelier'], dim, 1)}
for name, base, stops, state, dy in (('off', 'Unselect', GREY, 'off', 0), ('on', 'Unselect', BLUE, 'on', 0), ('plein', 'Select', HOT, 'on', 0), ('clic', 'Press', BLUE, 'on', 1)):
    im = Image.open(SRC + '/images/ui/Inventory/HUD_Button_Autosort%s.png' % base).convert('RGBA')
    im = im.resize((im.width // 2, im.height // 2), Image.NEAREST)
    w, h = im.size
    for y in range(h):
        for x in range(w):
            c = im.getpixel((x, y))
            if c[3]:
                inside = 4 <= x < w - 4 and 4 <= y < h - 4
                im.putpixel((x, y), mix(stops, .04 + .12 * (y / h) if inside else lum(c) * 1.25) + (c[3],))
    im.alpha_composite(gear[state], ((w - 11) // 2, (h - 11) // 2 + dy))
    save(im, UI + '/fusilier_%s.png' % name)

# --- classe : tete d'automate et cadre de cuivre et d'azur --------------------------------------------------
ROBOT = """
...........................
............KK.............
...........KXXK............
...........KAAK............
............KK.............
...........K22K............
.......KKKKKKKKKKKK........
.....KK111111111112KK......
....K11111111111112223K....
...K1112222222222222223K...
...K12KKKKKKKKKKKKKKK23K...
..KK2KkkkkkkkkkkkkkkkK3KK..
.K3K2KkAAAkkkkkkkAAAkK3K3K.
K23K2KkAXAkkkkkkkAXAkK3K23K
K23K2KkAAAkkkkkkkAAAkK3K23K
.K3K2KkkkkkkkkkkkkkkkK3K3K.
..KK2KKKKKKKKKKKKKKKKK3KK..
...K122222222222222233K....
...K12KKKKKKKKKKKKKK23K....
....K2KSKSKSKSKSKSKK3K.....
....K2KsKsKsKsKsKsKK3K.....
.....K2KKKKKKKKKKKK3K......
......K22222222233KK.......
.......KKKKKKKKKKKK........
........KsSSSSSsK..........
.......K1222222223K........
.......KKKKKKKKKKKK........
"""
rows = [r.ljust(27, '.')[:27] for r in ROBOT.strip('\n').split('\n')]
assert len(rows) == 27
face = Image.new('RGBA', (27, 27))
for y, r in enumerate(rows):
    for x, c in enumerate(r):
        if c != '.':
            face.putpixel((x, y), TONES[c] + (255,))
grey = face.copy()
for y in range(27):
    for x in range(27):
        c = face.getpixel((x, y))
        if c[3]:
            grey.putpixel((x, y), (int(14 + lum(c) * 100 * .30), int(14 + lum(c) * 100 * .31), int(18 + lum(c) * 100 * .36), 255))
save(face, CS + 'Icon_FusilierOn_00.png')
save(grey, CS + 'Icon_Fusilier_00.png')
STOPS = [(16, 28, 56), (150, 88, 44), (255, 206, 130)]
for state in ('', 'High', 'Press'):
    im = Image.open(VANILLA + 'IconBGLegends%s_00.png' % state).convert('RGBA')
    q = im.copy()
    for y in range(im.height):
        for x in range(im.width):
            c = im.getpixel((x, y))
            if c[3] and lum(c) > .02:
                k = min(1, max(0, (lum(c) - .2) / (.62 if state == 'High' else .42)))
                v = mix(STOPS, k)
                if state == 'High':
                    v = tuple(min(255, int(p * 1.15 + 18)) for p in v)
                q.putpixel((x, y), v + (c[3],))
    d = ImageDraw.Draw(q)
    for cx, cy in ((4, 4), (46, 4), (4, 46), (46, 46)):
        d.rectangle((cx, cy, cx + 3, cy + 3), fill=(190, 232, 255, 255))
    save(q, CS + 'IconBGFusilier%s_00.png' % state, 1)

if SHEET:
    page = Image.new('RGBA', (1500, 1150), (60, 62, 72, 255))
    d = ImageDraw.Draw(page)
    x = y = 6
    row = 0
    for name, im in done:
        k = 1 if im.width > 150 else 3 if im.width < 60 else 2
        b = im.convert('RGBA').resize((im.width * k, im.height * k), Image.NEAREST)
        if x + b.width > 1490:
            x, y, row = 6, y + row + 18, 0
        page.alpha_composite(b, (x, y + 12))
        d.text((x, y), name[:22], fill=(255, 255, 255, 255))
        x, row = x + max(b.width, 90) + 8, max(row, b.height)
    page.convert('RGB').save(SHEET)
print('images du Fusilier :', len(done))
