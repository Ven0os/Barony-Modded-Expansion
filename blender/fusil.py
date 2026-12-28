"""Fusil du Fusilier : modele Blender (1 unite = 1 voxel de la vue a la premiere personne), rendu, puis decoupe en voxels.
usage : blender --background --factory-startup --python fusil.py -- <dossier de sortie> [sans rendu]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atelier import *

fresh()
# --- crosse : ossature de cuivre, plaque d'epaule, bois sombre
box('4', 1.5, 12.5, -1.6, 1.6, -5.2, -.6, .8, 1, .20)
box('5', 3, 10, -1.75, 1.75, -4.1, -2.9, .2, 2, .20)
box('2', .2, 2.0, -2.0, 2.0, -7.8, .2, .5, 3)
box('3', -.5, .5, -1.6, 1.6, -7.2, -.4, .3, 4)
tube('1', (2, 0, .9), (13, 0, 1.6), .75, .1, 3)
# --- boitier
box('s', 11, 27, -3.1, 3.1, -3.2, 3.0, .7, 5)
box('k', 12.5, 26, -3.35, 3.35, -2.2, .4, .3, 6)
box('2', 10.2, 12.4, -2.9, 2.9, -3.0, 2.9, .5, 7)
box('2', 25.6, 28.2, -2.9, 2.9, -2.9, 2.9, .5, 7)
for y in (-3.45, 3.45):  # rivets
    for x, z in ((13.5, 1.8), (24.6, 1.8), (13.5, -2.6), (24.6, -2.6)):
        tube('1', (x, y - .2, z), (x, y + .2, z), .55, .05, 9, 12)
# engrenages lateraux : un robot se remonte
for side in (-1, 1):
    y = side * 3.4
    tube('2', (16.4, y - .35, -.8), (16.4, y + .35 + side * .25, -.8), 2.5, .1, 8)
    for i in range(10):
        a = 2 * math.pi * i / 10
        cx, cz = 16.4 + 2.8 * math.cos(a), -.8 + 2.8 * math.sin(a)
        box('2', cx - .45, cx + .45, y - .35, y + .35, cz - .45, cz + .45, .05, 8, -a)
    tube('1', (16.4, y - .5, -.8), (16.4, y + .5 + side * .4, -.8), 1.1, .1, 10)
    box('A', 20.2, 25.0, y - .25 + side * .1, y + .25 + side * .1, -1.4, -.5, .1, 10)  # voyants
# --- pile : tube lumineux entre deux capuchons de cuivre
tube('A', (14.2, 0, 4.7), (23.8, 0, 4.7), 1.55, .1, 12)
tube('X', (14.2, 0, 4.7), (23.8, 0, 4.7), .7, 0, 13)
tube('2', (12.6, 0, 4.7), (14.6, 0, 4.7), 2.15, .3, 14)
tube('2', (23.4, 0, 4.7), (25.4, 0, 4.7), 2.15, .3, 14)
for x in (16.6, 19, 21.4):
    tube('1', (x - .3, 0, 4.7), (x + .3, 0, 4.7), 1.95, .1, 14)
tube('3', (25.2, 0, 4.6), (29.5, 0, 2.0), .6, .1, 11)
# trois cartouches de rechange, dans une cartouchiere de cuir sur chaque flanc de la crosse
for side in (-1, 1):
    y = side * 1.95
    box('5', 3.6, 10.6, min(y, y - side * .5), max(y, y - side * .5), -2.4, -1.5, .1, 4)
    for x in (4.7, 7.1, 9.5):
        tube('1', (x, y, -3.4), (x, y, -.9), .62, .08, 5, 16)
        tube('A', (x, y, -.9), (x, y, .2), .5, .05, 5, 16, .15)
# fenetre d'ejection, a droite
box('K', 20.4, 25.2, 3.0, 3.75, 1.0, 2.5, .1, 9)
box('1', 21.2, 24.4, 2.9, 3.7, 1.35, 2.1, .1, 8)
# --- chargeur courbe, ouvert sur les flancs : on y voit les cartouches
def curved(z):  # la courbure avance quand on descend
    return 20.6 + .028 * (z + 2) ** 2


def rail(x0, x1):  # bande qui suit la courbure
    zs = [-2.6 - i * .46 for i in range(16)]
    return [(curved(z) + x0, z) for z in zs] + [(curved(z) + x1, z) for z in zs[::-1]]


for y0, y1 in ((-2.15, -1.5), (1.5, 2.15)):
    prism('s', rail(-2.75, -1.7), y0, y1, 6, .12, 'chargeur')
    prism('s', rail(1.7, 2.75), y0, y1, 6, .12, 'chargeur')
prism('k', rail(-2.75, -1.9), -1.6, 1.6, 6, .08, 'chargeur')
prism('k', rail(1.9, 2.75), -1.6, 1.6, 6, .08, 'chargeur')
prism('3', rail(-1.9, 1.9), -1.2, 1.2, 4, 0, 'chargeur')
for i in range(4):  # les cartouches, pointe vers l'avant
    z = -3.5 - i * 1.72
    x = curved(z)
    tube('1', (x - 1.9, 0, z), (x + .75, 0, z), 1.72, .1, 5, 20, tag='chargeur')
    tube('A', (x + .75, 0, z), (x + 1.95, 0, z), 1.55, .1, 5, 20, .7, tag='chargeur')
x = curved(-10)
box('2', x - 3.1, x + 3.1, -2.45, 2.45, -10.2, -9.2, .25, 7, tag='chargeur')
box('1', x - .9, x + .9, -2.6, 2.6, -9.9, -9.5, .1, 8, tag='chargeur')
box('2', 17.4, 24.4, -2.7, 2.7, -3.9, -2.9, .25, 7)  # puits du chargeur, sur l'arme
# --- poignee et detente
box('4', 11.6, 14.6, -1.5, 1.5, -9.2, -2.6, .7, 2, .32)
box('5', 11.2, 14.0, -1.6, 1.6, -7.0, -5.8, .2, 3, .32)
tube('2', (15.0, 0, -5.4), (17.4, 0, -5.4), .45, .1, 3)
tube('1', (16.0, 0, -3), (15.6, 0, -5.0), .4, .1, 4)
# --- canon, ailettes de refroidissement, garde-main
tube('S', (27, 0, .7), (47.5, 0, .7), 1.65, .1, 5)
tube('s', (27, 0, -2.0), (40.5, 0, -2.0), .95, .1, 5)
for i in range(5):
    x = 31.2 + i * 2.6
    tube('2' if i % 2 else '1', (x - .5, 0, .7), (x + .5, 0, .7), 2.45, .12, 6)
box('4', 29.2, 37.5, -1.7, 1.7, -4.6, -2.4, .7, 4)
box('5', 30.4, 36.4, -1.8, 1.8, -4.0, -3.2, .15, 5)
box('2', 40.2, 41.8, -1.9, 1.9, -3.0, 2.6, .4, 7)
# --- bouche : frein de bouche et anneau d'energie
tube('s', (44, 0, .7), (50, 0, .7), 2.75, .35, 8)
tube('A', (45.8, 0, .7), (46.9, 0, .7), 2.95, .1, 9)
tube('2', (48.7, 0, .7), (50.4, 0, .7), 3.05, .3, 10)
tube('K', (49.2, 0, .7), (50.9, 0, .7), 1.35, 0, 11)
# --- mire
box('k', 27.4, 29.0, -.5, .5, 2.6, 5.0, .15, 6)
box('1', 45.6, 46.6, -.45, .45, 3.0, 5.0, .15, 9)

bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT + '/fusil.blend')
AT, BOX = (-.8, -5, 8), (52, 10, 19)


def half(step):
    return [math.ceil(v / step) for v in BOX]


store('fusil', {'fp': cut(AT, half(1), 1), 'fp_vide': cut(AT, half(1), 1, lambda t: t != 'chargeur'), 'tp': cut(AT, half(2), 2), 'icone': cut(AT, half(.5), .5),
                'chargeur': cut(AT, half(1), 1, lambda t: t == 'chargeur', True)})
if RENDER:
    picture(OUT + '/fusil.png', (24.5, 0, -1.6), (50, -78, 26), -11.5)
