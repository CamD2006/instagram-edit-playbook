"""dedupe.py REFDIR OUT.json : match every analysed clip's 1 fps pHashes against the local reference hashes
and against the other new clips. Writes per-clip best matches."""
import sys, os, json, glob, numpy as np
import _paths  # noqa: F401
import config
D = config.SOCIAL_DIR
refdir, out = sys.argv[1], sys.argv[2]
THR = 8

def pc(x):  # popcount of uint64 array
    return np.unpackbits(x.view(np.uint8).reshape(-1, 8), axis=1).sum(1)

def ok(h):
    c = bin(h).count("1"); return 10 <= c <= 54

refs, rid = [], []
names = []
for f in glob.glob(f"{refdir}/*.json"):
    j = json.load(open(f))
    if "h" not in j or not j["h"]: continue
    names.append((j["path"], j["probe"]["dur"], j["probe"]["w"], j["probe"]["h"]))
    k = len(names) - 1
    for h in j["h"]:
        if ok(h): refs.append(h); rid.append(k)
refs = np.array(refs, dtype=np.uint64); rid = np.array(rid)
clips = {}
for f in glob.glob(f"{D}/analysis/*.json"):
    j = json.load(open(f))
    hs = [h for t, h in j.get("hashes", []) if ok(h)]
    clips[j["file"]] = dict(dur=j["probe"]["dur"], h=np.array(hs, dtype=np.uint64))
res = {}
for c, v in clips.items():
    r = dict(dur=v["dur"], n=len(v["h"]), local=[], social=[])
    if len(v["h"]) == 0 or len(refs) == 0:
        res[c] = r; continue
    cnt = {}
    for h in v["h"]:
        d = pc(refs ^ h)
        for k in set(rid[d <= THR].tolist()):
            cnt[k] = cnt.get(k, 0) + 1
    r["local"] = sorted([dict(path=names[k][0], ref_dur=names[k][1], ref_res=f"{names[k][2]}x{names[k][3]}", frac=round(n / len(v["h"]), 2))
                         for k, n in cnt.items() if n / len(v["h"]) >= 0.15], key=lambda z: -z["frac"])[:5]
    for c2, v2 in clips.items():
        if c2 == c or len(v2["h"]) == 0: continue
        m = sum(1 for h in v["h"] if (pc(v2["h"] ^ h) <= THR).any())
        if m / len(v["h"]) >= 0.3:
            r["social"].append(dict(file=c2, dur=v2["dur"], frac=round(m / len(v["h"]), 2)))
    r["social"].sort(key=lambda z: -z["frac"])
    res[c] = r
json.dump(res, open(out, "w"), indent=1)
print(len(res), "clips;", sum(1 for r in res.values() if r["local"]), "with local matches;",
      sum(1 for r in res.values() if r["social"]), "with social matches")
