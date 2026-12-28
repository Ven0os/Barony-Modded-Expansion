"""Reliques du Thanaturge : capuche-crane, linceul a la colonne d'os, arc des ames.
usage : blender --background --factory-startup --python reliques.py -- <dossier de sortie> [sans rendu]
Chaque piece garde le centre du modele du jeu qu'elle remplace. '.' : vide (la tete reste visible)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atelier import *

MATS['.'] = MATS['K']
res = {}


def flame(x, y, z, h, r, way=1, order=20, lean=0.0):
    curve('T', [(x, y, z), (x + lean * .4, y, z + way * h * .5), (x + lean, y, z + way * h)], r, order, r2=.2)
    ball('C', (x, y, z + way * r * .4), r * .7, order + 1)


def clean(one, turn):
    size = one['taille']
    cells = [c for c in one['cases'] if c[3] != '.']
    return {'taille': [size[a] for a in turn[0]], 'cases': [turn[1](*c, size) for c in cells]}


# --- capuche : un crane sert de front, sa pointe brule -------------------------------------------------
fresh()
prism('v', [(-3.6, -6.2), (-4.6, -2.0), (-4.4, 1.0), (-3.0, 2.9), (0.0, 3.6), (2.8, 2.9), (4.4, 1.6), (4.6, .2), (3.6, -1.4), (2.0, -4.0), (.6, -6.2)], -4.6, 4.6, 2, .9)
prism('V', [(3.0, 2.4), (4.7, 1.4), (4.9, .1), (3.9, -1.6), (2.3, -4.2), (.9, -6.2), (-.4, -6.2), (1.2, -3.6), (2.6, -1.0), (3.2, .6)], -4.75, 4.75, 4, .3)
box('.', -2.6, 7, -3.4, 3.4, -7, .7, .5, 8)                                   # le creux ou loge la tete
curve('v', [(-1.6, 0, 2.2), (-3.6, 0, 4.0), (-4.8, 0, 5.6)], 2.3, 3, r2=.9)
curve('w', [(-4.0, 0, 1.6), (-4.9, 0, -1.6), (-4.4, 0, -5.4)], 1.1, 5, r2=1.3)    # couture du dos
for z in (1.0, -1.0, -3.0, -5.0):
    box('T', -6.2, -4.6, -.5, .5, z - .5, z + .5, .1, 9)
flame(-4.9, 0, 5.6, 1.6, 1.0, lean=-.3)
ball('O', (3.6, 0, 2.2), 2.5, 10, stretch=(1, 1.0, .72))                       # le crane
box('O', 3.6, 6.2, -2.4, 2.4, .9, 1.9, .2, 10)
for s in (-1, 1):
    box('K', 4.6, 6.05, min(s * .55, s * 2.45), max(s * .55, s * 2.45), 1.95, 3.05, .05, 12)
    box('C', 4.6, 6.1, min(s * .55, s * 1.45), max(s * .55, s * 1.45), 1.98, 3.02, .05, 13)
    curve('q', [(2.4, s * 2.6, 2.6), (1.2, s * 4.4, 3.8), (-.2, s * 4.9, 5.8)], .85, 11, r2=.35)   # cornes
    box('T', 1.4, 2.4, s * 3.4 - .5, s * 3.4 + .5, -5.6, -.2, .1, 9, tilt=.42)     # ourlet d'ame
for y in (-2, 0, 2):
    box('O', 5.0, 6.3, y - .5, y + .5, -.2, 1.2, .05, 14)                      # dents, au-dessus du regard
size = (13, 11, 14)
res['capuche'] = clean(cut((-6.5, -5.5, 7), size, 1), ((0, 2, 1), lambda x, y, z, c, s: [x, z, y, c]))
for o, key, _, _ in parts:
    o.hide_render = key == '.'
if RENDER:
    picture(OUT + '/capuche.png', (0, 0, -.6), (27, -17, 9), -6.6, 60, (760, 760), 36, 1.2)

# --- linceul : tissu en lambeaux, colonne et cotes brodees d'os, le bas se dissout en ames ---------------
fresh()


def back(z, off=0.0):
    """profondeur du tissu a cette hauteur"""
    return -1.6 - (6.5 - z) * .16 - off


front = [(y, z) for y, z in ((-3.0, 7.0), (3.0, 7.0), (4.3, 2.0), (4.9, -5.0), (4.4, -8.2), (3.4, -6.4), (2.5, -8.9), (1.3, -6.8), (0, -9.4), (-1.3, -6.8), (-2.5, -8.9), (-3.4, -6.4), (-4.4, -8.2), (-4.9, -5.0), (-4.3, 2.0))]
n = len(front)
solid('v', [(back(z) + .75, y, z) for y, z in front] + [(back(z) - .75, y, z) for y, z in front],
      [list(range(n)), list(range(n, 2 * n))[::-1]] + [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)], 2, .1)
for s in (-1, 1):                                                                # plis
    for y in (1.9, 3.7):
        curve('w', [(back(5.5, .5), s * y * .75, 5.5), (back(0, .6), s * y * .95, 0), (back(-6.5, .6), s * y, -6.5)], .5, 4)
        curve('V', [(back(4.5, .55), s * (y * .75 + .75), 4.5), (back(-5.5, .65), s * (y + .75), -5.5)], .4, 3)
ringed('w', (1.0, 0, 6.6), 2.9, 1.0, 5)                                          # col
ringed('V', (1.0, 0, 7.5), 2.8, .55, 6)
box('.', -.9, 3.0, -1.9, 1.9, 4, 10, .4, 7)
for s in (-1, 1):
    ball('w', (.2, s * 3.6, 6.1), 1.35, 5, stretch=(1.2, 1, .7))
    ball('O', (2.9, s * 2.2, 6.2), .95, 10)                                      # agrafes : deux osselets et leur chaine
    tube('c', (3.4, s * 1.8, 6.0), (3.6, 0, 5.2), .4, 0, 9)
ball('C', (3.7, 0, 5.0), .75, 12)
for i in range(6):                                                               # colonne vertebrale
    z = 5.5 - 1.6 * i
    ball('O' if i % 2 == 0 else 'o', (back(z, .9), 0, z), .82, 10, stretch=(1, 1, .8))
for i, w in enumerate((2.6, 3.2, 2.9, 2.0)):                                       # cotes
    z = 4.0 - 1.9 * i
    for s in (-1, 1):
        curve('o' if i % 2 else 'O', [(back(z, .9), 0, z + .3), (back(z, .85), s * w * .6, z + .2), (back(z - .8, .7), s * w, z - .8)], .5, 9, r2=.35)
ball('T', (back(-4.6, .8), 0, -4.7), .8, 11)
for y, z in ((-4.4, -7.4), (-2.5, -8.2), (0, -8.6), (2.5, -8.2), (4.4, -7.4), (-3.4, -5.9), (3.4, -5.9), (-1.3, -6.2), (1.3, -6.2)):
    flame(back(z), y, z, 1.4, .62, -1, 12)
    ball('t', (back(z), y, z + 1.2), .75, 8)
size = (10, 11, 19)
res['linceul'] = clean(cut((-5, -5.5, 9.5), size, 1), ((1, 0, 2), lambda x, y, z, c, s: [y, s[0] - 1 - x, z, c]))
for o, key, _, _ in parts:
    o.hide_render = key == '.'
if RENDER:
    picture(OUT + '/linceul.png', (-2, 0, -1.4), (-40, -20, 9), -9.8, 60, (760, 960), 36, 1.3)

# --- arc des ames : deux cotes geantes nouees a une poignee de tissu, un crane garde la fleche -------------
fresh()
for s in (-1, 1):
    limb = [(5.6, 0, s * 2.2), (5.7, 0, s * 6), (3.9, 0, s * 10), (.2, 0, s * 13.6), (-3.9, 0, s * 16.6), (-5.9, 0, s * 19.2), (-4.4, 0, s * 21.6)]
    curve('O', limb, 1.15, 3, r2=.7)
    curve('o', [(x - .75, y, z) for x, y, z in limb[1:]], .8, 4, r2=.45)           # l'ombre du ventre
    for (x, z), h in zip(((5.9, 8.2), (3.0, 11.9), (-1.0, 15.2)), (2.6, 2.3, 1.9)):  # epines, comme les moignons d'une cage
        tube('O', (x, 0, s * z), (x + h, 0, s * (z + h * .7)), .8, .05, 5, 16, .15)
    for x, z in ((5.3, 5.2), (2.2, 12.0), (-3.0, 16.2)):
        d = Vector((0, 0, 1)) if z < 6 else Vector((-.75, 0, .66 * s))
        at = Vector((x, 0, s * z))
        tube('V', tuple(at - d * .9), tuple(at + d * .9), 1.4 if z < 13 else 1.2, .15, 6)   # ligatures
        tube('v', tuple(at - d * .3), tuple(at + d * .3), 1.5 if z < 13 else 1.3, .05, 7)
    flame(-4.3, 0, s * 21.4, 2.6, 1.0, s, lean=.8)
    tube('T', (-6.0, 0, s * 19.0), (-7.4, 0, s * 15.0), .45, 0, 8)                 # corde
    tube('T', (-7.5, 0, s * 15.4), (-7.5, 0, 0), .5, 0, 8)
    for i in range(5):
        ball('C', (-7.5, 0, s * (1.4 + 3 * i)), .62, 9)
    # les cranes qui serrent la poignee, tournes vers l'archer
    ball('O', (5.0, 0, s * 4.6), 1.62, 10, stretch=(1, .93, .95))
    box('o', 3.2, 4.6, -1.0, 1.0, s * 4.6 - 2.0, s * 4.6 - .9, .2, 10)
    for y in (-1, 1):
        box('K', 3.4, 4.6, y * 1.0 - .5, y * 1.0 + .5, s * 4.6 - .6, s * 4.6 + .5, .1, 11)
        box('C', 3.3, 3.75, y * 1.0 - .4, y * 1.0 + .4, s * 4.6 - .5, s * 4.6 + .4, .1, 12)
for i in range(7):                                                               # bandelettes croisees de la poignee
    z = i - 3
    tube('vwVwvwV'[i], (5.6, 0, z - .5), (5.6, 0, z + .5), 1.12 if i % 2 else 1.3, .08, 6)
    if i % 2:
        box('T' if i == 3 else 'o', 4.2, 5.0, -.5, .5, z - .5, z + .5, .05, 8)
ball('T', (7.4, 0, 0), 1.1, 9)                                                  # l'ame de l'arc, du cote de la fleche
ball('C', (7.8, 0, 0), .75, 10)
for s in (-1, 1):
    curve('c', [(6.2, 0, 2.2 * s), (7.9, 0, 1.7 * s), (8.7, 0, .7 * s)], .45, 11, r2=.2)
res['arc_fp'] = cut((-12, -5.5, 25), (24, 11, 50), 1)
step = 42 / 16
res['arc'] = cut((-4.5 * step, -1.5 * step, 10 * step), (9, 3, 20), step)
if RENDER:
    picture(OUT + '/arc.png', (0, 0, 0), (26, -92, 12), -26, 58, (760, 960), 36, 1.2)
bpy.ops.wm.save_as_mainfile(filepath=OUT + '/arc.blend') if RENDER else None
store('reliques', res)
