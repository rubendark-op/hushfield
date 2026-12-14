# Hushfield animation pipeline (Blender → Roblox R6)

The animations are written once as R6 joint rotations, keyed onto the community "Blender R6" rig, rendered for review, then rebuilt in Studio as KeyframeSequences.

| File | What it is |
|---|---|
| `anims.py` | **Source of truth.** Each animation as poses per joint, in Roblox axes (degrees), plus easing and procedural layers. |
| `build_blend.py` | Run inside Blender. It loads the R6 rig, mutes the InternalArmature constraints, keys one action per animation, renders previews, writes `export/*.json` and saves `Hushfield_R6_Anims.blend`. |
| `to_luau.py` | Turns an export into a Luau call to `ServerStorage.Hushfield.AnimBuilder`. |
| `Hushfield_R6_Anims.blend` | The rig with all actions; open it in Blender to scrub or polish by hand. |
| `previews/*.mp4` | Eevee renders of each animation. |

## Current set

| Name | Length | Used by |
|---|---|---|
| HushWalk | 0.93 s loop | Player walk/run (R6), NPC walks later |
| HushIdle | 5 s loop | Most NPCs, player idle: breathing, a weight shift, a glance and a snap back |
| HushWait | 10 s loop | Silas, Pearl, Wen, Hollis, Dot: looks down the road, checks the watch ("any minute now") |
| HushShadeEyes | 6 s loop | Ezra, Hank, Agnes: shades the eyes against the sun |
| HushTalk | 4 s loop | Any NPC while a player is talking to it (layered over the idle) |
| HushWring | 8 s loop | Mabel: hands knotted at the apron, a glance up the road |
| HushArmsCrossed | 7 s loop | Brandt, Ray |
| HushFidget | 6 s loop | Theo: rocking, looking around, kicking the dirt |
| HushSwingSit | 4 s loop | June, on the park swing |

Style notes from the reference reels: pose-to-pose with holds, snappy eases, the head does the acting, arms trail the legs, and a relaxed walk with a small arm swing.

## Rebuild

```bash
blender -b --factory-startup --disable-autoexec "Blender R6.blend" --python build_blend.py -- <outdir> render
python to_luau.py HushWalk 2   # paste the output into Studio's command bar (or run via MCP)
```

## Joint math (for whoever touches this next)

- Blender (x, y, z) = Roblox (x, −z, y). The rig faces Blender +Y, which is Roblox −Z (forward).
- A pose is `R = RotY · RotX · RotZ` about the joint pivot, in Part0's axes.
- In Studio, `Transform = C0⁻¹ · (T(pivot + offset) · R · T(−pivot)) · C0`, where pivot = `C0.Position`.

This was checked numerically. With the right hip at +30°, the right leg's center lands at (0.50, −1.86, −0.51) in Roblox and Blender alike.

## Going live

Temporary ids only work in Studio. Publish each KeyframeSequence in `ReplicatedStorage.Hushfield.Animations` (right-click > Save to Roblox, or the Animation Editor's Publish), then paste the ids into `ReplicatedStorage.Hushfield.AnimIds`.
