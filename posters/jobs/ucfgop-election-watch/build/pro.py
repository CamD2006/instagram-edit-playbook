"""Pro portrait set: face-aligned, consistent colour grade -> fx/pro/{key}.png (800x1000 RGBA)."""
import sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, '/Volumes/FOOTAGE/Editor/poster-master/engine'); from facecrop import facecrop
from faces import WHO
SRC = '../assets/faces/cut'; O = 'fx/pro'; os.makedirs(O, exist_ok=True)


def grade(p):
    im = Image.open(p).convert('RGBA'); a = np.asarray(im)[..., 3]
    rgb = np.asarray(im.convert('RGB')).astype(np.float32) / 255
    L = rgb.mean(2, keepdims=True)
    rgb = L + (rgb - L) * .82                      # pull saturation down a touch, unify
    rgb = (rgb - .5) * 1.08 + .5                   # gentle contrast
    rgb = rgb * np.array([1.02, 1.0, .97]) + .01   # warm, lifted blacks
    rgb = rgb.clip(0, 1) ** 1.02
    out = Image.fromarray((rgb * 255).astype(np.uint8)).convert('RGBA'); out.putalpha(Image.fromarray(a)); out.save(p)


for k in WHO:
    facecrop(f'{SRC}/{k}.png', f'{O}/{k}.png', 800, 900, .46, .42); grade(f'{O}/{k}.png'); print(k, end=' ')
