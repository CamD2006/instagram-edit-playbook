"""Uniform portrait crops: detect the face with Apple Vision, then crop every subject so the face is the
same size and the eyes sit on the same line. usage: python3 facecrop.py in.png out.png [W H face_frac eye_y]"""
import sys
import Vision
from Foundation import NSURL
from PIL import Image


def face_box(path):
    req = Vision.VNDetectFaceRectanglesRequest.alloc().init()
    h = Vision.VNImageRequestHandler.alloc().initWithURL_options_(NSURL.fileURLWithPath_(path), None)
    h.performRequests_error_([req], None)
    fs = req.results() or []
    if not fs: return None
    b = max(fs, key=lambda f: f.boundingBox().size.width).boundingBox()
    return b.origin.x, b.origin.y, b.size.width, b.size.height  # normalised, origin bottom-left


def facecrop(src, dst, W=800, H=1000, face_frac=.34, eye_y=.36, bg=None):
    """face_frac: face-box width / output width. eye_y: face-box centre height as a fraction of H."""
    im = Image.open(src).convert('RGBA'); iw, ih = im.size
    fb = face_box(src)
    if not fb: raise SystemExit(f'no face: {src}')
    x, y, w, h = fb; fx, fy, fw = x * iw, (1 - y - h) * ih, w * iw; fh = h * ih
    s = (W * face_frac) / fw
    im = im.resize((round(iw * s), round(ih * s)), Image.LANCZOS)
    cx, cy = (fx + fw / 2) * s, (fy + fh / 2) * s
    out = Image.new('RGBA', (W, H), bg or (0, 0, 0, 0))
    out.alpha_composite(im, (round(W / 2 - cx), round(H * eye_y - cy))) if False else out.paste(im, (round(W / 2 - cx), round(H * eye_y - cy)), im)
    out.save(dst); return dst


if __name__ == '__main__':
    a = sys.argv[1:]
    args = [float(v) for v in a[2:]]
    kw = dict(zip(['W', 'H', 'face_frac', 'eye_y'], args))
    if 'W' in kw: kw['W'] = int(kw['W'])
    if 'H' in kw: kw['H'] = int(kw['H'])
    print(facecrop(a[0], a[1], **kw))
