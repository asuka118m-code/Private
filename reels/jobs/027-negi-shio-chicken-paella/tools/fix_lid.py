# 027 写真11：蓋のつまみ（THERMOS の文字）を生成画像のつまみに戻し、ガラスに印刷された注意書きの文字（暗い細い線）だけを周りの画素で埋める。料理の画素は動かさない
import sys, numpy as np, cv2
from PIL import Image
p=np.array(Image.open(sys.argv[1]).convert('RGB')); g=np.array(Image.open(sys.argv[2]).convert('RGB').resize((p.shape[1],p.shape[0]),Image.LANCZOS))
cx,cy,rx,ry=map(int,sys.argv[4].split(','))
m=np.zeros(p.shape[:2],np.uint8); cv2.ellipse(m,(cx,cy),(rx,ry),0,0,360,255,-1)
a=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),3)[...,None]; out=(g*a+p*(1-a)).astype(np.uint8)
poly=np.array(list(map(int,sys.argv[5].split(',')))).reshape(-1,2); R=np.zeros_like(m); cv2.fillPoly(R,[poly],255)
R[m>0]=0
hsv=cv2.cvtColor(out,cv2.COLOR_RGB2HSV); bg=cv2.medianBlur(hsv[...,2],21)
t=((hsv[...,2].astype(int)<bg.astype(int)-25)&(R>0)).astype(np.uint8)*255
t=cv2.dilate(t,np.ones((5,5),np.uint8))
out=cv2.inpaint(out,t,7,cv2.INPAINT_TELEA)
Image.fromarray(out).save(sys.argv[3],quality=94); print('text px',int((t>0).sum()))
