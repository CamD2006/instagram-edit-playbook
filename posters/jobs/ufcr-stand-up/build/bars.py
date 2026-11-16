# Graded cutouts of Haley + Vivek with a black bar across the eyes (bar follows head tilt).
import sys, math
sys.path.insert(0,'build')
import Vision
from Foundation import NSURL
from PIL import Image, ImageDraw
from prep import grade  # re-runs prep, harmless
def eye_centres(p):
    req=Vision.VNDetectFaceLandmarksRequest.alloc().init()
    h=Vision.VNImageRequestHandler.alloc().initWithURL_options_(NSURL.fileURLWithPath_(p),None); h.performRequests_error_([req],None)
    f=max(req.results(),key=lambda f:f.boundingBox().size.width); b=f.boundingBox(); W,H=Image.open(p).size
    out=[]
    for reg in (f.landmarks().leftEye(),f.landmarks().rightEye()):
        P=[reg.normalizedPoints()[i] for i in range(reg.pointCount())]
        out.append((sum((b.origin.x+q.x*b.size.width)*W for q in P)/len(P),sum((1-(b.origin.y+q.y*b.size.height))*H for q in P)/len(P)))
    return sorted(out)
for n in ('haley','vivek'):
    (x1,y1),(x2,y2)=eye_centres(f'assets/cut_{n}.png')
    im=grade(Image.open(f'assets/cut_{n}.png'),contrast=1.3)
    d=math.hypot(x2-x1,y2-y1); a=math.atan2(y2-y1,x2-x1); ux,uy=math.cos(a),math.sin(a); nx,ny=-uy,ux
    ext=d*.95; th=d*.42; cx,cy=(x1+x2)/2,(y1+y2)/2
    poly=[(cx-ux*ext+nx*th,cy-uy*ext+ny*th),(cx+ux*ext+nx*th,cy+uy*ext+ny*th),(cx+ux*ext-nx*th,cy+uy*ext-ny*th),(cx-ux*ext-nx*th,cy-uy*ext-ny*th)]
    ImageDraw.Draw(im).polygon(poly,fill=(6,5,6,255))
    im.crop(im.getbbox()).save(f'build/fx/{n}_bar.png')
    print(n, im.getbbox())
