import sys, glob, os; sys.path.insert(0, '../../engine')
from PIL import Image, ImageOps
import numpy as np, cv2
import cutout as C, fx
srcs = sorted(glob.glob('assets/horses/x*.jpg')) + ['assets/h1.jpg','assets/h2.jpg','assets/h4.jpg','assets/h5.jpg','assets/h7.jpg','assets/h8.jpg','assets/j3.jpg']
os.makedirs('build/fx/tiles', exist_ok=True)
T = 560
for i, s in enumerate(srcs):
    try:
        im = ImageOps.exif_transpose(Image.open(s)).convert('RGB'); im.thumbnail((1800, 1800)); tmp = f'/tmp/_t{i}.jpg'; im.save(tmp)
        m = C.mask(tmp); m = cv2.resize(m, im.size) > 0.5
        ys, xs = np.where(m)
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    except BaseException as e:
        x0, y0, x1, y1 = 0, 0, im.width, im.height
    msoft = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 6) if 'm' in dir() and m.shape[:2]==im.size[::-1] else np.ones(im.size[::-1], np.float32)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; side = max(x1 - x0, y1 - y0) * 1.12
    side = min(max(side, 300), min(im.size)); l = int(min(max(cx - side / 2, 0), im.width - side)); t = int(min(max(cy - side / 2, 0), im.height - side))
    box = (l, t, l + int(side), t + int(side))
    sq = im.crop(box).resize((T, T), Image.LANCZOS)
    mk = cv2.resize(msoft[box[1]:box[3], box[0]:box[2]], (T, T))
    arr = np.asarray(sq).astype(np.float32) * (0.12 + 0.88 * mk[..., None])
    sq = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
    b = fx.bw(sq, lo=0.02, hi=0.85, gamma=0.9, clahe=2.0)
    b = ImageOps.invert(b.convert('L')).convert('RGBA')
    fx.halftone(b, cell=7, angle=45, ink='#efece0', paper='#0b0b0b', lo=0.04, hi=0.96).convert('RGB').save(f'build/fx/tiles/t{i:02d}.png')
    print(i, os.path.basename(s))
