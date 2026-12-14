# thumbnail

Blender (Cycles) pipeline that turns the live Studio Parts of the WHSH radio block on Main Street into the
game thumbnail render. Roblox-native look: the real blocky Parts, procedural brick/wood/grime materials,
glowing windows, golden-hour sun.

- `data/town_block.txt`: 2,239 Parts exported from Studio (`kind|x,y,z,rotation|size|rgb|Material|Transparency|Name`).
- `build_scene.py`: builds the scene. Run:
  `blender -b --factory-startup --python build_scene.py -- <out_prefix> <width> <height> <samples>`
  with env `CAMKEYS=A`. Final settings were 3840x2160 at 160 samples on GPU (OPTIX + OIDN).
  Flags: `FLAT`, `CPU`, `NOTOWN`, `DEPTH`, `SUN_ROT`, `KID` (paused seated-character experiment).
- `preview_960x540.png`: low-res check render (24 samples).
- Replaces the old box-proxy teal sedan with a modelled one; ground proxies are flattened to the real ground height (y=2.29).

Not included: the 4K renders and Figma/Photopea composition (large, and being redone). Title lockup was set in
Playfair Display Black, "HUSHFIELD." with the tagline "It is always 7:42."
