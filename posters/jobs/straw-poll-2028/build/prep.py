import sys;sys.path.insert(0,'../../engine');import fx
from PIL import Image
import numpy as np
def head(name,frac):
    im=Image.open(f'assets/cut_{name}.png').convert('RGBA')
    a=np.array(im)[:,:,3];ys,xs=np.where(a>128);top=ys.min();l,r=xs.min(),xs.max()
    H=im.height-top; h=int(H*frac)
    # center on head columns in the top band
    band=a[top:top+int(h*0.5)];bx=np.where(band.max(0)>128)[0];cx=(bx.min()+bx.max())//2
    side=h; box=(cx-side//2, top-int(side*0.06), cx+side//2, top-int(side*0.06)+side)
    c=im.crop(box); g=fx.bw(c); return g
for n,f in [('desantis',.42),('mcentee',.34),('rubio',.6),('massie',.62),('vance',.6),('cruz',.6)]:
    head(n,f).save(f'build/fx/h_{n}.png')
big=fx.bw(Image.open('assets/cut_desantis.png').convert('RGBA'))
big=fx.sticker(big,width=16,shadow=0); big.save('build/fx/desantis_big.png')
fx.grunge((1080,1350),base='#f4eedf',ink='#d9d0bb',seed=7,scratches=40,density=.35).save('build/fx/ground.png')
