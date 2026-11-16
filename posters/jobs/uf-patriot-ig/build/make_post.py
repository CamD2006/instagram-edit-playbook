"""Make a UF Patriot meme post.
python3 build/make_post.py "caption text" path/to/image.jpg out/NAME [--pos 'center 30%']"""
import sys, os, subprocess, shutil, argparse
ap=argparse.ArgumentParser(); ap.add_argument('caption'); ap.add_argument('image'); ap.add_argument('out'); ap.add_argument('--pos',default='center')
a=ap.parse_args()
HERE=os.path.dirname(os.path.abspath(__file__))
img='fx/_post_'+os.path.basename(a.image); shutil.copy(a.image, os.path.join(HERE,img))
cap=a.caption.replace('&','&amp;').replace('<','&lt;')
n=len(cap); size=64 if n<60 else 56 if n<110 else 48
lines=max(1,round(n*size*.52/920)+ (1 if n*size*.52%920>300 else 0))
welltop=36+72+int(size*1.13*lines)+24
t=open(os.path.join(HERE,'post_tpl.html')).read()
t=t.replace('CAPSIZE',str(size)).replace('CAPTION',cap).replace('IMAGE',img).replace('POSITION',a.pos).replace('WELLTOP',str(welltop)).replace('MAXCAP',str(welltop-60))
p=os.path.join(HERE,'_post.html'); open(p,'w').write(t)
subprocess.run(['python3',os.path.join(HERE,'../../../engine/render.py'),p,a.out,'--grain','.03','--size','1080x1350'],check=True)
