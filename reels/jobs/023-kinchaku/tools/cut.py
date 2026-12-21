# 023 調理台の写真（01〜10）の背景差し替え。食材・器・まな板・手の画素はそのまま、
# それ以外（ステンレス台・ワイン瓶・足・影）を大理石（017 の plate-counter）にする。
# usage: cut.py in.jpg out.jpg crop=x0,y0,x1,y1 [board] [ell=cx,cy,rx,ry] [rect=x0,y0,x1,y1,r] [keep=x0,y0,x1,y1(色の強い所だけ)] [poly=x,y,x,y,...]
import sys, numpy as np, cv2
from PIL import Image, ImageOps, ImageFilter
PLATE='/home/user/Private/reels/jobs/023-kinchaku/tools/plate-counter.png'
im=np.array(ImageOps.exif_transpose(Image.open(sys.argv[1])).convert('RGB')); H,W=im.shape[:2]
hsv=cv2.cvtColor(im,cv2.COLOR_RGB2HSV); S=hsv[...,1].astype(int); V=hsv[...,2].astype(int)
m=np.zeros((H,W),np.uint8); crop=None
for a in sys.argv[3:]:
    k,_,v=a.partition('='); p=list(map(int,v.split(','))) if v else []
    if k=='crop': crop=p
    elif k=='board':   # まな板：温かい灰色の最大の塊＋穴埋め
        b=((S>=50)&(S<=100)&(V>=78)&(V<=160)).astype(np.uint8)
        b=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((9,9),np.uint8))
        n,lab,st,_=cv2.connectedComponentsWithStats(b,8); kk=1+np.argmax(st[1:,cv2.CC_STAT_AREA])
        bb=(lab==kk).astype(np.uint8)*255
        bb=cv2.morphologyEx(bb,cv2.MORPH_CLOSE,np.ones((41,41),np.uint8))
        cs,_=cv2.findContours(bb,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); bb[:]=0; cv2.drawContours(bb,cs,-1,255,-1)
        m|=bb
    elif k=='ell': cv2.ellipse(m,(p[0],p[1]),(p[2],p[3]),0,0,360,255,-1)
    elif k=='rect':
        x0,y0,x1,y1,r=p; cv2.rectangle(m,(x0+r,y0),(x1-r,y1),255,-1); cv2.rectangle(m,(x0,y0+r),(x1,y1-r),255,-1)
        for cx,cy in ((x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r)): cv2.circle(m,(cx,cy),r,255,-1)
    elif k=='keep':   # 枠の中で色の強いもの（木のスプーン・手・油揚げ）
        x0,y0,x1,y1=p; sub=np.zeros((H,W),np.uint8); sub[y0:y1,x0:x1]=((S>70)&(V>90))[y0:y1,x0:x1]*255
        sub=cv2.morphologyEx(sub,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); m|=sub
    elif k=='poly': cv2.fillPoly(m,[np.array(p).reshape(-1,2)],255)
pl=Image.open(PLATE).convert('RGB'); sc=max(W/pl.width,H/pl.height); pl=pl.resize((int(pl.width*sc)+1,int(pl.height*sc)+1),Image.LANCZOS).crop((0,0,W,H))
mi=Image.fromarray(m).filter(ImageFilter.GaussianBlur(1.5))
sh=Image.fromarray(m).filter(ImageFilter.GaussianBlur(14)); sh=Image.fromarray(np.roll(np.roll(np.array(sh),12,0),6,1)).point(lambda v:int(v*0.30))
bg=Image.composite(Image.new('RGB',(W,H),(70,55,40)),pl,sh)
o=Image.composite(Image.fromarray(im),bg,mi)
if crop: o=o.crop(crop)
o.resize((1080,1440),Image.LANCZOS).save(sys.argv[2],quality=93)
Image.fromarray(m).crop(crop if crop else (0,0,W,H)).resize((270,360)).save(sys.argv[2].replace('.jpg','_m.png'))
