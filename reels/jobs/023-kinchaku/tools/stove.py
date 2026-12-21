# 023 コンロ写真（11〜15）の写り込み除去。フライパン・取っ手・中身の画素はそのまま。
# 指定した枠（シール・缶・赤いキャップ・青い箱・マカロニの皿）だけを、近くのきれいなコンロ面の
# コピー（dx,dy 指定時）か、にじみ埋め＋ざらつきで消し、3:4 に切り出す。
# usage: stove.py in.jpg out.jpg cx0,cy0,cx1,cy1 box1 box2 ...   box = x0,y0,x1,y1[,dx,dy]
import sys, numpy as np, cv2
from PIL import Image, ImageOps
im=np.array(ImageOps.exif_transpose(Image.open(sys.argv[1])).convert('RGB')); H,W=im.shape[:2]
c=list(map(int,sys.argv[3].split(',')))
hsv=cv2.cvtColor(im,cv2.COLOR_RGB2HSV)
dark=(hsv[...,2]<75).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(dark,8)
k=1+np.argmax(st[1:,cv2.CC_STAT_AREA]); ys,xs=np.where(lab==k)
hull=cv2.convexHull(np.stack([xs,ys],1).astype(np.int32))
pan=np.zeros((H,W),np.uint8); cv2.fillConvexPoly(pan,hull,255)
x,y,w,h=cv2.boundingRect(hull); cx=x+w//2
cv2.rectangle(pan,(cx-95,y+h-40),(cx+95,H),255,-1)
pan=cv2.dilate(pan,np.ones((7,7),np.uint8))
o=im.astype(float); rng=np.random.default_rng(1)
inp=np.zeros((H,W),np.uint8)
for b in sys.argv[4:]:
    v=list(map(int,b.split(','))); x0,y0,x1,y1=v[:4]
    m=np.zeros((H,W),np.float32); m[y0:y1,x0:x1]=1; m[pan>0]=0
    if len(v)==6:
        dx,dy=v[4:]; srcimg=np.roll(np.roll(im,-dy,0),-dx,1).astype(float)
        mf=cv2.GaussianBlur(m,(0,0),5)[...,None]; mf=np.maximum(mf,m[...,None]*0)  # 縁をなじませる
        mf[pan>0]=0
        o=o*(1-mf)+srcimg*mf
    else:
        inp[m>0]=255
if inp.any():
    filled=cv2.inpaint(o.clip(0,255).astype(np.uint8),cv2.dilate(inp,np.ones((5,5),np.uint8))&~pan,7,cv2.INPAINT_TELEA).astype(float)
    filled+=rng.normal(0,3.5,im.shape)
    mm=cv2.GaussianBlur((cv2.dilate(inp,np.ones((5,5),np.uint8))&~pan).astype(np.float32)/255,(0,0),2)[...,None]
    o=o*(1-mm)+filled*mm
o=o.clip(0,255).astype(np.uint8)
Image.fromarray(o[c[1]:c[3],c[0]:c[2]]).resize((1080,1440),Image.LANCZOS).save(sys.argv[2],quality=93)
