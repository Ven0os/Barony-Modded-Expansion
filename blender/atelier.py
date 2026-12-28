"""Outils communs aux modeles Blender du mod : matieres, formes, decoupe en voxels, rendu.
Repere : +x = devant, y = largeur, +z = le haut. Une matiere porte la lettre de la couleur du modele voxel (voir models.py)."""
import bpy, json, math, os, random, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT, RENDER = ARGS[0], len(ARGS) < 2
os.makedirs(OUT, exist_ok=True)

# lettre -> couleur, metal, rugosite, lueur
MATS = {
    'k': ((40, 42, 58), .9, .42, 0), 's': ((72, 78, 98), .95, .34, 0), 'S': ((108, 116, 136), 1, .28, 0), 'p': ((150, 158, 184), 1, .22, 0), 'P': ((196, 202, 224), 1, .16, 0),
    '1': ((232, 176, 96), 1, .26, 0), '2': ((184, 116, 56), 1, .32, 0), '3': ((116, 66, 38), 1, .4, 0),
    '4': ((104, 60, 36), 0, .55, 0), '5': ((66, 38, 26), 0, .6, 0), 'K': ((12, 12, 18), .4, .6, 0),
    'A': ((60, 150, 255), 0, .2, 2.2), 'X': ((170, 225, 255), 0, .2, 5), 'a': ((40, 96, 220), 0, .3, 1.6),
    # os, tissus et ame du Thanaturge
    'O': ((226, 214, 176), 0, .5, 0), 'o': ((182, 166, 122), 0, .6, 0), 'q': ((118, 104, 72), 0, .7, 0),
    'V': ((112, 72, 156), 0, .8, 0), 'v': ((76, 46, 112), 0, .85, 0), 'w': ((48, 28, 74), 0, .9, 0), 'N': ((26, 22, 32), 0, .9, 0), 'n': ((52, 46, 62), 0, .8, 0),
    'C': ((150, 255, 226), 0, .2, 5), 'T': ((60, 224, 186), 0, .3, 2.4), 't': ((24, 140, 122), 0, .4, .8), 'u': ((12, 76, 74), 0, .6, .2),
    # laiton, nuit et crepuscule du Chronomancien
    'B': ((240, 200, 112), 1, .2, 0), 'c': ((190, 138, 62), 1, .3, 0), 'D': ((110, 74, 38), 1, .42, 0),
    'J': ((104, 96, 184), 0, .7, 0), 'I': ((64, 56, 128), 0, .8, 0), 'i': ((40, 34, 84), 0, .85, 0), 'j': ((24, 20, 52), 0, .9, 0),
    'H': ((255, 120, 190), 0, .3, 2.2), 'h': ((190, 76, 150), 0, .4, .9), 'Q': ((255, 214, 236), 0, .2, 4.5),
    'R': ((188, 40, 40), 0, .35, .5), 'r': ((110, 22, 32), 0, .5, .1), 'M': ((184, 132, 252), 0, .3, 1.8), 'e': ((124, 64, 216), 0, .4, 1),
    'W': ((252, 248, 228), 0, .3, 3), 'Y': ((252, 224, 112), 0, .3, 2.5),
}
_mats, parts = {}, []


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()
    parts.clear()


def mat(key):
    if key not in _mats:
        rgb, metal, rough, glow = MATS[key]
        m = bpy.data.materials.new(key)
        m.use_nodes = True
        nodes, links = m.node_tree.nodes, m.node_tree.links
        b = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
        lin = [(c / 255) ** 2.2 for c in rgb] + [1]
        b.inputs['Base Color'].default_value = lin
        b.inputs['Metallic'].default_value = metal
        b.inputs['Roughness'].default_value = rough
        if glow:
            b.inputs['Emission Color'].default_value = lin
            b.inputs['Emission Strength'].default_value = glow
        else:  # usure : un grain leger dans la rugosite et le relief
            noise = nodes.new('ShaderNodeTexNoise')
            noise.inputs['Scale'].default_value = .9 if metal else 1.6
            noise.inputs['Detail'].default_value = 8
            ramp = nodes.new('ShaderNodeMapRange')
            ramp.inputs['To Min'].default_value, ramp.inputs['To Max'].default_value = max(.05, rough - .14), min(1, rough + .2)
            bump = nodes.new('ShaderNodeBump')
            bump.inputs['Strength'].default_value = .10 if metal else .35
            coord = nodes.new('ShaderNodeTexCoord')
            links.new(coord.outputs['Object'], noise.inputs['Vector'])
            links.new(noise.outputs[0], ramp.inputs['Value'])
            links.new(ramp.outputs[0], b.inputs['Roughness'])
            links.new(noise.outputs[0], bump.inputs['Height'])
            links.new(bump.outputs[0], b.inputs['Normal'])
        _mats[key] = m
    return _mats[key]


def finish(o, key, bevel, order, tag=''):
    o.data.materials.append(mat(key))
    if bevel:
        m = o.modifiers.new('biseau', 'BEVEL')
        m.width, m.segments, m.limit_method = bevel, 3, 'ANGLE'
    for f in o.data.polygons:
        f.use_smooth = True
    w = o.modifiers.new('normales', 'WEIGHTED_NORMAL')
    w.keep_sharp = True
    parts.append((o, key, order, tag))
    return o


def box(key, x0, x1, y0, y1, z0, z1, bevel=.35, order=0, tilt=0, taper=None, tag='', turn=(0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), rotation=(turn[0], tilt, turn[1]))
    o = bpy.context.object
    o.scale = (x1 - x0, y1 - y0, z1 - z0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if taper:  # (hauteur a l'arriere) / (hauteur a l'avant)
        for v in o.data.vertices:
            if v.co.x < 0:
                v.co.z *= taper
    return finish(o, key, bevel, order, tag)


def tube(key, a, b, r, bevel=.15, order=0, sides=32, r2=None, tag=''):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cone_add(vertices=sides, radius1=r, radius2=r if r2 is None else r2, depth=(b - a).length, location=(a + b) / 2)
    o = bpy.context.object
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference((b - a).normalized())
    return finish(o, key, bevel, order, tag)


def ball(key, at, r, order=0, tag='', stretch=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=1, location=at)
    o = bpy.context.object
    o.scale = [r * s for s in stretch]
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, key, 0, order, tag)


def ringed(key, at, r, thick, order=0, axis='z', tag=''):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=thick, major_segments=48, minor_segments=14, location=at,
                                     rotation={'x': (0, math.pi / 2, 0), 'y': (math.pi / 2, 0, 0), 'z': (0, 0, 0)}[axis])
    return finish(bpy.context.object, key, 0, order, tag)


def curve(key, points, r, order=0, tag='', r2=None):
    """tige souple passant par des points ; son rayon va de r a r2"""
    for i in range(len(points) - 1):
        k0, k1 = i / (len(points) - 1), (i + 1) / (len(points) - 1)
        end = r if r2 is None else r2
        tube(key, points[i], points[i + 1], r + (end - r) * k0, 0, order, 16, r + (end - r) * k1, tag)
        if i:
            ball(key, points[i], r + (end - r) * k0, order, tag)


def solid(key, verts, faces, order=0, bevel=.1, tag='', thick=0, smooth=0):
    """maillage libre ; thick : une feuille (tissu, lame) recoit une epaisseur"""
    me = bpy.data.meshes.new(key)
    me.from_pydata([Vector(v) for v in verts], [], faces)
    me.validate()
    o = bpy.data.objects.new(key, me)
    bpy.context.scene.collection.objects.link(o)
    if smooth:
        m = o.modifiers.new('lisse', 'SUBSURF')
        m.levels = m.render_levels = smooth
    if thick:
        m = o.modifiers.new('epaisseur', 'SOLIDIFY')
        m.thickness, m.offset = thick, 0
    return finish(o, key, bevel, order, tag)


def prism(key, outline, y0, y1, order=0, bevel=.1, tag='', plane='xz'):
    """contour ferme, extrude en travers : lames, plaques, aiguilles"""
    n = len(outline)
    at = (lambda a, b, d: (a, d, b)) if plane == 'xz' else (lambda a, b, d: (d, a, b)) if plane == 'yz' else (lambda a, b, d: (a, b, d))
    verts = [at(a, b, y0) for a, b in outline] + [at(a, b, y1) for a, b in outline]
    faces = [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    o = solid(key, verts, faces, order, bevel, tag)
    bpy.context.view_layer.objects.active = o
    for other in bpy.context.selected_objects:
        other.select_set(False)
    o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    return o


# --- decoupe en voxels : l'objet de plus grand ordre l'emporte -------------------------------------------
def solids(keep=lambda tag: True):
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    out = []
    for o, key, order, tag in parts:
        if not keep(tag):
            continue
        tree = BVHTree.FromObject(o, deps)
        inv = o.matrix_world.inverted()
        ev = o.evaluated_get(deps)
        corners = [o.matrix_world @ Vector(c) for c in ev.bound_box]
        out.append((order, key, tree, inv, [min(c[i] for c in corners) for i in range(3)], [max(c[i] for c in corners) for i in range(3)]))
    out.sort(key=lambda s: -s[0])
    return out


DIRS = [Vector(d).normalized() for d in ((.137, .211, .968), (-.341, .717, -.608), (.823, -.417, .387))]


def inside(tree, inv, p):
    votes = 0
    for d in DIRS:  # trois rayons, a la majorite : un maillage imparfait ne laisse pas de trou
        q, hits = inv @ p, 0
        for _ in range(24):
            at, _n, _i, _d = tree.ray_cast(q, d)
            if at is None:
                break
            hits += 1
            q = at + d * 1e-4
        votes += hits % 2
    return votes >= 2


def cut(start, size, step, keep=lambda tag: True, trim=False):
    """start : coin (arriere, y mini, haut) ; size : nombre de cases en x, y, z"""
    todo, cells = solids(keep), []
    for i in range(size[0]):
        for j in range(size[1]):
            for k in range(size[2]):
                p = Vector((start[0] + (i + .5) * step, start[1] + (j + .5) * step, start[2] - (k + .5) * step))
                for _, key, tree, inv, lo, hi in todo:
                    if all(lo[a] - .01 <= p[a] <= hi[a] + .01 for a in range(3)) and inside(tree, inv, p):
                        cells.append((i, j, k, key))
                        break
    if trim and cells:
        lo = [min(c[a] for c in cells) for a in range(3)]
        cells = [(c[0] - lo[0], c[1] - lo[1], c[2] - lo[2], c[3]) for c in cells]
        size = [max(c[a] for c in cells) + 1 for a in range(3)]
    return {'taille': list(size), 'cases': cells}


# --- rendu -------------------------------------------------------------------------------------------------
def picture(path, target, camera, floor, lens=52, res=(1280, 720), samples=48, key_light=1.0, tint=(.018, .024, .045)):
    scene = bpy.context.scene
    world = bpy.data.worlds.new('fond')
    scene.world = world
    world.use_nodes = True
    next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = tint + (1,)
    target, camera = Vector(target), Vector(camera)
    span = (camera - target).length

    def lamp(kind, off, power, color, size):
        d = bpy.data.lights.new(kind, 'AREA')
        d.energy, d.color, d.size = power * (span / 90) ** 2 * key_light, color, size * span / 90
        o = bpy.data.objects.new(kind, d)
        o.location = target + Vector(off) * span / 90
        o.rotation_euler = (target - o.location).to_track_quat('-Z', 'Y').to_euler()
        scene.collection.objects.link(o)

    lamp('cle', (21, -45, 46), 42000, (1, .88, .72), 22)
    lamp('contre', (-19, 40, 26), 36000, (.45, .65, 1), 26)
    lamp('bas', (6, -40, -24), 9000, (.5, .6, 1), 30)
    bpy.ops.mesh.primitive_plane_add(size=900, location=(target.x, target.y, floor))
    ground = bpy.context.object
    fm = bpy.data.materials.new('sol')
    fm.use_nodes = True
    b = next(n for n in fm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (.02, .025, .04, 1)
    b.inputs['Roughness'].default_value = .35
    ground.data.materials.append(fm)
    cam = bpy.data.objects.new('camera', bpy.data.cameras.new('camera'))
    cam.data.lens, cam.data.clip_end = lens, 5000
    cam.location = camera
    cam.rotation_euler = (target - camera).to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.threads_mode, scene.render.threads = 'FIXED', 5
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def store(name, res):
    json.dump(res, open(os.path.join(OUT, name + '.json'), 'w'))
    print('VOXELS', name, {k: (v['taille'], len(v['cases'])) for k, v in res.items()})
