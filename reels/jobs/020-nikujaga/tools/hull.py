# usage: hull.py in_mask.png out_mask.png [droptop]  -> each component replaced by its convex hull; optional: drop comps touching top edge
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import label, binary_opening
from scipy.spatial import ConvexHull
a=np.array(Image.open(sys.argv[1]).convert('RGBA').getchannel('A'))>40
a=binary_opening(a,iterations=2)
lb,n=label(a); out=Image.new('L',(a.shape[1],a.shape[0]),0); d=ImageDraw.Draw(out)
for i in range(1,n+1):
    ys,xs=np.nonzero(lb==i)
    if len(xs)<5000: continue
    if len(sys.argv)>3 and ys.min()==0: continue
    pts=np.c_[xs,ys]; h=ConvexHull(pts); d.polygon([tuple(p) for p in pts[h.vertices]],fill=255)
rgba=Image.new('RGBA',out.size,(0,0,0,0)); rgba.putalpha(out); rgba.save(sys.argv[2])
