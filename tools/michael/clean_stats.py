"""clean_stats.py NPZ [t0 t1 ...]: metric percentiles over Michael frames, then frame rows for the given windows."""
import sys, numpy as np
import _paths  # noqa: F401
import config
import clean_metrics as cmx

COLS = ["sim", "ear_r", "ear_l", "eyeBlinkLeft", "eyeBlinkRight", "eyeLookDownLeft", "open", "mar", "mwidth", "lift",
        "teeth", "jawOpen", "mouthFunnel", "mouthPucker", "mouthSmileLeft", "mouthSmileRight", "brow", "browInnerUp",
        "browOuterUpLeft", "yaw", "pitch", "face_px"]
SHORT = ["sim", "earR", "earL", "blkL", "blkR", "lkDn", "open", "mar", "mw", "lift", "teeth", "jaw", "funl", "puck",
         "smL", "smR", "brow", "brIn", "brOL", "yaw", "pit", "fpx"]

m = cmx.load(sys.argv[1])
sel = m["ok"] & (m["sim"] > 0.6)
print(f"{sys.argv[1]}: {len(m['t'])} frames, landmarks {m['ok'].sum()}, sim>0.6 with landmarks {sel.sum()}")
if sel.sum():
    print("pct   " + " ".join(f"{s:>6}" for s in SHORT))
    for q in (5, 25, 50, 75, 95):
        print(f"p{q:<4} " + " ".join(f"{np.nanpercentile(m[c][sel], q):6.2f}" for c in COLS))
w = [float(a) for a in sys.argv[2:]]
for a, b in zip(w[::2], w[1::2]):
    print(f"-- window {a}-{b}")
    print("t        " + " ".join(f"{s:>6}" for s in SHORT))
    for i in np.where((m["t"] >= a - 1e-3) & (m["t"] <= b + 1e-3))[0]:
        print(f"{m['t'][i]:<8.3f} " + " ".join(f"{m[c][i]:6.2f}" for c in COLS))
