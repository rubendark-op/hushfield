"""
Builds Hushfield's R6 animations on the downloaded "Blender R6" rig.

  blender -b --factory-startup --disable-autoexec R6.blend --python build_blend.py -- <outdir> [render]

- Mutes the InternalArmature's constraints and keys its 6 Roblox-part bones directly (pure FK,
  one bone per R6 Motor6D, pivots identical to Roblox's joints).
- One Blender action per animation (fake user), saved to <outdir>/Hushfield_R6_Anims.blend.
- Writes <outdir>/export/<Name>.json: per-frame joint rotations as quaternions in ROBLOX axes,
  which tools/ in Studio turn into KeyframeSequences.
- With "render": renders PNG frames per animation to <outdir>/renders/<Name>/.
"""
import bpy, sys, os, json, math, importlib
from mathutils import Matrix, Quaternion, Vector, Euler

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0]
RENDER = len(argv) > 1 and argv[1] == "render"
ONLY = argv[2].split(",") if len(argv) > 2 else None
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anims
importlib.reload(anims)

# Roblox (x, y, z) -> Blender (x, -z, y)
P = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
PT = P.transposed()

BONE = {
    "Root": "Torso",
    "Neck": "Head",
    "RightShoulder": "Right Arm",
    "LeftShoulder": "Left Arm",
    "RightHip": "Right Leg",
    "LeftHip": "Left Leg",
}


def roblox_rot(rx, ry, rz):
    """R = RotY * RotX * RotZ in Roblox axes (degrees). Returns 3x3."""
    r = math.radians
    return (Matrix.Rotation(r(ry), 3, 'Y') @ Matrix.Rotation(r(rx), 3, 'X') @ Matrix.Rotation(r(rz), 3, 'Z'))


ia = bpy.data.objects["InternalArmature"]
pa = bpy.data.objects["__PrimaryArmature"]
for pb in ia.pose.bones:
    for c in pb.constraints:
        c.mute = True
    pb.rotation_mode = 'QUATERNION'
# The rig ships with rotation inheritance off; Roblox limbs and head DO turn with the torso.
for b in ia.data.bones:
    b.use_inherit_rotation = True
pa.hide_render = True
pa.hide_viewport = True
for o in bpy.data.objects:
    if o.name.startswith("_Shape"):
        o.hide_render = True

rest = {b.name: b.matrix_local.copy() for b in ia.data.bones}


def basis_for(joint, rot_r, pos_r):
    bn = BONE[joint]
    R_b = (P @ rot_r @ PT).to_4x4()
    head = rest[bn].translation.copy()
    if joint == "Root":
        head = rest["Torso"].translation.copy()
    D = Matrix.Translation(head + P @ Vector(pos_r)) @ R_b @ Matrix.Translation(-head)
    return rest[bn].inverted() @ D @ rest[bn]


def apply_pose(pose):
    for j, bn in BONE.items():
        rot_r = roblox_rot(*pose[j])
        pos = pose["RootPos"] if j == "Root" else pose.get(j + "Pos", (0, 0, 0))
        B = basis_for(j, rot_r, pos)
        pb = ia.pose.bones[bn]
        loc, q, _ = B.decompose()
        pb.location = loc
        pb.rotation_quaternion = q


scene = bpy.context.scene
scene.render.fps = anims.FPS
os.makedirs(os.path.join(OUT, "export"), exist_ok=True)

if ia.animation_data is None:
    ia.animation_data_create()

built = []
for fn in (anims.ALL + anims.EXTRA if ONLY else anims.ALL):
    a = fn()
    if ONLY and a["name"] not in ONLY:
        continue
    act = bpy.data.actions.get(a["name"]) or bpy.data.actions.new(a["name"])
    act.use_fake_user = True
    ia.animation_data.action = act
    export = {"name": a["name"], "fps": anims.FPS, "loop": a["loop"], "priority": a["priority"], "frames": []}
    for i, pose in enumerate(a["frames"]):
        apply_pose(pose)
        for bn in BONE.values():
            pb = ia.pose.bones[bn]
            pb.keyframe_insert("rotation_quaternion", frame=i)
            pb.keyframe_insert("location", frame=i)
        fr = {}
        for j in BONE:
            q = roblox_rot(*pose[j]).to_quaternion()
            fr[j] = [round(q.w, 6), round(q.x, 6), round(q.y, 6), round(q.z, 6)]
        fr["RootPos"] = [round(v, 5) for v in pose["RootPos"]]
        for k in anims.POS_KEYS:
            fr[k] = [round(v, 5) for v in pose[k]]
        export["frames"].append(fr)
    with open(os.path.join(OUT, "export", a["name"] + ".json"), "w") as f:
        json.dump(export, f)
    built.append((a["name"], len(a["frames"])))
    print("BUILT", a["name"], len(a["frames"]))


# ---------------------------------------------------------------- preview stage
VIEW = {"front": (0, 12, 3.6), "side": (12, 0, 3.2), "back": (7.5, -9.5, 5.2)}.get(os.environ.get("VIEW"), (7.5, 9.5, 4.6))


def stage():
    if bpy.data.objects.get("PreviewCam"):
        return
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = "PreviewGround"
    m = bpy.data.materials.new("PreviewGroundMat")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.35, 0.16, 0.08, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.6
    ground.data.materials.append(m)

    sun = bpy.data.lights.new("PreviewSun", 'SUN')
    sun.energy = 4.0
    sun.color = (1.0, 0.55, 0.25)
    so = bpy.data.objects.new("PreviewSun", sun)
    so.rotation_euler = Euler((math.radians(80), 0, math.radians(-60)))
    scene.collection.objects.link(so)

    cam = bpy.data.cameras.new("PreviewCam")
    cam.lens = 50
    co = bpy.data.objects.new("PreviewCam", cam)
    co.location = VIEW
    scene.collection.objects.link(co)
    tgt = bpy.data.objects.new("PreviewTarget", None)
    tgt.location = (0, 0, 2.6)
    scene.collection.objects.link(tgt)
    tc = co.constraints.new('TRACK_TO')
    tc.target = tgt
    tc.track_axis = 'TRACK_NEGATIVE_Z'
    tc.up_axis = 'UP_Y'
    scene.camera = co

    w = scene.world or bpy.data.worlds.new("World")
    scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.9, 0.45, 0.2, 1)
    bg.inputs["Strength"].default_value = 0.7


stage()
bpy.data.objects["PreviewCam"].location = VIEW

if RENDER:
    try:
        scene.render.engine = 'BLENDER_EEVEE'
    except Exception:
        scene.render.engine = 'BLENDER_WORKBENCH'
    scene.render.resolution_x = 480
    scene.render.resolution_y = 480
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    ladder = []
    for x in (-1.25, 1.25):
        ladder.append(((x, 1.5, 4.5), (0.12, 0.12, 5)))
    for k in range(12):
        ladder.append(((0, 1.5, 0.4 + k * 0.8), (1.25, 0.1, 0.1)))
    props = []
    for loc, sc in ladder:
        bpy.ops.mesh.primitive_cube_add(size=2, location=loc)
        bpy.context.active_object.scale = sc
        props.append(bpy.context.active_object)
    for name, n in built:
        ia.animation_data.action = bpy.data.actions[name]
        for o in props:
            o.hide_render = name != "HushClimb"
        bpy.data.objects["PreviewGround"].hide_render = name.startswith("HushSwim")
        scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.12, 0.35, 0.5, 1) if name.startswith("HushSwim") else (0.9, 0.45, 0.2, 1)
        d = os.path.join(OUT, "renders", name)
        os.makedirs(d, exist_ok=True)
        step = 1 if n <= 40 else 2
        for i in range(0, n, step):
            scene.frame_set(i)
            scene.render.filepath = os.path.join(d, "f%04d.png" % i)
            bpy.ops.render.render(write_still=True)
        print("RENDERED", name)

if RENDER:
    for o in props:
        bpy.data.objects.remove(o)

# leave the walk active, frame range on it
walk = bpy.data.actions.get("HushWalk")
if walk:
    ia.animation_data.action = walk
    scene.frame_start, scene.frame_end = 0, 27
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "Hushfield_R6_Anims.blend"))
print("SAVED")
