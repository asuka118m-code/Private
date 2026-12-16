import sys, math, os
from PIL import Image, ImageOps, ImageDraw, ImageFont
J=sys.argv[1]; OUT=sys.argv[2]; FPS=30; TOTAL=54.0
OW,OH=1080,1440; PY=440; BG=(245,241,235); ACC=(231,115,59); TXT=(52,38,30)
FB='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
font=ImageFont.truetype(FB,70,index=0)
def L(n):
    p=f'{J}/frames/{n}.jpg' if os.path.exists(f'{J}/frames/{n}.jpg') else f'{J}/{n}.jpg'
    return ImageOps.exif_transpose(Image.open(p)).convert('RGB')
def kb(img,t,z0,z1,c0=(0.5,0.5),c1=(0.5,0.5)):
    e=0.5-0.5*math.cos(math.pi*min(max(t,0),1)); z=z0+(z1-z0)*e
    cx=c0[0]+(c1[0]-c0[0])*e; cy=c0[1]+(c1[1]-c0[1])*e
    W,H=img.size; bh=min(H,W*4/3); bw=bh*3/4; w,h=bw/z,bh/z
    l=min(max(cx*W-w/2,0),W-w); u=min(max(cy*H-h/2,0),H-h)
    return img.crop((l,u,l+w,u+h)).resize((OW,OH),Image.BILINEAR)
# shots: (image, start, end, z0, z1, c0, c1, crossfade_in)  -- 03-voice-timing.md の各行の開始秒の0.1秒前で切り替える
S=[]
def add(n,a,b,z0=1.0,z1=1.08,c0=(0.5,0.5),c1=(0.5,0.5),xf=0.2): S.append((L(n),a,b,z0,z1,c0,c1,xf))
K=(0.47,0.62)   # 17-land の黒い長方形皿
P=(0.52,0.45)   # フライパン（IHのバーナー上）
W0,W1=(0.27,0.5),(0.73,0.5)   # 食卓を横に流す
add('17-land',0,3.61,1.15,1.25,K,K,0)              # 1 完成＋大きなテロップ
add('17-land',3.61,4.58,1.25,1.2,K,K,xf=0)         # 2 私はアラ派
add('07',4.58,6.74,1.0,1.06)                       # 3 アラ（生）
add('17-land',6.74,10.64,1.0,1.0,W0,W1)            # 4 無駄に丁寧に（食卓を流す）
add('01',10.64,12.76,1.0,1.06)                     # 5 大根丸ごと
add('03',12.76,14.40,1.0,1.06)                     # 6 皮むき後
add('04',14.40,16.03,1.0,1.06)                     # 6 半分に
add('04',16.03,18.36,1.06,1.18,xf=0)               # 7 しょうが（写真なし・04に寄る）
add('06',18.36,20.80,1.0,1.06,P,P)                 # 8 水・米
add('11',20.80,22.75,1.0,1.06,P,P)                 # 8 下茹で
add('11',22.75,24.81,1.06,1.16,P,P,xf=0)           # 8 水を切って米を洗い流す
add('07',24.81,26.90,1.0,1.05)                     # 9 アラ
add('08',26.90,29.59,1.0,1.06)                     # 9 熱湯（霜降り）
add('13',29.59,34.83,1.0,1.08,P,P)                 # 10 煮汁
add('14',34.83,39.45,1.0,1.08,P,P)                 # 11 醤油・しょうが
add('14',39.45,42.30,1.08,1.16,P,P,xf=0)           # 12 醤油を最後に
add('14',42.30,44.28,1.16,1.22,P,P,xf=0)           # 13 甘みも出てバッチリ
add('16',44.28,46.21,1.0,1.06,P,P)                 # 14 落としぶた
add('17-land',46.21,48.24,1.05,1.2,K,K)            # 15 完成
add('17-land',48.24,52.39,1.0,1.0,W1,W0,xf=0.15)   # 16 副菜（食卓を流す）
add('17-land',52.39,TOTAL,1.0,1.15,(0.5,0.5),K,xf=0.15) # 17 美味しかった
TEL=[(0.00,'醤油は最後だけ／ブリ大根'),(3.61,'私はアラ派'),(4.58,'アラの方が／美味しい'),(6.74,'今回は／無駄に丁寧に'),
     (10.64,'大根 1/3本／300g'),(12.76,'3cm幅・皮は厚めに／半分に切る'),(16.03,'しょうが 1/2かけ／千切り'),
     (18.36,'米 大さじ1／ふたして弱火で30分'),(22.75,'水を切って／米を洗い流す'),(24.81,'ブリ（アラ）2切れ／熱湯→冷水で洗う'),
     (29.59,'水 300cc／酒・みりん 大さじ2ずつ'),(33.47,'砂糖 大さじ1/2'),(34.83,'アルコールが飛んだら／醤油 大さじ2・しょうが'),
     (39.45,'醤油を／最後にした'),(42.30,'甘みも出て／バッチリ'),(44.28,'落としぶたで／弱火20分'),
     (46.21,'残りのしょうがを／のせて完成'),(48.24,'副菜は おつまみ肉じゃが／厚揚げと小松菜の焼き浸し'),(52.39,'美味しかった')]
def header(text):
    im=Image.new('RGB',(1080,PY),BG); dr=ImageDraw.Draw(im); dr.rectangle((500,200,579,206),fill=ACC)
    lines=text.split('／'); ws=[dr.textlength(s,font=font) for s in lines]; x=(1080-max(ws))/2
    y0=244 if len(lines)==2 else 287
    for i,s in enumerate(lines): dr.text((x,y0+i*87-8),s,font=font,fill=TXT)
    return im,max(ws)
HD={}
for t,s in TEL:
    HD[t],w=header(s); assert w<=1000, (s,w)
def hdr(T): return HD[max(t for t,_ in TEL if t<=T+1e-6)]
os.makedirs(OUT,exist_ok=True); N=int(round(TOTAL*FPS)); prev_last={}
for f in range(N):
    T=f/FPS
    k=max(i for i,s in enumerate(S) if s[1]<=T+1e-9)
    img,a,b,z0,z1,c0,c1,xf=S[k]; fr=kb(img,(T-a)/(b-a),z0,z1,c0,c1)
    if k>0 and T-a<xf:
        p=S[k-1]; pf=kb(p[0],(T-p[1])/(p[2]-p[1]),*p[3:7]); fr=Image.blend(pf,fr,(T-a)/xf)
    can=Image.new('RGB',(1080,1920),BG); can.paste(hdr(T),(0,0)); can.paste(fr,(0,PY))
    can.save(f'{OUT}/{f:05d}.jpg',quality=90)
print(N/FPS)
