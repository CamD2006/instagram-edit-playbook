"""Score every frame of Michael for how flattering it is (landmarks from YuNet).
mouth: dark-cavity fraction between the mouth corners (0 = closed)
eyes:  darkest-pixel contrast inside each eye box (high = open)
yaw:   nose offset from the eye midpoint, in eye-distances (0 = frontal, ~0.2-0.45 = three-quarter)
chin:  eye-to-nose over nose-to-mouth (higher = chin up)"""
import sys, subprocess, json, numpy as np
import _paths  # noqa: F401
import config, faceid
ref = faceid.load_print()

def luma(a): return 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]

def score(im, f):
    x, y, w, h = f[:4]; L = luma(im.astype(np.float32))
    re, le, no, rm, lm = [np.array(f[4 + 2 * k:6 + 2 * k]) for k in range(5)]
    ed = np.linalg.norm(le - re)
    skin = np.median(L[int(y + .45 * h):int(y + .65 * h), int(x + .3 * w):int(x + .7 * w)])
    # mouth
    mx0, mx1 = int(min(rm[0], lm[0]) + .15 * ed * .3), int(max(rm[0], lm[0]) - .15 * ed * .3)
    my = (rm[1] + lm[1]) / 2
    box = L[int(my - .10 * h):int(my + .10 * h), mx0:mx1]
    mouth = float((box < skin * 0.42).mean()) if box.size else 1.0
    # eyes
    ev = []
    for e in (re, le):
        b = L[int(e[1] - .05 * h):int(e[1] + .05 * h), int(e[0] - .08 * w):int(e[0] + .08 * w)]
        ev.append(float((skin - np.percentile(b, 5)) / max(skin, 1)) if b.size else 0)
    eyes = min(ev)
    mid = (re + le) / 2
    yaw = float((no[0] - mid[0]) / ed)
    chin = float((no[1] - mid[1]) / max(((rm[1] + lm[1]) / 2 - no[1]), 1))
    return dict(mouth=round(mouth, 3), eyes=round(eyes, 3), yaw=round(yaw, 3), chin=round(chin, 3))

def run(src, t0, t1, fps, out):
    w0, h0 = [int(v) for v in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
               "stream=width,height", "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip().split(",")[:2]]
    k = 1920 / max(w0, h0)
    W, H = int(w0 * k) // 2 * 2, int(h0 * k) // 2 * 2
    raw = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(t0), "-i", src, "-t", str(t1 - t0), "-vf", f"fps={fps},scale={W}:{H}",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    res, i = [], 0
    while True:
        b = raw.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        im = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        fs = [f for f in faceid.detect(im, 0.5) if f[3] >= 60]
        best = max(((float(np.dot(faceid.embed(im, f), ref)), f) for f in fs), key=lambda z: z[0], default=(0, None))
        if best[0] >= 0.45:
            f = best[1]; d = score(im, f)
            d.update(t=round(t0 + i / fps, 3), sim=round(best[0], 3), cx=round(float((f[0] + f[2] / 2) / W), 3),
                     cy=round(float((f[1] + f[3] / 2) / H), 3), fh=round(float(f[3] / H), 3))
            res.append(d)
        i += 1
    json.dump(res, open(out, "w")); print(out, len(res))

if __name__ == "__main__":
    run(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5])
