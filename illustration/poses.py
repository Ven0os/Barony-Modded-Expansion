"""Les poses des trois nouvelles classes, communes a la banniere, a la vignette et aux fiches."""
from persos import *


def pose_assassin(W, tight=False):  # ramasse, une dague dans chaque main ; en groupe, les lames plus droites, faute de place
    if tight: return assassin(W, armR=(-24, -26, 0), armL=(22, -14, 0), legR=-36, legL=30, head=(8, 2), blades=((22, 10), (24, 14)))
    return assassin(W, armR=(-30, -30, 0), armL=(26, -8, 0), legR=-36, legL=30, head=(8, 2), blades=((24, 30), (30, 42)))


def pose_fusilier(W, solo=False):  # seul (la fiche) : le fusil presque de profil, la tete vers nous ; en groupe, de trois quarts
    if solo: return fusilier(W, armR=(0, -118, 0), armL=(-30, -108, 0), legR=-24, legL=24, head=(-40, -8), gun=-6)
    return fusilier(W, armR=(0, -112, 0), armL=(-26, -96, 0), legR=-24, legL=24, head=(-8, -14), gun=-12)


def pose_chronomancer(W, **k):  # le baton leve, l'autre main tendue
    return chronomancer(W, armR=(-20, -52, 0), armL=(28, -78, 0), legR=22, legL=-20, head=(-6, -4), bent=(False, True), staff=34, face=381, **k)


def pose_colossus(W):  # campe derriere son Menhir, la masse levee
    return colossus(W, armR=(-20, -70, 0), armL=(-30, -44, 0), legR=16, legL=-18, head=(-4, 4), bent=(True, False), mace=0, shield=(50, 0))


def pose_hexeater(W, spread=8.5):  # les deux mains levees, il lache ses gueules
    hexeater(W, armR=(-26, -104, 0), armL=(26, -96, 0), legR=-20, legL=18, head=(-4, 2))
    jaw = material(.45)
    for i, (x, y, z), k, turn in ((2579, (5, 0, 10.6), .62, 0), (2575, (6, -spread, 6), .55, -14), (2575, (6, spread, 6), .55, 14))[:3 if spread > 8 else 2]: put(model(i, jaw, lambda c: .3 * hexed(c), velvet), W @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Scale(k, 4))


def pose_gambler(W, turn=0):  # une quinte royale en eventail dans une main, l'arc de cartes dans l'autre ; turn : ou regarde le heros, en degres
    A = gambler(W, armR=(66, -118, 0), armL=(-58, -58, 0), legR=20, legL=-20, head=(4, -4), bent=(False, False)); d = math.radians
    m = material(.55); big = W.to_scale()[0]; base = lambda a: Matrix.Translation(a @ Vector((0, 0, -8.4))) @ Matrix.Rotation(d(turn), 4, 'Z') @ Matrix.Scale(big, 4)
    put(model(2658, m, cards), base(A[1]) @ Matrix.Rotation(d(128), 4, 'Z') @ Matrix.Rotation(d(10), 4, 'Y') @ Matrix.Scale(1.05, 4))
    for k, n in enumerate((23, 24, 25, 26, 14)):  # dix, valet, dame, roi, as de coeur
        put(model(2600 + n - 1, m, cards), base(A[0]) @ Matrix.Translation((1.2 + .75 * k, 0, 0)) @ Matrix.Rotation(d(18 * (2 - k) + 10), 4, 'X') @ Matrix.Translation((0, 0, 5.6)) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Scale(.56, 4))
    return A
