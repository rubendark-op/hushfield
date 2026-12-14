"""
Turns export/<Name>.json into a compact Luau call for ServerStorage.Hushfield.AnimBuilder:
  python to_luau.py HushWalk [step]   -> prints Luau
Each key row: frame, then for Root/Neck/RS/LS/RH/LH a quaternion (w,x,y,z), then RootPos x,y,z.
"""
import json, sys, os

ORDER = ["Root", "Neck", "RightShoulder", "LeftShoulder", "RightHip", "LeftHip"]
name = sys.argv[1]
step = int(sys.argv[2]) if len(sys.argv) > 2 else 1
d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "export", name + ".json")))
frames = d["frames"]
idx = list(range(0, len(frames), step))
rows = []
for i in idx:
    fr = frames[i]
    vals = [i]
    for j in ORDER:
        vals += [round(v, 4) for v in fr[j]]
    vals += [round(v, 4) for v in fr["RootPos"]]
    rows.append("{" + ",".join(("%g" % v) for v in vals) + "}")
print('return require(game.ServerStorage.Hushfield.AnimBuilder).build("%s", %d, %s, "%s", {%s})'
      % (d["name"], len(frames), "true" if d["loop"] else "false", d["priority"], ",".join(rows)))
