# Press conference poster: Andre cutout (Fishback town hall) over the tattered flag, same mauve B&W grade.
import sys; sys.argv=['x']
from PIL import Image
exec(open('build/prep.py').read().split('grade(Image.open(A+\'tattered.jpg\')')[0])
grade(Image.open(A+'cut_andre26.png'),contrast=1.3,gamma=.62).save(O+'andre.png')
grade(Image.open(A+'tattered.jpg'),contrast=1.4,gamma=1.1).save(O+'tattered_full.png')
f=Image.open(A+'flag_0200.jpg'); w,h=f.size
grade(f,crop=(int(w*.28),int(h*.08),int(w*.78),int(h*.88)),contrast=1.3,gamma=.8).save(O+'flag.png')
grade(Image.open(A+'cut_andre_headon.png'),contrast=1.3,gamma=.72).save(O+'andre_headon.png')
hs=Image.open(A+'andre_headshot.png').convert('RGB'); m=Image.open(A+'andre_headshot_mask.png').convert('L').resize(hs.size)
hs.putalpha(m.filter(ImageFilter.GaussianBlur(1.5))); grade(hs,contrast=1.3,gamma=.95).save(O+'andre_hs.png')
