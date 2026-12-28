"""Serviteurs du Thanaturge : le Gardien et le Veilleur, sculptes debout puis decoupes membre par membre.
usage : blender --background --factory-startup --python thanaturge.py -- <dossier de sortie> [sans rendu]
Chaque membre garde le centre de son modele d'origine ; repere du corps : +x = devant, y = largeur, +z = haut, torse en 0."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atelier import *

PI = math.pi
# membre -> centre dans le corps, taille de sa boite
SHAPE = {'tete': ((0, 0, 7.5), (12, 13, 16)), 'torse': ((0, 0, 0), (12, 13, 13)), 'brasD': ((0, 4.4, -1.5), (8, 7, 11)), 'brasDplie': ((0, 4.4, -1.5), (9, 8, 8)),
         'brasG': ((0, -4.4, -1.5), (8, 7, 11)), 'brasGplie': ((0, -4.4, -1.5), (9, 8, 8)), 'jambe': ((0, 1.5, -8.5), (7, 6, 11))}
# trajet des bras, dans leur boite : epaule, coude, poignet, main (memes prises d'arme que les squelettes du jeu)
ARM = [(-.5, -.9, 4.3), (-1.3, .2, 1.9), (-1.2, .6, .4), (.4, .2, -1.7), (2.1, -.5, -3.8)]
BENT = [(-1.9, -1.3, 2.6), (-1.9, -.2, 1.0), (-1.5, .3, -.4), (.6, .3, -1.4), (2.7, -.5, -.6)]


class At:
    """dessine dans le repere d'un membre"""
    def __init__(self, part):
        self.o, self.tag = Vector(SHAPE[part][0]), part

    def p(self, v):
        return tuple(self.o + Vector(v))

    def box(self, k, x0, x1, y0, y1, z0, z1, order=0, bevel=.12, **kw):
        o = self.o
        return box(k, o.x + x0, o.x + x1, o.y + y0, o.y + y1, o.z + z0, o.z + z1, bevel, order, tag=self.tag, **kw)

    def tube(self, k, a, b, r, order=0, r2=None, bevel=.05, sides=20):
        return tube(k, self.p(a), self.p(b), r, bevel, order, sides, r2, self.tag)

    def ball(self, k, at, r, order=0, stretch=(1, 1, 1)):
        return ball(k, self.p(at), r, order, self.tag, stretch)

    def curve(self, k, pts, r, order=0, r2=None):
        curve(k, [self.p(v) for v in pts], r, order, self.tag, r2)

    def ring(self, k, at, r, t, order=0, axis='z'):
        return ringed(k, self.p(at), r, t, order, axis, self.tag)

    def prism(self, k, pts, y0, y1, order=0, plane='xz', bevel=.08):
        o = self.o
        off = {'xz': (o.x, o.z, o.y), 'yz': (o.y, o.z, o.x), 'xy': (o.x, o.y, o.z)}[plane]
        return prism(k, [(a + off[0], b + off[1]) for a, b in pts], y0 + off[2], y1 + off[2], order, bevel, self.tag, plane)

    def flame(self, at, h, r, order=20, lean=-.3):
        x, y, z = at
        self.curve('t', [(x, y, z), (x + lean * h * .3, y, z + h * .45), (x + lean * h, y, z + h)], r, order, .15)
        self.curve('T', [(x + .1, y, z), (x + lean * h * .25, y, z + h * .4), (x + lean * h * .7, y, z + h * .75)], r * .72, order + 1, .1)
        self.ball('C', (x + .1, y, z + r * .5), r * .5, order + 2)


def guardian():
    h = At('tete')  # heaume ouvert sur un crane, deux cornes, une flamme d'ame pour cimier
    h.ball('O', (0, 0, .3), 2.75, 1, (1.05, .95, 1))
    h.box('O', .5, 2.9, -1.9, 1.9, -2.2, .6, 2)
    h.box('o', .6, 2.8, -1.4, 1.4, -3.9, -2.4, 2)                   # machoire
    h.box('q', 2.35, 3.05, -1.4, 1.4, -2.5, -2.0, 6)                # dents
    for y in (-1.2, 0, 1.2):
        h.box('O', 2.5, 3.1, y - .35, y + .35, -3.1, -1.8, 7, .03)
    for s in (-1, 1):
        h.box('K', 1.9, 3.0, min(.5 * s, 2.5 * s), max(.5 * s, 2.5 * s), -1.0, 1.0, 8, .15)  # orbites, alignees sur les voxels
        h.box('C', 2.0, 3.15, 2 * s - .5, 2 * s + .5, -.35, .75, 12, .2)
        h.box('T', 2.0, 3.1, 1 * s - .3, 1 * s + .3, -.2, .4, 11, .05)
    h.box('K', 2.6, 3.2, -.45, .45, -1.6, -.5, 7, .02)              # nez
    h.prism('s', [(-3.4, -2.2), (-3.5, 1.6), (-2.2, 3.4), (.6, 3.7), (2.6, 2.6), (2.9, 1.2), (.4, 1.2), (.2, -2.2)], -3.3, 3.3, 3, bevel=.6)
    h.box('S', 1.6, 3.5, -3.4, 3.4, 1.0, 1.95, 9, .2)               # bandeau
    h.box('S', 2.7, 3.6, -.5, .5, -.6, 1.4, 9, .1)                  # nasal
    h.box('p', 3.1, 3.7, -.5, .5, 1.0, 2.6, 10, .1)
    for s in (-1, 1):
        h.prism('S', [(-.2, 1.2), (1.9, 1.2), (2.4, -.6), (1.4, -3.2), (.2, -2.6)], min(2.5 * s, 3.4 * s), max(2.5 * s, 3.4 * s), 9, bevel=.12)
        h.curve('q', [(-.4, 2.9 * s, 2.0), (-.8, 4.6 * s, 2.6), (-.2, 5.5 * s, 4.4)], 1.05, 10, .8)  # cornes de belier dressees
        h.curve('O', [(-.2, 5.5 * s, 4.4), (.8, 5.6 * s, 6.0), (2.0, 5.0 * s, 7.4)], .8, 11, .3)
        h.ball('S', (-.3, 3.1 * s, 1.9), 1.15, 9)
    h.box('S', -3.2, 2.4, -.6, .6, 3.2, 4.2, 8, .2)                 # arete
    h.flame((.6, 0, 4.0), 3.4, .95, lean=-.5)
    h.flame((-1.6, 0, 3.8), 2.6, .8, lean=-.6)

    t = At('torse')  # cage de cotes ouverte sur l'ame, spallieres a piques, tabard
    for i, (z, w, d) in enumerate(((2.6, 2.9, 2.2), (.9, 3.0, 2.5), (-.8, 2.6, 2.2))):
        for s in (-1, 1):
            t.curve('O' if i % 2 == 0 else 'o', [(-2.0, .5 * s, z + .5), (-1.2, w * s, z + .3), (.6, (w + .1) * s, z), (d, 1.7 * s, z - .3)], .62, 6, .5)
    t.tube('o', (-2.1, 0, 5.0), (-2.1, 0, -5.0), .85, 5)
    for z in (4, 2, 0, -2, -4):
        t.box('q', -3.3, -2.0, -.5, .5, z - .45, z + .45, 6, .1)
    t.ball('t', (0, 0, .9), 2.0, 2)
    t.ball('T', (.2, 0, .9), 1.6, 3)
    t.ball('C', (.5, 0, .9), 1.1, 4)
    t.box('s', -2.4, 2.4, -2.7, 2.7, 3.6, 5.4, 7, .5)               # gorgerin
    t.box('S', 1.5, 2.9, -1.9, 1.9, 3.1, 4.6, 8, .3)
    t.ball('T', (2.8, 0, 3.9), .6, 12)
    for s in (-1, 1):
        t.ball('s', (0, 4.0 * s, 3.8), 2.35, 8, (1.05, .95, .85))   # spalliere
        t.ball('S', (0, 4.2 * s, 4.6), 2.05, 9, (1.05, .95, .7))
        t.ring('k', (0, 4.1 * s, 3.2), 2.15, .3, 10)
        t.tube('O', (0, 4.6 * s, 5.4), (-.2, 5.7 * s, 6.5), .6, 11, .1)
    t.box('k', -2.3, 2.4, -2.7, 2.7, -3.2, -2.1, 7, .2)             # ceinture
    t.box('S', 1.9, 2.9, -.8, .8, -3.3, -2.0, 9, .15)
    t.box('C', 2.6, 3.1, -.4, .4, -2.95, -2.35, 12, .05)
    t.prism('V', [(-1.6, -3.0), (1.6, -3.0), (1.7, -5.7), (.6, -5.2), (0, -6.6), (-.6, -5.2), (-1.7, -5.7)], 1.6, 2.75, 6, 'yz')
    t.prism('v', [(-2.4, -3.0), (2.4, -3.0), (2.6, -5.2), (1.4, -4.6), (0, -6.0), (-1.4, -4.6), (-2.6, -5.2)], -2.6, -1.7, 6, 'yz')
    for s in (-1, 1):
        t.box('s', -1.4, 1.5, 2.1 * s - .5, 2.1 * s + .5, -4.8, -3.0, 6, .15)

    for part, path in (('brasD', ARM), ('brasDplie', BENT)):
        a = At(part)
        a.curve('O', path[:3], .85, 3)
        a.curve('o', path[2:], .7, 3)
        a.ball('T', path[2], 1.05, 5)
        a.ring('S', path[2], 1.05, .35, 6, 'y')
        m, e = Vector(path[3]), Vector(path[4])
        w = Vector(path[2]) + (m - Vector(path[2])) * .55
        a.tube('S', tuple(w), tuple(m + (e - m) * .35), 1.25, 7, 1.05)   # gantelet
        a.tube('s', tuple(w), tuple(w + (m - w) * .3), 1.5, 8)
        a.ball('O', tuple(e), .95, 9)
        a.box('o', e.x + .2, e.x + 1.0, e.y - .8, e.y + .8, e.z - 1.0, e.z + .2, 9, .1)
    j = At('jambe')
    j.tube('o', (-.6, 0, 4.6), (-.4, 0, 1.6), .95, 3)
    j.box('s', -1.6, 1.0, -1.2, 1.2, 2.2, 4.4, 5, .3)
    j.ball('S', (.3, 0, 1.2), 1.35, 7)                              # genouillere
    j.tube('p', (1.0, 0, 1.2), (2.1, 0, 1.7), .55, 8, .1)
    j.tube('s', (-.5, 0, .6), (-.4, 0, -3.2), 1.15, 5, 1.3)
    j.box('S', .2, 1.1, -.7, .7, -3.0, .4, 6, .15)
    j.box('S', -1.6, 1.4, -1.35, 1.35, -4.5, -3.0, 6, .3)
    j.box('O', 1.2, 2.6, -1.3, 1.3, -4.5, -3.6, 7, .25)


def watcher():
    h = At('tete')  # capuche pointue et vide ; seuls deux yeux d'ame y brulent
    h.prism('v', [(-3.2, -3.2), (-3.7, .4), (-3.0, 2.8), (-1.2, 3.9), (1.4, 3.7), (3.0, 2.2), (3.2, .6), (2.6, -1.4), (2.4, -3.2)], -3.3, 3.3, 2, bevel=1.1)
    h.curve('v', [(-1.0, 0, 3.0), (-3.2, 0, 4.4), (-4.9, 0, 4.2), (-5.4, 0, 2.6)], 1.75, 3, .55)    # la pointe retombe en arriere
    h.ball('T', (-5.3, 0, 2.0), .75, 9)
    h.box('K', 1.2, 3.6, -1.9, 1.9, -2.6, 1.9, 6, .5)
    for s in (-1, 1):
        h.curve('V', [(3.0, .4 * s, 2.7), (3.2, 2.2 * s, 1.6), (3.1, 2.6 * s, -.4), (2.6, 2.1 * s, -2.9)], .68, 8, .6)  # ourlet
        h.box('C', 2.9, 3.85, 1 * s - .55, 1 * s + .55, 0, 1.0, 12, .1)
        h.box('T', 2.9, 3.75, 1 * s - .55, 1 * s + .55, -1.0, 0, 11, .1)
    h.box('O', 2.9, 4.2, -.5, .5, 1.6, 3.6, 10, .1)                 # croc d'os au front
    h.tube('O', (3.5, 0, 3.2), (4.3, 0, 5.2), .6, 10, .15)
    for s in (-1, 1):
        h.tube('o', (2.4, 1.8 * s, 2.7), (2.9, 2.4 * s, 4.5), .55, 10, .15)
    h.box('w', -2.9, 2.2, -3.0, 3.0, -4.2, -2.9, 1, .5)             # col

    t = At('torse')  # pelerine en lambeaux, carquois d'ames, lanterne
    t.prism('w', [(-1.9, 4.4), (1.9, 4.4), (2.1, -2.4), (2.6, -5.8), (-2.7, -5.8), (-2.2, -2.4)], -2.6, 2.6, 2, bevel=.5)
    t.prism('n', [(2.0, 2.0), (2.4, 2.0), (2.8, -5.6), (2.0, -5.6)], -1.3, 1.3, 4)
    for z in (-1.0, -3.0, -5.0):
        t.box('T', 2.3, 3.1, -.5, .5, z - .5, z + .5, 9, .05)       # runes
    t.prism('v', [(-3.0, 1.0), (-2.3, 5.0), (1.9, 5.0), (2.9, 1.2), (2.2, .4), (-2.4, .2)], -4.3, 4.3, 5, bevel=.7)
    for i, y in enumerate((-3.8, -2.1, 2.1, 3.8)):                   # bords dechires
        t.prism('V', [(y - .8, 1.6), (y + .8, 1.6), (y + (.4 if i % 2 else -.4), -1.2)], 1.8, 2.8, 6, 'yz')
    t.prism('w', [(-3.2, 3.0), (3.2, 3.0), (3.0, -4.4), (1.8, -3.4), (.6, -5.6), (-.6, -3.8), (-1.8, -5.6), (-3.0, -3.8)], -3.4, -2.3, 6, 'yz')
    t.ball('O', (2.7, 0, 3.6), 1.05, 10)                            # agrafe : un petit crane
    for s in (-1, 1):
        t.box('K', 3.3, 3.9, .5 * s - .28, .5 * s + .28, 3.4, 3.95, 12, .02)
    t.box('k', -2.5, 2.6, -2.8, 2.8, -2.4, -1.4, 6, .2)
    t.box('o', 2.2, 3.0, .7, 1.7, -2.5, -1.3, 8, .1)
    t.tube('4', (-3.4, 1.9, -2.6), (-3.8, -1.8, 3.6), 1.15, 8)      # carquois en travers du dos
    t.tube('q', (-3.72, -1.35, 2.9), (-3.82, -1.9, 3.8), 1.4, 9)
    for dy, dz in ((-.5, .2), (.4, .5), (0, -.3)):
        t.tube('o', (-3.8, -1.8 + dy, 3.6), (-4.0, -2.9 + dy, 5.4 + dz), .3, 9)
        t.ball('C', (-4.0, -3.0 + dy, 5.6 + dz), .55, 12)
    x, y = 1.6, 4.3                                                 # lanterne d'ame a la hanche
    t.tube('c', (x, y - 1.4, -1.8), (x, y, -1.8), .3, 8)
    t.box('c', x - 1, x + 1, y - 1, y + 1, -3.0, -2.2, 9, .15)
    t.box('T', x - .8, x + .8, y - .8, y + .8, -4.8, -3.0, 8, .1)
    t.ball('C', (x, y, -3.9), .95, 10)
    t.box('c', x - 1, x + 1, y - 1, y + 1, -5.6, -4.8, 9, .15)

    for part, path in (('brasD', ARM), ('brasDplie', BENT)):
        a = At(part)
        a.curve('v', path[:3], 1.15, 3, 1.2)
        a.curve('v', path[2:4], 1.2, 3, 1.6)
        m, e = Vector(path[3]), Vector(path[4])
        k = m + (e - m) * .3
        a.tube('V', tuple(m), tuple(k), 1.7, 5, 1.75)               # manche evasee, ourlee de lumiere
        a.tube('T', tuple(k), tuple(k + (e - m) * .1), 1.55, 4)
        a.prism('w', [(m.x - 1.2, m.z - .8), (m.x + .8, m.z - .8), (m.x - .8, m.z - 2.6)], m.y - .5, m.y + .5, 4)
        a.tube('o', tuple(m), tuple(e), .6, 6)
        a.ball('O', tuple(e), .9, 9)
    j = At('jambe')
    j.prism('w', [(-1.6, 4.6), (1.5, 4.6), (1.9, -1.6), (.9, -.9), (.2, -2.6), (-.7, -1.2), (-1.8, -2.4)], -1.6, 1.6, 3, bevel=.3)
    j.prism('v', [(1.0, 4.4), (1.8, 4.4), (2.2, -1.4), (1.3, -.6)], -1.2, 1.2, 5)
    j.tube('o', (-.5, 0, 0), (-.4, 0, -3.4), .8, 2)
    j.box('k', -1.4, 1.2, -1.2, 1.2, -4.5, -2.8, 5, .3)
    j.box('n', 1.0, 2.5, -1.1, 1.1, -4.5, -3.5, 6, .25)


res = {}
for who, make in (('gardien', guardian), ('veilleur', watcher)):
    fresh()
    make()
    for part, (at, size) in SHAPE.items():
        if part in ('brasG', 'brasGplie'):
            continue
        start = (at[0] - size[0] / 2, at[1] - size[1] / 2, at[2] + size[2] / 2)
        res['%s_%s' % (who, part)] = cut(start, size, 1, lambda t, p=part: t == p)
    if RENDER:  # le corps entier : bras gauche et jambe droite en reflet, un bras plie
        for o, key, order, tag in list(parts):
            if tag == 'brasD':
                o.hide_render = who == 'veilleur'
            if tag == 'brasDplie':
                o.hide_render = who == 'gardien'
            if tag in ('brasD', 'brasDplie', 'jambe'):
                twin = o.copy()
                twin.data = o.data.copy()
                bpy.context.scene.collection.objects.link(twin)
                from mathutils import Matrix
                twin.matrix_world = Matrix.Diagonal((1, -1, 1, 1)) @ o.matrix_world
                twin.hide_render = tag == ('brasDplie' if who == 'gardien' else 'brasD')
        bpy.ops.wm.save_as_mainfile(filepath=OUT + '/%s.blend' % who)
        picture(OUT + '/%s.png' % who, (0, 0, .5), (52, -30 if who == 'gardien' else 30, 14), -13.2, 44, (760, 960), 36, 1.25)
store('thanaturge', res)
