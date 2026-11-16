cd /Volumes/FOOTAGE/Editor/poster-master/jobs/ufcr-justice-juan
for s in a b c d; do for i in 01 02 03 04 05 06 07; do python3 ../../engine/render.py build/$s$i.html out/JFJ_${s}$i --grain .045 >/dev/null 2>&1 || echo FAIL $s$i; done; done
python3 - <<'PY'
from PIL import Image
for s in 'abcd':
    ims=[Image.open(f'out/JFJ_{s}{i:02d}.jpg') for i in range(1,8)]
    W=360;H=450;sh=Image.new('RGB',(W*4+50,H*2+30),'#222')
    for k,im in enumerate(ims): sh.paste(im.resize((W,H)),(10+(k%4)*(W+10),10+(k//4)*(H+10)))
    sh.save(f'out/JFJ_{s}_contact.jpg',quality=90)
print('done')
PY
