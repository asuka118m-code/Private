import sys, numpy as np
from PIL import Image, ImageOps, ImageDraw
from scipy.ndimage import label, binary_opening, binary_fill_holes, binary_closing
from scipy.spatial import ConvexHull
f=sys.argv[1]; thr=int(sys.argv[2]) if len(sys.argv)>2 else 55
im=ImageOps.exif_transpose(Image.open(f'/home/user/Private/reels/jobs/021-buridaikon/photos/{f}.jpg')).convert('RGB')
v=np.array(im.convert('HSV'))[...,2]
d=v<thr; d=binary_opening(d,iterations=3)
H,W=d.shape; lb,n=label(d); sz=np.bincount(lb.ravel()); sz[0]=0
# component covering center region
cy,cx=H//2,W//2
best=sz.argmax(); comp=lb==best
comp=binary_fill_holes(binary_closing(comp,iterations=8))
ys,xs=np.nonzero(comp); pts=np.c_[xs,ys]; h=ConvexHull(pts)
m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon([tuple(p) for p in pts[h.vertices]],fill=255)
out=im.copy(); out.putalpha(m); out.save(f'm/c{f}.png')
prev=Image.new('RGB',(W,H),(255,0,255)); prev.paste(im,(0,0),m); prev.thumbnail((300,400)); prev.save(f'm/v{f}.jpg')
print(f, xs.min(),xs.max(),ys.min(),ys.max(),W,H)
