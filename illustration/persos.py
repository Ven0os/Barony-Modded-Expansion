"""Les deux classes et les serviteurs, montes d'apres les positions relevees en jeu (scene_*.csv)."""
import math
from voxels import *


def warm(c):  # flammes et or : lumineux
    r, g, b = c; return 1.0 if r > .85 and g > .3 and b < .62 else .9 if r > .9 and g > .85 else 0
def soul(c):
    r, g, b = c; return 1.5 if g > .5 and g > r * 1.25 else 0
def skin(c):  # peau eclaircie : en jeu la lumiere du joueur la rend claire
    r, g, b = c; return tuple(.45 * q + .55 * p for q, p in zip(c, (.93, .70, .52))) if r > .45 and r > g > b and g / r < .82 else c
def gold(c): return .9


def sanctifier(W, armL=(0, 0, 0), armR=(0, 0, 0), legL=0, legR=0, head=(0, 0), bent=(False, False), halo=True):
    """armL/armR = (yaw, pitch, roll) ; en degres. L = cote gauche a l'ecran vu de face"""
    d = math.radians; hy, hp = map(d, head); steel, cloth = material(.6), material(.7)
    H = limb((0, 0, 0), hy, hp)
    put(model(342, cloth, None, skin), W @ H @ limb((0, 0, 0), 0, 0, 0, (0, 0, -1.5)))
    put(model(2455, steel), W @ H @ limb((0, 0, 0), 0, 0, math.pi / 2, (-.25, -3, .5), 1.01))
    if halo: put(model(2413, material(.4), gold), W @ H @ limb((0, 0, -6.3), 0, 0, 0, (0, 0, 0), .7))
    put(model(2442, steel), W @ limb((-.25, 0, 2.5)))
    put(model(2451, steel), W @ limb((.25, 1, 5), 0, d(legR), 0, (0, 0, 2)))
    put(model(2452, steel), W @ limb((.25, -1, 5), 0, d(legL), 0, (0, 0, 2)))
    out = []
    for (y, p, r), side, m, b in ((armR, 1, 2437, bent[1]), (armL, -1, 2438, bent[0])):
        M = W @ limb((-.2, 2.5 * side, 1.5), d(y), d(p), d(r), (.75 if b else 0, .15 * side, .75 if b else 1.5))
        put(model(m + 2 if b else m, material(.5), warm), M); out.append(W @ limb((-.2, 2.5 * side, 1.5), d(y), d(p), d(r)))
    return out


def thanaturge(W, armL=(0, 0, 0), armR=(0, 0, 0), legL=0, legR=0, head=(0, 0), bent=(True, True), bow=(0, .25), quiver=True, bow_side=1, torso=106):
    d = math.radians; hy, hp = map(d, head); cloth = material(.75); H = limb((0, 0, 0), hy, hp)
    put(model(332, cloth, None, skin), W @ H @ limb((0, 0, 0), 0, 0, 0, (0, 0, -1.5)))
    put(model(2446, cloth, lambda c: soul(c) * .22), W @ H @ limb((0, 0, 0), 0, 0, math.pi / 2, (-.5, -2.5, .5), 1.01))
    put(model(torso, cloth), W @ limb((-.25, 0, 2.5)))
    put(model(2447, cloth, soul), W @ limb((-1, 0, 0), math.pi / 2, 0, 0, (0, .5, 3.75), 1.01))
    put(model(148, cloth), W @ limb((.25, 1, 5), 0, d(legR), 0, (0, 0, 2)))
    put(model(150, cloth), W @ limb((.25, -1, 5), 0, d(legL), 0, (0, 0, 2)))
    if quiver: put(model(2293, cloth), W @ limb((-1.45, -2.25, 1.22), 0, 0, 0, (2, 0, 3), 1.05))
    out = []
    for (y, p, r), side, m, b in ((armR, 1, 111, bent[1]), (armL, -1, 112, bent[0])):
        M = W @ limb((-.2, 2.5 * side, 1.5), d(y), d(p), d(r), (.75 if b else 0, .15 * side, .75 if b else 1.5)); put(model(m, cloth), M)
        out.append(W @ limb((-.2, 2.5 * side, 1.5), d(y), d(p), d(r)))
    if bow is not None: put(model(2444, material(.5), soul), out[0 if bow_side == 1 else 1] @ limb((0, 0, 0), d(bow[0]), bow[1], 0, (1, 0, 1.25)))
    return out


def servant(W, kind='gardien', armL=0, armR=0, legs=(0, 0), head=(0, 0)):
    d = math.radians; g = kind == 'gardien'; mat = material(.6); hy, hp = map(d, head); H = limb((0, 0, 0), hy, hp)
    b = 2417 if g else 2424
    put(model(b, mat, soul), W @ H @ limb((0, 0, 0), 0, 0, 0, (0, 0, -1.5))); put(model(b + 1, mat, soul), W @ limb((-.125, 0, 2)))
    for s, a in ((1, legs[0]), (-1, legs[1])): put(model(b + 6, mat, soul), W @ limb((.125, s, 4), 0, d(a), 0, (0, 0, 2)))
    if g:
        A = W @ limb((-.1, 2, .6), 0, d(armR)); put(model(2420, mat, soul), A @ limb((0, 0, 0), 0, 0, 0, (1, 0, 1))); put(model(9, material(.35, .5)), A @ limb((.25, 0, -.5), 0, .25, 0, (2.2, 0, 0)))
        put(model(2422, mat, soul), W @ limb((-.1, -2, .6), d(-22), d(armL), 0, (1, 0, 1))); put(model(12, mat), W @ limb((-.1, -3, 2.5), d(-30), 0, 0, (1.85, .5, 0)))
    else:
        A = W @ limb((-.1, 2, .6), 0, d(armR)); put(model(2427, mat, soul), A @ limb((0, 0, 0), 0, 0, 0, (1, 0, 1))); put(model(13, mat), A @ limb((.25, 0, -.5), 0, .25, 0, (2.2, 0, 0)))
        put(model(2428, mat, soul), W @ limb((-.1, -2, .6), 0, d(armL), 0, (0, 0, 2)))


def skeleton(W, armL=(0, 0), armR=(0, 0), legs=(0, 0), head=(0, 0), axe=None):
    """squelette du jeu ; arm = (pitch, roll)"""
    d = math.radians; hy, hp = map(d, head); m = material(.7); put(model(229, m), W @ limb((0, 0, 0), hy, hp, 0, (0, 0, -1.5))); put(model(230, m), W @ limb((-.25, 0, 2.5)))
    for s, i, a in ((1, 236, legs[0]), (-1, 235, legs[1])): put(model(i, m), W @ limb((.25, s, 5), 0, d(a), 0, (0, 0, 2)))
    A = W @ limb((-.2, 2.5, 1.5), 0, d(armR[0]), d(armR[1])); put(model(233, m), A @ limb((0, 0, 0), 0, 0, 0, (0, 0, 2)))
    if axe: put(model(axe, m), A @ limb((0, 0, 3.6), 0, math.pi / 2 * .1, 0, (2.2, 0, 0)))
    put(model(231, m), W @ limb((-.2, -2.5, 1.5), 0, d(armL[0]), d(armL[1]), (0, 0, 2)))


def steel_eye(c):  # yeux et lampes de l'automate, canon du fusil
    r, g, b = c; return 1.3 if b > .75 and g > .5 and b > r * 1.25 else 0
def rose(c):
    r, g, b = c; return .9 if r > .7 and b > .5 and g < r * .85 else 0
def blood(c):
    r, g, b = c; return .55 if r > .6 and g < .38 and b < .45 else 0
def dusk(c):  # peau foncee, un peu eclaircie comme sous la lumiere du joueur
    r, g, b = c; return tuple(min(1, q * 1.45 + .05) for q in c) if r > g > b and r - b > .08 else c


def echo(c):  # l'Echo : une silhouette rose et or, comme en jeu
    t = min(1, 1.5 * (c[0] * .4 + c[1] * .4 + c[2] * .2)); return tuple(a + (b - a) * t for a, b in zip((.36, .14, .34), (1, .74, .86)))


def felt(c):  # feutre et drap, un peu eclaircis comme sous la lumiere du joueur
    return tuple(min(1, .01 + 1.35 * q) for q in c)


def fusilier(W, armR=(0, -84, 0), armL=(-34, -78, 0), legR=0, legL=0, head=(0, 0), gun=0):
    """l'automate et son fusil, tenu a deux mains ; armes en (yaw, pitch, roll)"""
    d = math.radians; hy, hp = map(d, head); m = material(.45, .35)
    put(model(770, m, steel_eye), W @ limb((0, 0, 0), hy, hp, 0, (0, 0, -1.5))); put(model(743, m, steel_eye), W @ limb((-.25, 0, 2.25)))
    legs = material(.8); put(model(2588, legs, None, felt), W @ limb((.25, 1, 5), 0, d(legR), 0, (0, 0, 2))); put(model(2589, legs, None, felt), W @ limb((.25, -1, 5), 0, d(legL), 0, (0, 0, 2)))  # pantalon et bottes
    put(model(747, m, steel_eye), W @ limb((-.2, 2, .85), d(armR[0]), d(armR[1] + 90), d(armR[2]), (1, .25, 1)))
    put(model(746, m, steel_eye), W @ limb((-.2, -2, .85), d(armL[0]), d(armL[1] + 90), d(armL[2]), (1, -.25, 1)))
    cloth = material(.8); put(model(2569, cloth, None, felt), W @ limb((0, 0, 0), hy, hp) @ limb((0, 0, 0), 0, 0, math.pi / 2, (-.25, -3.5, .5), 1.01)); put(model(2570, cloth, None, felt), W @ limb((-.25, 0, 2.5), 0, 0, 0, (0, 0, 0), 1.03))
    G = W @ limb((-.2, 2, 1.85), d(armR[0]), d(armR[1] + 90 + gun), 0, (4.1, -.1, 0)); put(model(2461, material(.35, .3), steel_eye), G); return G


def night(c):  # la tenue nocturne reste noire, mais ses plis se lisent sur le fond sombre
    return (.006, .005, .012) if max(c) < .0005 else tuple(.05 + 1.75 * q for q in c) if max(c) < .2 else c  # le creux de la capuche reste noir


def assassin(W, armR=(0, 0, 0), armL=(0, 0, 0), legR=0, legL=0, head=(0, 0), bent=(True, True), blades=(0, 0)):
    d = math.radians; hy, hp = map(d, head); cloth = material(.62); H = limb((0, 0, 0), hy, hp)
    put(model(114, cloth, lambda c: .3 if c[0] > .45 and c[0] > c[2] else 0, skin), W @ H @ limb((0, 0, 0), 0, 0, 0, (0, 0, -1.5))); put(model(2485, cloth, lambda c: 1.6 if min(c) > .7 else 0, night), W @ H @ limb((0, 0, 0), 0, 0, math.pi / 2, (-.5, -2.5, .5), 1.01))
    put(model(2486, cloth, None, night), W @ limb((-.25, 0, 2.5))); put(model(2499, cloth, None, night), W @ limb((-1, 0, 0), math.pi / 2, 0, 0, (0, .5, 3.75), 1.01))
    put(model(2495, cloth, None, night), W @ limb((.25, 1, 5), 0, d(legR), 0, (0, 0, 2))); put(model(2496, cloth, None, night), W @ limb((.25, -1, 5), 0, d(legL), 0, (0, 0, 2)))
    out = []
    for (y, p, r), side, m, b, tilt in ((armR, 1, 2489, bent[1], blades[1]), (armL, -1, 2490, bent[0], blades[0])):
        A = W @ limb((-.2, 2.5 * side, 1.5), d(y), d(p), d(r)); put(model(m + 2 if b else m, cloth, None, night), A @ limb((0, 0, 0), 0, 0, 0, (.75 if b else 0, .15 * side, .75 if b else 1.5)))
        # la poignee dans la main, le tranchant dehors : la dague gauche est le reflet de la droite
        hand = A @ (Vector((2.2, -.1 * side, -2.2)) if b else Vector((.2, -.1 * side, -4.4)))
        lean, out_, spin = (tuple(tilt) + (0,))[:3]; turn = W.to_3x3().normalized().to_4x4()
        D = Matrix.Translation(hand) @ turn @ limb((0, 0, 0), 0, d(lean), d(out_ * side)) @ limb((0, 0, 0), (0 if side == 1 else math.pi) + d(spin * side), 0, 0, (0, 0, -2.6))
        put(model(2467, material(.3, .4), lambda c: .06 if min(c) > .7 else 0), D); out.append(D)
    return out


def chronomancer(W, armR=(0, 0, 0), armL=(0, 0, 0), legR=0, legL=0, head=(0, 0), bent=(True, True), staff=0, mat=None, glow=None, face=372, torso=2820, legs=(2829, 2830), sleeves=(2823, 2824), hat=2819):
    d = math.radians; hy, hp = map(d, head); cloth = mat or material(.7); g = glow or rose; tint = echo if glow else velour; H = limb((0, 0, 0), hy, hp)
    if hat: put(model(hat, cloth, g, tint), W @ H @ limb((0, 0, 0), 0, 0, math.pi / 2, (-.35, -5.5, 0), 1.01))  # la tenue-cadran
    put(model(face, cloth, glow, echo if glow else dusk), W @ H @ limb((0, 0, 0), 0, 0, 0, (0, 0, -1.5))); put(model(torso, cloth, glow, tint), W @ limb((-.25, 0, 2.5)))
    put(model(2481, cloth, g, tint), W @ limb((-1, 0, 0), math.pi / 2, 0, 0, (0, .5, 3.75), 1.01))
    put(model(legs[0], cloth, glow, tint), W @ limb((.25, 1, 5), 0, d(legR), 0, (0, 0, 2))); put(model(legs[1], cloth, glow, tint), W @ limb((.25, -1, 5), 0, d(legL), 0, (0, 0, 2)))
    for (y, p, r), side, m, b in ((armR, 1, sleeves[0], bent[1]), (armL, -1, sleeves[1], bent[0])):
        A = W @ limb((-.2, 2.5 * side, 1.5), d(y), d(p), d(r)); put(model(m + 2 if b else m, cloth, g, tint), A @ limb((0, 0, 0), 0, 0, 0, (.75 if b else 0, .15 * side, .75 if b else 1.5)))
        if side == 1: S = A @ limb((.5, 0, -1.5), 0, .25 + d(staff), 0, (1.5, -.05, -.5)); put(model(2479, cloth, g, tint), S)
    return S


def amber(c):  # veines d'ambre et regard du Colosse
    r, g, b = c; return 1.7 if r > .75 and g > .4 and b < r * .62 else 0
def basalt(c):  # la pierre, un peu eclaircie : en jeu la lumiere du joueur la rend grise
    r, g, b = c; return c if amber(c) else tuple(min(1, .035 + 1.7 * q) for q in c)


def colossus(W, armR=(0, 0, 0), armL=(0, 0, 0), legR=0, legL=0, head=(0, 0), bent=(True, False), mace=0, shield=(0, 0)):
    d = math.radians; hy, hp = map(d, head); m = material(.8); H = limb((0, 0, 0), hy, hp)
    put(model(2546, m, amber, basalt), W @ H @ limb((0, 0, 0), 0, 0, 0, (0, 0, -1.75), 1.02)); put(model(2547, m, amber, basalt), W @ limb((-.25, 0, 2.5)))
    put(model(2593, m, amber, basalt), W @ limb((.25, 1, 5), 0, d(legR), 0, (0, 0, 2))); put(model(2594, m, amber, basalt), W @ limb((.25, -1, 5), 0, d(legL), 0, (0, 0, 2)))
    out = []
    for (y, p, r), side, i, b in ((armR, 1, 2549, bent[1]), (armL, -1, 2550, bent[0])):
        A = W @ limb((-.2, 2.5 * side, 1.5), d(y), d(p), d(r)); put(model(i + 2 if b else i, m, amber, basalt), A @ limb((0, 0, 0), 0, 0, 0, (.75 if b else 0, .15 * side, .75 if b else 1.5))); out.append(A)
    K = out[0] @ limb((.5, 0, -1.5), 0, .25 + d(mace), 0, (1.5, -.05, -.5)); put(model(2542, m, amber, basalt), K)
    put(model(2544, m, amber, basalt), out[1] @ limb((0, -.6, 1.5), d(shield[0]), d(shield[1]), 0, (1.6, 0, 0)))
    return out


def hexed(c):  # yeux, crocs et langue du Hexeater
    r, g, b = c; return 1.2 if r > .8 and b > .6 and g < r * .8 else .25 if min(c) > .8 else 0
def velvet(c):  # etoffe violette, eclaircie comme sous la lumiere du joueur
    r, g, b = c; return tuple(min(1, .02 + 1.9 * q) for q in c) if b > g * 1.2 and max(c) < .55 else c


def hexeater(W, armR=(0, 0, 0), armL=(0, 0, 0), legR=0, legL=0, head=(0, 0), bent=(True, True)):
    d = math.radians; hy, hp = map(d, head); cloth = material(.75); H = limb((0, 0, 0), hy, hp)
    put(model(332, cloth, None, skin), W @ H @ limb((0, 0, 0), 0, 0, 0, (0, 0, -1.5))); put(model(2572, cloth, hexed, velvet), W @ H @ limb((0, 0, 0), 0, 0, math.pi / 2, (-.5, -2.5, .5), 1.01))
    put(model(2573, cloth, hexed, velvet), W @ limb((-.25, 0, 2.5)))
    put(model(148, cloth), W @ limb((.25, 1, 5), 0, d(legR), 0, (0, 0, 2))); put(model(150, cloth), W @ limb((.25, -1, 5), 0, d(legL), 0, (0, 0, 2)))
    for (y, p, r), side, m, b in ((armR, 1, 111, bent[1]), (armL, -1, 112, bent[0])):
        put(model(m, cloth, None, skin), W @ limb((-.2, 2.5 * side, 1.5), d(y), d(p), d(r), (.75 if b else 0, .15 * side, .75 if b else 1.5)))


def cards(c):  # le rouge et l'or des cartes brillent un peu
    r, g, b = c; return .5 if r > .6 and g < .25 and b < .3 else .12 if min(c) > .6 else 0
def bas(c):  # ses chausses violet nuit, comme en jeu
    l = .3 * c[0] + .59 * c[1] + .11 * c[2]; return (.05 + .55 * l, .03 + .35 * l, .14 + 1.0 * l)
def velour(c):  # drap de nuit et lie-de-vin, eclaircis comme sous la lumiere du joueur
    return tuple(min(1, .012 + 1.7 * q) for q in c) if max(c) < .4 else c


def gambler(W, armR=(0, 0, 0), armL=(0, 0, 0), legR=0, legL=0, head=(0, 0), bent=(True, True), face=341):
    """haut-de-forme, gilet, cape de cartes ; rend les deux bras : (droit, gauche)"""
    d = math.radians; hy, hp = map(d, head); cloth = material(.7); H = limb((0, 0, 0), hy, hp)
    put(model(face, cloth, None, skin), W @ H @ limb((0, 0, 0), 0, 0, 0, (0, 0, -1.5)))
    put(model(2660, cloth, None, velour), W @ H @ limb((0, 0, 0), 0, 0, math.pi / 2, (-.35, -6, 0), 1.01))
    put(model(2661, cloth, None, velour), W @ limb((-.25, 0, 2.5)))
    put(model(2669, cloth, None, velour), W @ limb((-1, 0, 0), math.pi / 2, 0, 0, (0, .5, 3.75), 1.01))
    put(model(148, cloth, None, bas), W @ limb((.25, 1, 5), 0, d(legR), 0, (0, 0, 2))); put(model(150, cloth, None, bas), W @ limb((.25, -1, 5), 0, d(legL), 0, (0, 0, 2)))
    out = []
    for (y, p, r), side, m, b in ((armR, 1, 2664, bent[1]), (armL, -1, 2665, bent[0])):
        A = W @ limb((-.2, 2.5 * side, 1.5), d(y), d(p), d(r)); out.append(A)
        put(model(m + 2 if b else m, cloth), A @ limb((0, 0, 0), 0, 0, 0, (.75 if b else 0, .15 * side, .75 if b else 1.5)))
    return out
