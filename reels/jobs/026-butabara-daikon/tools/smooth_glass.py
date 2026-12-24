# 026: 生成画像の黒いガラス天板に出た映り込み（人影のような暗い形）を、天板の暗い画素だけで強くぼかして消す。料理の画素には触れない。
# usage: smooth_glass.py in.jpg out.jpg x0,y0,x1,y1 [vmax=70] [sigma=45]
import sys, numpy as np, cv2
from PIL import Image
im=np.array(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)
x0,y0,x1,y1=map(int,sys.argv[3].split(',')); vmax=int(sys.argv[4]) if len(sys.argv)>4 else 70; sg=float(sys.argv[5]) if len(sys.argv)>5 else 45
v=im.max(2); m=np.zeros(v.shape,np.float32); m[y0:y1,x0:x1]=1; m*=(v<=vmax)
m=cv2.erode(m,np.ones((7,7),np.uint8))
num=cv2.GaussianBlur(im*m[...,None],(0,0),sg); den=cv2.GaussianBlur(m,(0,0),sg)[...,None]+1e-6
sm=num/den; a=cv2.GaussianBlur(m,(0,0),3)[...,None]
out=im*(1-a)+sm*a
Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save(sys.argv[2],quality=94)
