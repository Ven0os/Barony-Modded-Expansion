"""Derniere passe sur les images : tout revient au style de Barony. Contour noir pur, matiere mouchetee, lumiere en haut a gauche.
Les objets et les sorts gardent le dessin d'origine du mod (dossier dessins) et recoivent la matiere du jeu ; les logos et les classes sont peints dans logos.py.
usage : python icones.py <jeu d'origine (lecture seule)> <dossier du mod>"""
import colorsys, math, os, sys
from PIL import Image
import logos

SRC, DST = sys.argv[1], sys.argv[2]
I, UI = '/items/images/', DST + '/images/ui/mod/'
CS = DST + '/images/ui/Main Menus/Play/PlayerCreation/ClassSelection/ClassSelect_'
BLACK = (0, 0, 0, 255)
HERE = os.path.dirname(os.path.abspath(__file__))


def hexa(s): return [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in s.split()]


# du plus sombre au plus clair
IVORY = hexa('4b4246 7d7468 a99c80 d0c49c ece2c2 fffbe8')
STONE = hexa('26222a 3c3840 55504f 716b62 8f877a b0a692')
MAGENTA = hexa('2a0c2a 5c1450 98287e d646ae ff9ade')
CRIMSON = hexa('2c0a16 5a1024 8c1a34 c0304a')
MAW = hexa('1c0f2c 341a50 502878 70389c 9654bc bc80d8')


def lum(c): return (c[0] * 30 + c[1] * 59 + c[2] * 11) / 25500
def sat(c): return (max(c[:3]) - min(c[:3])) / max(1, max(c[:3]))
def ink(c): return c[3] > 128 and max(c[:3]) > 15          # ni vide, ni contour


def base(name):
    im = Image.open(SRC + I + name + '.png').convert('RGBA')
    return im.resize((18, 18), Image.NEAREST)


def tint(im, ramp, where=None, low=0.0, high=1.0):
    """garde le modele et les ombres d'origine, change la matiere"""
    spots = [(x, y) for y in range(im.height) for x in range(im.width) if ink(im.getpixel((x, y))) and (not where or where(x, y, im.getpixel((x, y))))]
    if not spots: return im
    lums = sorted(lum(im.getpixel(p)) for p in spots)
    a, b = lums[int(len(lums) * .03)], lums[int(len(lums) * .97) - (len(lums) > 30)]
    for p in spots:
        t = low + (high - low) * max(0, min(1, (lum(im.getpixel(p)) - a) / max(.001, b - a)))
        im.putpixel(p, ramp[min(len(ramp) - 1, int(t * len(ramp)))] + (255,))
    return im


def dots(im, spots, color):
    for x, y in spots: im.putpixel((x, y), tuple(color) + (255,))
    return im


def outline(im):
    out = im.copy()
    for y in range(im.height):
        for x in range(im.width):
            if im.getpixel((x, y))[3] > 128: continue
            if any(0 <= x + a < im.width and 0 <= y + b < im.height and im.getpixel((x + a, y + b))[3] > 128 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): out.putpixel((x, y), BLACK)
    return out


def save(im, path, scale=2):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.resize((im.width * scale, im.height * scale), Image.NEAREST).save(path)


def item(name, im): save(im, DST + I + 'mod/%s.png' % name)
def spell(name, im): save(im, DST + I + 'spells/%s.png' % name)


def blank(w=18, h=None): return Image.new('RGBA', (w, h or w))


# --- les dessins d'origine du mod (dossier dessins), avec la matiere du jeu ------------------------------------------
def drawn(name):
    im = Image.open(os.path.join(HERE, 'dessins', name + '.png')).convert('RGBA')
    return logos.barony(im.resize((im.width // 2, im.height // 2), Image.NEAREST))


ITEMS = ('bandes diademe tenue jambieres arc capuche linceul mousquetaire manteau_drap dague nuit_capuche nuit_plastron nuit_gants nuit_bottes nuit_cape '
         'baton manteau clef menhir idole basalte').split()
for name in ITEMS: item(name, drawn(name))
item('fusil', logos.exact(logos.RIFLE))
item('mousq_bottes', logos.paint(logos.BOOTS, size=18)); item('basalte_bottes', logos.paint(logos.GREAVES, size=18))
im = tint(base('HoodRed'), MAW[:5])
for y, xs, c in ((7, (6, 11), MAGENTA[4]), (8, (6, 7, 10, 11), MAGENTA[3]), (11, (6, 8, 10), IVORY[5]), (13, (7, 9, 11), IVORY[4])): dots(im, [(x, y) for x in xs], c)
dots(im, [(x, 12) for x in range(6, 12)] + [(7, 11), (9, 11), (11, 11), (6, 13), (8, 13), (10, 13)], CRIMSON[1]); item('hex_capuche', im)
im = tint(base('robe_wizard'), MAW[:5], lambda x, y, c: c[2] > c[0] * 1.15); item('hex_robe', tint(im, CRIMSON[1:], lambda x, y, c: 7 <= x <= 10 and y < 11 and sat(c) < .3))


# --- sorts -------------------------------------------------------------------------------------------------------
for name in 'pugilist_judgement mana_arrow plasma_burst scorching_railgun frost_bomb rewind'.split(): spell(name, drawn(name))
spell('shadow_dash', logos.paint(logos.DASH, size=18)); spell('stone_form', logos.paint(logos.STONE, size=18))


for i in range(1, 6): spell('hungry_hex%s' % ('' if i == 1 else '_%d' % i), logos.paint(logos.HEXES[i - 1], size=18))
print('objets et sorts : ok')


# --- classes : 27 x 27, un gros sujet ou deux objets, comme celles du jeu ---------------------------------------------
def pair(*parts): # des objets du mod, du fond vers l'avant
    im = blank(27)
    for part, x, y in parts:
        layer = blank(27); layer.paste(part, (x, y), part); im.alpha_composite(layer)
    return im


flip = lambda im: im.transpose(Image.FLIP_LEFT_RIGHT)
CLASSES = {name: logos.paint(art, size=27, force=.8) for name, art in logos.CLASSES.items()}
CLASSES['Fusilier'] = logos.exact(logos.RIFLE_LOGO, 27)
CLASSES['Assassin'] = pair((drawn('nuit_capuche'), 4, 0), (drawn('dague'), 9, 9), (flip(drawn('dague')), 0, 9))
for name, im in CLASSES.items(): # eteint, un logo du jeu prend la teinte de son bouton : meme ombres, contour a peine plus sombre
    save(im, CS + 'Icon_%sOn_00.png' % name)
    frame = Image.open(CS + 'IconBG%s_00.png' % name).convert('RGBA').getpixel((6, 27))
    hue = colorsys.rgb_to_hsv(*[v / 255 for v in frame[:3]])[0]; faded = im.copy()
    for y in range(27):
        for x in range(27):
            c = im.getpixel((x, y))
            if c[3] > 128: faded.putpixel((x, y), tuple(round(v * 255) for v in colorsys.hsv_to_rgb(hue, .40, .14 + .36 * lum(c) if ink(c) else .10)) + (255,))
    save(faded, CS + 'Icon_%s_00.png' % name)
print('classes : ok')

# --- logos des effets, des passifs et des ameliorations : 16 x 16, peints dans logos.py -------------------------------
SANCT = 'ferveur aureole rempart suaire pelerin clarte egide moisson chatiment verdict epines purete festin dime'.split()
FILES = {'effet_' + n: n for n in SANCT + ['plaie']}
FILES.update({'pouvoir_' + n: n for n in SANCT + ['jugement', 'giga', 'brise', 'fleche']})
FILES.update({n: n for n in logos.ART if '_' in n or n == 'monument'})
FILES['effet_replique'] = 'pierre_replique'
OFF = {**{'effet_%s_off' % n: 'effet_' + n for n in SANCT + ['plaie']}, 'pouvoir_suaire_off': 'pouvoir_suaire', 'pouvoir_fleche_off': 'pouvoir_fleche', 'pouvoir_eteint': 'pouvoir_jugement', 'dash_off': 'dash_on',
       'ombre_off': 'ombre_pret', 'temps_retour_off': 'temps_retour', 'voile_ames_off': 'voile_ames', 'pierre_prete_off': 'pierre_prete', 'hex_gueule_off': 'hex_gueule', **{'%s_off' % n: n for n in logos.ART if n.startswith('legende_')}}
for name, art in FILES.items(): save(logos.draw(art), UI + name + '.png')
for name, on in OFF.items(): save(logos.off(logos.draw(FILES[on])), UI + name + '.png')
seal = logos.paint(logos.SEAL, size=11)
save(seal, UI + 'sceau_on.png'); save(logos.off(seal), UI + 'sceau_off.png'); save(logos.paint(logos.SEAL, size=11, force=.25), UI + 'sceau_plein.png')
for name in ('ame_on', 'ame_off', 'backstab'): save(drawn(name), UI + name + '.png')
for name in ('arc', 'bandes', 'capuche', 'linceul', 'tenue'):              # les memes objets, montres ailleurs dans l'interface
    Image.open(DST + I + 'mod/%s.png' % name).save(UI + name + '.png')


face = lambda shut=False: logos.paint(logos.HEX_SHUT if shut else logos.HEX_FACE, size=11)


# les pieces du jeu, en violet : bouton « Devour » et sa fenetre
def mixed(stops, t):
    t = max(0, min(.9999, t)) * (len(stops) - 1)
    a, b, k = stops[int(t)], stops[int(t) + 1], t % 1
    return tuple(round(x + (y - x) * k) for x, y in zip(a, b))


for name, state, stops, seal in (('off', 'Unselect', hexa('121014 3a363c 68626a 96909a'), logos.off(face())), ('on', 'Unselect', hexa('1c0826 5a2070 a448b4 f0a0f0'), face()), ('plein', 'Select', hexa('30103c 8c2c98 e070d8 ffe0ff'), face()), ('clic', 'Press', hexa('1c0826 5a2070 a448b4 f0a0f0'), face(shut=True))):
    im = Image.open(SRC + '/images/ui/Inventory/HUD_Button_Autosort%s.png' % state).convert('RGBA'); im = im.resize((im.width // 2, im.height // 2), Image.NEAREST); w, h = im.size
    for y in range(h):
        for x in range(w):
            c = im.getpixel((x, y))
            if c[3]: im.putpixel((x, y), mixed(stops, .04 + .10 * y / h if 4 <= x < w - 4 and 4 <= y < h - 4 else lum(c) * 1.25) + (c[3],))
    im.alpha_composite(seal, ((w - 11) // 2, (h - 11) // 2 + (name == 'clic'))); save(im, UI + 'devorer_%s.png' % name)
im = Image.open(SRC + '/images/ui/ScrollSpells/Scroll_Window_GoldManaCost_00.png').convert('RGBA')
for y in range(im.height):
    for x in range(im.width):
        c = im.getpixel((x, y))
        if not c[3]: continue
        t, warm = lum(c), c[0] > 120 and c[0] > c[2] * 1.8 or c[1] == max(c[:3]) and c[1] > c[0] * 1.12
        im.putpixel((x, y), mixed(hexa('1c0826 5a2070 a448b4 f0a0f0') if warm else hexa('08060c 241a2e 4c3458 9068a0 e4c0ec'), .3 + t * .9 if warm else t * 1.15) + (c[3],))
im.save(UI + 'fenetre_devorer.png')
print('petites icones : ok')
