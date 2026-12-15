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
# Detached-limb style: every non-root joint can also carry an offset (studs, in Torso axes).
# A Roblox KeyframeSequence Pose is a full CFrame, so the part can sit off its hinge.
POS_KEYS = ["NeckPos", "RightShoulderPos", "LeftShoulderPos", "RightHipPos", "LeftHipPos"]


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
    for k in POS_KEYS:
        p[k] = [0.0, 0.0, 0.0]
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


# ---------------------------------------------------------------- WALK, step 1: leg and arm swing
def _walk_base():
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
    return {"name": "_HushWalkBase", "loop": True, "priority": "Movement", "frames": frames}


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


# ---------------------------------------------------------------- WRING (Mabel: hands knotted at the apron, glances at the road)
def wring():
    n = 240  # 8 s
    hands = {"RightShoulder": (52, 46, -6), "LeftShoulder": (50, -46, 6), "Neck": (-14, 0, 0), "Root": (-3, 0, 0)}
    keys = [
        (0,   hands, "inout"),
        (70,  {**hands, "Neck": (-16, 3, 1)}, "inout"),
        (80,  {**hands, "Neck": (-2, -30, -2), "Root": (-1, -5, 0)}, "snap"),    # looks up the road...
        (120, {**hands, "Neck": (-1, -32, -2), "Root": (-1, -5, 0)}, "inout"),   # ...holds...
        (134, {**hands, "Neck": (-18, -4, 0), "Root": (-4, 0, 0)}, "inout"),     # ...looks back down. nothing.
        (200, {**hands, "Neck": (-15, 2, 1)}, "inout"),
        (240, hands, "inout"),
    ]
    frames = keyed(n, keys)

    def rub(i):
        t = 2 * math.pi * i / n
        r = math.sin(t * 6)          # hands working over each other
        b = math.sin(t * 3)
        return {
            "RightShoulder": [2.5 * r, 3 * r, 0],
            "LeftShoulder": [-2.5 * r, -3 * r, 0],
            "RootPos": [0, 0.025 * b, 0],
            "Root": [0.6 * b, 0, 0],
        }
    return {"name": "HushWring", "loop": True, "priority": "Idle", "frames": add(frames, rub)}


# ---------------------------------------------------------------- ARMS CROSSED (Brandt, Ray)
def crossed():
    n = 210  # 7 s
    base = {"RightShoulder": (84, 50, -4), "LeftShoulder": (78, -48, 4), "Root": (1.5, 0, 0), "Neck": (-2, 0, 0),
            "RightHip": (0, 0, 3), "LeftHip": (0, 0, -3)}
    keys = [
        (0,   base, "inout"),
        (90,  {**base, "Neck": (-1, 4, 0)}, "inout"),
        (100, {**base, "Neck": (3, 22, 4), "Root": (1.5, 6, 0)}, "snap"),      # sizes you up
        (150, {**base, "Neck": (4, 23, 4), "Root": (1.5, 6, 0)}, "inout"),
        (162, {**base, "Neck": (-4, -2, 0)}, "snap"),                            # looks away
        (210, base, "inout"),
    ]
    frames = keyed(n, keys)

    def breathe(i):
        t = 2 * math.pi * i / n
        b = math.sin(t * 3)
        w = math.sin(t)
        return {"RootPos": [0.03 * w, 0.03 * b, 0], "Root": [0.8 * b, 0, 1.2 * w],
                "RightShoulder": [1.2 * b, 0, 0], "LeftShoulder": [1.2 * b, 0, 0]}
    return {"name": "HushArmsCrossed", "loop": True, "priority": "Idle", "frames": add(frames, breathe)}


# ---------------------------------------------------------------- FIDGET (Theo: hands behind back, rocking, looking around)
def fidget():
    n = 180  # 6 s
    base = {"RightShoulder": (-24, -32, -2), "LeftShoulder": (-24, 32, 2), "Neck": (-4, 0, 0)}
    keys = [
        (0,   base, "inout"),
        (30,  {**base, "Neck": (-2, 26, 6)}, "snap"),     # what's over there
        (60,  {**base, "Neck": (-2, 28, 6)}, "inout"),
        (70,  {**base, "Neck": (6, -20, -6)}, "snap"),    # and there
        (104, {**base, "Neck": (7, -22, -6)}, "inout"),
        (116, {**base, "Neck": (-12, 0, 0)}, "inout"),    # kicks at the dirt
        (124, {**base, "Neck": (-14, 0, 0), "RightHip": (24, 0, 0)}, "snap"),
        (132, {**base, "Neck": (-14, 0, 0), "RightHip": (-6, 0, 0)}, "snap"),
        (140, {**base, "Neck": (-14, 0, 0), "RightHip": (20, 0, 0)}, "snap"),
        (150, {**base, "Neck": (-10, 0, 0)}, "inout"),
        (180, base, "inout"),
    ]
    frames = keyed(n, keys)

    def rock(i):
        t = 2 * math.pi * i / n
        r = math.sin(t * 6)          # heel-toe rocking
        return {"RootPos": [0, 0.06 * max(0.0, r), 0], "Root": [2.0 * r, 0, 0],
                "RightHip": [-2.0 * r, 0, 0], "LeftHip": [-2.0 * r, 0, 0]}
    return {"name": "HushFidget", "loop": True, "priority": "Idle", "frames": add(frames, rock)}


# ---------------------------------------------------------------- SWING SIT (June: on the swing, holding the chains, kicking her feet)
def swing():
    n = 120  # 4 s
    frames = []
    for i in range(n):
        t = 2 * math.pi * i / n
        s = math.sin(t)
        k = math.sin(t * 2)
        p = blank()
        p["RightHip"] = [86 + 14 * s, 0, 2]
        p["LeftHip"] = [86 + 14 * math.sin(t + 0.5), 0, -2]
        p["RightShoulder"] = [128 + 3 * s, 0, -7]    # hands up on the chains
        p["LeftShoulder"] = [128 + 3 * s, 0, 7]
        p["Root"] = [5 * s, 0, 0]                    # gentle rock back and forth
        p["Neck"] = [-6 - 3 * s + 1.5 * k, 6 * math.sin(t * 0.5), 2 * math.sin(t * 0.5)]
        frames.append(p)
    return {"name": "HushSwingSit", "loop": True, "priority": "Idle", "frames": frames}


# ================================================================ IDLE VARIANTS (2026-12-14)
# Extra standing idles so a character doesn't loop one motion forever. NpcIdle plays a
# character's main idle and now and then swaps in one of these, then goes back.
# Style from the reference reel: each one is a little moment with a beat (a look, a laugh,
# a yawn), clear holds, snappy hits, and the body settling after.


def planted(frames):
    """Keep the feet under the body: counter the torso's lean/turn at the hips and shift the
    torso so the hip line stays over the feet. Call after all layers are added."""
    for p in frames:
        rx, ry, rz = p["Root"]
        for h in ("RightHip", "LeftHip"):
            p[h] = [p[h][0] - rx, p[h][1] - ry, p[h][2] - rz]
        a = math.radians(rx)
        p["RootPos"] = [p["RootPos"][0], p["RootPos"][1] + (math.cos(a) - 1), p["RootPos"][2] + math.sin(a)]
    return frames


def breath(n, per_loop=2, amt=1.0):
    def layer(i):
        b = math.sin(2 * math.pi * i / n * per_loop)
        return {"RootPos": [0, 0.025 * amt * b, 0], "Root": [0.6 * amt * b, 0, 0], "Neck": [-0.5 * amt * b, 0, 0],
                "RightShoulder": [0.5 * amt * b, 0, 0.8 * amt * b], "LeftShoulder": [0.5 * amt * b, 0, -0.8 * amt * b]}
    return layer


def window(i, a, b, fade=6):
    """0..1 envelope that is 1 between frames a and b, with short fades."""
    if i < a - fade or i > b + fade:
        return 0.0
    if i < a:
        return (i - (a - fade)) / fade
    if i > b:
        return 1 - (i - b) / fade
    return 1.0


# ---------------------------------------------------------------- LOOK AROUND (slow scan, rubs the back of the neck)
def look_around():
    n = 240  # 8 s
    rub = {"RightShoulder": (172, 0, -26), "Neck": (-14, -4, -3), "Root": (-2, 0, 0)}
    keys = [
        (0,   {}, "inout"),
        (20,  {}, "hold"),
        (44,  {"Neck": (-2, 36, 3), "Root": (0, 5, 0)}, "inout"),          # slow look left
        (84,  {"Neck": (-1, 38, 3), "Root": (0, 5, 0)}, "inout"),
        (118, {"Neck": (1, -40, -3), "Root": (0, -6, 0)}, "inout"),        # pans all the way right
        (150, {"Neck": (2, -42, -3), "Root": (0, -6, 0)}, "inout"),
        (160, {"Neck": (-6, -6, 0)}, "snap"),                               # back to centre
        (176, rub, "back"),                                                 # rubs the back of the neck
        (206, {**rub, "Neck": (-16, 3, 2)}, "inout"),
        (222, {"Neck": (-3, 0, 0)}, "inout"),
        (240, {}, "inout"),
    ]
    frames = keyed(n, keys)

    def rubbing(i):
        w = window(i, 180, 204)
        r = math.sin(i * 0.9)
        return {"RightShoulder": [4 * r * w, 3 * r * w, 0]}
    frames = add(add(frames, breath(n, 3)), rubbing)
    return {"name": "HushLookAround", "loop": True, "priority": "Idle", "frames": planted(frames)}


# ---------------------------------------------------------------- STRETCH (arms up, out, a neck roll)
def stretch():
    n = 270  # 9 s
    up = {"RightShoulder": (176, 0, 10), "LeftShoulder": (176, 0, -10), "Neck": (14, 0, 0), "Root": (5, 0, 0),
          "RootPos": (0, 0.06, 0)}
    out = {"RightShoulder": (8, 0, 92), "LeftShoulder": (8, 0, -92), "Neck": (6, 0, 0), "Root": (3, 0, 0)}
    keys = [
        (0,   {}, "inout"),
        (24,  {"Neck": (-4, 0, 0), "Root": (-2, 0, 0)}, "inout"),           # gathers
        (46,  up, "back"),                                                  # reach up
        (92,  {**up, "RightShoulder": (179, 0, 13), "LeftShoulder": (179, 0, -13), "Neck": (16, 0, 0)}, "inout"),
        (114, out, "inout"),                                                # arms out wide
        (146, {**out, "RightShoulder": (4, 0, 95), "LeftShoulder": (4, 0, -95)}, "inout"),
        (168, {"Neck": (-12, 0, 0)}, "inout"),                              # drop, head down
        (184, {"Neck": (-8, 0, 18)}, "inout"),                              # neck roll right...
        (200, {"Neck": (6, 0, 0)}, "inout"),                                # ...back...
        (216, {"Neck": (-8, 0, -18)}, "inout"),                             # ...left
        (232, {"Neck": (-2, 0, 0)}, "inout"),
        (270, {}, "inout"),
    ]
    frames = add(keyed(n, keys), breath(n, 3))
    return {"name": "HushStretch", "loop": True, "priority": "Idle", "frames": planted(frames)}


# ---------------------------------------------------------------- HANDS ON HIPS (impatient foot tap)
def hips_tap():
    n = 210  # 7 s
    base = {"RightShoulder": (-14, -10, 34), "LeftShoulder": (-14, 10, -34), "Root": (1, 0, -2), "Neck": (-2, 0, 0)}
    keys = [
        (0,   base, "inout"),
        (30,  {**base, "Neck": (-1, -22, -5)}, "snap"),                     # looks off, unimpressed
        (110, {**base, "Neck": (-2, -24, -6)}, "inout"),
        (122, {**base, "Neck": (-6, 4, 4)}, "snap"),                        # huffs, looks back
        (128, {**base, "Neck": (-9, 4, 4), "RootPos": (0, -0.03, 0)}, "inout"),
        (140, {**base, "Neck": (-3, 2, 2)}, "inout"),
        (210, base, "inout"),
    ]
    frames = keyed(n, keys)

    def tap(i):
        w = window(i, 40, 104, 4)
        t = (i % 14) / 14.0
        lift = 9 * math.sin(math.pi * min(1.0, t * 2.2)) * w   # quick toe-lift, longer rest
        return {"RightHip": [lift, 0, 0]}
    frames = add(add(frames, breath(n, 3)), tap)
    return {"name": "HushHipsTap", "loop": True, "priority": "Idle", "frames": planted(frames)}


# ---------------------------------------------------------------- YAWN (hand to the mouth, head shake)
def yawn():
    n = 240  # 8 s
    mouth = {"RightShoulder": (132, 0, -34), "Neck": (16, 2, 0), "Root": (5, 0, 0), "RootPos": (0, 0.04, 0)}
    keys = [
        (0,   {}, "inout"),
        (20,  {"Neck": (-3, 0, 0)}, "inout"),
        (40,  {"Neck": (14, 0, 0), "Root": (4, 0, 0)}, "inout"),           # the yawn starts in the head
        (50,  mouth, "back"),                                              # hand comes up to cover it
        (92,  {**mouth, "Neck": (19, 3, 2), "Root": (6, 0, 0)}, "inout"),
        (106, {"Neck": (-8, 0, 0)}, "inout"),                              # hand drops
        (112, {"Neck": (-8, 12, 0)}, "inout"),                             # little head shake
        (118, {"Neck": (-8, -12, 0)}, "inout"),
        (124, {"Neck": (-7, 6, 0)}, "inout"),
        (132, {"Neck": (-5, 0, 0)}, "inout"),
        (240, {}, "inout"),
    ]
    frames = add(keyed(n, keys), breath(n, 2))
    return {"name": "HushYawn", "loop": True, "priority": "Idle", "frames": planted(frames)}


# ---------------------------------------------------------------- SCRATCH HEAD (puzzled)
def scratch_head():
    n = 210  # 7 s
    scratch = {"RightShoulder": (168, 0, -30), "Neck": (-4, -6, -12), "Root": (0, 0, -2)}
    keys = [
        (0,   {}, "inout"),
        (24,  {"Neck": (-3, -8, -12)}, "inout"),                           # head tilts: huh
        (36,  scratch, "back"),                                            # hand up to the head
        (96,  {**scratch, "Neck": (-6, -4, -14)}, "inout"),
        (110, {"Neck": (-2, 10, 8)}, "inout"),                             # drop, tilt the other way
        (150, {"Neck": (-3, 12, 9)}, "inout"),
        (166, {"Neck": (-3, 0, 0)}, "inout"),
        (210, {}, "inout"),
    ]
    frames = keyed(n, keys)

    def scratching(i):
        w = window(i, 42, 92)
        s = math.sin(i * 1.6)
        return {"RightShoulder": [3.5 * s * w, 0, 2 * s * w], "Neck": [0, 0, 1.0 * s * w]}
    frames = add(add(frames, breath(n, 2)), scratching)
    return {"name": "HushScratchHead", "loop": True, "priority": "Idle", "frames": planted(frames)}


# ---------------------------------------------------------------- SKY GLANCE (the sun hasn't moved; rubs the hands, lets it go)
def sky_glance():
    n = 240  # 8 s
    hands = {"RightShoulder": (34, 26, -4), "LeftShoulder": (34, -26, 4)}
    keys = [
        (0,   {}, "inout"),
        (30,  {"Neck": (28, 6, 0), "Root": (3, 0, 0)}, "inout"),           # slowly looks up at the sky
        (86,  {"Neck": (30, 8, 2), "Root": (3, 0, 0)}, "inout"),
        (96,  {"Neck": (31, -14, -2), "Root": (3, -3, 0)}, "snap"),        # checks another patch of it
        (134, {"Neck": (32, -15, -2), "Root": (3, -3, 0)}, "inout"),
        (146, {"Neck": (-14, 0, 0), "Root": (-2, 0, 0)}, "snap"),          # looks down: not thinking about it
        (160, {**hands, "Neck": (-12, 0, 0), "Root": (-2, 0, 0)}, "inout"),
        (206, {**hands, "Neck": (-10, 3, 0), "Root": (-2, 0, 0)}, "inout"),
        (226, {"Neck": (-3, 0, 0)}, "inout"),
        (240, {}, "inout"),
    ]
    frames = keyed(n, keys)

    def rub(i):
        w = window(i, 162, 204)
        r = math.sin(i * 1.1)
        return {"RightShoulder": [2.5 * r * w, 3 * r * w, 0], "LeftShoulder": [-2.5 * r * w, -3 * r * w, 0]}
    frames = add(add(frames, breath(n, 2)), rub)
    return {"name": "HushSkyGlance", "loop": True, "priority": "Idle", "frames": planted(frames)}


# ---------------------------------------------------------------- HUG SELF (cold, hunched, a look over the shoulder)
def hug_self():
    n = 240  # 8 s
    base = {"RightShoulder": (74, 58, -2), "LeftShoulder": (72, -58, 2), "Neck": (-12, 0, 0), "Root": (-5, 0, 0)}
    keys = [
        (0,   base, "inout"),
        (64,  {**base, "Neck": (-13, 4, 1)}, "inout"),
        (74,  {**base, "Neck": (-4, 62, 5), "Root": (-4, 12, 0)}, "snap"),   # what was that? over the shoulder
        (122, {**base, "Neck": (-3, 64, 5), "Root": (-4, 12, 0)}, "inout"),
        (132, {**base, "Neck": (-15, -2, 0)}, "snap"),                        # back, quicker than it went
        (240, base, "inout"),
    ]
    frames = keyed(n, keys)

    def shiver(i):
        t = 2 * math.pi * i / n
        s = math.sin(i * 2.3) * (0.5 + 0.5 * window(i, 150, 200, 20))
        b = math.sin(t * 3)
        return {"RightShoulder": [1.8 * s, 0, 0], "LeftShoulder": [-1.8 * s, 0, 0], "Neck": [0, 0, 0.6 * s],
                "RootPos": [0, 0.02 * b, 0], "Root": [0.5 * b, 0, 0]}
    frames = add(frames, shiver)
    return {"name": "HushHugSelf", "loop": True, "priority": "Idle", "frames": planted(frames)}


# ---------------------------------------------------------------- LAUGH (doubles over, wipes an eye)
def laugh():
    n = 180  # 6 s
    belly = {"RightShoulder": (38, 42, -4)}
    keys = [
        (0,   {}, "inout"),
        (10,  {**belly, "Neck": (12, 0, 0), "Root": (3, 0, 0)}, "snap"),               # head back: ha!
        (40,  {**belly, "Neck": (10, 4, 2), "Root": (2, 0, 0)}, "inout"),
        (52,  {**belly, "LeftShoulder": (34, 0, -8), "Neck": (-18, 0, 0), "Root": (-20, 0, 0)}, "snap"),  # doubles over
        (92,  {**belly, "LeftShoulder": (36, 0, -8), "Neck": (-16, -4, 0), "Root": (-19, 0, 0)}, "inout"),
        (104, {**belly, "Neck": (8, 0, 0), "Root": (0, 0, 0)}, "inout"),                 # comes back up
        (118, {"RightShoulder": (150, 0, -40), "Neck": (-4, 4, 2)}, "back"),             # wipes an eye
        (138, {"RightShoulder": (148, 0, -38), "Neck": (-5, 4, 2)}, "inout"),
        (150, {"Neck": (-3, 0, 0)}, "inout"),
        (180, {}, "inout"),
    ]
    frames = keyed(n, keys)

    def shake(i):
        w = window(i, 12, 98, 8)
        s = math.sin(i * 1.5)
        return {"Root": [2.6 * s * w, 0, 0], "Neck": [2.0 * s * w, 0, 0], "RootPos": [0, 0.03 * s * w, 0],
                "LeftShoulder": [1.5 * s * w, 0, 0]}
    frames = add(frames, shake)
    return {"name": "HushLaugh", "loop": True, "priority": "Idle", "frames": planted(frames)}


# ---------------------------------------------------------------- WALK V3: the original walk, restyled
def _walk_limbs():
    """HushWalk's own leg and arm swing, with the arms set lower than the torso top, the legs set
    forward of it, and far less bounce and sway. Offsets exist only here (moving); idles stay
    fully hinged, and the head never leaves the neck."""
    frames = _walk_base()["frames"]
    n = len(frames)
    for i, p in enumerate(frames):
        f = 2 * math.pi * i / n
        p["RootPos"] = [0, 0.025 * math.cos(2 * f), 0]       # was 0.07
        p["Root"] = [-3, -1.5 * math.sin(f), 0]              # was 4 deg twist + 1.6 deg roll
        p["Neck"] = [1, 1.5 * math.sin(f), 0]                # cancels the twist: head looks ahead
        p["RightShoulder"][2], p["LeftShoulder"][2] = 7, -7  # hands a little away from the hips
        p["RightShoulderPos"] = [0.04, -0.32, 0]              # shoulders sit below the torso top
        p["LeftShoulderPos"] = [-0.04, -0.32, 0]
        p["RightHipPos"] = [0, 0, -0.25]                     # legs step out in front of the torso
        p["LeftHipPos"] = [0, 0, -0.25]
    return {"name": "_HushWalkLimbs", "loop": True, "priority": "Movement", "frames": frames}


# ---------------------------------------------------------------- WALK V4: V3 plus whole-body motion
def walk():
    """The limbs above, with the body joining in. f = 90 deg is the right foot's contact; cos f > 0 means
    the right leg is swinging and the weight is on the left foot."""
    frames = _walk_limbs()["frames"]
    n = len(frames)
    for i, p in enumerate(frames):
        f = 2 * math.pi * i / n
        s, c = math.sin(f), math.cos(f)
        twist = -6.5 * math.sin(f - 0.15)                    # shoulders turn against the stride
        roll = 1.5 * c                                       # leans onto the standing foot
        pitch = -4 - 1.6 * math.cos(2 * f - 2.6)             # dips into each step, then recovers
        p["Root"] = [pitch, twist, roll]
        p["RootPos"] = [-0.06 * c, 0.04 * math.cos(2 * f - 0.25), 0]
        # legs undo most of the torso's turn and lean, so the feet still travel straight
        for j in ("RightHip", "LeftHip"):
            p[j] = [p[j][0], -0.8 * twist, -0.8 * roll]
        # head keeps looking ahead, a beat late, with a small nod per step
        p["Neck"] = [2.5 + 1.8 * math.cos(2 * f - 3.4), 5.2 * math.sin(f - 0.45), -1.1 * math.cos(f - 0.35)]
        # arms: cross slightly in front on the way forward, open on the way back; shoulders roll and settle late
        for j, sd in (("RightShoulder", 1), ("LeftShoulder", -1)):
            a = (p[j][0] - 2) / 24                           # -1 back .. 1 forward
            p[j] = [p[j][0], 5 * sd * max(0.0, a), sd * (7 - 3.5 * a)]
            x, y, z = p[j + "Pos"]
            p[j + "Pos"] = [x, y + 0.045 * math.cos(2 * f - 1.1), z - 0.07 * a]
    return {"name": "HushWalk", "loop": True, "priority": "Movement", "frames": frames}


# ---------------------------------------------------------------- planted limbs (crawl, climb, swim)
# World space here = Roblox axes with the ground at y = 0 and the character facing -Z.
PIVOT = {"Neck": (0, 1, 0), "RightShoulder": (1, .5, 0), "LeftShoulder": (-1, .5, 0), "RightHip": (1, -1, 0), "LeftHip": (-1, -1, 0)}
CENTER = {"Neck": (0, .5, 0), "RightShoulder": (.5, -.5, 0), "LeftShoulder": (-.5, -.5, 0), "RightHip": (-.5, -1, 0), "LeftHip": (.5, -1, 0)}


def _rot(rx, ry, rz):
    """RotY * RotX * RotZ (degrees) as rows; same order as build_blend.roblox_rot."""
    x, y, z = map(math.radians, (rx, ry, rz))
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return [[cy * cz + sy * sx * sz, -cy * sz + sy * sx * cz, sy * cx],
            [cx * sz, cx * cz, -sx],
            [-sy * cz + cy * sx * sz, sy * sz + cy * sx * cz, cy * cx]]


def _mv(m, v):
    return [sum(m[i][k] * v[k] for k in range(3)) for i in range(3)]


def _tr(m):
    return [[m[j][i] for j in range(3)] for i in range(3)]


def _mm(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def _euler(m):
    return [math.degrees(math.asin(max(-1, min(1, -m[1][2])))), math.degrees(math.atan2(m[0][2], m[2][2])),
            math.degrees(math.atan2(m[1][0], m[1][1]))]


def torso(p):
    return _rot(*p["Root"]), [p["RootPos"][0], 3 + p["RootPos"][1], p["RootPos"][2]]


def socket(p, x, y, z=0.0):
    """a point on the torso (torso axes, studs from its centre) in world space"""
    R, t = torso(p)
    return [a + b for a, b in zip(t, _mv(R, (x, y, z)))]


def plant(p, joint, start, end):
    """Aim a limb from start towards end and put its tip exactly ON end. If the points are closer or
    further than the limb's 2 studs, the top slides off the hinge: that is the detached look."""
    d = [b - a for a, b in zip(start, end)]
    L = math.sqrt(sum(v * v for v in d))
    d = [v / L for v in d]
    Rw = _rot(math.degrees(math.atan2(-d[2], -d[1])), 0, math.degrees(math.asin(d[0])))
    R, t = torso(p)
    Rl = _mm(_tr(R), Rw)
    c = _mv(_tr(R), [e - v - q for e, v, q in zip(end, d, t)])
    p[joint] = _euler(Rl)
    p[joint + "Pos"] = [a - b - o for a, b, o in zip(c, PIVOT[joint], _mv(Rl, CENTER[joint]))]


def lowest(p):
    """lowest point of each part, world height (0 = ground)"""
    R, t = torso(p)
    out = {"Torso": min(t[1] + _mv(R, (a, b, c))[1] for a in (-1, 1) for b in (-1, 1) for c in (-.5, .5))}
    for j in PIVOT:
        Rl = _rot(*p[j])
        hs = (.5, .5, .5) if j == "Neck" else (.5, 1, .5)
        ys = []
        for a in (-1, 1):
            for b in (-1, 1):
                for c in (-1, 1):
                    v = _mv(Rl, [o + k * h for o, k, h in zip(CENTER[j], (a, b, c), hs)])
                    v = [q + w + e for q, w, e in zip(PIVOT[j], p[j + "Pos"], v)]
                    ys.append(t[1] + _mv(R, v)[1])
        out[j] = min(ys)
    return out


def stride(t, plant_part=0.6):
    """phase 0..1 -> (travel 1 front .. 0 back, lift 0..1). Planted = steady travel back; then a quick eased return."""
    t %= 1
    if t < plant_part:
        return 1 - t / plant_part, 0.0
    u = (t - plant_part) / (1 - plant_part)
    return u * u * (3 - 2 * u), math.sin(math.pi * u)


SIDES = (("Right", 1, 0.0), ("Left", -1, 0.5))


# ---------------------------------------------------------------- RUN
def run():
    n = 20  # 0.67 s per two steps
    frames = []
    for i in range(n):
        f = 2 * math.pi * i / n
        s, c = math.sin(f), math.cos(f)
        p = blank()
        twist, roll = -11 * math.sin(f - 0.15), 2.2 * c
        p["Root"] = [-13 - 2.5 * math.cos(2 * f - 2.6), twist, roll]
        p["RootPos"] = [-0.06 * c, 0.0 + 0.11 * math.cos(2 * f - 0.2), 0]
        p["Neck"] = [10 + 2.5 * math.cos(2 * f - 3.4), 9 * math.sin(f - 0.4), -1.6 * math.cos(f - 0.35)]
        for side, sd, _ in SIDES:
            g = math.copysign(abs(s) ** 0.8, s) * sd
            lift = max(0.0, c * sd)                          # the leg coming forward tucks up
            p[side + "Hip"] = [8 + 50 * g, -0.8 * twist, -0.8 * roll]
            p[side + "HipPos"] = [0, 0.32 * lift, -0.28]
            l = -math.sin(f - 0.4) * sd
            a = math.copysign(abs(l) ** 0.85, l)
            p[side + "Shoulder"] = [10 + 52 * a, 14 * sd * max(0.0, a), sd * (9 - 5 * a)]
            p[side + "ShoulderPos"] = [0.04 * sd, -0.3 + 0.07 * math.cos(2 * f - 1.1), -0.14 * a]
        frames.append(p)
    return {"name": "HushRun", "loop": True, "priority": "Movement", "frames": frames}


# ---------------------------------------------------------------- CRAWL (prone)
def _prone(p, pitch=-74, yaw=0.0, roll=0.0, x=0.0, y=0.0):
    p["Root"] = [pitch, yaw, roll]
    p["RootPos"] = [x, -2.16 + y, 0]
    p["Neck"] = [66, -yaw * 0.8, 0]


def crawl_idle():
    n = 120
    frames = []
    for i in range(n):
        t = 2 * math.pi * i / n
        b, w = math.sin(2 * t), math.sin(t)
        p = blank()
        _prone(p, -73 + 1.2 * b, 1.5 * w, 1.2 * w, 0, 0.03 * b)
        look = 16 * (window(i, 34, 78, 9)) - 12 * window(i, 92, 112, 7)
        p["Neck"] = [66 - 1.5 * b, look, 0]
        for side, sd, _ in SIDES:
            plant(p, side + "Shoulder", socket(p, 1.4 * sd, 0.55), [1.0 * sd, 0.51, -2.35])
            plant(p, side + "Hip", socket(p, 0.55 * sd, -1), [0.95 * sd, 0.51, 2.85])
        frames.append(p)
    return {"name": "HushCrawlIdle", "loop": True, "priority": "Idle", "frames": frames}


def crawl():
    n = 36
    frames = []
    for i in range(n):
        t = i / n
        f = 2 * math.pi * t
        p = blank()
        _prone(p, -75 + 1.5 * math.cos(2 * f), 8 * math.cos(f - 0.2), 5 * math.sin(f), 0.06 * math.sin(f), 0.05 + 0.03 * math.cos(2 * f))
        p["Neck"] = [67 + 2 * math.cos(2 * f - 0.8), -6 * math.cos(f - 0.6), 0]
        for side, sd, ph in SIDES:
            u, lift = stride(t + ph)
            plant(p, side + "Shoulder", socket(p, 1.4 * sd, 0.55), [(1.2 + 0.25 * lift) * sd, 0.5 + 0.35 * lift, -1.75 - 1.05 * u])
            u, lift = stride(t + ph + 0.5)                   # opposite leg pushes with the arm
            plant(p, side + "Hip", socket(p, 0.6 * sd, -1), [(0.9 + 1.0 * u) * sd, 0.53 + 0.15 * lift, 3.1 - 1.25 * u])
        frames.append(p)
    return {"name": "HushCrawl", "loop": True, "priority": "Movement", "frames": frames}


# ---------------------------------------------------------------- CLIMB (ladder plane 1.35 studs ahead)
def climb():
    n = 28
    frames = []
    for i in range(n):
        t = i / n
        f = 2 * math.pi * t
        p = blank()
        p["Root"] = [-5 + 1.5 * math.cos(2 * f), 5 * math.sin(f - 0.3), 4 * math.sin(f - 0.3)]
        p["RootPos"] = [0.08 * math.sin(f - 0.3), 0.07 * math.sin(2 * f), 0]
        p["Neck"] = [16 + 2 * math.cos(2 * f - 0.6), -4 * math.sin(f - 0.6), -2 * math.sin(f - 0.6)]
        for side, sd, ph in SIDES:
            u, lift = stride(t + ph)
            plant(p, side + "Shoulder", socket(p, 1.4 * sd, 0.6), [(1.05 + 0.12 * lift) * sd, 3.85 + 1.45 * u, -1.35 + 0.35 * lift])
            u, lift = stride(t + ph + 0.5)
            plant(p, side + "Hip", socket(p, 0.5 * sd, -0.95, -0.15), [0.55 * sd, 0.2 + 1.0 * u, -1.0 + 0.3 * lift])
        frames.append(p)
    return {"name": "HushClimb", "loop": True, "priority": "Movement", "frames": frames}


# ---------------------------------------------------------------- SWIM
def swim_idle():
    n = 90
    frames = []
    for i in range(n):
        f = 2 * math.pi * i / n
        k = 2 * f
        p = blank()
        p["Root"] = [-9 + 2 * math.sin(k), 3 * math.sin(f), 2.5 * math.sin(f)]
        p["RootPos"] = [0.06 * math.sin(f), 0.12 * math.sin(k), 0]
        p["Neck"] = [8 - 2 * math.sin(k - 0.4), -3 * math.sin(f - 0.3), -2 * math.sin(f - 0.3)]
        for side, sd, ph in SIDES:
            sweep = math.sin(k)                              # both arms press down and out, then draw in
            p[side + "Shoulder"] = [32 + 12 * math.cos(k), -18 * sd * math.cos(k), sd * (62 - 16 * sweep)]
            p[side + "ShoulderPos"] = [0.12 * sd, -0.12 + 0.05 * math.sin(k - 0.8), -0.08]
            g = math.sin(k + 2 * math.pi * ph)               # slow bicycle kick
            p[side + "Hip"] = [12 + 26 * g, 0, 4 * sd]
            p[side + "HipPos"] = [0, 0.14 * math.cos(k + 2 * math.pi * ph), -0.15]
        frames.append(p)
    return {"name": "HushSwimIdle", "loop": True, "priority": "Idle", "frames": frames}


def swim():
    """front crawl: arms wheel overhead -> down -> hip -> over the back, three kicks per arm"""
    n = 42
    frames = []
    for i in range(n):
        t = i / n
        f = 2 * math.pi * t
        p = blank()
        p["Root"] = [-76 + 2 * math.cos(2 * f), 4 * math.sin(f), 0]
        # roll about the spine: after RotY*RotX, RotZ would spin the front face, so use the long (Y) axis
        p["Root"] = _euler(_mm(_rot(*p["Root"]), _rot(0, 17 * math.cos(f), 0)))
        p["RootPos"] = [0, 0.05 * math.sin(2 * f), 0]
        p["Neck"] = [52 + 3 * math.cos(2 * f), -13 * math.cos(f), 0]
        for side, sd, ph in SIDES:
            u = t + ph
            u += 0.07 * math.sin(2 * math.pi * u)            # quick through the recovery, long at the reach
            a = 180 - 360 * u
            p[side + "Shoulder"] = [a, 0, sd * (9 + 9 * max(0.0, -math.sin(math.radians(a))))]
            out = [0, -0.35 * max(0.0, -math.cos(math.radians(a))), 0]   # reaches past the shoulder at full stretch
            p[side + "ShoulderPos"] = _mv(_rot(*p[side + "Shoulder"]), out)
            p[side + "ShoulderPos"][0] += 0.08 * sd
            p[side + "Hip"] = [-4 + 19 * math.sin(3 * f + 2 * math.pi * ph), 0, 3 * sd]
            p[side + "HipPos"] = [0, -0.08, 0]
        frames.append(p)
    return {"name": "HushSwim", "loop": True, "priority": "Movement", "frames": frames}


MOVEMENT = [run, crawl_idle, crawl, climb, swim_idle, swim]

VARIANTS = [look_around, stretch, hips_tap, yawn, scratch_head, sky_glance, hug_self, laugh]

ALL = [walk, idle, wait, talk, shade, wring, crossed, fidget, swing] + VARIANTS
ALL += MOVEMENT
EXTRA = []   # put experiments here: built only when named on the command line


if __name__ == "__main__":
    for fn in ALL:
        a = fn()
        print(a["name"], len(a["frames"]), "frames", "%.2fs" % (len(a["frames"]) / FPS))
