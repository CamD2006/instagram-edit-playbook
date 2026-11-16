"""Subject cutout with Apple Vision (offline, foreground instance mask) -> transparent PNG.
usage: python3 cutout.py in.jpg out.png [--feather 1.2]"""
import sys
import numpy as np
import Vision, Quartz
from Foundation import NSURL
from PIL import Image, ImageFilter


def mask(path):
    url = NSURL.fileURLWithPath_(path)
    req = Vision.VNGenerateForegroundInstanceMaskRequest.alloc().init()
    h = Vision.VNImageRequestHandler.alloc().initWithURL_options_(url, None)
    ok, err = h.performRequests_error_([req], None)
    res = req.results()
    if not ok or not res:
        raise SystemExit(f'no subject found ({err})')
    r = res[0]
    buf, err = r.generateScaledMaskForImageForInstances_fromRequestHandler_error_(r.allInstances(), h, None)
    Quartz.CVPixelBufferLockBaseAddress(buf, 0)
    w, hh = Quartz.CVPixelBufferGetWidth(buf), Quartz.CVPixelBufferGetHeight(buf)
    stride = Quartz.CVPixelBufferGetBytesPerRow(buf)
    raw = Quartz.CVPixelBufferGetBaseAddress(buf).as_buffer(stride * hh)
    m = np.frombuffer(raw, np.float32, count=stride // 4 * hh).reshape(hh, stride // 4)[:, :w].copy()
    Quartz.CVPixelBufferUnlockBaseAddress(buf, 0)
    return m


def cutout(src, dst, feather=1.2):
    im = Image.open(src).convert('RGB')
    m = mask(src)
    a = Image.fromarray((m.clip(0, 1) * 255).astype(np.uint8)).resize(im.size, Image.LANCZOS)
    if feather:
        a = a.filter(ImageFilter.GaussianBlur(feather))
    im.putalpha(a)
    bb = a.point(lambda v: 255 if v > 8 else 0).getbbox()
    im.crop(bb).save(dst)
    return dst


if __name__ == '__main__':
    f = float(sys.argv[sys.argv.index('--feather') + 1]) if '--feather' in sys.argv else 1.2
    print(cutout(sys.argv[1], sys.argv[2], f))
