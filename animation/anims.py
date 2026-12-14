"""
Hushfield R6 animation definitions (source of truth).

Every animation is written as R6 joint rotations in ROBLOX axes, as seen from the joint's
Part0 (Torso for limbs and head, HumanoidRootPart for the root):
  +X rotation swings a hanging limb FORWARD, tilts the head BACK (look up)
  +Y rotation turns toward the character's LEFT (yaw)
  +Z rotation lifts the RIGHT arm outward / tilts toward the right
Root also has a translation offset (studs, Roblox axes: +Y up, -Z forward).

Style notes (from the reference reels):
  - pose-to-pose with clear holds, snappy eases between them
  - the head does the acting; arms stay close to the body
  - follow-through: arms lag the legs, head lags the torso
  - walks are relaxed: small arm swing, a little torso sway, steady head

Run standalone to sanity-check: python anims.py
"""
import math

FPS = 30
JOINTS = ["Root", "Neck", "RightShoulder", "LeftShoulder", "RightHip", "LeftHip"]


# ---------------------------------------------------------------- easing
def ease(name, t):
    t = max(0.0, min(1.0, t))
    if name == "linear":
        return t
    if name == "in":
        return t * t * t
    if name == "out":
        return 1 - (1 - t) ** 3
    if name == "inout":
        return 4 * t * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2
    if name == "snap":  # fast start, long settle: TKY-style pose hits
        return 1 - (1 - t) ** 5
    if name == "back":  # tiny overshoot then settle
        c1, c3 = 1.4, 2.4
        return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2
    if name == "hold":
        return 0.0
    raise ValueError(name)


def blank():
    p = {j: [0.0, 0.0, 0.0] for j in JOINTS}
    p["RootPos"] = [0.0, 0.0, 0.0]
    return p


def keyed(length, keys, loop=True):
    """keys: list of (frame, pose_dict, ease_into_this_key). Missing joints = 0.
    Returns per-frame list of full poses (length frames)."""
    full = []
    for f, pose, e in keys:
        b = blank()
        for k, v in pose.items():
            b[k] = list(v)
        full.append((f, b, e))
    if loop and full[-1][0] != length:
        full.append((length, full[0][1], full[0][2]))
    out = []
    for fr in range(length):
        for i in range(len(full) - 1):
            f0, p0, _ = full[i]
            f1, p1, e1 = full[i + 1]
            if f0 <= fr <= f1:
                t = 0 if f1 == f0 else (fr - f0) / (f1 - f0)
                w = ease(e1, t)
                p = {k: [a + (b - a) * w for a, b in zip(p0[k], p1[k])] for k in p0}
                out.append(p)
                break
    return out


def add(frames, layer):
    """add a procedural layer: layer(frame_index) -> partial pose dict"""
    for i, p in enumerate(frames):
        for k, v in layer(i).items():
            p[k] = [a + b for a, b in zip(p[k], v)]
    return frames


# ---------------------------------------------------------------- WALK
def walk():
    n = 28  # 0.93 s per full cycle (two steps)
    frames = []
    for i in range(n):
        f = 2 * math.pi * i / n
        s = math.sin(f)
        shaped = math.copysign(abs(s) ** 0.8, s)           # legs snap a little at the extremes
        lag = math.sin(f - 0.45)                             # arms trail the legs
        lagshaped = math.copysign(abs(lag) ** 0.9, lag)
        p = blank()
        p["RightHip"] = [31 * shaped, 0, 0]
        p["LeftHip"] = [-31 * shaped, 0, 0]
        # opposite arm to leg, small swing, slightly out from the body
        p["RightShoulder"] = [-24 * lagshaped + 2, 0, 5]
        p["LeftShoulder"] = [24 * lagshaped + 2, 0, -5]
        # body: bob (low at contact), twist with the shoulders, lean onto the stance leg
        p["RootPos"] = [0, 0.07 * math.cos(2 * f) - 0.02, 0]
        p["Root"] = [-3 - 1.2 * (1 - math.cos(2 * f)) / 2, -4 * s, 1.6 * math.sin(f - 0.3)]
        # head stays steady: counters the twist, a slow nod a beat late, eyes slightly down
        p["Neck"] = [-3 + 1.4 * math.cos(2 * f - 0.6), 3.4 * math.sin(f - 0.25), -1.2 * math.sin(f - 0.5)]
        frames.append(p)
    return {"name": "HushWalk", "loop": True, "priority": "Movement", "frames": frames}


# ---------------------------------------------------------------- IDLE (breathing + weight shift + a glance)
def idle():
    n = 150  # 5 s
    keys = [
        (0,   {}, "inout"),
        (40,  {"Neck": (-2, 0, 0)}, "inout"),
        (52,  {"Neck": (-1, 14, 2)}, "snap"),       # glance to the left...
        (88,  {"Neck": (-1, 15, 2)}, "inout"),      # ...hold it
        (100, {"Neck": (-3, -2, 0)}, "snap"),       # snap back, slightly past
        (150, {}, "inout"),
    ]
    frames = keyed(n, keys)

    def breathe(i):
        t = 2 * math.pi * i / n
        b = math.sin(2 * t)           # two breaths per loop
        w = math.sin(t)               # one slow weight shift
        return {
            "RootPos": [0.04 * w, 0.03 * b, 0],
            "Root": [0.8 * b, 1.0 * w, 1.4 * w],
            "RightShoulder": [0.6 * b, 0, 1.2 + 1.0 * b],
            "LeftShoulder": [0.6 * b, 0, -1.2 - 1.0 * b],
            "RightHip": [0, 0, -1.4 * w],
            "LeftHip": [0, 0, -1.4 * w],
            "Neck": [-0.8 * b, 0, -0.8 * w],
        }
    return {"name": "HushIdle", "loop": True, "priority": "Idle", "frames": add(frames, breathe)}


# ---------------------------------------------------------------- WAIT ("any minute now": look down the road, check the watch)
def wait():
    n = 300  # 10 s
    look_road = {"Neck": (2, -38, -3), "Root": (0, -6, 0)}
    raise_watch = {"LeftShoulder": (70, -38, 8), "Neck": (-26, 14, 4), "Root": (-3, 4, 0)}
    keys = [
        (0,   {}, "inout"),
        (30,  {}, "hold"),
        (44,  look_road, "snap"),                     # turn to the road
        (110, {"Neck": (3, -40, -3), "Root": (0, -6, 0)}, "inout"),   # hold, a tiny drift
        (124, {"Neck": (-4, -6, 0)}, "inout"),        # give up, back
        (150, {"Neck": (-4, -4, 0)}, "hold"),
        (162, raise_watch, "back"),                   # wrist up, head down to it
        (210, {"LeftShoulder": (72, -38, 8), "Neck": (-27, 14, 4), "Root": (-3, 4, 0)}, "inout"),
        (216, {"LeftShoulder": (72, -38, 8), "Neck": (-14, -10, 0), "Root": (-3, 4, 0)}, "snap"),  # glance up the road again
        (236, {"LeftShoulder": (72, -38, 8), "Neck": (-14, -12, 0), "Root": (-3, 4, 0)}, "inout"),
        (252, {"Neck": (-2, 0, 0)}, "inout"),         # arm drops, any minute now
        (300, {}, "inout"),
    ]
    frames = keyed(n, keys)

    def breathe(i):
        b = math.sin(4 * math.pi * i / n * 2)
        return {"RootPos": [0, 0.025 * b, 0], "Root": [0.6 * b, 0, 0], "Neck": [-0.5 * b, 0, 0]}
    return {"name": "HushWait", "loop": True, "priority": "Idle", "frames": add(frames, breathe)}


# ---------------------------------------------------------------- TALK (gesture loop for dialogue)
def talk():
    n = 120  # 4 s
    keys = [
        (0,   {}, "inout"),
        (8,   {"RightShoulder": (34, 10, 12), "Neck": (-4, 4, 3), "Root": (-2, 3, 0)}, "snap"),   # open hand out
        (30,  {"RightShoulder": (36, 12, 13), "Neck": (-3, 5, 3), "Root": (-2, 3, 0)}, "inout"),
        (38,  {"RightShoulder": (26, 4, 8), "Neck": (-7, 2, 0), "Root": (-2, 2, 0)}, "inout"),     # small nod
        (46,  {"RightShoulder": (30, 6, 10), "Neck": (-2, 3, 1), "Root": (-2, 2, 0)}, "inout"),
        (62,  {"RightShoulder": (6, 0, 4), "LeftShoulder": (30, -8, -12), "Neck": (-3, -6, -3), "Root": (-1, -3, 0)}, "snap"),  # switch hands
        (84,  {"LeftShoulder": (32, -9, -12), "Neck": (-2, -7, -3), "Root": (-1, -3, 0)}, "inout"),
        (94,  {"LeftShoulder": (14, -2, -6), "Neck": (-6, -2, 0)}, "inout"),
        (120, {}, "inout"),
    ]
    frames = keyed(n, keys)

    def breathe(i):
        b = math.sin(2 * math.pi * i / n * 2)
        return {"RootPos": [0, 0.025 * b, 0], "Root": [0.5 * b, 0, 0]}
    return {"name": "HushTalk", "loop": True, "priority": "Action", "frames": add(frames, breathe)}


# ---------------------------------------------------------------- SQUINT (look into the sun, shade the eyes)
def shade():
    n = 180  # 6 s
    shade = {"RightShoulder": (150, 0, -36), "Neck": (8, 0, 0), "Root": (1, 0, 0)}
    keys = [
        (0,   {}, "inout"),
        (20,  {"Neck": (6, 0, 0)}, "inout"),         # look up toward the light
        (32,  shade, "back"),                         # hand up to shade the eyes
        (130, {"RightShoulder": (148, 0, -35), "Neck": (10, 4, 0), "Root": (1, 1, 0)}, "inout"),
        (150, {"Neck": (-4, 0, 0)}, "inout"),
        (180, {}, "inout"),
    ]
    frames = keyed(n, keys)

    def breathe(i):
        b = math.sin(2 * math.pi * i / n * 3)
        return {"RootPos": [0, 0.02 * b, 0], "Root": [0.5 * b, 0, 0]}
    return {"name": "HushShadeEyes", "loop": True, "priority": "Idle", "frames": add(frames, breathe)}


ALL = [walk, idle, wait, talk, shade]


if __name__ == "__main__":
    for fn in ALL:
        a = fn()
        print(a["name"], len(a["frames"]), "frames", "%.2fs" % (len(a["frames"]) / FPS))
