"""Treated art for the UCF GOP election watch party posters -> build/fx/"""
import sys, os
from PIL import Image, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', 'assets'); O = os.path.join(HERE, 'fx')
sys.path.insert(0, '/Volumes/FOOTAGE/Editor/poster-master/engine'); import fx


def load(n, w):
    im = Image.open(os.path.join(A, n)).convert('RGBA'); return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)


def inv(im):
    a = im.getchannel('A'); r = ImageOps.invert(im.convert('RGB')).convert('RGBA'); r.putalpha(a); return r


which = sys.argv[1:] or ['all']
def want(k): return 'all' in which or k in which

if want('v01'):
    L = fx.bw(load('cut_lincoln.png', 1400), lo=.08, hi=.9, gamma=1.1, clahe=2.5)
    fx.linescreen(inv(L), period=7, angle=-8, ink='#f1ece0').save(f'{O}/lincoln_lines_white.png')
    fx.grunge((1080, 1350), base='#1a1a1a', ink='#333331', seed=4, density=.55).save(f'{O}/grunge_dark.png')
if want('v02'):
    S = load('cut_unclesam.png', 1100)
    S = S.crop((0, 0, S.width, int(S.height * .93)))
    S = fx.bw(S, lo=.06, hi=.92, gamma=1.05, clahe=1.6)
    fx.sticker(S, width=16, color='#ffffff', shadow=1, shadow_color='#000000', sdx=12, sdy=12).save(f'{O}/sam_sticker.png')
if want('v03'):
    C = fx.bw(load('cut_capitol_dome.png', 1300), lo=.05, hi=.95, clahe=2.2)
    fx.halftone(C, cell=9, angle=45, ink='#111111').save(f'{O}/capitol_ht.png')
    E = load('cut_eagle.png', 1000)
    fx.halftone(fx.bw(E, lo=.04, hi=.9, clahe=2.5), cell=8, angle=30, ink='#141414').save(f'{O}/eagle_ht.png')
    F = Image.open(f'{A}/flag.jpg').convert('RGBA'); F = F.crop((int(F.width*.22), int(F.height*.12), int(F.width*.72), int(F.height*.62))).resize((900, 900))
    fx.torn(F, rough=22, seed=8).save(f'{O}/flag_torn.png')
    T = load('cut_torch.png', 700); fx.torn(fx.duotone(T, dark='#1d2547', light='#e9e2cf'), rough=0, edges='').save(f'{O}/torch_duo.png')
if want('v05'):
    E = load('cut_eagle.png', 1250)
    fx.linescreen(fx.bw(E, lo=.03, hi=.88, gamma=.95, clahe=2.8), period=6.5, angle=0, ink='#161616').save(f'{O}/eagle_lines.png')
if want('v06'):
    C = Image.open(f'{A}/capitol_dome.jpg').convert('RGBA'); C = C.crop((0, int(C.height*.05), C.width, int(C.height*.8)))
    C = C.resize((1100, int(C.height*1100/C.width)), Image.LANCZOS)
    fx.halftone(fx.bw(C, lo=.04, hi=.96, clahe=2.0), cell=7, angle=45, ink='#1b1a17', paper='#e9e2d2').save(f'{O}/capitol_news.png')
    fx.grunge((1080, 1350), base='#ece6d7', ink='#d9d0bd', seed=9, density=.45, scratches=10).save(f'{O}/newsprint.png')
if want('v07'):
    import numpy as np
    E = load('cut_eagle.png', 1200); a = E.getchannel('A')
    rgb = np.asarray(E.convert('RGB')).astype(np.float32) / 255
    rgb = ((rgb - .5) * 1.18 + .5).clip(0, 1); L = rgb.mean(2, keepdims=True); rgb = (L + (rgb - L) * 1.1).clip(0, 1)
    rgb = rgb * np.array([1.03, 1.0, .94])
    o = Image.fromarray((rgb.clip(0, 1) * 255).astype('uint8')).convert('RGBA'); o.putalpha(a)
    o.save(f'{O}/eagle_grade.png')
if want('v08'):
    L = Image.open(f'{A}/liberty_face.jpg').convert('RGBA'); w, h = L.size
    L = L.crop((int(w*.04), int(h*.03), int(w*.96), int(h*.97)))
    L = L.resize((1240, int(L.height*1240/L.width)), Image.LANCZOS)
    fx.bw(L, lo=.10, hi=.93, gamma=1.15, clahe=2.2).convert('RGB').save(f'{O}/liberty_bw.jpg', quality=95)
if want('v10'):
    C = fx.bw(load('cut_capitol_dome.png', 1000), lo=.05, hi=.95, clahe=2.0)
    fx.linescreen(inv(C), period=5, angle=0, ink='#c9a45c').save(f'{O}/capitol_gold_lines.png')
if want('v11'):
    B = fx.bw(load('cut_p_byron.png', 1300), lo=.04, hi=.97, gamma=1.0, clahe=2.6)
    fx.posterize(B, colors=('#0f2a44', '#c8242c', '#78a3b3', '#f5e1a4'), cuts=(.24, .46, .7), smooth=3).save(f'{O}/byron_hope.png')
print('ok')
