# usage: paste.py orig.jpg gen.png cutmask.png out.png  -> gen resized to orig, aligned by phase correlation, orig pixels pasted inside eroded+feathered mask
import sys, numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import binary_erosion, binary_fill_holes, shift as nshift
o=Image.open(sys.argv[1]).convert('RGB'); g=Image.open(sys.argv[2]).convert('RGB').resize(o.size, Image.LANCZOS)
m=np.array(Image.open(sys.argv[3]).convert('RGBA').getchannel('A').resize(o.size))>128
m=binary_fill_holes(m)
ys,xs=np.nonzero(m); y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
A=np.array(o.convert('L'),float)[y0:y1,x0:x1]; B=np.array(g.convert('L'),float)[y0:y1,x0:x1]
F=np.fft.fft2(A-A.mean())*np.conj(np.fft.fft2(B-B.mean())); r=np.fft.ifft2(F/ (abs(F)+1e-9)).real
dy,dx=np.unravel_index(r.argmax(),r.shape); dy=dy-r.shape[0] if dy>r.shape[0]//2 else dy; dx=dx-r.shape[1] if dx>r.shape[1]//2 else dx
print('offset gen->orig',dx,dy)
G=np.array(g); G=np.stack([nshift(G[...,c],(dy,dx),mode='nearest') for c in range(3)],-1)
me=binary_erosion(m,iterations=4)
a=Image.fromarray((me*255).astype('uint8')).filter(ImageFilter.GaussianBlur(3))
out=Image.composite(o,Image.fromarray(G.astype('uint8')),a); out.save(sys.argv[4])
