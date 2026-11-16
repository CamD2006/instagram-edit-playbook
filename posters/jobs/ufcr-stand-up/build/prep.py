# B&W + mauve grade (Liberty) with crushed blacks; cutouts stay transparent.
from PIL import Image, ImageOps, ImageEnhance, ImageFilter
import numpy as np
A='assets/'; O='build/fx/'
def grade(im, crop=None, contrast=1.35, gamma=1.15):
    im=im.convert('RGBA'); a=im.split()[3]
    if crop: im=im.crop(crop); a=a.crop(crop)
    g=np.asarray(ImageOps.grayscale(im)).astype(float)/255
    g=np.clip((g-.5)*contrast+.5,0,1)**gamma
    sh=np.array([16,12,15]); hi=np.array([236,228,232])
    rgb=(sh+(hi-sh)*g[...,None]).astype('uint8')
    out=Image.fromarray(rgb).convert('RGBA'); out.putalpha(a); return out
def fit(im,w): return im.resize((w,int(im.height*w/im.width)),Image.LANCZOS)
grade(Image.open(A+'tattered.jpg'),crop=(330,220,1000,1012),contrast=1.5,gamma=1.0).save(O+'tattered.png')
grade(Image.open(A+'cut_w4.png')).save(O+'washington.png')
grade(Image.open(A+'cut_minuteman.png'),contrast=1.25).save(O+'minuteman.png')
grade(Image.open(A+'iwo.jpg'),contrast=1.3).save(O+'iwo.png')
grade(Image.open(A+'apollo.jpg'),contrast=1.3).save(O+'apollo.png')
b=Image.open(A+'boyflag.jpg'); w,h=b.size
grade(b,crop=(int(w*.05),int(h*.05),int(w*.95),int(h*.75)),contrast=1.3).save(O+'boy.png')

# Full-backdrop statues: red-filter B&W (dark sky, bright clouds), then the same mauve grade.
def redfilter(path, contrast=1.45, gamma=1.1):
    im=Image.open(path).convert('RGB'); a=np.asarray(im).astype(float)/255
    g=np.clip(a[...,0]*1.05+a[...,1]*0.25-a[...,2]*0.30,0,1)
    g=np.clip((g-.45)*contrast+.45,0,1)**gamma
    sh=np.array([16,12,15]); hi=np.array([236,228,232])
    return Image.fromarray((sh+(hi-sh)*g[...,None]).astype('uint8'))
im=redfilter(A+'w1.jpg'); w,h=im.size; im.crop((int(w*.10),0,int(w*.94),int(h*.66))).save(O+'washington_full.png')
redfilter(A+'mm5.jpg').save(O+'minuteman_full.png')

# v2 slides
grade(Image.open(A+'capitol.jpg'),contrast=1.4).save(O+'capitol.png')
grade(Image.open(A+'haley.jpg'),contrast=1.3).save(O+'haley.png')
grade(Image.open(A+'vivek.jpg'),contrast=1.3).save(O+'vivek.png')
grade(Image.open(A+'b2.jpg'),contrast=1.45,gamma=1.05).save(O+'border.png')
n=Image.open(A+'nast.jpg'); w,h=n.size
grade(n,crop=(0,0,w,int(h*.93)),contrast=1.1,gamma=1.0).save(O+'nast.png')
grade(Image.open(A+'lincoln3.jpg'),contrast=1.35,gamma=1.1).save(O+'lincoln.png')
