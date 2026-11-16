# Extend the circle-cropped elephant art horizontally (stripes left, head right) from crop radius r0 out to r1,
# so the mark breaks out past the red ring instead of stopping at a hard circular edge.
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
exec(open('build/recolor.py').read().split("b=Image.open")[0])
BLK=[11,11,13]; WH=[255,255,255]; RED=[200,16,46]
im=recolor(Image.open('assets/seal_hi.png'),[BLK,WH,BLK,RED]); n=im.size[0]; c=n/2
a=np.asarray(im).astype(float)
r0=745; r1=815
yy,xx=np.mgrid[0:n,0:n]; dy=yy-c
half0=np.sqrt(np.clip(r0**2-dy**2,0,None))
out=a.copy()
inside=(xx-c)**2+dy**2<=r0**2
# for pixels outside r0: sample the row's boundary pixel just inside r0 (left side -> left boundary, right -> right)
xl=np.clip((c-half0+3).astype(int),0,n-1); xr=np.clip((c+half0-4).astype(int),0,n-1)
src_x=np.where(xx<c,xl,xr)
ext=a[yy,src_x]
out=np.where(inside[...,None],a,ext)
# only keep extension in rows where the boundary pixel is artwork (white/red), i.e. stripes and head edges
art=lambda arr:(arr[...,:3].max(-1)>60)
edge_art=art(ext)
lim=((xx-c)**2+dy**2<=r1**2)&(np.abs(dy)<0.5*r0)
keep=inside|(lim&edge_art)
artmask=(art(out)&keep).astype('uint8')*255
sil=Image.fromarray(artmask).filter(ImageFilter.MaxFilter(41))           # black outline halo around artwork
clip=Image.new('L',(n,n),0); ImageDraw.Draw(clip).ellipse((c-r1-6,c-r1-6,c+r1+6,c+r1+6),fill=255)
al=np.minimum(np.asarray(sil),np.asarray(clip)).astype(float)
res=out.copy(); res[...,:3]=np.where(keep[...,None],out[...,:3],11); res[...,3]=al
Image.fromarray(res.clip(0,255).astype('uint8'),'RGBA').filter(ImageFilter.SMOOTH).save('build/fx/ele_ext.png')
