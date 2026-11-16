# Vision instance cutout keeping only the instance under a given point.  usage: cut_one.py in out x y
import sys, numpy as np, Vision, Quartz
from Foundation import NSURL, NSIndexSet
from PIL import Image, ImageFilter
src,dst,px,py=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4])
h=Vision.VNImageRequestHandler.alloc().initWithURL_options_(NSURL.fileURLWithPath_(src),None)
req=Vision.VNGeneratePersonInstanceMaskRequest.alloc().init(); h.performRequests_error_([req],None)
r=req.results()[0]
def m(ix):
    buf,_=r.generateScaledMaskForImageForInstances_fromRequestHandler_error_(NSIndexSet.indexSetWithIndex_(ix),h,None)
    Quartz.CVPixelBufferLockBaseAddress(buf,0); w,hh=Quartz.CVPixelBufferGetWidth(buf),Quartz.CVPixelBufferGetHeight(buf); st=Quartz.CVPixelBufferGetBytesPerRow(buf)
    a=np.frombuffer(Quartz.CVPixelBufferGetBaseAddress(buf).as_buffer(st*hh),np.float32,count=st//4*hh).reshape(hh,st//4)[:,:w].copy()
    Quartz.CVPixelBufferUnlockBaseAddress(buf,0); return a
ids=list(r.allInstances()); print('instances',ids)
best=max(ids,key=lambda i:m(i)[int(py),int(px)])
im=Image.open(src).convert('RGB'); a=Image.fromarray((m(best)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2))
im.putalpha(a); im.save(dst)
