# Full CRA lockup (seal + wordmark) recolored per flag field; soft nearest-colour mapping keeps antialiasing clean.
import numpy as np
from PIL import Image
SRC=np.array([[0,26,58],[244,244,244],[150,200,245],[220,30,55]],float)   # navy, white, light blue, red
def recolor(im,dst,s=900.0):
    a=np.asarray(im.convert('RGBA')).astype(float); rgb=a[...,:3]
    d=((rgb[...,None,:]-SRC[None,None])**2).sum(-1); w=np.exp(-(d-d.min(-1,keepdims=True))/s); w/=w.sum(-1,keepdims=True)
    out=(w[...,:,None]*np.array(dst,float)[None,None]).sum(-2)
    return Image.fromarray(np.dstack([out,a[...,3]]).clip(0,255).astype('uint8'),'RGBA')
b=Image.open('assets/bumper.png'); W,H=b.size; X=2200; seal=b.crop((0,0,X,H)); word=b.crop((X,0,W,H))
NAVY=[1,26,60]; WHITE=[255,255,255]; LB=[163,211,243]; RED=[226,28,60]; BLACK=[11,11,13]
def lock(sealmap,wordmap,name):
    out=Image.new('RGBA',(W,H)); out.alpha_composite(recolor(seal,sealmap)); out.alpha_composite(recolor(word,wordmap),(X,0)); out.save(f'build/fx/lockup_{name}.png')
lock([BLACK,WHITE,LB,RED],[WHITE,WHITE,LB,RED],'dark')
lock([NAVY,WHITE,LB,RED],[NAVY,WHITE,WHITE,RED],'light')
