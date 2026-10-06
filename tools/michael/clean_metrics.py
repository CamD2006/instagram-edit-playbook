"""Per-frame expression metrics from clean_measure.py output (MediaPipe landmarks + blendshapes)."""
import numpy as np, subprocess, io
from PIL import Image

BS_KEYS = ["eyeBlinkLeft", "eyeBlinkRight", "eyeLookDownLeft", "eyeLookDownRight", "eyeSquintLeft", "eyeSquintRight",
           "jawOpen", "mouthClose", "mouthFunnel", "mouthPucker", "mouthSmileLeft", "mouthSmileRight",
           "mouthStretchLeft", "mouthStretchRight", "mouthUpperUpLeft", "mouthUpperUpRight", "mouthLowerDownLeft",
           "mouthLowerDownRight", "mouthRollLower", "mouthRollUpper", "mouthPressLeft", "mouthPressRight",
           "browInnerUp", "browOuterUpLeft", "browOuterUpRight", "browDownLeft", "browDownRight", "cheekSquintLeft",
           "cheekSquintRight", "mouthDimpleLeft", "mouthDimpleRight", "eyeLookOutLeft", "eyeLookOutRight",
           "eyeLookInLeft", "eyeLookInRight", "eyeLookUpLeft", "eyeLookUpRight", "eyeWideLeft", "eyeWideRight"]
R_BROW, L_BROW = [70, 63, 105, 66, 107], [300, 293, 334, 296, 336]


def euler(M):
    """Yaw, pitch, roll in degrees from MediaPipe's facial transformation matrix (camera looks down -z)."""
    R = M[:3, :3]
    yaw = np.degrees(np.arctan2(R[0, 2], R[2, 2]))
    pitch = np.degrees(np.arcsin(np.clip(-R[1, 2], -1, 1)))
    roll = np.degrees(np.arctan2(R[1, 0], R[1, 1]))
    return yaw, pitch, roll


def load(path):
    d = np.load(path, allow_pickle=False)
    t, rows, L, B, Ms = d["t"], d["rows"], d["lmk"].astype(np.float32), d["bs"].astype(np.float32), d["mat"]
    names = list(d["bs_names"])
    n = len(t)
    m = dict(src=str(d["src"]), W=int(d["W"]), H=int(d["H"]), fps=float(d["fps"]), t=t,
             sim=rows[:, 0], box=rows[:, 1:5], teeth=rows[:, 6], dark=rows[:, 7], marea=rows[:, 8])
    for k in BS_KEYS:
        m[k] = B[:, names.index(k)] if names else np.full(n, np.nan)
    ok = np.isfinite(L[:, 0, 0])
    m["ok"] = ok
    reye = (L[:, 33] + L[:, 133]) / 2; leye = (L[:, 263] + L[:, 362]) / 2
    ev = leye - reye; iod = np.linalg.norm(ev, axis=1); iod[~ok] = np.nan
    ux = ev / iod[:, None]; uy = np.stack([-ux[:, 1], ux[:, 0]], 1)        # face frame: x along eyes, y down
    mid = (reye + leye) / 2

    def fy(i):   # landmark i's y in the face frame, in IOD units (down = positive)
        return ((L[:, i] - mid) * uy).sum(1) / iod

    def fx(i):
        return ((L[:, i] - mid) * ux).sum(1) / iod

    def dist(a, b):
        return np.linalg.norm(L[:, a] - L[:, b], axis=1)

    m["iod"] = iod
    m["ear_r"] = (dist(160, 144) + dist(158, 153)) / (2 * dist(33, 133))
    m["ear_l"] = (dist(385, 380) + dist(387, 373)) / (2 * dist(362, 263))
    m["open"] = dist(13, 14) / iod                                   # inner lip gap
    m["mwidth"] = dist(61, 291) / iod                                # outer corner width
    m["mar"] = dist(13, 14) / np.maximum(dist(78, 308), 1e-3)        # opening / inner width (round "O" = high)
    m["lift"] = ((fy(13) + fy(14)) / 2 - (fy(61) + fy(291)) / 2)     # corners above lip centre = positive
    m["brow_r"] = -np.mean([fy(i) for i in R_BROW], 0)                # brow height above the eye line
    m["brow_l"] = -np.mean([fy(i) for i in L_BROW], 0)
    m["brow"] = (m["brow_r"] + m["brow_l"]) / 2
    m["nose_mouth"] = fy(13) - fy(1)                                  # face-frame vertical scale check
    yaw, pitch, roll = np.full(n, np.nan), np.full(n, np.nan), np.full(n, np.nan)
    for i in np.where(ok)[0]:
        yaw[i], pitch[i], roll[i] = euler(Ms[i])
    m["yaw"], m["pitch"], m["roll"] = yaw, pitch, roll
    m["yaw_lm"] = (L[:, 1, 0] - L[:, 234, 0]) / np.maximum(L[:, 454, 0] - L[:, 234, 0], 1e-3) - 0.5
    m["face_px"] = rows[:, 4]
    return m


def frame(src, t, scale=None):
    """The exact decoded frame whose timestamp is t (accurate seek just below t)."""
    vf = ["-vf", f"scale={scale}"] if scale else []
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, t - 0.004):.4f}", "-i", src, "-frames:v", "1"] + vf +
                       ["-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    return np.asarray(Image.open(io.BytesIO(b)).convert("RGB"))
