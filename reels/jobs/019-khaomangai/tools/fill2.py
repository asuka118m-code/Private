# usage: fill2.py src.jpg out.png mask1.png [mask2.png ...] -> union of masks, holes filled, RGB from src
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import binary_fill_holes, binary_closing, label
import os
src=Image.open(sys.argv[1]).convert('RGB')
m=None
for p in sys.argv[3:]:
    a=np.array(Image.open(p).convert('RGBA').getchannel('A').resize(src.size))>40
    m=a if m is None else (m|a)
m=binary_closing(m,iterations=3); m=binary_fill_holes(m)
if os.environ.get('LARGEST'):
    lb,n=label(m); sz=np.bincount(lb.ravel()); sz[0]=0; m=lb==sz.argmax()
out=src.copy(); out.putalpha(Image.fromarray((m*255).astype('uint8'))); out.save(sys.argv[2])
