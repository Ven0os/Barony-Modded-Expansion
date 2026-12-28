"""Dague de l'ombre de l'Assassin : lame courbe a barbes en acier blanc, garde en griffes, manche de cuir sombre.
usage : blender --background --factory-startup --python dague.py -- <dossier de sortie> [sans rendu]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atelier import *

MATS.update({'6': ((250, 250, 252), .35, .2, 0), '7': ((226, 228, 234), .5, .26, 0), '8': ((184, 188, 198), .7, .3, 0), '9': ((122, 128, 142), .9, .34, 0),
             '0': ((46, 38, 36), 0, .7, 0), 'y': ((92, 78, 70), 0, .6, 0)})
res = {}
fresh()
# lame : dos sombre, corps d'acier, tranchant luisant ; elle se courbe vers l'avant
spine = [(-1.6, -3.0), (-2.0, 0), (-1.9, 3.5), (-1.2, 7.0), (.2, 10.2), (2.0, 13.2)]
edge = [(2.2, 13.0), (2.3, 9.8), (2.2, 6.5), (1.9, 3.0), (1.7, 0), (1.9, -3.0)]
prism('8', spine + edge, -.55, .55, 3, .12)
prism('7', [(-.5, -3.0), (-.6, 3.0), (.1, 7.0), (1.6, 11.6), (1.9, 9.6), (1.6, 6.0), (1.2, 2.5), (1.0, -3.0)], -.75, .75, 4, .1)
curve('6', [(1.7, 0, -2.6), (1.75, 0, 0), (2.0, 0, 3.2), (2.4, 0, 6.8), (2.5, 0, 10.0), (2.2, 0, 13.0)], .55, 6, r2=.4)
for z in (-1.5, 1.5, 4.5, 7.5):                                       # gouttiere gravee, quatre crans
    box('9', -.45 + max(0, z) * .09, .45 + max(0, z) * .09, -.95, .95, z - .5, z + .5, .1, 7)
curve('8', [(-.2, 0, -3), (-.2, 0, 3), (.6, 0, 8)], .95, 5, r2=.55)
for z, x in ((1.0, -2.0), (4.2, -1.9), (7.2, -1.1)):                    # barbes du dos
    prism('8', [(x + .5, z - 1.2), (x - 1.9, z - 1.6), (x + .5, z + .8)], -.45, .45, 5, .06)
# garde : quatre griffes
box('9', -2.0, 2.1, -1.4, 1.4, -4.4, -3.0, .3, 8)
for s in (-1, 1):
    curve('8', [(1.6 * s, 0, -3.8), (3.4 * s, 0, -3.6), (4.2 * s, 0, -2.2), (3.9 * s, 0, -.9)], .72, 9, r2=.3)
    curve('8', [(0, 1.2 * s, -3.7), (0, 2.5 * s, -3.2), (0, 2.9 * s, -2.0)], .62, 9, r2=.3)
    ball('8', (0, 1.35 * s, -3.6), .85, 12)
    ball('6', (.1, 1.75 * s, -3.4), .45, 13)
# poignee : cuir croise, pommeau d'acier dans sa serre
tube('0', (0, 0, -4.2), (0, 0, -10.8), 1.25, .1, 6)
for i in range(4):
    ringed('0' if i % 2 == 0 else 'y', (0, 0, -5.2 - 1.6 * i), 1.18, .42, 7)
tube('9', (0, 0, -10.4), (0, 0, -11.6), 1.5, .2, 8, 32, 1.75)
ball('7', (0, 0, -12.6), 1.45, 9)
ball('6', (.7, 0, -12.4), .7, 10)
for a in range(3):
    t = a * 2.0944 + math.pi  # le meme dessin des deux cotes de la lame
    curve('9', [(1.5 * math.cos(t), 1.5 * math.sin(t), -11.4), (1.75 * math.cos(t), 1.75 * math.sin(t), -12.8), (.6 * math.cos(t), .6 * math.sin(t), -14.2)], .4, 11, r2=.18)
res['dague_fp'] = cut((-5, -3.5, 15), (10, 7, 30), 1)
step = 2.0
res['dague'] = cut((-2.5 * step, -1.5 * step, 7.5 * step), (5, 3, 15), step)
if RENDER:
    bpy.ops.wm.save_as_mainfile(filepath=OUT + '/dague.blend')
    picture(OUT + '/dague.png', (.4, 0, -.4), (24, -52, 12), -15.2, 62, (760, 960), 36, 1.3)
store('dague', res)
