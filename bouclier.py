"""Jauge du bouclier de l'Egide, posee sur la barre de vie : memes pieces que celles de Barony, en plus fin et en or.
usage : python bouclier.py <dossier du mod>"""
import sys
from PIL import Image, ImageDraw
OUT = sys.argv[1] + '/images/ui/mod/egide_%s.png'
INK, DARK = (30, 16, 12, 255), (20, 14, 14, 255)


def save(im, name):  # pixels doubles, comme toute l'interface du jeu
    im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(OUT % name)


def rows(cols, w=1):
    im = Image.new('RGBA', (w, len(cols)))
    for y, c in enumerate(cols):
        for x in range(w):
            im.putpixel((x, y), tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    return im


GOLD = ['#8a5210', '#d08e22', '#ffd458', '#fff2a8', '#f2b838', '#d08e22', '#b87418', '#7a4710']
save(rows(GOLD), 'plein')
save(rows(['#e8c878', '#fff0b8', '#ffffff', '#ffffff', '#fff6d0', '#fff0b8', '#f0d890', '#d8b060']), 'eclat')
tip = rows(GOLD, 2)
for y in (0, 7):
    tip.putpixel((1, y), (0, 0, 0, 0))
save(tip, 'pointe')
save(rows(['#1e100c', '#465054', '#2c3638', '#20282a', '#1c2426', '#1c2426', '#20282a', '#2c3638', '#465054', '#1e100c']), 'fond')

plate = Image.new('RGBA', (24, 10), INK)
d = ImageDraw.Draw(plate)
d.rectangle((1, 1, 22, 8), fill=(94, 56, 12, 255))
d.rectangle((2, 2, 21, 7), fill=(134, 84, 18, 255))
save(plate, 'nombre')

cap = Image.new('RGBA', (5, 12))  # la meme agrafe que le bout de la barre de vie
d = ImageDraw.Draw(cap)
d.rectangle((0, 0, 4, 11), fill=INK)
d.rectangle((0, 3, 1, 8), fill=(0, 0, 0, 0))
d.line((1, 1, 3, 1), fill=(212, 180, 70, 255))
d.line((3, 2, 3, 5), fill=(212, 180, 70, 255))
d.line((3, 6, 3, 10), fill=(110, 62, 14, 255))
d.line((1, 10, 3, 10), fill=(150, 98, 26, 255))
save(cap, 'fin')

ECU = """
kkkkkkkkkk
kyyyWWgggk
kygggwgGGk
kygggwgGGk
kWwwwwwwck
kygggwgGGk
kygggwgGGk
kkygGwGGkk
.kkgGwGkk.
..kkGckk..
...kkkk...
....kk....
""".split()
PAL = {'k': INK, 'y': (255, 240, 160, 255), 'g': (255, 204, 60, 255), 'G': (216, 146, 28, 255), 'w': (255, 255, 255, 255), 'W': (255, 250, 224, 255), 'c': (194, 172, 132, 255)}
crest, grey = Image.new('RGBA', (10, 12)), Image.new('RGBA', (10, 12))
for y, line in enumerate(ECU):
    for x, c in enumerate(line):
        if c != '.':
            p = PAL[c]
            crest.putpixel((x, y), p)
            k = (p[0] * 30 + p[1] * 59 + p[2] * 11) // 100
            grey.putpixel((x, y), p if c == 'k' else (k * 46 // 100, k * 46 // 100, k * 52 // 100, 255))
save(crest, 'ecu')
save(grey, 'ecu_vide')
print('jauge du bouclier : 8 images')
