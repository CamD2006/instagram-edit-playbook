"""Face identity scoring against Michael's face print (YuNet detect + SFace embed).

detect(rgb, thr)  -> rows [x, y, w, h, 5 landmark pairs (eyes, nose, mouth corners), score]
embed(rgb, row)   -> unit 128-d SFace vector; dot it with the face print: > 0.45 is Michael, real Michael 0.6-0.9
faces_scored(rgb, ref) -> [(similarity, cx, cy, face_h, det_score)] normalised to the image, best first
"""
import subprocess, io, numpy as np, cv2
from PIL import Image, ImageOps
import _paths  # noqa: F401
import config

_det = None
_rec = cv2.FaceRecognizerSF.create(f"{config.FACE_MODELS}/sface.onnx", "")


def detect(img, thr=0.5):
    global _det
    h, w = img.shape[:2]
    if _det is None:
        _det = cv2.FaceDetectorYN.create(f"{config.FACE_MODELS}/yunet.onnx", "", (w, h), thr, 0.3, 50)
    _det.setInputSize((w, h)); _det.setScoreThreshold(thr)
    _, d = _det.detect(cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
    return [] if d is None else list(d)


def embed(img, face):
    al = _rec.alignCrop(cv2.cvtColor(img, cv2.COLOR_RGB2BGR), face)
    f = _rec.feature(al).ravel()
    return f / np.linalg.norm(f)


def load_print(path=None):
    return np.load(path or config.FACE_PRINT)


def frame(src, t, scale=None):
    vf = ["-vf", f"scale={scale}"] if scale else []
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", src, "-frames:v", "1"] + vf +
                       ["-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    return np.asarray(Image.open(io.BytesIO(b)).convert("RGB"))


def photo(path):
    return np.asarray(ImageOps.exif_transpose(Image.open(path)).convert("RGB"))


def faces_scored(img, ref, thr=0.5):
    """[(similarity, cx, cy, face_h, det_score)] normalised to the image."""
    h, w = img.shape[:2]
    out = []
    for f in detect(img, thr):
        if f[3] < 24:            # too small to embed reliably
            continue
        s = float(np.dot(embed(img, f), ref))
        out.append((round(s, 3), round((f[0] + f[2] / 2) / w, 3), round((f[1] + f[3] / 2) / h, 3),
                    round(f[3] / h, 3), round(float(f[-1]), 2)))
    return sorted(out, reverse=True)
