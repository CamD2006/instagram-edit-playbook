import sys; sys.path.insert(0, '../../engine')
from PIL import Image, ImageOps, ImageFilter
import numpy as np, cv2, math
import fx
W, H = 1080, 1350
# hero statue: contrasty B&W
st = Image.open('assets/cut_j4.png')
st = st.resize((st.width * 3 // 2, st.height * 3 // 2), Image.LANCZOS)
c = np.asarray(st.convert('RGB')).astype(int)
a = np.asarray(st.getchannel('A')).copy()
# remove only big bright-blue sky patches (gaps between legs/tail); keep patinated bronze
sky = ((c[..., 2] - c[..., 0] > 22) & (c.mean(-1) > 135)).astype(np.uint8)
sky = cv2.morphologyEx(sky, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
n, lab, stt, _ = cv2.connectedComponentsWithStats(sky, 8)
big = np.isin(lab, [i for i in range(1, n) if stt[i, 4] > 2500])
big = cv2.dilate(big.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
big[0:270, 760:1230] = False  # keep the raised hat
a[big] = 0
# solid mask: threshold, fill pinholes, tiny feather
m = (a > 110).astype(np.uint8) * 255
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
m = cv2.GaussianBlur(m, (0, 0), 1.1)
rgb = np.asarray(st.convert('RGB')).astype(np.float32)
# darken the fringe so no light halo survives on dark backgrounds
edge = cv2.GaussianBlur(cv2.erode((m > 128).astype(np.uint8), np.ones((15, 15), np.uint8)).astype(np.float32), (0, 0), 4)
rgb = rgb * (0.45 + 0.55 * edge[..., None])
st = Image.fromarray(np.dstack([rgb.clip(0, 255).astype(np.uint8), m]), 'RGBA')
fx.bw(st, lo=0.06, hi=0.97, gamma=1.4, clahe=2.2).save('build/fx/jackson.png')
# moss canopy: B&W, dark, crushed
m = ImageOps.exif_transpose(Image.open('assets/moss.jpg')).convert('L')
m = ImageOps.fit(m, (W * 2, int(W * 2 * m.height / m.width)), Image.LANCZOS)
g = np.asarray(m).astype(np.float32) / 255
g = cv2.createCLAHE(2.0, (8, 8)).apply((g * 255).astype(np.uint8)) / 255.
g = (g.clip(0.25, 0.95) - 0.25) / 0.7
Image.fromarray((g ** 1.6 * 255).astype(np.uint8)).save('build/fx/moss.jpg', quality=92)
# weathered Florida saltire (red), transparent elsewhere, 2x
S = 2; w, h = W * S, H * S
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
band = 0.105 * w
d1 = np.abs((xx * h - yy * w)) / math.hypot(w, h)            # TL->BR
d2 = np.abs(((w - xx) * h - yy * w)) / math.hypot(w, h)      # TR->BL
rng = np.random.default_rng(7)
edge = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 6) * 14
cov = ((np.minimum(d1, d2) + edge) < band).astype(np.float32)
mott = cv2.GaussianBlur(rng.random((h, w)).astype(np.float32), (0, 0), 3)
mott2 = cv2.GaussianBlur(rng.random((h, w)).astype(np.float32), (0, 0), 40)
wear = ((mott * 0.6 + mott2 * 0.9) > 0.62).astype(np.float32)
cov = cov * (0.2 + 0.8 * wear)
cov = cv2.GaussianBlur(cov, (0, 0), 0.8)
rgba = np.zeros((h, w, 4), np.uint8); rgba[..., :3] = fx.hexrgb('#9E0F1A'); rgba[..., 3] = (cov * 255).astype(np.uint8)
Image.fromarray(rgba, 'RGBA').save('build/fx/saltire.png')
