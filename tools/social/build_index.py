"""build_index.py : assemble $SOCIAL_DIR/index.json from analysis/, notes.json, dedupe.json, the crawl lists in
$CRAWL_DIR (xlist.txt, xmeta/, tt_list.txt, ig_list.txt, ig_meta.txt, local_vids.txt) and a usage grep over every
project's build.py and assets/sources.json. Optional EXTRA_LOCAL_GLOB adds more local videos for the status-id match."""
import os, json, glob, re, time, datetime
import _paths  # noqa: F401
import config
D = config.SOCIAL_DIR
S = config.CRAWL_DIR
BANNED = "ufcr_linedance_at_bbq"
notes = json.load(open(f"{D}/notes.json")) if os.path.exists(f"{D}/notes.json") else {}
dd = json.load(open(f"{D}/dedupe.json")) if os.path.exists(f"{D}/dedupe.json") else {}

def clean(t):
    t = (t or "").replace("\u2014", ", ").replace("\u2013", "-").replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    t = "".join(ch for ch in t if ord(ch) < 0x2000)
    return re.sub(r"\s+", " ", t).strip()

def iso(ts):
    return datetime.datetime.fromtimestamp(int(ts), datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")

# platform metadata
meta = {}
for l in open(f"{S}/xlist.txt"):
    p = l.split()
    meta.setdefault("x_" + p[0], dict(url=f"https://x.com/UFCR/status/{p[0]}", post_date=p[1][:16] + ("Z" if "T" in p[1] else "")))
for f in glob.glob(f"{S}/xmeta/*.json"):
    sid = os.path.basename(f)[:-5]
    try: j = json.load(open(f))
    except Exception: continue
    if not j: continue
    e = (j.get("entries") or [j])[0]
    m = meta.setdefault("x_" + sid, dict(url=f"https://x.com/UFCR/status/{sid}"))
    m["post_text"] = (e.get("description") or "")[:400]
    if e.get("timestamp"): m["post_date"] = iso(e["timestamp"])
    if e.get("uploader_id") and e.get("uploader_id") != "UFCR": m["video_uploader"] = e.get("uploader_id")
for l in open(f"{S}/tt_list.txt"):
    p = l.rstrip("\n").split("|")
    meta["tt_" + p[0]] = dict(url=f"https://www.tiktok.com/@uf.college.republ/video/{p[0]}", post_date=iso(p[1]),
                              post_text=p[3] if len(p) > 3 else "")
if os.path.exists(f"{S}/ig_meta.txt"):
    for l in open(f"{S}/ig_meta.txt"):
        p = l.strip().split("|")
        if len(p) >= 2 and p[1] != "NA":
            meta["ig_" + p[0]] = dict(url=f"https://www.instagram.com/reel/{p[0]}/", post_date=iso(p[1]))
for code in open(f"{S}/ig_list.txt").read().split():
    meta.setdefault("ig_" + code, dict(url=f"https://www.instagram.com/reel/{code}/"))

# usage corpus
corpus = {}
for f in glob.glob(f"{config.PROJECTS_GLOB}/assets/sources.json") + glob.glob(f"{config.PROJECTS_GLOB}/build*.py"):
    proj = next((p for p in f.split(os.sep) if p.startswith("UFCR_")), os.path.basename(os.path.dirname(f)))
    try: corpus[proj] = corpus.get(proj, "") + open(f, errors="ignore").read()
    except Exception: pass

def used(tokens):
    return sorted(p for p, txt in corpus.items() if any(t and t in txt for t in tokens))

def ranges(faces, thr=0.6):
    ts = sorted(set(f["t"] for f in faces if f["sim"] > thr))
    out = []
    for t in ts:
        if out and t - out[-1][1] <= 1.5: out[-1][1] = t
        else: out.append([t, t])
    res = []
    for a, b in out:
        px = max(f["fpx"] for f in faces if f["sim"] > thr and a <= f["t"] <= b)
        sm = max(f["sim"] for f in faces if f["sim"] > thr and a <= f["t"] <= b)
        res.append(dict(start_s=a, end_s=round(b + 1.0, 2), max_face_px=px, max_score=sm))
    return res

# automatic duplicate decisions: same video re-posted (duration within 1 s and mutual frame match)
anal = {}
for f in glob.glob(f"{D}/analysis/*.json"):
    a = json.load(open(f)); pr = a.get("probe", {})
    if pr.get("w"): anal[os.path.basename(f)[:-5]] = pr
def px(b): return anal[b]["w"] * anal[b]["h"]
pref = {"x": 0, "ig": 1, "tt": 2}
auto_dup, auto_have = {}, {}
for c, r in dd.items():
    b = c[:-4]
    if b not in anal: continue
    for s in r["social"]:
        b2 = s["file"][:-4]
        if b2 not in anal: continue
        back = [z for z in dd.get(s["file"], {}).get("social", []) if z["file"] == c]
        if s["frac"] >= 0.5 and back and back[0]["frac"] >= 0.5 and abs(anal[b]["dur"] - anal[b2]["dur"]) <= 1.0:
            better = (px(b2), -pref[b2.split("_")[0]]) > (px(b), -pref[b.split("_")[0]])
            if better and b not in auto_dup: auto_dup[b] = b2
    for l in r["local"]:
        if l["frac"] >= 0.6 and abs(anal[b]["dur"] - l["ref_dur"]) <= 1.0:
            lw, lh = [int(v) for v in l.get("ref_res", "0x0").split("x")]
            if px(b) > lw * lh * 1.2:
                auto_have[b] = dict(path=l["path"], note=f"social copy is higher resolution ({anal[b]['w']}x{anal[b]['h']} vs {lw}x{lh}); kept as an upgrade")
            else:
                auto_have[b] = dict(path=l["path"], note="same video already in the local library")
# status id already in a local file name (same duration)
import subprocess
LV = ([l.strip() for l in open(config.LOCAL_VIDS) if l.strip()] if os.path.exists(config.LOCAL_VIDS) else []) + \
     (glob.glob(os.path.expanduser(os.environ["EXTRA_LOCAL_GLOB"])) if os.environ.get("EXTRA_LOCAL_GLOB") else [])
for b, pr in anal.items():
    sid = b.split("_")[1]
    for lp in LV:
        if sid in os.path.basename(lp):
            try: ld = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", lp], capture_output=True, text=True).stdout)
            except Exception: continue
            if abs(ld - pr["dur"]) <= 1.0 and b not in auto_have:
                auto_have[b] = dict(path=lp, note="same post already downloaded locally (status id in the file name)")
# follow chains so every duplicate points at a primary
for b in list(auto_dup):
    seen = {b}; t = auto_dup[b]
    while t in auto_dup and t not in seen: seen.add(t); t = auto_dup[t]
    auto_dup[b] = t
clips, dupes, banned = [], [], []
for f in sorted(glob.glob(f"{D}/analysis/*.json")):
    a = json.load(open(f)); b = os.path.basename(f)[:-5]
    path = f"{D}/{b}.mp4"
    if not os.path.exists(path): continue
    pr = a.get("probe", {})
    if not pr.get("w"): continue                     # audio-only (photo slideshow): not footage
    plat = {"x": "x", "tt": "tiktok", "ig": "instagram"}[b.split("_")[0]]
    sid = b.split("_", 1)[1].split("_")[0]
    m = meta.get(b) or meta.get(re.sub(r"_\d+$", "", b), {})
    n = notes.get(b, {})
    d = dd.get(os.path.basename(path), {})
    loc = [x for x in d.get("local", []) if x["frac"] >= 0.15]
    if any(BANNED in x["path"] for x in loc):
        banned.append(b); continue
    mich = ranges(a.get("faces", []))
    toks = [sid, b] + [os.path.basename(x["path"]) for x in loc if x["frac"] >= 0.5]
    up = used(toks)
    e = dict(id=b, file=path, platform=plat, source_url=m.get("url"), post_date=m.get("post_date"),
             post_text=clean(m.get("post_text", ""))[:280], duration_s=pr["dur"], resolution=f'{pr["w"]}x{pr["h"]}',
             orientation="vertical" if pr["h"] > pr["w"] else ("square" if pr["h"] == pr["w"] else "horizontal"),
             fps=pr["fps"], has_audio=pr.get("audio"),
             description=n.get("desc", "PENDING: not yet checked by eye"), tags=n.get("tags", []),
             kind=n.get("kind", "unknown"), era=n.get("era", "current chapter (2025-2026)"),
             michael_andre=dict(appears=bool(mich), ranges=mich, note=n.get("michael_note", "")),
             fishback_focus=n.get("fishback_focus", False),
             marks=dict(summary=n.get("marks", "unchecked"), static_overlay_boxes_norm_xywh=[x[:4] for x in a.get("static_boxes", [])]),
             moments=[dict(start_s=x[0], end_s=x[1], what=x[2]) for x in n.get("moments", [])],
             cuts_s=a.get("cuts", [])[:60], times_used_before=len(up), used_in=up,
             local_overlap=[dict(path=x["path"], local_duration_s=x["ref_dur"], frac_of_clip=x["frac"],
                                 relation=("same video" if abs(x["ref_dur"] - pr["dur"]) <= 1.0 else
                                           "segment of a longer local file" if x["ref_dur"] > pr["dur"] else
                                           "longer than the local file (contains it or the same locked-off shot)"))
                            for x in loc if x["frac"] >= 0.3],
             sheet=f"{D}/sheets/{b}.jpg")
    if m.get("video_uploader"): e["video_uploader"] = m["video_uploader"]
    e["footage_already_local"] = any(x["frac"] >= 0.5 for x in loc)
    e["fresh"] = e["times_used_before"] == 0 and not e["footage_already_local"]
    dup = n.get("dup_of") or auto_dup.get(b)
    if dup:
        e["duplicate_of"] = dup; dupes.append(e); continue
    have = n.get("already_have") or auto_have.get(b)
    if have and not (isinstance(have, dict) and "upgrade" in have.get("note", "")):
        e["already_have"] = have; dupes.append(e); continue
    if have: e["upgrade_of_local"] = have
    clips.append(e)
# resolve duplicate chains to a primary clip (or to the local file the target already duplicates)
byid = {e["id"]: e for e in dupes}
for e in dupes:
    seen = set()
    while e.get("duplicate_of") in byid and e["duplicate_of"] not in seen:
        seen.add(e["duplicate_of"]); t = byid[e["duplicate_of"]]
        if t.get("duplicate_of"): e["duplicate_of"] = t["duplicate_of"]
        else:
            e["already_have"] = t.get("already_have"); e["duplicate_of"] = t["id"] + " (itself already local)"; break
clips.sort(key=lambda e: (not e["fresh"], {"raw": 0, "edit": 1}.get(e["kind"], 2), -(e["duration_s"] or 0)))
idx = dict(generated=time.strftime("%Y-%m-%d %H:%M"), library=D,
           sources=dict(x="https://x.com/UFCR (search from:UFCR filter:videos, filter:media, plus the Videos tab)",
                        tiktok="https://www.tiktok.com/@uf.college.republ", instagram="https://www.instagram.com/ufcollegerepublicans/ (logged out: newest 16 reels only)"),
           fresh_rule="fresh = no project assets/sources.json or build.py mentions the file, its status id, or a local file it overlaps (>= 50% of frames), and its footage is not already in the local library",
           times_used_rule="count of edit projects whose sources.json/build.py mention the clip file, its status/post id, or a local file the clip overlaps by >= 50% of frames (so a town hall clip inherits townhall.mp4 usage)",
           michael_rule="face print (config.FACE_PRINT) via faceid.py, sampled 1 fps on frames scaled to max 1920 px; score > 0.6 = Michael; ranges are 1 s resolution",
           partial=any(c["description"].startswith("PENDING") for c in clips),
           counts=dict(clips=len(clips), duplicates_or_already_had=len(dupes), banned_skipped=len(banned)),
           clips=clips, duplicates=dupes, banned_skipped=banned)
json.dump(idx, open(f"{D}/index.json.tmp", "w"), indent=1)
os.replace(f"{D}/index.json.tmp", f"{D}/index.json")
print(len(clips), "clips;", len(dupes), "dupes;", len(banned), "banned; pending", sum(c["description"].startswith("PENDING") for c in clips))
