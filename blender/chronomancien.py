"""Chronomancien : baton-aiguille, cadran et son aiguille, manteau-cadran.
usage : blender --background --factory-startup --python chronomancien.py -- <dossier de sortie> [sans rendu]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atelier import *

PI = math.pi


def on_ring(a, r):
    return r * math.cos(a), r * math.sin(a)


# --- baton : une aiguille d'horloge de deux metres, 1 unite = 1 voxel en main (hauteur 0 au milieu) -----------
def staff():
    tube('i', (0, 0, -21), (0, 0, 13), .92, .1, 2, 24)
    for z in range(-18, 13, 3):  # ligature de cuir et de laiton, en spirale
        ringed('J' if z % 2 else 'I', (0, 0, z), .95, .22, 3)
    for z in (-7.5, 3.5):
        tube('c', (0, 0, z - .8), (0, 0, z + .8), 1.35, .15, 4)
        ringed('B', (0, 0, z), 1.35, .3, 5)
    # cadran ajoure au sommet
    ringed('B', (0, 0, 16), 3.9, .55, 6, 'x')
    ringed('c', (0, 0, 16), 2.7, .3, 5, 'x')
    for i in range(12):
        c, s = on_ring(i * PI / 6, 3.3)
        box('Q' if i % 3 == 0 else 'D', -.35, .35, c - .3, c + .3, 16 + s - .3, 16 + s + .3, .05, 7)
    ball('H', (0, 0, 16), 1.35, 8)
    ball('Q', (0, 0, 16), .8, 9)
    # la pointe en fer de lance, quatre ailettes : belle sous tous les angles
    blade = [(0, 27), (1.1, 24.4), (2.1, 22.2), (1.4, 20.6), (.7, 19.8), (-.7, 19.8), (-1.4, 20.6), (-2.1, 22.2), (-1.1, 24.4)]
    prism('B', blade, -.45, .45, 6, .15, plane='yz')
    prism('c', [(a * .8, b) for a, b in blade], -.45, .45, 5, .15, plane='xz')
    tube('Q', (0, 0, 20.4), (0, 0, 25), .55, 0, 7, 12, .1)
    tube('c', (0, 0, 11.4), (0, 0, 13.2), 1.7, .2, 6, 24, 1.1)
    # contrepoids : le croissant d'un balancier
    tube('c', (0, 0, -21.4), (0, 0, -19.4), 1.5, .2, 5)
    ringed('B', (0, 0, -23.6), 1.9, .5, 6, 'x')
    ball('h', (0, 0, -23.6), 1.0, 7)


fresh()
staff()
bpy.ops.wm.save_as_mainfile(filepath=OUT + '/baton.blend')
res = {'baton_fp': cut((-2.5, -5.5, 27), (5, 11, 53), 1), 'baton': cut((-2.5 * 1.8, -2.5 * 1.8, 27), (5, 5, 30), 1.8)}
if RENDER:
    picture(OUT + '/baton.png', (0, 0, 9), (46, -24, 18), -26.5, 40, (720, 900), 40)

# --- cadran au sol et son aiguille, vus du dessus : +x = midi -------------------------------------------------------
fresh()
ringed('B', (0, 0, 0), 15.2, 1.0, 3)
ringed('i', (0, 0, 0), 12.6, .75, 2)
ringed('H', (0, 0, 0), 13.7, .6, 4)
for i in range(60):
    c, s = on_ring(i * PI / 30, 10.8)
    if i % 5 == 0:
        a = i * PI / 30
        n = 3 if i % 15 == 0 else 1
        for k in range(n):
            q = a + (k - (n - 1) / 2) * .11
            tube('Q' if n == 3 else 'B', (8.0 * math.cos(q), 8.0 * math.sin(q), 0), (11.2 * math.cos(q), 11.2 * math.sin(q), 0), .62, 0, 5, 10)
    elif i % 5 != 0:
        ball('h', (c, s, 0), .55, 4)
for i in range(4):  # rouages au coeur
    c, s = on_ring(i * PI / 2 + PI / 4, 4.6)
    ringed('c', (c, s, 0), 1.8, .6, 2)
ringed('B', (0, 0, 0), 2.6, .7, 4)
res['cadran'] = cut((-16.5, -16.5, .5), (33, 33, 1), 1)
fresh()
for reach, wide, key in ((13.5, 1.0, 'Q'), (8.5, 1.5, 'H')):  # grande et petite aiguille
    turn = 0 if key == 'Q' else 2 * PI / 3
    pts = [(-2.5, 0), (-1, wide * .8), (reach * .62, wide * .45), (reach * .72, wide * 1.5), (reach * .82, wide * .9), (reach, 0)]
    pts = pts + [(x, -y) for x, y in pts[-2:0:-1]]
    pts = [(x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn)) for x, y in pts]
    prism(key, pts[::-1], -.5, .5, 5 if key == 'Q' else 4, .05, plane='xy')
ball('B', (0, 0, 0), 1.6, 7)
res['aiguille'] = cut((-16.5, -16.5, .5), (33, 33, 1), 1)

# --- le cadran brode au dos du manteau, face aux x negatifs ------------------------------------------------------------
fresh()
ringed('B', (0, 0, 0), 3.4, .55, 3, 'x')
ball('H', (0, 0, 0), .7, 5)
box('Q', -.4, .4, -.35, .35, 0, 2.9, .05, 4)
box('H', -.4, .4, 0, 2.2, -.35, .35, .05, 4)
res['broderie'] = cut((-.5, -4.5, 4.5), (1, 9, 9), 1)
store('chronomancien', res)
