import sys; sys.path.insert(0, '../../engine')
from PIL import Image, ImageFilter
import numpy as np, cv2
import cutout as C, fx
src = 'assets/j4.jpg'
im = Image.open(src).convert('RGB'); W, H = im.size
m = C.mask(src); m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LANCZOS4)
rgb = np.asarray(im).astype(np.float32)
sky = (rgb[..., 2] - rgb[..., 0] > 30) & (rgb.mean(-1) > 140)
m[sky] = 0
m[1640:, :] = 0                                     # drop the pedestal
m = (m > 0.45).astype(np.uint8) * 255
n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)  # keep the biggest blob (statue)
keep = 1 + np.argmax(st[1:, 4]); m = (lab == keep).astype(np.uint8) * 255
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
core = cv2.GaussianBlur(m, (0, 0), 3.5)
# X-ray: invert bronze luminance, contrast-stretch, tint bone->moss
g = cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2GRAY)
g = cv2.createCLAHE(3.0, (8, 8)).apply(g).astype(np.float32) / 255
g = 1 - g
g = ((g - 0.40) / 0.22).clip(0, 1); g = g*g*(3-2*g)
rng=np.random.default_rng(4); nz=cv2.GaussianBlur(rng.random(g.shape).astype(np.float32),(0,0),1.1); g = ((g + (nz-0.5)*0.35)>0.5).astype(np.float32)*0.93+0.0
lo = np.array(fx.hexrgb('#050505'), np.float32); hi = np.array(fx.hexrgb('#f1f0e8'), np.float32)
col = lo + (hi - lo) * g[..., None]
a = core.astype(np.float32) / 255
# soft outer glow, same mask, big blur, green
glow = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 38)
out = np.dstack([col, a * 255])
ys, xs = np.where(m > 0); box = (max(xs.min() - 120, 0), max(ys.min() - 120, 0), min(xs.max() + 120, W), min(ys.max() + 40, H))
Image.fromarray(out.clip(0, 255).astype(np.uint8), 'RGBA').crop(box).save('build/fx/xray_hc.png')
gl = np.zeros((H, W, 4), np.uint8); gl[..., :3] = fx.hexrgb('#7fa04a'); gl[..., 3] = (glow * 255).astype(np.uint8)
Image.fromarray(gl, 'RGBA').crop(box).save('build/fx/xray_hc_glow.png')
print(box, Image.open('build/fx/xray_hc.png').size)
