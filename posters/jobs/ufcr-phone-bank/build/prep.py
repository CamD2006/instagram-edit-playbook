import sys; sys.path.insert(0, '../../engine')
from PIL import Image
import fx
im = Image.open('assets/cut_phone.png')
im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
b = fx.bw(im, lo=0.05, hi=0.72, gamma=1.0, clahe=3.5)
fx.sticker(b, width=16, shadow=1, sdx=14, sdy=14).save('build/fx/phone_sticker.png')
