import sys; sys.path.insert(0,'../../engine')
from PIL import Image, ImageOps, ImageEnhance
import fx
A='assets/'; O='build/fx/'
m=Image.open(A+'cut_moody.png').convert('RGBA')
w,h=m.size; m=m.crop((0,0,w,int(h*.82)))
m=m.resize((1400,int(m.height*1400/m.width)),Image.LANCZOS)
a=m.split()[3]; m=ImageOps.invert(ImageEnhance.Brightness(fx.bw(m.convert('RGB'),lo=.02,hi=.9,gamma=.82)).enhance(1.0).convert('RGB')).convert('RGBA'); m.putalpha(a)
fx.linescreen(m,period=7,angle=0,ink='#F9471A',lo=.03,hi=.95,gamma=1.0).save(O+'moody_ls.png')
n=Image.open(A+'nixon_tee_post.jpg').convert('RGB').crop((190,590,910,1060))
pc=fx.halftone(fx.bw(n,lo=.06,hi=.9),cell=5,angle=45,ink='#141414',paper='#e9e5dc')
fx.torn(pc.convert('RGBA'),rough=16,seed=9).save(O+'nixon_scrap.png')
fx.grunge((1080,1350),base='#0b0b0c',ink='#1b1b1d',seed=11,scratches=90,density=.6).save(O+'ground.png')
