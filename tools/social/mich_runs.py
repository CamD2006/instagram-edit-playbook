"""mich_runs.py : run clean_runs.main() on the social measurements (cache and draft stay in ufcr_social/michael_clean)."""
import _paths  # noqa: F401
import config
import sys, os, json, glob
import clean_runs as cr
MC = os.path.join(config.SOCIAL_DIR, "michael_clean")
cr.CLEAN = MC
names = sorted(os.path.basename(f)[:-4] for f in glob.glob(f"{MC}/soc_*.npz"))
runs, islands, segs = cr.main(names)
json.dump(dict(thresholds=cr.T, min_run_frames=cr.MIN_RUN, runs=runs, short_islands=islands, segments=segs),
          open(f"{MC}/runs_draft.json", "w"), indent=1)
for g in segs:
    if g["candidates"]: print(g["segment"], "sim>.6", g["score_gt_06"], "face", g["median_face_px"], "cand", g["candidates"], "clean", g["clean_frames"], "runs", g["runs"])
for r in runs + islands:
    print(f"{r['id']} {os.path.basename(r['source'])[:26]:26} {r['start_s']:7.3f}-{r['end_s']:7.3f} n={r['n_frames']:3d} sim {r['face_score_mean']:.2f} {r['label']:13} face {r['face_box_px']['h']}px")
