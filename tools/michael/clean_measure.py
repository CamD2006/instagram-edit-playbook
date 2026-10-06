"""clean_measure.py SRC T0 T1 OUT.npz [full_frame_det_scale]
Per native frame of SRC between T0 and T1: Michael's face score (YuNet + SFace), MediaPipe FaceLandmarker
landmarks (478), 52 blendshapes and head pose on a face-centred crop, plus pixel measures (teeth, mouth cavity).
Runs in the MediaPipe venv (mediapipe pins numpy < 2, so it lives apart from the main venv)."""
import sys, os, re, subprocess, tempfile, numpy as np, cv2
import _paths  # noqa: F401
import config
import faceid
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions

REF = np.load(config.FACE_PRINT)
MODEL = f"{config.MP_MODELS}/face_landmarker.task"
CROP = 512
INNER_LIP = [78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308, 324, 318, 402, 317, 14, 87, 178, 88, 95]


def probe(src):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,avg_frame_rate", "-of", "csv=p=0", src],
                         capture_output=True, text=True).stdout.strip().split(",")
    n, d = out[2].split("/")
    return int(out[0]), int(out[1]), float(n) / float(d)


def landmarker():
    opts = vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=MODEL),
                                        running_mode=vision.RunningMode.IMAGE, num_faces=3,
                                        min_face_detection_confidence=0.3, min_face_presence_confidence=0.3,
                                        output_face_blendshapes=True, output_facial_transformation_matrixes=True)
    return vision.FaceLandmarker.create_from_options(opts)


def crop_face(im, f):
    """Square crop, 2.0x the face box, centred on the box; returns crop (CROP x CROP), origin, scale."""
    x, y, w, h = f[:4]
    cx, cy, s = x + w / 2, y + h / 2, 2.0 * max(w, h)
    x0, y0 = int(round(cx - s / 2)), int(round(cy - s / 2)); S = int(round(s))
    H, W = im.shape[:2]
    pad = max(0, -x0, -y0, x0 + S - W, y0 + S - H)
    if pad:
        im = cv2.copyMakeBorder(im, pad, pad, pad, pad, cv2.BORDER_REPLICATE); x0 += pad; y0 += pad
    c = cv2.resize(im[y0:y0 + S, x0:x0 + S], (CROP, CROP), interpolation=cv2.INTER_CUBIC if S < CROP else cv2.INTER_AREA)
    return np.ascontiguousarray(c), (x0 - pad, y0 - pad), S / CROP


def pixel_measures(c, P):
    """Teeth and dark-cavity fractions inside the inner-lip polygon, relative to cheek skin."""
    poly = np.round(P[INNER_LIP]).astype(np.int32)
    m = np.zeros(c.shape[:2], np.uint8); cv2.fillPoly(m, [poly], 1)
    area = int(m.sum())
    if area < 12:
        return 0.0, 0.0, area
    hsv = cv2.cvtColor(c, cv2.COLOR_RGB2HSV)
    V, Sat = hsv[..., 2].astype(np.float32), hsv[..., 1].astype(np.float32)
    # cheek skin sample: between nose wing and mouth corner on each side
    sk = []
    for a, b in ((205, 50), (425, 280)):
        px = np.round(P[a]).astype(int)
        sk.append(V[max(0, px[1] - 6):px[1] + 6, max(0, px[0] - 6):px[0] + 6].ravel())
    skin = float(np.median(np.concatenate(sk))) if sum(len(s) for s in sk) else float(np.median(V))
    sel = m.astype(bool)
    teeth = float(((V[sel] > 0.80 * skin) & (Sat[sel] < 90)).mean())
    dark = float((V[sel] < 0.45 * skin).mean())
    return teeth, dark, area


def det_region(im, x0, y0, x1, y1, s):
    """YuNet on im[y0:y1, x0:x1] scaled by s; boxes and landmarks returned in full-frame pixels."""
    sub = im[y0:y1, x0:x1]
    if s < 1:
        sub = cv2.resize(sub, (max(32, int(sub.shape[1] * s)), max(32, int(sub.shape[0] * s))), interpolation=cv2.INTER_AREA)
    sx, sy = (x1 - x0) / sub.shape[1], (y1 - y0) / sub.shape[0]
    out = []
    for f in faceid.detect(np.ascontiguousarray(sub), 0.5):
        g = np.array(f, np.float32)
        g[0:14:2] = g[0:14:2] * sx + x0; g[1:14:2] = g[1:14:2] * sy + y0
        g[2] = f[2] * sx; g[3] = f[3] * sy
        if g[3] >= 24:
            out.append(g)
    return out


def track(im, st):
    """Find Michael: ROI search around the last hit, full-frame search (every 6th frame) when lost."""
    H, W = im.shape[:2]
    st["i"] += 1
    last = st.get("last")
    if last is not None:
        cx, cy, r = last[0] + last[2] / 2, last[1] + last[3] / 2, 2.5 * max(last[2], last[3])
        x0, y0, x1, y1 = int(max(0, cx - r)), int(max(0, cy - r)), int(min(W, cx + r)), int(min(H, cy + r))
        cands = det_region(im, x0, y0, x1, y1, min(1.0, 120.0 / max(last[3], 1)))
    else:
        if st["i"] % 6 and st["i"] > 1:
            return -1.0, None
        cands = det_region(im, 0, 0, W, H, st["scale"])
    if last is not None and cands:
        cands.sort(key=lambda g: (g[0] + g[2] / 2 - cx) ** 2 + (g[1] + g[3] / 2 - cy) ** 2)
    best, bf = -1.0, None
    for g in cands:
        s = float(np.dot(faceid.embed(im, g), REF))
        if s > best:
            best, bf = s, g
        if last is not None and s >= 0.45:
            break
    if bf is not None and best >= 0.45:
        st["last"] = bf; st["miss"] = 0
    elif last is not None:
        st["miss"] = st.get("miss", 0) + 1
        if st["miss"] > 3:
            st["last"] = None
    return best, bf


def main(src, t0, t1, out, scale=1.0):
    W, H, fps = probe(src)
    lm = landmarker()
    state = dict(i=0, scale=scale)
    log = tempfile.NamedTemporaryFile(suffix=".log", delete=False).name
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-loglevel", "info", "-ss", f"{t0:.3f}", "-t", f"{t1 - t0:.3f}",
           "-copyts", "-i", src, "-vf", "showinfo", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    with open(log, "w") as lf:
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=lf)
        rows, lmks, bss, mats = [], [], [], []
        bs_names = None
        while True:
            b = p.stdout.read(W * H * 3)
            if len(b) < W * H * 3:
                break
            im = np.frombuffer(b, np.uint8).reshape(H, W, 3)
            best, bf = track(im, state)
            row = [best] + ([float(v) for v in bf[:4]] + [float(bf[-1])] if bf is not None else [np.nan] * 5)
            L = np.full((478, 2), np.nan, np.float32); B = np.full(52, np.nan, np.float32); M = np.full((4, 4), np.nan, np.float32)
            extra = [np.nan, np.nan, np.nan]
            if bf is not None and best >= 0.40:
                c, (ox, oy), sc = crop_face(im, bf)
                r = lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=c))
                if r.face_landmarks:
                    # pick the mesh whose nose tip is closest to the crop centre
                    k = int(np.argmin([(fl[1].x - .5) ** 2 + (fl[1].y - .5) ** 2 for fl in r.face_landmarks]))
                    P = np.array([[q.x * CROP, q.y * CROP] for q in r.face_landmarks[k]], np.float32)
                    extra = list(pixel_measures(c, P))
                    L = (P * sc + np.array([ox, oy], np.float32)).astype(np.float32)   # back to source pixels
                    B = np.array([q.score for q in r.face_blendshapes[k]], np.float32)
                    if bs_names is None:
                        bs_names = [q.category_name for q in r.face_blendshapes[k]]
                    M = np.array(r.facial_transformation_matrixes[k], np.float32)
            rows.append(row + extra); lmks.append(L); bss.append(B); mats.append(M)
        p.wait()
    pts = [float(m) for m in re.findall(r"pts_time:\s*([0-9.]+)", open(log).read())]
    os.unlink(log)
    n = len(rows)
    if len(pts) < n:
        pts += [pts[-1] + (i + 1) / fps for i in range(n - len(pts))] if pts else [t0 + i / fps for i in range(n)]
    np.savez_compressed(out, src=src, W=W, H=H, fps=fps, t=np.array(pts[:n]),
                        rows=np.array(rows, np.float32), lmk=np.array(lmks, np.float16), bs=np.array(bss, np.float16),
                        mat=np.array(mats, np.float32), bs_names=np.array(bs_names or []),
                        cols=np.array(["sim", "x", "y", "w", "h", "det", "teeth", "dark", "mouth_area"]))
    sim = np.array([r[0] for r in rows])
    ok = np.isfinite(np.array(bss)[:, 0])
    print(f"{os.path.basename(out)}: {n} frames @ {fps:.3f} fps, sim>0.6: {(sim > 0.6).sum()}, landmarks: {ok.sum()}")


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], float(sys.argv[5]) if len(sys.argv) > 5 else 1.0)
