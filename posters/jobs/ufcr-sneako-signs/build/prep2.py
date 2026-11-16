"""Sales push art (2026-11-10) -> build/fx2/"""
import sys, os
from PIL import Image, ImageOps
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, '..', 'assets'); O = os.path.join(H, 'fx2')
sys.path.insert(0, '/Volumes/FOOTAGE/Editor/poster-master/engine'); import fx
def load(p, w):
    im = Image.open(p).convert('RGBA'); return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
G = fx.bw(load(f'{O}/cut_18.png', 1000), lo=.05, hi=.93, gamma=1.0, clahe=1.8)
fx.sticker(G, width=16, color='#ffffff', shadow=1, shadow_color='#000000', sdx=14, sdy=14).save(f'{O}/st_18.png')
S = fx.bw(load(f'{O}/cut_39.png', 700), lo=.05, hi=.93, clahe=1.6)
fx.sticker(S, width=14, color='#ffffff', shadow=1, shadow_color='#000000', sdx=10, sdy=10).save(f'{O}/st_39.png')
C = fx.bw(load(f'{O}/cut_33.png', 700), lo=.05, hi=.93, clahe=1.6)
fx.sticker(C, width=14, color='#ffffff', shadow=1, shadow_color='#000000', sdx=10, sdy=10).save(f'{O}/st_33.png')
# story thumbnails: photocopy-ish bw so the set reads as one zine page
for n in ['banner','sign-1','sign-2','sign-3','sign-4','sign-5','sign-6','no-clowns']:
    im = Image.open(f'{A}/{n}.jpg').convert('RGBA')
    fx.bw(im, lo=.06, hi=.94, gamma=1.0, clahe=2.0).convert('RGB').save(f'{O}/bw_{n}.jpg', quality=92)
# email/og: banner shot as blue duotone
B = Image.open(sorted(__import__('glob').glob(f'{A}/rally/*.jpeg'))[13]).convert('RGBA')
fx.duotone(B, dark='#061a5c', light='#f3efe4', lo=.04, hi=.96).convert('RGB').save(f'{O}/banner_duo.jpg', quality=92)
fx.halftone(fx.bw(B, clahe=2.0), cell=8, angle=45, ink='#0b0b0b').save(f'{O}/banner_ht.png')
