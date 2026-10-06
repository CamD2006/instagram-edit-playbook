"""ref_hash.py LIST OUTDIR [fps] : hash every video in LIST into OUTDIR/<md5 of path>.json"""
import sys, os, json, hashlib
import _paths  # noqa: F401
import config, vhash
lst, out = sys.argv[1], sys.argv[2]
fps = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
os.makedirs(out, exist_ok=True)
for p in [l.strip() for l in open(lst) if l.strip()]:
    f = os.path.join(out, hashlib.md5(p.encode()).hexdigest() + ".json")
    if os.path.exists(f): continue
    try:
        pr = vhash.probe(p)
        if not pr["w"]: hs = []
        else: hs = vhash.frame_hashes(p, fps)
        json.dump(dict(path=p, probe=pr, fps=fps, h=[x[1] for x in hs]), open(f, "w"))
    except Exception as e:
        json.dump(dict(path=p, err=str(e)), open(f, "w"))
print("done", lst)
