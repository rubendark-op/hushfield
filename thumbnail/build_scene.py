"""
Hushfield thumbnail scene builder (Blender 5.x, Cycles).
Rebuilds the Main Street / WHSH radio block from Part data exported out of the live place
(01_data/town_block.txt: kind|cframe(12)|size(3)|rgb|material|transparency|name).

  blender -b --factory-startup --python build_scene.py -- <out_prefix> <res_x> <res_y> <samples> [save_blend]

Roblox (x,y,z) -> Blender (x,-z,y). That is a proper rotation, so part rotations convert by conjugation.
"""
import bpy, sys, os, math, mathutils
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = args[0] if args else os.path.join(HERE, "02_render", "preview")
RX = int(args[1]) if len(args) > 1 else 960
RY = int(args[2]) if len(args) > 2 else 540
SAMPLES = int(args[3]) if len(args) > 3 else 64
SAVE = (args[4] == "save") if len(args) > 4 else False

CAM = dict(
    pos=(60.0, 7.0, 20.0),      # Roblox coords
    look=(57.0, 26.0, -50.0),
    lens=30.0,
)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

C = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
Cinv = C.inverted()


def srgb_to_lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


# ---------- shared meshes ----------
def make_mesh(name, verts, faces):
    m = bpy.data.meshes.new(name)
    m.from_pydata(verts, [], faces)
    m.update()
    for p in m.polygons:
        p.use_smooth = False
    return m


cube = make_mesh("cube", [(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)],
                 [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
N = 20
cv, cf = [], []
for i in range(N):
    a = 2 * math.pi * i / N
    cv += [(-.5, .5 * math.cos(a), .5 * math.sin(a)), (.5, .5 * math.cos(a), .5 * math.sin(a))]
for i in range(N):
    j = (i + 1) % N
    cf.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
cf.append(tuple(2 * i for i in range(N))[::-1])
cf.append(tuple(2 * i + 1 for i in range(N)))
cyl = make_mesh("cyl", cv, cf)
bm_sphere = bpy.data.meshes.new("sphere")
import bmesh
bmx = bmesh.new()
bmesh.ops.create_uvsphere(bmx, u_segments=16, v_segments=10, radius=0.5)
bmx.to_mesh(bm_sphere)
bmx.free()
# wedge: vertical back face at +Z, slope falls toward -Z
wedge = make_mesh("wedge",
                  [(-.5, -.5, -.5), (.5, -.5, -.5), (-.5, -.5, .5), (.5, -.5, .5), (-.5, .5, .5), (.5, .5, .5)],
                  [(0, 1, 3, 2), (2, 3, 5, 4), (0, 2, 4), (1, 5, 3), (0, 4, 5, 1)])
MESH = {"B": cube, "C": cyl, "S": bm_sphere, "W": wedge}

# ---------- materials ----------
ROUGH = {"Plastic": .5, "SmoothPlastic": .4, "Concrete": .9, "WoodPlanks": .8, "Wood": .75, "Plaster": .95,
         "Grass": .95, "Fabric": .95, "Brick": .9, "Sand": .95, "Metal": .35, "Glass": .05, "Neon": 1.0,
         "Slate": .8, "Cobblestone": .9, "Asphalt": .9, "Pavement": .9, "Ground": 1.0, "Marble": .3, "Granite": .6}
mats = {}

def add_surface(m, bsdf, mat, col):
    """Procedural stand-ins for Roblox material textures + low-edge grime (world-space, so scale-independent)."""
    nt = m.node_tree
    N = nt.nodes
    L = nt.links
    geo = N.new("ShaderNodeNewGeometry")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(geo.outputs["Position"], sep.inputs["Vector"])

    def noise(scale, detail=6, rough=0.55, distort=0.0):
        n = N.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough
        n.inputs["Distortion"].default_value = distort
        L.new(geo.outputs["Position"], n.inputs["Vector"])
        return n

    def rng(src, a, b, c, d):
        r = N.new("ShaderNodeMapRange")
        r.inputs["From Min"].default_value = a
        r.inputs["From Max"].default_value = b
        r.inputs["To Min"].default_value = c
        r.inputs["To Max"].default_value = d
        L.new(src, r.inputs["Value"])
        return r.outputs["Result"]

    height = None
    color_out = None
    if mat == "Brick":
        wall = N.new("ShaderNodeMath"); wall.operation = "ADD"
        L.new(sep.outputs["X"], wall.inputs[0]); L.new(sep.outputs["Y"], wall.inputs[1])
        comb = N.new("ShaderNodeCombineXYZ")
        L.new(wall.outputs["Value"], comb.inputs["X"]); L.new(sep.outputs["Z"], comb.inputs["Y"])
        b = N.new("ShaderNodeTexBrick")
        b.inputs["Scale"].default_value = 0.5
        b.inputs["Color1"].default_value = (col[0] * 1.1, col[1] * 1.1, col[2] * 1.1, 1)
        b.inputs["Color2"].default_value = (col[0] * 0.8, col[1] * 0.8, col[2] * 0.8, 1)
        b.inputs["Mortar"].default_value = (0.55, 0.5, 0.45, 1)
        b.inputs["Mortar Size"].default_value = 0.03
        L.new(comb.outputs["Vector"], b.inputs["Vector"])
        color_out = b.outputs["Color"]
        height = b.outputs["Fac"]
    elif mat in ("WoodPlanks", "Wood"):
        wall = N.new("ShaderNodeMath"); wall.operation = "ADD"
        L.new(sep.outputs["X"], wall.inputs[0]); L.new(sep.outputs["Y"], wall.inputs[1])
        w = N.new("ShaderNodeTexWave")
        w.wave_type = "BANDS"; w.bands_direction = "Z"; w.wave_profile = "SAW"
        w.inputs["Scale"].default_value = 0.9
        w.inputs["Distortion"].default_value = 2.0
        w.inputs["Detail"].default_value = 3
        L.new(geo.outputs["Position"], w.inputs["Vector"])
        shade = rng(w.outputs["Fac"], 0.0, 1.0, 0.72, 1.12)
        mix = N.new("ShaderNodeMixRGB"); mix.blend_type = "MULTIPLY"; mix.inputs["Fac"].default_value = 1.0
        mix.inputs["Color1"].default_value = (col[0], col[1], col[2], 1)
        L.new(shade, mix.inputs["Color2"])
        color_out = mix.outputs["Color"]
        height = w.outputs["Fac"]
    else:
        big = noise(0.35, 5)
        fine = noise(14.0, 4)
        base_var = {"Concrete": (0.7, 1.15), "Plaster": (0.85, 1.08), "Grass": (0.6, 1.2), "Sand": (0.8, 1.1),
                    "Metal": (0.85, 1.05), "Fabric": (0.85, 1.1), "Asphalt": (0.75, 1.1)}.get(mat, (0.88, 1.06))
        shade = rng(big.outputs["Fac"], 0.35, 0.65, base_var[0], base_var[1])
        mix = N.new("ShaderNodeMixRGB"); mix.blend_type = "MULTIPLY"; mix.inputs["Fac"].default_value = 1.0
        mix.inputs["Color1"].default_value = (col[0], col[1], col[2], 1)
        L.new(shade, mix.inputs["Color2"])
        color_out = mix.outputs["Color"]
        height = fine.outputs["Fac"]
    # grime / dirt toward the ground (world z; street level ~2.3)
    g = rng(sep.outputs["Z"], 2.3, 9.0, 0.62, 1.0)
    dirt = N.new("ShaderNodeMixRGB"); dirt.blend_type = "MULTIPLY"; dirt.inputs["Fac"].default_value = 1.0
    L.new(color_out, dirt.inputs["Color1"]); L.new(g, dirt.inputs["Color2"])
    L.new(dirt.outputs["Color"], bsdf.inputs["Base Color"])
    bump = N.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35 if mat in ("Brick", "WoodPlanks", "Wood", "Concrete") else 0.12
    bump.inputs["Distance"].default_value = 0.1
    L.new(height, bump.inputs["Height"])
    L.new(bump.outputs["Normal"], bsdf.inputs["Normal"])



def get_mat(rgb, mat, tr):
    key = (rgb, mat, round(tr, 1))
    if key in mats:
        return mats[key]
    m = bpy.data.materials.new("m%d" % len(mats))
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    col = tuple(srgb_to_lin(c) for c in rgb) + (1,)
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Roughness"].default_value = ROUGH.get(mat, .7)
    if mat == "Metal":
        bsdf.inputs["Metallic"].default_value = .6
    if mat == "Neon":
        bsdf.inputs["Emission Color"].default_value = col
        bsdf.inputs["Emission Strength"].default_value = 2.6
    if mat == "Glass":
        bsdf.inputs["Emission Color"].default_value = (1.0, 0.55, 0.2, 1)
        bsdf.inputs["Emission Strength"].default_value = 1.1
        bsdf.inputs["Base Color"].default_value = (0.35, 0.15, 0.05, 1)
    elif tr > 0.05:
        bsdf.inputs["Alpha"].default_value = max(1 - tr, .08)
    if mat not in ("Glass", "Neon") and tr < 0.05:
        add_surface(m, bsdf, mat, col)
    mats[key] = m
    return m


# ---------- parts ----------
coll = bpy.data.collections.new("Town")
scene.collection.children.link(coll)
n = 0
sign_parts = {}
lamps = []
for line in open(os.path.join(HERE, "data", "town_block.txt"), encoding="utf-8"):
    line = line.strip()
    if not line:
        continue
    if os.environ.get("NOTOWN"): break
    k, cfs, szs, cols, mat, tr, name = line.split("|")
    v = [float(t) for t in cfs.split(",")]
    sx, sy, sz = [float(t) for t in szs.split(",")]
    rgb = tuple(int(t) for t in cols.split(","))
    tr = float(tr)
    p = Vector(v[:3])
    R = Matrix(((v[3], v[4], v[5]), (v[6], v[7], v[8]), (v[9], v[10], v[11])))
    Rb = C @ R
    pb = C @ p
    M = Matrix.Translation(pb) @ Rb.to_4x4()
    if name in ("Sign", "OnAir"):
        sign_parts.setdefault(name, []).append((M, (sx, sy, sz), p))
    if name == "LampMain":
        lamps.append((pb, sy))
        continue
    if name in ("Road_Asphalt_0", "Lots_0"):
        p = Vector((v[0], 2.29 - sy / 2, v[2])); pb = C @ p; M = Matrix.Translation(pb) @ Rb.to_4x4()
    if 47.6 <= v[0] <= 56.4 and 3.3 <= v[1] <= 8.4 and -53.1 <= v[2] <= -35.7 and name != 'Leg':
        continue
    S = Matrix.Diagonal((sx, sy, sz, 1))
    # huge ground slabs: keep as is
    o = bpy.data.objects.new(name, MESH.get(k, cube))
    o.matrix_world = M @ S
    if not o.data.materials:
        o.data.materials.append(None)
    o.material_slots[0].link = 'OBJECT'
    o.material_slots[0].material = get_mat(rgb, mat, tr)
    coll.objects.link(o)
    n += 1
def add_obj(mesh, loc, scale, rgb, mat, tr=0.0):
    o = bpy.data.objects.new("lamp", mesh)
    o.matrix_world = Matrix.Translation(loc) @ Matrix.Diagonal((scale[0], scale[1], scale[2], 1))
    o.data.materials.append(None) if not o.data.materials else None
    o.material_slots[0].link = 'OBJECT'
    o.material_slots[0].material = get_mat(rgb, mat, tr)
    coll.objects.link(o)


# vertical cylinder = rotate x-axis cylinder; use a z-up copy
cylz = cyl.copy()
cylz.transform(Matrix.Rotation(math.pi / 2, 4, "Y"))
for pb, h in lamps:
    base = Vector((pb.x, pb.y, pb.z - h / 2))
    add_obj(cylz, base + Vector((0, 0, h / 2)), (0.55, 0.55, h), (46, 42, 52), "Metal")
    add_obj(cylz, base + Vector((0, 0, 0.9)), (1.5, 1.5, 1.8), (46, 42, 52), "Metal")
    add_obj(bm_sphere, base + Vector((0, 0, h + 0.2)), (3.0, 3.0, 3.6), (255, 226, 120), "Neon")
    add_obj(cylz, base + Vector((0, 0, h - 0.9)), (1.6, 1.6, 0.5), (46, 42, 52), "Metal")
print("parts built:", n, "lamps:", len(lamps))


# ---------- realistic replacement sedan (the old one was a box proxy clipping the station wall) ----------
import bmesh as _bm


def solid(name, verts, faces, mat, bevel=0.0):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    o.data.materials.append(mat)
    coll.objects.link(o)
    if bevel:
        bv = o.modifiers.new("b", "BEVEL")
        bv.width = bevel
        bv.segments = 2
    for p in me.polygons:
        p.use_smooth = False
    return o


def box_v(cx, cy, cz, w, l, h):
    x0, x1, y0, y1, z0, z1 = cx - w / 2, cx + w / 2, cy - l / 2, cy + l / 2, cz - h / 2, cz + h / 2
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return v, f


def frustum(cx, cy, z0, z1, wb, lb, wt, lt, off=0.0):
    """cabin shape: wide at the bottom, narrower on top; off shifts the top along y."""
    v = [(cx - wb / 2, cy - lb / 2, z0), (cx + wb / 2, cy - lb / 2, z0), (cx + wb / 2, cy + lb / 2, z0), (cx - wb / 2, cy + lb / 2, z0),
         (cx - wt / 2, cy + off - lt / 2, z1), (cx + wt / 2, cy + off - lt / 2, z1), (cx + wt / 2, cy + off + lt / 2, z1), (cx - wt / 2, cy + off + lt / 2, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return v, f


def pmat(name, rgb, rough, metal=0.0, emit=None, es=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = tuple(srgb_to_lin(c) for c in rgb) + (1,)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = tuple(srgb_to_lin(c) for c in emit) + (1,)
        b.inputs["Emission Strength"].default_value = es
    return m


def make_sedan(cx, cy, gz, yaw=0.0):
    """cx,cy,gz = ground centre in Blender coords; car long axis along Y, nose toward +Y."""
    paint = pmat("paint", (34, 58, 62), 0.22, 0.35)
    glass = pmat("cglass", (14, 20, 26), 0.04, 0.0)
    rubber = pmat("rubber", (18, 18, 18), 0.85)
    chrome = pmat("chrome", (170, 172, 176), 0.2, 1.0)
    trim = pmat("trim", (22, 22, 24), 0.5)
    head = pmat("head", (255, 244, 214), 0.2, 0.0, (255, 230, 170), 2.0)
    tail = pmat("tail", (170, 20, 16), 0.3, 0.0, (255, 40, 30), 1.2)
    parts = []
    L, W = 16.0, 6.6
    # lower body (two-tone hood/trunk + sides), cabin greenhouse
    v, f = box_v(0, 0, 2.15, W, L, 1.9)
    parts.append(solid("body", v, f, paint, 0.22))
    v, f = box_v(0, L / 2 - 2.0, 3.05, W - 0.5, 4.0, 0.35)      # hood
    parts.append(solid("hood", v, f, paint, 0.12))
    v, f = box_v(0, -L / 2 + 1.7, 3.05, W - 0.5, 3.4, 0.35)     # trunk
    parts.append(solid("trunk", v, f, paint, 0.12))
    v, f = frustum(0, -0.4, 3.1, 4.75, W - 0.7, 8.4, W - 1.5, 5.6, 0.7)
    parts.append(solid("roof_body", v, f, paint, 0.1))
    v, f = frustum(0, -0.4, 3.2, 4.65, W - 0.55, 8.7, W - 1.35, 5.9, 0.7)
    g = solid("glass", v, f, glass, 0.0)
    g.scale = (1.0, 1.0, 1.0)
    parts.append(g)
    v, f = box_v(0, -0.2, 4.72, W - 1.4, 5.0, 0.18)
    parts.append(solid("roof", v, f, paint, 0.08))
    # bumpers, grille, lights, plates, mirrors
    for sgn, nm in ((1, "front"), (-1, "rear")):
        v, f = box_v(0, sgn * (L / 2 + 0.1), 1.45, W + 0.1, 0.45, 0.7)
        parts.append(solid(nm + "_bumper", v, f, trim, 0.1))
    v, f = box_v(0, L / 2 + 0.05, 2.35, 3.0, 0.12, 0.7)
    parts.append(solid("grille", v, f, chrome, 0.02))
    for sx in (-1, 1):
        v, f = box_v(sx * 2.45, L / 2 + 0.02, 2.45, 1.1, 0.15, 0.55)
        parts.append(solid("headlight", v, f, head, 0.03))
        v, f = box_v(sx * 2.4, -L / 2 - 0.02, 2.5, 1.3, 0.15, 0.5)
        parts.append(solid("taillight", v, f, tail, 0.03))
        v, f = box_v(sx * (W / 2 + 0.15), 2.3, 3.45, 0.35, 0.8, 0.45)
        parts.append(solid("mirror", v, f, paint, 0.05))
    v, f = box_v(0, -L / 2 - 0.06, 1.75, 1.7, 0.08, 0.6)
    parts.append(solid("plate", v, f, chrome, 0.01))
    # wheels
    cylm = bpy.data.meshes.new("wheel")
    bmw = _bm.new()
    _bm.ops.create_cone(bmw, cap_ends=True, segments=20, radius1=1.28, radius2=1.28, depth=0.85)
    bmw.to_mesh(cylm)
    bmw.free()
    hubm = bpy.data.meshes.new("hub")
    bmh = _bm.new()
    _bm.ops.create_cone(bmh, cap_ends=True, segments=16, radius1=0.78, radius2=0.78, depth=0.9)
    bmh.to_mesh(hubm)
    bmh.free()
    for sx in (-1, 1):
        for sy in (-1, 1):
            for me, mat in ((cylm, rubber), (hubm, chrome)):
                o = bpy.data.objects.new("wheel", me)
                o.data.materials.clear()
                o.data.materials.append(mat)
                o.rotation_euler = (0, math.pi / 2, 0)
                o.location = (sx * (W / 2 - 0.3 + (0.08 if me is hubm else 0)), sy * 4.9, 1.28)
                coll.objects.link(o)
                parts.append(o)
    # place whole car
    root = bpy.data.objects.new("sedan_root", None)
    coll.objects.link(root)
    for p in parts:
        p.parent = root
    root.location = (cx, cy, gz)
    root.rotation_euler = (0, 0, yaw)
    return root


# new parking spot: left of the station wall, clear of the tower legs and the red wagon
make_sedan(48.4, 41.5, 2.29, math.radians(180))


# ---------- character: pale R6 kid sitting on the station stoop (blocky R6 proportions, catalog-style clothes) ----------
import random as _rnd
FACE_IMG = os.path.join(HERE, "assets", "face.png")


def char_mat(name, builder):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt2 = m.node_tree
    b = nt2.nodes["Principled BSDF"]
    builder(nt2, b)
    return m


def _col(c):
    return tuple(srgb_to_lin(x) for x in c) + (1,)


def objcoord_y(nt2):
    tc = nt2.nodes.new("ShaderNodeTexCoord")
    sp = nt2.nodes.new("ShaderNodeSeparateXYZ")
    nt2.links.new(tc.outputs["Object"], sp.inputs["Vector"])
    return sp.outputs["Y"]


def mixc(nt2, fac, c1, c2):
    mx = nt2.nodes.new("ShaderNodeMixRGB")
    nt2.links.new(fac, mx.inputs["Fac"])
    for i, c in ((1, c1), (2, c2)):
        if isinstance(c, tuple):
            mx.inputs[i].default_value = c
        else:
            nt2.links.new(c, mx.inputs[i])
    return mx.outputs["Color"]


def nmath(nt2, op, a, b=None):
    n_ = nt2.nodes.new("ShaderNodeMath")
    n_.operation = op
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n_.inputs[i].default_value = v
        else:
            nt2.links.new(v, n_.inputs[i])
    return n_.outputs["Value"]


SKIN = (236, 234, 224)


def shirt_builder(sleeve):
    def f(nt2, b):
        y = objcoord_y(nt2)
        t = nmath(nt2, "MULTIPLY_ADD", y, 1.0)
        v = nt2.nodes.new("ShaderNodeMath"); v.operation = "MULTIPLY_ADD"
        nt2.links.new(y, v.inputs[0]); v.inputs[1].default_value = 7.0; v.inputs[2].default_value = 3.5
        fr = nmath(nt2, "FRACT", v.outputs["Value"])
        st = nmath(nt2, "LESS_THAN", fr, 0.5)
        col = mixc(nt2, st, _col((120, 118, 112)), _col((26, 26, 28)))
        if sleeve:
            msk = nmath(nt2, "LESS_THAN", y, -0.12)
            col = mixc(nt2, msk, col, _col(SKIN))
        nz = nt2.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 40
        bump = nt2.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.15
        nt2.links.new(nz.outputs["Fac"], bump.inputs["Height"])
        nt2.links.new(bump.outputs["Normal"], b.inputs["Normal"])
        nt2.links.new(col, b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.92
    return f


def jeans_builder(nt2, b):
    y = objcoord_y(nt2)
    nz = nt2.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9; nz.inputs["Detail"].default_value = 6
    var = nt2.nodes.new("ShaderNodeMapRange")
    var.inputs["To Min"].default_value = 0.75; var.inputs["To Max"].default_value = 1.2
    nt2.links.new(nz.outputs["Fac"], var.inputs["Value"])
    base = nt2.nodes.new("ShaderNodeMixRGB"); base.blend_type = "MULTIPLY"; base.inputs["Fac"].default_value = 1
    base.inputs["Color1"].default_value = _col((24, 28, 40))
    nt2.links.new(var.outputs["Result"], base.inputs["Color2"])
    shoe = nmath(nt2, "LESS_THAN", y, -0.34)
    sole = nmath(nt2, "LESS_THAN", y, -0.46)
    col = mixc(nt2, shoe, base.outputs["Color"], _col((232, 232, 234)))
    col = mixc(nt2, sole, col, _col((40, 36, 34)))
    nt2.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9


def flat_builder(c, rough=0.6):
    def f(nt2, b):
        b.inputs["Base Color"].default_value = _col(c)
        b.inputs["Roughness"].default_value = rough
    return f


def rbbox(name, center, size, R, mat, bevel=0.0, mesh=None):
    o = bpy.data.objects.new(name, mesh or cube)
    o.data = o.data  # shared
    o.matrix_world = Matrix.Translation(C @ Vector(center)) @ (C @ R).to_4x4() @ Matrix.Diagonal((size[0], size[1], size[2], 1))
    if not o.data.materials:
        o.data.materials.append(None)
    o.material_slots[0].link = "OBJECT"
    o.material_slots[0].material = mat
    coll.objects.link(o)
    if bevel:
        bv = o.modifiers.new("bv", "BEVEL"); bv.width = bevel / max(size); bv.segments = 2
    return o


def rx(a): return Matrix.Rotation(math.radians(a), 3, "X")
def ry(a): return Matrix.Rotation(math.radians(a), 3, "Y")
def rz(a): return Matrix.Rotation(math.radians(a), 3, "Z")


def make_kid(S):
    """S = Roblox-space point where the hips touch the seat. Faces +Z (toward the street)."""
    skin = char_mat("skin", flat_builder(SKIN, 0.55))
    torso_m = char_mat("shirt", shirt_builder(False))
    sleeve_m = char_mat("sleeve", shirt_builder(True))
    jeans_m = char_mat("jeans", jeans_builder)
    black = char_mat("blk", flat_builder((12, 12, 14), 0.45))
    S = Vector(S)
    I3 = Matrix.Identity(3)
    # torso (slightly leaning forward)
    lean = rx(-6)
    rbbox("torso", S + Vector((0, 1.0, 0.1)), (2, 2, 1), lean, torso_m, 0.04)
    # head: rounded box, tilted down, looking at the street
    hc = S + Vector((0, 2.65, 0.28))
    hrot = rx(-10)
    rbbox("head", hc, (1.85, 1.15, 1.0), hrot, skin, 0.3)
    # face decal plane on the front (+Z)
    me = bpy.data.meshes.new("faceplane")
    me.from_pydata([(-0.5, -0.5, 0), (0.5, -0.5, 0), (0.5, 0.5, 0), (-0.5, 0.5, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UV")
    for i, (u, v_) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = (u, v_)
    fm = bpy.data.materials.new("face"); fm.use_nodes = True
    nt3 = fm.node_tree
    img = bpy.data.images.load(FACE_IMG)
    tx = nt3.nodes.new("ShaderNodeTexImage"); tx.image = img
    b3 = nt3.nodes["Principled BSDF"]
    nt3.links.new(tx.outputs["Color"], b3.inputs["Base Color"])
    nt3.links.new(tx.outputs["Alpha"], b3.inputs["Alpha"])
    b3.inputs["Roughness"].default_value = 0.6
    me.materials.append(fm)
    fo = bpy.data.objects.new("face", me)
    fo.matrix_world = Matrix.Translation(C @ (hc + hrot @ Vector((0, -0.05, 0.512)))) @ (C @ hrot).to_4x4() @ Matrix.Diagonal((1.35, 1.0, 1, 1))
    # plane normal is +Z local; Roblox +Z local = world forward after identity; matches
    coll.objects.link(fo)
    # glasses
    for sx in (-0.42, 0.42):
        for (w_, h_, dx, dy) in ((0.62, 0.05, 0, 0.18), (0.62, 0.05, 0, -0.18), (0.05, 0.4, -0.31, 0), (0.05, 0.4, 0.31, 0)):
            rbbox("rim", hc + hrot @ Vector((sx + dx, 0.12 + dy * 0.0 + dy, 0.545)), (w_, h_, 0.04), hrot, black)
    rbbox("bridge", hc + hrot @ Vector((0, 0.12 + 0.18, 0.545)), (0.2, 0.05, 0.04), hrot, black)
    # messy black hair (cap + spikes)
    rbbox("hair_cap", hc + hrot @ Vector((0, 0.62, -0.02)), (2.0, 0.42, 1.15), hrot, black, 0.18)
    rbbox("hair_back", hc + hrot @ Vector((0, 0.1, -0.52)), (2.0, 1.2, 0.3), hrot, black, 0.1)
    rbbox("hair_l", hc + hrot @ Vector((-0.97, 0.38, 0.0)), (0.22, 0.8, 1.1), hrot, black, 0.08)
    rbbox("hair_r", hc + hrot @ Vector((0.97, 0.38, 0.0)), (0.22, 0.8, 1.1), hrot, black, 0.08)
    rbbox("fringe", hc + hrot @ Vector((0, 0.5, 0.52)), (1.9, 0.3, 0.14), hrot, black, 0.05)
    spk = bpy.data.meshes.new("spike")
    bs = _bm.new()
    _bm.ops.create_cone(bs, cap_ends=True, segments=4, radius1=0.2, radius2=0.0, depth=0.8)
    bs.to_mesh(spk); bs.free()
    rnd = _rnd.Random(7)
    for i in range(46):
        th = rnd.uniform(0, 2 * math.pi)
        el = rnd.uniform(0.15, 1.2)
        d = Vector((math.cos(th) * math.cos(el) * 0.95, math.sin(el), math.sin(th) * math.cos(el) * 0.6))
        p = hc + hrot @ (d * Vector((1.0, 1.0, 1.0)) * 0.9) + hrot @ Vector((0, 0.15, 0))
        o = bpy.data.objects.new("spike", spk)
        q = (hrot @ d).to_track_quat("Z", "Y")
        o.matrix_world = Matrix.Translation(C @ p) @ (C.to_4x4() @ q.to_matrix().to_4x4()) @ Matrix.Diagonal((rnd.uniform(.8, 1.4), rnd.uniform(.8, 1.4), rnd.uniform(.9, 1.5), 1))
        o.data.materials.clear(); o.data.materials.append(black)
        coll.objects.link(o)
    # backpack straps on the torso front
    for sx in (-0.62, 0.62):
        rbbox("strap", S + Vector((sx, 1.05, 0.62)), (0.26, 1.9, 0.08), lean, black, 0.02)
    # arms: left rests forward on the knee, right hangs a little
    for side, ang in ((-1, -58), (1, -22)):
        piv = S + Vector((side * 1.5, 1.85, 0.1))
        R = rx(ang)
        c = piv + R @ Vector((0, -1.0, 0))
        rbbox("arm", c, (1, 2, 1), R, sleeve_m, 0.04)
    # legs: thighs forward, shins angled onto the lower step
    for side in (-1, 1):
        piv = S + Vector((side * 0.5, 0.0, 0.0))
        R = rx(-52) @ ry(side * 4)
        c = piv + R @ Vector((0, -1.0, 0))
        rbbox("leg", c, (1, 2, 1), R, jeans_m, 0.04)


# station stoop: top step surface y=4.0 at z -33.5; sit right of the door, hips just above the step
if os.environ.get("KID"):  # seated character experiment (paused: needs real catalogue clothing/hair)
    make_kid((81.2, 4.55, -33.35))

# ---------- sign text (from the live SurfaceGuis) ----------
SIGNS = [  # (part name, roblox pos, text, text rgb)
    ("Sign", (74.6, 14.0, -33.9), "WHSH  1170 AM", (240, 220, 170)),
    ("OnAir", (74.6, 15.2, -33.7), "ON AIR", (255, 240, 220)),
    ("Sign", (19.0, 13.2, -26.8), "PRUITT'S  BARBER", (236, 214, 160)),
    ("Sign", (-14.0, 12.2, 26.8), "FIVE  &  DIME", (120, 30, 30)),
    ("Sign", (92.0, 12.2, 26.8), "BAIT  &  TACKLE", (236, 214, 160)),
    ("Sign", (64.0, 13.2, 26.8), "LAUNDROMAT", (236, 214, 160)),
]
for pname, ppos, text, trgb in SIGNS:
    best = None
    for M, size, p in sign_parts.get(pname, []):
        d = (p - Vector(ppos)).length
        if d < 1.5 and (best is None or d < best[0]):
            best = (d, M, size)
    if not best:
        print("sign not found", text)
        continue
    _, M, size = best
    cu = bpy.data.curves.new("t", "FONT")
    cu.body = text
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.size = 1.0
    cu.extrude = 0.01
    t = bpy.data.objects.new("txt_" + text, cu)
    # width fit
    scene.collection.objects.link(t)
    bpy.context.view_layer.update()
    w = max(t.dimensions.x, 0.01)
    h = max(t.dimensions.y, 0.01)
    f = min(size[0] * 0.88 / w, size[1] * 0.62 / h)
    # Roblox Front face = local -Z. Blender local axes map identically (conjugated), so -Z local still front.
    # Text faces +Z by default (normal), so rotate 180 about local Y to face -Z, and sit just outside the face.
    bb = [Vector(c_) for c_ in t.bound_box]
    xm = (min(c_.x for c_ in bb) + max(c_.x for c_ in bb)) / 2
    ym = (min(c_.y for c_ in bb) + max(c_.y for c_ in bb)) / 2
    off = Matrix.Translation((0, -0.14 * size[1], -(size[2] / 2 + 0.03))) @ Matrix.Rotation(math.pi, 4, "Y")
    t.matrix_world = M @ off @ Matrix.Diagonal((f, f, f, 1)) @ Matrix.Translation((-xm, -ym, 0))
    m = bpy.data.materials.new("txt")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = tuple(srgb_to_lin(c) for c in trgb) + (1,)
    b.inputs["Emission Color"].default_value = tuple(srgb_to_lin(c) for c in trgb) + (1,)
    b.inputs["Emission Strength"].default_value = 0.6 if pname == "Sign" else 3.0
    b.inputs["Roughness"].default_value = .6
    cu.materials.append(m)
    scene.collection.objects.unlink(t)
    coll.objects.link(t)

# ---------- world: golden-hour sky ----------
world = bpy.data.worlds.new("W")
scene.world = world
world.use_nodes = True
nt = world.node_tree
bg = nt.nodes["Background"]
out = nt.nodes["World Output"]
bg.inputs["Strength"].default_value = 1.6
tc = nt.nodes.new("ShaderNodeTexCoord")
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.interpolation = "EASE"
el = ramp.color_ramp.elements
el[0].position = 0.5; el[0].color = (1.0, 0.45, 0.12, 1)
el[1].position = 1.0; el[1].color = (0.20, 0.22, 0.30, 1)
e1 = el.new(0.56); e1.color = (1.0, 0.30, 0.18, 1)
e2 = el.new(0.70); e2.color = (0.62, 0.28, 0.34, 1)
e3 = el.new(0.85); e3.color = (0.30, 0.30, 0.36, 1)
# Generated.z runs 0..1 around the equator at 0.5
add = nt.nodes.new("ShaderNodeMath"); add.operation = "MULTIPLY_ADD"
add.inputs[1].default_value = 0.5; add.inputs[2].default_value = 0.5
nt.links.new(sep.outputs["Z"], add.inputs[0])
nt.links.new(add.outputs["Value"], ramp.inputs["Fac"])
glow = nt.nodes.new("ShaderNodeEmission")
glow.inputs["Color"].default_value = (1.0, 0.55, 0.2, 1)
if os.environ.get("FLAT"):
    bg.inputs["Color"].default_value = (0.5, 0.5, 0.5, 1)
else:
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])

vol = nt.nodes.new("ShaderNodeVolumeScatter")
vol.inputs["Color"].default_value = (1.0, 0.62, 0.38, 1)
vol.inputs["Density"].default_value = 0.0035
vol.inputs["Anisotropy"].default_value = 0.6


# sun lamp matching Roblox sun dir (-0.993, 0.036, 0.113) -> Blender (-0.993, -0.113, 0.036)
sun_dir = Vector((-0.993, -0.113, 0.07)).normalized()
sun = bpy.data.lights.new("Sun", "SUN")
sun.energy = 18.0
sun.color = (1.0, 0.58, 0.28)
sun.angle = math.radians(2.0)
so = bpy.data.objects.new("Sun", sun)
so.rotation_euler = (-sun_dir).to_track_quat("-Z", "Y").to_euler()
scene.collection.objects.link(so)

# ---------- camera ----------
CAMS = {
    "A": ((58, 5.6, 17), (68, 22, -60), 27),
    "B": ((30, 6.5, 18), (70, 22, -60), 24),
    "C": ((57, 7.5, 24), (57, 30, -60), 32),
    "D": ((82, 6.5, 10), (50, 24, -60), 35),
}
cam = bpy.data.cameras.new("Cam")
cam.sensor_width = 36
cam.dof.use_dof = False
co = bpy.data.objects.new("Cam", cam)
scene.collection.objects.link(co)
scene.camera = co


def aim(key):
    pos, look, lens = CAMS[key]
    cam.lens = lens
    cp = C @ Vector(pos)
    lp = C @ Vector(look)
    co.location = cp
    co.rotation_euler = (lp - cp).to_track_quat("-Z", "Y").to_euler()


# ---------- render ----------
scene.render.engine = "CYCLES"
cy = scene.cycles
cy.samples = SAMPLES
cy.use_denoising = True
cy.denoiser = "OPENIMAGEDENOISE"
cy.max_bounces = 8
cy.film_exposure = 1.0
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for dt in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = dt
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type != "CPU"]
            if gpus:
                for d in prefs.devices:
                    d.use = d.type != "CPU"
                cy.device = "CPU" if os.environ.get("CPU") else "GPU"
                print("GPU:", dt, [d.name for d in gpus])
                break
        except Exception as e:
            print("device", dt, e)
except Exception as e:
    print("prefs", e)
scene.render.resolution_x = RX
scene.render.resolution_y = RY
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = "AgX"
for look in ("AgX - Punchy", "Punchy"):
    try:
        scene.view_settings.look = look
        break
    except Exception:
        pass
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.color_depth = os.environ.get("DEPTH","8")
scene.render.filepath = OUT
os.makedirs(os.path.dirname(OUT), exist_ok=True)
if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "hushfield_thumbnail.blend"))
for key in os.environ.get('CAMKEYS','A').split(','):
    aim(key)
    scene.render.filepath = OUT + '_' + key
    bpy.ops.render.render(write_still=True)
print('rendered', OUT)
