"""clean_verify.py RUNS.json : contact sheets (first / middle / last frame of each run, face-cropped) plus an
all-frames sheet per run for review, and a check that the known bad windows are not inside any run."""
import sys, os, json, numpy as np
import _paths  # noqa: F401
import config
import clean_metrics as cmx, clean_sheet as cs

WORK = config.MICHAEL_WORK
BAD = [("townhall.mp4", 8513.3, 8513.6, "O mouth"), ("townhall.mp4", 8517.0, 8517.25, "eyes closed"),
       ("townhall.mp4", 8.30, 8.40, "mid-word"), ("townhall.mp4", 1.17, 1.30, "wide open")]


def frames_of(run):
    m = cmx.load(f"{config.CLEAN_DIR}/{run['segment']}.npz")
    idx = np.where((m["t"] >= run["start_s"] - 1e-3) & (m["t"] <= run["last_frame_s"] + 1e-3))[0]
    return m, idx


def main(path, per_sheet=8, all_frames=True):
    d = json.load(open(path))
    runs = d["runs"]
    # known bad windows
    for src, a, b, why in BAD:
        hit = [r["id"] for r in runs if os.path.basename(r["source"]) == src and r["start_s"] < b and r["end_s"] > a]
        print(f"bad window {a}-{b} ({why}): {'INSIDE ' + ','.join(hit) if hit else 'excluded'}")
    sheets = []
    for s in range(0, len(runs), per_sheet):
        items = []
        for r in runs[s:s + per_sheet]:
            m, idx = frames_of(r)
            for tag, i in (("first", idx[0]), ("mid", idx[len(idx) // 2]), ("last", idx[-1])):
                items.append((r["source"], float(m["t"][i]), m["box"][i], f"{r['id']} {tag} {m['t'][i]:.3f}s",
                              f"{r['label']}, {r['n_frames']}f, {os.path.basename(r['source'])[:14]}"))
        out = f"{WORK}/clean_runs_sheet_{s // per_sheet + 1}.png"
        cs.sheet(items, out, cols=6, cell=230, title=f"Michael clean runs {s + 1}-{min(len(runs), s + per_sheet)} of {len(runs)}: first / middle / last frame")
        sheets.append(out)
    if all_frames:
        for r in runs:
            m, idx = frames_of(r)
            items = [(r["source"], float(m["t"][i]), m["box"][i], f"{m['t'][i]:.3f}", "") for i in idx]
            cs.sheet(items, f"{config.CLEAN_DIR}/allframes_{r['id']}.png", cols=8, cell=170, title=f"{r['id']} every frame")
    print("sheets:", ", ".join(os.path.basename(x) for x in sheets))


if __name__ == "__main__":
    main(sys.argv[1], all_frames=len(sys.argv) < 3)
