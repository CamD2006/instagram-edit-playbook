"""mich_sheets.py : every-frame face crops of each social run (long runs sampled to 24 frames) for review by eye."""
import _paths  # noqa: F401
import config
import sys, os, json, numpy as np
import clean_metrics as cmx, clean_sheet as cs
MC = os.path.join(config.SOCIAL_DIR, "michael_clean")
d = json.load(open(f"{MC}/runs_draft.json"))
for r in d["runs"]:
    m = cmx.load(f"{MC}/{r['segment']}.npz")
    idx = np.where((m["t"] >= r["start_s"] - 1e-3) & (m["t"] <= r["last_frame_s"] + 1e-3))[0]
    if len(idx) > 24: idx = idx[np.linspace(0, len(idx) - 1, 24).astype(int)]
    items = [(r["source"], float(m["t"][i]), m["box"][i], f"{m['t'][i]:.3f}", "") for i in idx]
    cs.sheet(items, f"{MC}/allframes_{r['id']}.png", cols=8, cell=150, title=f"{r['id']} {os.path.basename(r['source'])} {r['label']}")
print(len(d["runs"]), "sheets")
