"""Outils Blender communs : charge les modeles .vox du jeu moddé et monte les personnages comme le moteur.
1 voxel = 1 unite. Repere du jeu (x devant, y droite, z bas) -> Blender (x, -y, -z), positions x2."""
import bpy, math, os, random, struct
from mathutils import Matrix, Vector

GAME = None; NAMES = []; CACHE = {}


def setup(game):
    global GAME, NAMES
    GAME = game; NAMES = [l.strip() for l in open(game + '/models/models.txt', encoding='utf-8', errors='replace')]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.engine = 'CYCLES'
    p = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA'):
        try: p.compute_device_type = kind
        except TypeError: continue
        p.get_devices()
        if any(d.type == kind for d in p.devices):
            for d in p.devices: d.use = d.type == kind
            s.cycles.device = 'GPU'; print('rendu', kind); break
    return s


def lin(c): return tuple((q / 12.92 if q <= .04045 else ((q + .055) / 1.055) ** 2.4) for q in c)


def vox(i):
    path = GAME + '/' + (NAMES[i] if isinstance(i, int) else i)
    b = open(path, 'rb').read(); X, Y, Z = struct.unpack('<iii', b[:12]); n = X * Y * Z; d, p = b[12:12 + n], b[12 + n:]
    v = {}
    for x in range(X):
        for y in range(Y):
            for z in range(Z):
                c = d[z + Z * (y + Y * x)]
                if c != 255: v[x, y, z] = tuple(min(255, 4 * q) / 255 for q in p[3 * c:3 * c + 3])
    return (X, Y, Z), v


CUBE = ([(x / 2, y / 2, z / 2) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])  # voxel brut, comme dans le jeu
_mats = {}


def material(rough=.55, metal=0.0, trans=0.0):
    k = (rough, metal, trans)
    if k in _mats: return _mats[k]
    m = bpy.data.materials.new('vox%s' % (k,)); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'
    nt.links.new(a.outputs['Color'], b.inputs['Base Color']); nt.links.new(a.outputs['Color'], b.inputs['Emission Color']); nt.links.new(a.outputs['Alpha'], b.inputs['Emission Strength'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if trans: b.inputs['Alpha'].default_value = 1 - trans
    _mats[k] = m; return m


def mesh(name, cells, mat, glow=None, seed=1, jitter=.05):
    """cells : {(x,y,z centre Blender): couleur sRGB} ; glow(couleur)->force d'emission"""
    rnd = random.Random(seed); vs, fs, cols = [], [], []
    solid = {(round(x), round(y), round(z)) for x, y, z in cells} if jitter >= 0 else set()
    for (x, y, z), c in cells.items():
        r = (round(x), round(y), round(z))
        if all((r[0] + i, r[1] + j, r[2] + k) in solid for i, j, k in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))): continue
        o = len(vs); vs += [(x + p[0], y + p[1], z + p[2]) for p in CUBE[0]]; fs += [[o + q for q in f] for f in CUBE[1]]
        g = glow(c) if glow else 0; k = 1 + rnd.uniform(-jitter, jitter); cols += [(*[min(1, q * k) for q in lin(c)], g)] * len(CUBE[0])
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    at.data.foreach_set('color', [q for c in cols for q in c]); me.materials.append(mat); me.update(); return me


def model(i, mat=None, glow=None, recolor=None):
    key = (i, id(mat), id(glow), id(recolor))
    if key not in CACHE:
        (X, Y, Z), v = vox(i)
        CACHE[key] = mesh('m%s' % i, {(x - X / 2 + .5, -(y - Y / 2 + .5), -(z - Z / 2 - .5)): (recolor(c) if recolor else c) for (x, y, z), c in v.items()}, mat or material(), glow)
    return CACHE[key]


GROUP = [0]; COUNT = {}


def group(g): GROUP[0] = g  # personnage courant, pour les contours


def put(me, M):
    o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o); o.matrix_world = M
    COUNT[GROUP[0]] = COUNT.get(GROUP[0], 0) + 1; o.color = (GROUP[0] / 32, COUNT[GROUP[0]] / 64, 1, 1); return o


def limb(pos, yaw=0, pitch=0, roll=0, focal=(0, 0, 0), scale=1):
    """matrice d'un membre, memes operations que glDrawVoxel, dans le repere Blender"""
    # GL (x, haut, y) -> Blender (x, -y, haut) : axe GL Y = Z, axe GL Z = -Y
    return (Matrix.Translation((pos[0] * 2, -pos[1] * 2, -pos[2] * 2)) @ Matrix.Rotation(-yaw, 4, 'Z') @ Matrix.Rotation(pitch, 4, 'Y') @ Matrix.Rotation(roll, 4, 'X')
            @ Matrix.Translation((focal[0] * 2, -focal[1] * 2, -focal[2] * 2)) @ Matrix.Scale(scale, 4))


def world(loc=(0, 0, 0), yaw=0, lean=0, side=0):
    """loc = pieds ; yaw en radians autour de la verticale ; lean = penche en avant ; side = penche sur le cote"""
    return Matrix.Translation(loc) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(lean, 4, 'Y') @ Matrix.Rotation(side, 4, 'X') @ Matrix.Translation((0, 0, 17))


def area(loc, target, size, power, color):
    l = bpy.data.lights.new('l', 'AREA'); l.size = size; l.energy = power; l.color = color; o = bpy.data.objects.new('l', l)
    o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o


def point(loc, power, color, r=1.0):
    l = bpy.data.lights.new('p', 'POINT'); l.shadow_soft_size = r; l.energy = power; l.color = color; o = bpy.data.objects.new('p', l); o.location = loc; bpy.context.scene.collection.objects.link(o); return o


def camera(loc, target, lens, w, h, roll=0):
    c = bpy.data.cameras.new('c'); c.lens = lens; c.clip_end = 2000; o = bpy.data.objects.new('c', c); s = bpy.context.scene; s.collection.objects.link(o); o.location = loc
    o.matrix_world = Matrix.Translation(loc) @ (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(roll, 4, 'Z')
    s.camera = o; s.render.resolution_x, s.render.resolution_y = w, h; s.render.resolution_percentage = 100; return o


def render(path, samples=48):
    s = bpy.context.scene; s.cycles.samples = samples; s.cycles.use_denoising = True
    s.render.image_settings.file_format = 'OPEN_EXR' if path.endswith('.exr') else 'PNG'; s.render.filepath = path; bpy.ops.render.render(write_still=True)


def tile(name, corner, u, v, nu, nv, tint=(1, 1, 1), size=32):
    """pavage d'une texture du jeu : coin, vecteurs unitaires, nombre de cases"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = .9
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(GAME + '/images/tiles/' + name + '.png'); t.interpolation = 'Closest'
    x = nt.nodes.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY'; x.inputs[1].default_value = tint; nt.links.new(t.outputs['Color'], x.inputs[0]); nt.links.new(x.outputs[0], b.inputs['Base Color'])
    c, u, v = Vector(corner), Vector(u) * size, Vector(v) * size; me = bpy.data.meshes.new(name)
    me.from_pydata([c, c + u * nu, c + u * nu + v * nv, c + v * nv], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new()
    for k, q in enumerate(((0, 0), (nu, 0), (nu, nv), (0, nv))): uv.data[k].uv = q
    me.materials.append(m); return put(me, Matrix())


def render_ids(path):
    """meme image, une couleur plate par piece : sert a tracer les contours noirs"""
    s = bpy.context.scene; m = bpy.data.materials.new('id'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e, i, o = nt.nodes.new('ShaderNodeEmission'), nt.nodes.new('ShaderNodeObjectInfo'), nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(i.outputs['Color'], e.inputs['Color']); nt.links.new(e.outputs[0], o.inputs['Surface'])
    s.view_layers[0].material_override = m; s.cycles.samples = 1; s.cycles.use_denoising = False; s.cycles.filter_width = .01; s.view_settings.view_transform = 'Raw'
    s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '32'; s.render.filepath = path; bpy.ops.render.render(write_still=True)
