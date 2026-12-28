"""L'illustration du mod. usage : blender -b --factory-startup -P scene.py -- <jeu modde> <sortie sans extension> <carre|large|un heros> [echantillons]"""
import os, sys
ARG = sys.argv[sys.argv.index('--') + 1:]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voxels as V
from persos import *
from poses import *
game, out, fmt = ARG[:3]; samples = int(ARG[3]) if len(ARG) > 3 else 96
s = V.setup(game); s.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.012, .016, .03, 1)
wide = fmt != 'carre'; R = math.radians  # 'menu' : la banniere du jeu, le Colosse dans le rang
#  # un heros seul : le decor de la banniere, sans les autres
# galerie de mine : les vraies textures du jeu
group(0); N = (.46, .58, .80)
V.tile('CaveFloor', (-96, -192, 0), (1, 0, 0), (0, 1, 0), 9, 12, (.42, .50, .72))
for k in range(-6, 6): V.tile('CobblestoneMineSupportWall' if k % 2 else 'CobblestoneMineWall', (-70, 32 * k, 0), (0, 1, 0), (0, 0, 1), 1, 1, N); V.tile('Cobblestone', (-70, 32 * k, 32), (0, 1, 0), (0, 0, 1), 1, 2, N)
# places (x vers la camera, y vers la droite) : la formation, l'Or au centre
AT = dict(fusilier=(-6, -36), assassin=(4, -20), sanct=(12, -1), chrono=(0, 17.5), thana=(-2, 36), colosse=(-44, -22), hexe=(-40, 6.5), gambler=(-38, 36)) if wide else dict(fusilier=(-22, -26), assassin=(8, -20), sanct=(16, 0), chrono=(-22, 28), thana=(6, 19.5), colosse=(-42, -18), hexe=(-36, -3), gambler=(-36, 19.5))
if fmt == 'menu': AT.update(fusilier=(-4, -43), assassin=(4, -30.5), colosse=(-14, -18), sanct=(8, -5), hexe=(-14, 8), chrono=(8, 16.5), gambler=(-8, 34), thana=(2, 44.5))  # tous dans le rang
POSTER = fmt in ('affiche', 'affichecarre', 'affichemenu')  # trois heros devant : le reste du mod n'a pas a tenir sur l'image
if POSTER: AT.update(sanct=(16, 0), assassin=(4, -21), gambler=(4, 21.5))
LEDGE = 0 if wide else 15  # vignette : deux heros sur une marche, derriere
if LEDGE:
    for k in range(-3, 3): V.tile('Cobblestone', (-12, 32 * k, LEDGE - 32), (0, 1, 0), (0, 0, 1), 1, 1, N)
    V.tile('CaveFloor', (-76, -96, LEDGE), (1, 0, 0), (0, 1, 0), 2, 6, (.42, .50, .72))


def blaze(q, seed, n=120, w=3.7, h=12):  # braises en voxels autour du poing
    rnd = random.Random(seed); cells = {}
    for _ in range(n):
        t = rnd.random() ** 1.5; a = rnd.uniform(0, 6.3); d = w * min(1, .45 + t * 4) * (1 - .8 * t) * rnd.uniform(.6, 1.1); z = -4 + h * t
        cells[round(d * math.cos(a) - 2 * t), round(d * math.sin(a)), round(z)] = [(1, .95, .55), (1, .78, .22), (1, .52, .12), (.88, .28, .08)][min(3, int(t * 4.6))]
    put(mesh('feu%d' % seed, cells, material(.4), lambda c: .8, jitter=0), Matrix.Translation(q) @ Matrix.Scale(.62, 4))


def puffs(q, seed, colors, n=26, spread=7, h=9, size=1.5, glow=0):  # volutes ou grains
    rnd = random.Random(seed)
    for k in range(n):
        a = rnd.uniform(0, 6.3); d = spread * rnd.random() ** .5; c = rnd.choice(colors); z = size * rnd.uniform(.5, 1.1)
        put(mesh('v%d_%d' % (seed, k), {(0, 0, 0): c}, material(.9), lambda c: glow, jitter=0), Matrix.Translation(q + Vector((d * math.cos(a), d * math.sin(a), h * rnd.random()))) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Scale(z, 4))


# --- Sanctificateur
x, y = AT['sanct']; group(1); S = world((x, y, 1.5), R(4), R(9), R(3)); PO = dict(R=(14, -104, 0), L=(-14, -66, -12))
FA = sanctifier(S, armR=PO['R'], armL=PO['L'], bent=(True, False), legR=-38, legL=34, head=(4, -7)); FIST = [FA[0] @ Vector((0, 0, -8)), FA[1] @ Vector((5.5, 0, -4.5))]
blaze(FIST[0], 3); blaze(FIST[1], 5)
# --- Thanaturge, arc bande
x, y = AT['thana']; group(2); TY = 8; T = world((x, y, 0), R(TY), R(-2), 0)
arms = thanaturge(T, armR=(-48, -84, 0), armL=(-34, -92, 0), bent=(True, False), legR=22, legL=-24, head=(20, -3), bow=None, torso=504)
aim = R(TY + 34); HAND = arms[1] @ Vector((0, 0, -8.4)); B0 = Matrix.Translation(HAND) @ Matrix.Rotation(aim, 4, 'Z'); put(model(2444, material(.5), soul), B0 @ Matrix.Scale(1.15, 4))
group(3); TIP = dict(thana=12, carre=9).get(fmt, 46); laser = lambda c: 1.7 if min(c) > .8 else 1.1  # la fleche de mana : un laser bleu, la fleche au bout
beam = {(k, 0, 0): (.92, .98, 1) for k in range(-9, TIP)}
for k in range(5, TIP):
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)): beam[k, a, b] = (.05, .40, 1) if k % 7 else (.10, .66, 1)
put(mesh('laser', beam, material(.4), laser, jitter=0), B0 @ Matrix.Diagonal((1, .7, .7, 1)))
for k, z in ((8, .30), (TIP if TIP < 20 else 17, .20)): put(model(2505, material(.4), laser), B0 @ Matrix.Translation((k, 0, 0)) @ Matrix.Scale(z, 4))
put(model(2456, material(.4), laser), B0 @ Matrix.Translation((TIP + 5, 0, 0)) @ Matrix.Scale(.5, 4)); LASER = B0 @ Vector((12, 0, 0))
group(4)
for a, h, r in ((35, 38, 5), (80, 31, 13)) if wide else ((-160, 31, 9), (80, 37, 11.5)): put(model(2415, material(.4), lambda c: .9), Matrix.Translation((x + r * math.cos(R(a)) - 4, y + r * math.sin(R(a)), h)) @ Matrix.Rotation(R(8), 4, 'Z') @ Matrix.Scale(.42, 4))
# --- Fusilier : le fusil de profil, une balle vient de partir
x, y = AT['fusilier']; group(9); ALONE = fmt == 'fusilier'; GY = -68 if ALONE else -34 if wide else -40; G = pose_fusilier(world((x, y, LEDGE), R(GY), R(4), 0), ALONE); MUZZLE = G @ Vector((12.8, 0, 1))
group(13); FLASH = {}
rnd = random.Random(4)
for k in range(70):
    t = rnd.random(); a = rnd.uniform(0, 6.3); d = (3.4 * (1 - t) + .4) * rnd.random() ** .5
    FLASH[round(9 * t), round(d * math.cos(a)), round(d * math.sin(a))] = [(1, 1, .9), (.75, .95, 1), (.35, .75, 1)][min(2, int(t * 3))]
FM = Matrix.Translation(MUZZLE) @ G.to_euler().to_matrix().to_4x4(); put(mesh('flamme', FLASH, material(.4), lambda c: 1.3, jitter=0), FM @ Matrix.Scale(.6, 4))
# --- Assassin, sortant de la fumee
x, y = AT['assassin']; group(10); pose_assassin(world((x, y, -1.2), R(12 if wide else 8), R(11), 0), fmt != 'assassin')
group(14); puffs(Vector((x - 13, y, 0)), 11, [(.20, .13, .28), (.30, .19, .42), (.42, .26, .58), (.13, .10, .19)], 90 if wide else 60, 10, 20, 2.3)
# --- Chronomancien, son Echo et son cadran
x, y = AT['chrono']; group(12); ghost = material(.6, 0, .35)
pose_chronomancer(world((x - 20, y + (4 if fmt == 'menu' else 10 if wide else 9), LEDGE), R(8), R(3), 0), mat=ghost, glow=lambda c: .10)
group(11); ST = pose_chronomancer(world((x, y, LEDGE), R(16), R(5), 0)); group(12)
DIAL = Matrix.Translation((x + 1, y, LEDGE + .8)) @ Matrix.Scale(.62, 4); put(model(2482, material(.4), lambda c: .7), DIAL); put(model(2483, material(.4), lambda c: 1.1), DIAL @ Matrix.Translation((0, 0, 1.2)) @ Matrix.Rotation(.7, 4, 'Z'))
puffs(Vector((x, y, LEDGE + 4)), 23, [(1, .84, .5), (1, .6, .8), (1, .92, .75)], 22, 10, 26, .9, 1.2)
# --- Colosse, le plus grand, derriere tous
x, y = AT['colosse']; group(15); BIG = dict(colosse=1.0, menu=1.1, carre=1.5).get(fmt, 1.9); pose_colossus(Matrix.Translation((x, y, 17 * BIG + (LEDGE + 7 if fmt == 'carre' else 0))) @ Matrix.Rotation(R(6), 4, 'Z') @ Matrix.Scale(BIG, 4))
# --- Hexeater et ses gueules, l'autre grand du fond
x, y = AT['hexe']; group(16); BIG = dict(hexe=1.0, menu=1.1, carre=1.1).get(fmt, 1.5); pose_hexeater(world((x, y, LEDGE + 7 if fmt == 'carre' else 0), R(-4), 0, 0) @ Matrix.Scale(BIG, 4) if BIG == 1 else Matrix.Translation((x, y, 17 * BIG + (LEDGE + 7 if fmt == 'carre' else 0))) @ Matrix.Rotation(R(-4), 4, 'Z') @ Matrix.Scale(BIG, 4), *(() if wide else (5.5,)))
# --- Gambler et sa quinte royale, le troisieme grand du fond
x, y = AT['gambler']; group(17); BIG = dict(gambler=1.0, affiche=1.04, affichecarre=1.04, affichemenu=1.0, menu=.96, carre=1.1).get(fmt, 1.5); pose_gambler(Matrix.Translation((x, y, 17 * BIG + (LEDGE + 7 if fmt == 'carre' else 0))) @ Matrix.Rotation(R(4), 4, 'Z') @ Matrix.Scale(BIG, 4))
# lumieres
gx = (1, .56, .18); tl = (.22, 1, .82)
for q in FIST: point(q + Vector((6, 0, 0)), 420, gx, 2)
point(HAND + Vector((6, 3, 3)), 500, tl, 2); point(LASER + Vector((6, 0, 0)), 800, (.12, .45, 1), 2); point(MUZZLE + Vector((5, 0, 2)), 900, (.45, .8, 1), 2); point((AT['chrono'][0] + 8, AT['chrono'][1], 4), 700, (1, .55, .8), 3)
for who, c, e in (('assassin', (.62, .36, 1), 22000), ('fusilier', (.35, .65, 1), 20000), ('sanct', (1, .66, .3), 20000), ('chrono', (1, .45, .75), 22000), ('thana', (.25, .95, .9), 26000), ('colosse', (1, .62, .28), 26000), ('hexe', (.95, .35, .9), 26000), ('gambler', (1, .3, .3), 26000 if wide else 14000)): area((-40, AT[who][1], 50), (AT[who][0], AT[who][1], 18), 14, e, c)
L = 1.0 if wide else .8
area((74, -30, 66), (0, 0, 14), 34, 112000 * L, (1, .97, .94)); area((74, 40, 60), (0, 20, 14), 30, 52000 * L, (.95, .97, 1)); area((-20, 0, 90), (-70, 0, 26), 90, 14000, (.45, .6, 1))
if fmt == 'menu': camera((106, 0, 14), (0, 0, 12.8), 33, 480, 270)
elif POSTER:
    area((-30, 0, 4), (-70, 0, 30), 30, 60000, (1, .56, .22))
    camera((106, 3.5, 15), (0, 3.5, 13.8), 26, 480, 270) if fmt == 'affichemenu' else camera((106, 3.5, 15), (0, 3.5, 8.6), 34, 480, 270) if fmt == 'affiche' else camera((104, 3.5, 14), (0, 3.5, 9.2), 45, 320, 320)
elif wide: camera((106, 0, 14), (0, 0, 13.4), 32, 480, 270)
else: camera((96, 0, 22), (0, 0, 15.5), 47, 320, 320)
SOLO = dict(sanct=(1,), thana=(2, 3, 4), fusilier=(9, 13), assassin=(10, 14), chrono=(11, 12), colosse=(15,), hexe=(16,), gambler=(17,))
if POSTER:
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and round(o.color[0] * 32) not in (0,) + SOLO['sanct'] + SOLO['assassin'] + SOLO['gambler']: bpy.data.objects.remove(o)
        elif o.type == 'LIGHT' and o.data.type == 'POINT' and abs(o.location.y) > 26: bpy.data.objects.remove(o)
if fmt in SOLO:
    x, y = AT[fmt]
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and round(o.color[0] * 32) not in (0,) + SOLO[fmt]: bpy.data.objects.remove(o)
        elif o.type == 'LIGHT' and o.data.type == 'POINT' and abs(o.location.y - y) > 14: bpy.data.objects.remove(o)
    dy, dz, far = dict(sanct=(0, 17, 76), thana=(9, 16.5, 88), fusilier=(-7, 15, 70), assassin=(0, 14.5, 68), chrono=(3, 17.5, 78), colosse=(0, 15.5, 72), hexe=(0, 18.5, 84), gambler=(0, 19, 88))[fmt]
    camera((x + far, y + dy, 17), (x, y + dy, dz), 58, 140, 160)
s.cycles.filter_width = .8; V.render(out + '.exr', samples); V.render_ids(out + '_id.exr')
import numpy as np
for f in (out, out + '_id'):
    i = bpy.data.images.load(f + '.exr'); i.colorspace_settings.name = 'Non-Color'; W0, H0 = i.size; b = np.empty(W0 * H0 * i.channels, np.float32); i.pixels.foreach_get(b)
    np.save(f + '.npy', b.reshape(H0, W0, i.channels)[::-1, :, :3])
