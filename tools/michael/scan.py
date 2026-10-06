"""scan.py SRC OUT.json [step_s] [t0] [t1] : every face matching Michael's print, sampled every step_s."""
import sys, json, subprocess, numpy as np
import _paths  # noqa: F401
import config, faceid
ref = faceid.load_print()
src, out = sys.argv[1], sys.argv[2]
step = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout)
t0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
t1 = float(sys.argv[5]) if len(sys.argv) > 5 else dur
w, h = [int(x) for x in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip().split(",")[:2]]
sc = min(1.0, 1920 / max(w, h))
W, H = int(w * sc) // 2 * 2, int(h * sc) // 2 * 2
p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(t0), "-i", src, "-t", str(t1 - t0), "-vf", f"fps=1/{step},scale={W}:{H}",
                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
hits, i = [], 0
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    im = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    for f in faceid.detect(im, 0.5):
        if f[3] < 28: continue
        s = float(np.dot(faceid.embed(im, f), ref))
        if s >= 0.45:
            hits.append(dict(t=round(t0 + i * step, 2), sim=round(s, 3), cx=round(float((f[0] + f[2] / 2) / W), 3),
                             cy=round(float((f[1] + f[3] / 2) / H), 3), fh=round(float(f[3] / H), 3), fpx=int(f[3] / sc)))
    i += 1
json.dump(dict(src=src, w=w, h=h, dur=dur, hits=hits), open(out, "w"))
print(f"{src.split('/')[-1]}: {len(hits)} hits in {i} frames")
