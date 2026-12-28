"""Bouton « sanctifier » du sac et fenetre doree du choix de l'objet (apres images.py et giga.py).
usage : python sanctifier.py <jeu d'origine (lecture seule)> <dossier du mod>"""
import sys
from PIL import Image

SRC, DST = sys.argv[1] + '/images/ui/', sys.argv[2] + '/images/ui/mod/'


def lum(c):
    return (c[0] * 30 + c[1] * 59 + c[2] * 11) / 25500


def mix(stops, t):  # degrade de couleurs
    t = max(0, min(.9999, t)) * (len(stops) - 1)
    a, b, k = stops[int(t)], stops[int(t) + 1], t % 1
    return tuple(round(x + (y - x) * k) for x, y in zip(a, b))


GREY = [(18, 16, 20), (58, 54, 60), (104, 98, 100), (150, 144, 140)]
GOLD = [(34, 14, 6), (120, 66, 14), (214, 152, 40), (255, 236, 150)]
HOT = [(60, 20, 6), (172, 98, 20), (250, 200, 84), (255, 252, 220)]


def button(name, base, stops, seal, dy=0):
    im = Image.open(SRC + 'Inventory/HUD_Button_Autosort%s.png' % base).convert('RGBA')
    im = im.resize((im.width // 2, im.height // 2), Image.NEAREST)
    w, h = im.size
    px = im.load()
    inside = [(x, y) for x in range(4, w - 4) for y in range(4, h - 4)]
    for y in range(h):
        for x in range(w):
            c = px[x, y]
            if c[3]:
                px[x, y] = mix(stops, .04 + .10 * (y / h) if (x, y) in inside else lum(c) * 1.25) + (c[3],)
    s = Image.open(DST + seal).convert('RGBA')
    s = s.resize((s.width // 2, s.height // 2), Image.NEAREST) if s.width > 14 else s
    im.alpha_composite(s, ((w - s.width) // 2, (h - s.height) // 2 + dy))
    im.resize((w * 2, h * 2), Image.NEAREST).save(DST + name)
    print(name, im.size, s.size)


button('sanctifier_off.png', 'Unselect', GREY, 'sceau_off.png')
button('sanctifier_on.png', 'Unselect', GOLD, 'sceau_on.png')
button('sanctifier_plein.png', 'Select', HOT, 'sceau_plein.png')
button('sanctifier_clic.png', 'Press', GOLD, 'sceau_plein.png', 1)

# la fenetre des parchemins, pierre sombre et filets d'or ; le vert du titre devient pourpre
im = Image.open(SRC + 'ScrollSpells/Scroll_Window_GoldManaCost_00.png').convert('RGBA')
px = im.load()
for y in range(im.height):
    for x in range(im.width):
        r, g, b, a = px[x, y]
        if not a:
            continue
        hi, lo, t = max(r, g, b), min(r, g, b), lum((r, g, b))
        if g == hi and g > r * 1.12 and g > b * 1.05:
            c = mix([(24, 6, 10), (96, 20, 30), (176, 48, 46), (244, 140, 90)], t * 1.7)
        elif r > 120 and r > b * 2.2:  # filets orange du cadre
            c = mix(GOLD, .5 + t * .7)
        elif t > .42 and r > b * 1.25:
            c = mix(GOLD, .35 + t * .8)
        else:
            c = mix([(8, 6, 10), (46, 26, 20), (104, 64, 24), (206, 148, 48), (255, 232, 140)], t * 1.15)
        px[x, y] = c + (a,)
im.save(DST + 'fenetre_sanctifier.png')
