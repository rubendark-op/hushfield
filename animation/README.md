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

**Movement set** (2026-12-14, previews only: not published or wired into the game yet). Limbs may leave their hinges while moving (`<Joint>Pos` offsets); the head never does, and idles stand fully hinged. `plant()` in `anims.py` pins hands and feet to the ground or ladder.

| Name | Length | What it is |
|---|---|---|
| HushWalk (new version) | 0.93 s loop | Arms set low, legs set forward, body twist and weight shift |
| HushRun | 0.67 s loop | Deeper lean, bigger arm drive, trailing leg tucks up |
| HushCrawlIdle / HushCrawl | 4 s / 1.2 s loops | Prone, head up; opposite arm and leg pull together |
| HushClimb | 0.93 s loop | Hand over hand on a ladder or truss |
| HushSwimIdle / HushSwim | 3 s / 1.4 s loops | Treading water / front crawl with body roll and kicks |

**Idle variants** (played once every 14–32 s by `NpcIdle`, then back to the main idle; who does which is `VARIANTS_FOR` in `studio_scripts/NpcIdle.server.lua`):

| Name | Length | What it is |
|---|---|---|
| HushLookAround | 8 s | Slow scan both ways, rubs the back of the neck |
| HushStretch | 9 s | Arms up, arms wide, neck roll |
| HushHipsTap | 7 s | Hands on hips, impatient foot tap |
| HushYawn | 8 s | Hand to the mouth, head shake |
| HushScratchHead | 7 s | Puzzled head scratch |
| HushSkyGlance | 8 s | Looks up at the stuck sun, looks away, rubs hands |
| HushHugSelf | 8 s | Hunched, shivering, a look over the shoulder |
| HushLaugh | 6 s | Doubles over laughing, wipes an eye |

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

Published 2026-12-14 as Animation assets (Open Cloud upload of the files from `publish_rbxmx.py`) and written into `ReplicatedStorage.Hushfield.AnimIds`:

| Name | Asset id |
|---|---|
| HushWalk | 126476424538772 |
| HushIdle | 76318763734795 |
| HushTalk | 129348075120828 |
| HushShadeEyes | 133818541329167 |
| HushWait | 117937777219990 |
| HushWring | 97033479103618 |
| HushArmsCrossed | 84111635377165 |
| HushFidget | 94063547764787 |
| HushSwingSit | 98847450903867 |
| HushLookAround | 121358060166924 |
| HushStretch | 140012237059241 |
| HushHipsTap | 83628522685009 |
| HushYawn | 137890990151034 |
| HushScratchHead | 90003481824984 |
| HushSkyGlance | 123548661829503 |
| HushHugSelf | 74137154654828 |
| HushLaugh | 112325698349244 |

All nine were checked in an R6 playtest (length, loop and priority match). To republish after editing: `python publish_rbxmx.py`, upload each file in `out/` as an Animation, and update `AnimIds`. `out/` is not committed.
