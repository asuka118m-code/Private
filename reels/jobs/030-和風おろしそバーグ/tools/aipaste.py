# 025で横長対応（生成が横長なら1440x1080で出す）。023 作り直し：Runway で背景ごと描き直した画像（gen）に、元写真の食べ物の画素を同じ位置に戻す。
# 位置合わせは SIFT 特徴点＋相似変換（拡大縮小・回転・移動）。器やフライパンの縁・まわりの影は gen のまま。
# usage: aipaste.py orig.jpg gen.png out.jpg [wb=0.7] [sat=1.1] shape ...
#   shape: ell=cx,cy,rx,ry | poly=x,y,x,y,...   （元写真の座標。戻す範囲）
import sys, numpy as np, cv2
from PIL import Image, ImageOps
o=np.array(ImageOps.exif_transpose(Image.open(sys.argv[1])).convert('RGB'))
G0=Image.open(sys.argv[2]).convert('RGB'); OW,OH=((1440,1080) if G0.width>G0.height else (1080,1440)); g=np.array(G0.resize((OW,OH),Image.LANCZOS))
H,W=o.shape[:2]; m=np.zeros((H,W),np.uint8); wb=0; sat=1.0; EM=None; SEL=0; OP=7; FILL=1; CL=15; K=np.zeros((H,W),np.uint8)
for a in sys.argv[4:]:
    k,_,v=a.partition('=')
    if k=='wb': wb=float(v); continue
    if k=='sat': sat=float(v); continue
    if k=='open': OP=int(v); continue
    if k=='fill': FILL=int(v); continue   # 026: fill=0 で穴を埋めない（肉のすき間の灰色シートを戻さない）
    if k=='close': CL=int(v); continue
    if k=='sel': SEL=list(map(int,v.split(','))); continue   # 灰色のまな板シートの上の油揚げなど：範囲の中で色のある画素（sel=S,V[,V2]：HSV の彩度≧S かつ明るさ≧V、または明るさ≧V2）だけ戻す
    if k=='ellmap': EM=list(map(float,v.split(','))); continue   # 元の楕円 cx,cy,rx,ry → gen の楕円 cx,cy,rx,ry（器の縁で合わせる）
    p=list(map(int,v.split(',')))
    if k=='ell': cv2.ellipse(m,(p[0],p[1]),(p[2],p[3]),0,0,360,255,-1)
    elif k=='poly': cv2.fillPoly(m,[np.array(p).reshape(-1,2)],255)
    elif k=='keep': cv2.fillPoly(K,[np.array(p).reshape(-1,2)],255)   # sel の色選びに関係なく必ず戻す範囲（菜箸など）
# 位置合わせ（元写真の対象のまわり＋縁で特徴点をとる。ellmap があればそれを使う）
if EM:
    a,b,c,d,e,f,gx,gy=EM; sx=gx/c; sy=gy/d; M=np.float32([[sx,0,e-a*sx],[0,sy,f-b*sy]]); print('ellmap scale',round(sx,3),round(sy,3))
else:
  reg=cv2.dilate(m,np.ones((121,121),np.uint8))
  sift=cv2.SIFT_create(6000)
  k1,d1=sift.detectAndCompute(cv2.cvtColor(o,cv2.COLOR_RGB2GRAY),reg)
  k2,d2=sift.detectAndCompute(cv2.cvtColor(g,cv2.COLOR_RGB2GRAY),None)
  mt=cv2.BFMatcher().knnMatch(d1,d2,k=2); good=[a for a,b in mt if a.distance<0.75*b.distance]
  P1=np.float32([k1[a.queryIdx].pt for a in good]); P2=np.float32([k2[a.trainIdx].pt for a in good])
  M,inl=cv2.estimateAffinePartial2D(P1,P2,method=cv2.RANSAC,ransacReprojThreshold=4)
  s=np.hypot(M[0,0],M[1,0]); print(f'{sys.argv[1]}: matches {len(good)} inliers {int(inl.sum())} scale {s:.3f} rot {np.degrees(np.arctan2(M[1,0],M[0,0])):.2f} shift {M[0,2]:.0f},{M[1,2]:.0f}')
if SEL:   # 色で食べ物だけを選び、穴を埋めて小さなかけらは捨てる
    hv=cv2.cvtColor(o,cv2.COLOR_RGB2HSV); sm=((((hv[...,1]>=SEL[0])&(hv[...,2]>=(SEL[1] if len(SEL)>1 else 0)))|(hv[...,2]>=(SEL[2] if len(SEL)>2 else 999)))&(m>0)).astype(np.uint8)*255
    sm=cv2.morphologyEx(sm,cv2.MORPH_CLOSE,np.ones((CL,CL),np.uint8)); sm=cv2.morphologyEx(sm,cv2.MORPH_OPEN,np.ones((OP,OP),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(sm); keep=[i for i in range(1,n) if st[i,4]>3000]
    sm=np.isin(lab,keep).astype(np.uint8)*255
    if FILL:
        cs,_=cv2.findContours(sm,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); m=np.zeros_like(m); cv2.drawContours(m,cs,-1,255,-1)
    else: m=sm
m=np.maximum(m,K)
src=o.astype(np.float32)
if wb:   # 元写真の電球の黄色みを、白い部分（皿など）の色で wb の割合だけ戻す
    hsv=cv2.cvtColor(o,cv2.COLOR_RGB2HSV); w=(m>0)&(hsv[...,2]>170)&(hsv[...,1]<70)
    ref=src[w].mean(0); gain=(ref.mean()/ref)**wb; src=np.clip(src*gain,0,255); print('wb gain',gain.round(3))
if sat!=1.0:
    hsv=cv2.cvtColor(src.astype(np.uint8),cv2.COLOR_RGB2HSV).astype(np.float32); hsv[...,1]=np.clip(hsv[...,1]*sat,0,255)
    src=cv2.cvtColor(hsv.astype(np.uint8),cv2.COLOR_HSV2RGB).astype(np.float32)
ow=cv2.warpAffine(src,M,(OW,OH),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT)
mw=cv2.warpAffine(m,M,(OW,OH),flags=cv2.INTER_LINEAR)
mw=cv2.erode(mw,np.ones((5,5),np.uint8)); a=cv2.GaussianBlur(mw.astype(np.float32)/255,(0,0),2.5)[...,None]
out=ow*a+g.astype(np.float32)*(1-a)
Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save(sys.argv[3],quality=94)
Image.fromarray(mw).resize((OW//4,OH//4)).save(sys.argv[3].rsplit('.',1)[0]+'_m.png')
