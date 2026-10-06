"""onepass.py CLIP OUTDIR : one hw-decoded pass at 2 fps -> 1 fps pHashes, cut estimates, static-overlay boxes,
Michael face-print hits (YuNet + SFace vs work/michael_ref.npy, frames scaled to max 1920 px like scan.py)."""
import sys, os, json, subprocess, numpy as np, cv2
import _paths  # noqa: F401
import config, vhash, faceid
REF = faceid.load_print()
clip, outdir = sys.argv[1], sys.argv[2]
base = os.path.splitext(os.path.basename(clip))[0]
pr = vhash.probe(clip)
res = dict(file=os.path.basename(clip), probe=pr, hashes=[], cuts=[], static_boxes=[], faces=[])
if pr["w"]:
    sc = min(1.0, 1920 / max(pr["w"], pr["h"]))
    W, H = int(pr["w"] * sc) // 2 * 2, int(pr["h"] * sc) // 2 * 2
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-hwaccel", "videotoolbox", "-i", clip, "-vf", f"fps=2,scale={W}:{H}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    i, prev, diffs, edges = 0, None, [], []
    NS = 12; want = [round(pr["dur"] * (k + 0.5) / NS * 2) for k in range(NS)]; thumbs = {}
    vert = H > W; cw, ch = (200, 356) if vert else (360, 203)
    sw = 320; sh = max(2, int(round(H * sw / W / 2) * 2))
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        im = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        t = round(i / 2.0, 2)
        if i in want and i not in thumbs:
            from PIL import Image
            th = Image.fromarray(im); th.thumbnail((cw, ch)); thumbs[i] = (t, th)
        g = cv2.cvtColor(cv2.resize(im, (sw, sh), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
        small = cv2.resize(g, (64, 36), interpolation=cv2.INTER_AREA).astype(np.float32)
        if prev is not None: diffs.append((t, float(np.mean(np.abs(small - prev)))))
        prev = small
        if i % 2 == 0:
            res["hashes"].append((t, vhash.phash(cv2.resize(g, (32, 32), interpolation=cv2.INTER_AREA))))
            edges.append(cv2.Canny(g, 80, 160) > 0)
            for f in faceid.detect(im, 0.5):
                if f[3] < 28: continue
                s = float(np.dot(faceid.embed(im, f), REF))
                res["faces"].append(dict(t=t, sim=round(s, 3), fpx=int(f[3] / sc), cx=round(float((f[0] + f[2] / 2) / W), 3),
                                         cy=round(float((f[1] + f[3] / 2) / H), 3)))
        i += 1
    # cuts: frame diff well above the local median
    if diffs:
        d = np.array([x[1] for x in diffs]); med = np.median(d) + 1e-3
        res["cuts"] = [diffs[k][0] for k in range(len(d)) if d[k] > max(18.0, 4 * med)]
    if len(edges) >= 6:
        ed = np.mean(edges, axis=0); m = cv2.dilate((ed > 0.8).astype(np.uint8), np.ones((5, 5), np.uint8))
        nl, lab, st, _ = cv2.connectedComponentsWithStats(m)
        for k in range(1, nl):
            x, y, w, h, a = [int(v) for v in st[k]]
            if a < 60 or (w > 0.9 * sw and h < 8) or (h > 0.9 * sh and w < 8): continue
            res["static_boxes"].append([round(x / sw, 3), round(y / sh, 3), round(w / sw, 3), round(h / sh, 3), a])
        res["static_boxes"] = sorted(res["static_boxes"], key=lambda z: -z[4])[:6]
    if thumbs:
        from PIL import Image, ImageDraw, ImageFont
        cols = 6 if vert else 4; rows = (NS + cols - 1) // cols
        sh_ = Image.new("RGB", (cols * cw, rows * ch)); dr = ImageDraw.Draw(sh_)
        try: font = ImageFont.truetype(config.FONT_BOLD, 18)
        except Exception: font = ImageFont.load_default()
        for k, fi in enumerate(want):
            if fi not in thumbs: continue
            t, th = thumbs[fi]; x, y = (k % cols) * cw, (k // cols) * ch
            sh_.paste(th, (x + (cw - th.width) // 2, y + (ch - th.height) // 2))
            lab = f"{t:.1f}s"; dr.rectangle([x, y, x + 8 + 11 * len(lab), y + 24], fill=(0, 0, 0))
            dr.text((x + 4, y + 2), lab, fill=(255, 255, 0), font=font)
        sp = os.path.join(os.path.dirname(outdir.rstrip("/")), "sheets", base + ".jpg")
        if not os.path.exists(sp): sh_.save(sp, quality=82)
json.dump(res, open(os.path.join(outdir, base + ".json"), "w"))
mx = max([f["sim"] for f in res["faces"]], default=0)
print(base, pr["dur"], "cuts", len(res["cuts"]), "faces", len(res["faces"]), "maxsim", mx)
