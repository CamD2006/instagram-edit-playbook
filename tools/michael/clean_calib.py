"""clean_calib.py OUT.png METRIC EDGES FILTER NPZ... : sample frames per metric bin for calibration by eye.
EDGES like "0,0.03,0.06,0.1"; FILTER is a python expression over metric arrays m[...] (e.g. "m['open']<0.06")."""
import sys, numpy as np
import _paths  # noqa: F401
import config
import clean_metrics as cmx, clean_sheet as cs

out, metric, edges, filt = sys.argv[1], sys.argv[2], [float(v) for v in sys.argv[3].split(",")], sys.argv[4]
per = 9
items = []
rng = np.random.default_rng(7)
ms = [cmx.load(p) for p in sys.argv[5:]]
for a, b in zip(edges, edges[1:]):
    pool = []
    for m in ms:
        v = eval(metric, {"m": m, "np": np}) if not metric.isidentifier() else m[metric]
        keep = m["ok"] & (m["sim"] > 0.6) & (v >= a) & (v < b) & eval(filt, {"m": m, "np": np})
        pool += [(m, i, float(v[i])) for i in np.where(keep)[0]]
    if not pool:
        continue
    # spread picks: keep frames at least 0.5 s apart where possible
    rng.shuffle(pool)
    pick = []
    for m, i, val in pool:
        if all(not (q[0] is m and abs(m["t"][q[1]] - m["t"][i]) < 0.5) for q in pick):
            pick.append((m, i, val))
        if len(pick) == per:
            break
    pick.sort(key=lambda q: q[2])
    for m, i, val in pick:
        tag = "C" if m["t"][i] > 1000 else "O"
        items.append((m["src"], float(m["t"][i]), m["box"][i], f"{tag}{m['t'][i]:.3f}", f"[{a:g},{b:g}) {val:.3f}"))
    items += [None] * ((-len(items)) % per)
items = [it for it in items]
real = [it if it else ("", 0, (0, 0, 1, 1), "", "") for it in items]
cs.sheet(real, out, cols=per, cell=190, title=f"{metric} bins {edges} | filter {filt}")
print(out, sum(1 for it in items if it))
