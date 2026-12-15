import sys, math, os
from PIL import Image, ImageOps, ImageDraw, ImageFont
J=sys.argv[1]; OUT=sys.argv[2]; FPS=30; TOTAL=48.5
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
# shots: (image, start, end, z0, z1, c0, c1, crossfade_in)  -- 03-voice-timing.md の各行の開始秒に合わせる
S=[]
def add(n,a,b,z0=1.0,z1=1.08,c0=(0.5,0.5),c1=(0.5,0.5),xf=0.2): S.append((L(n),a,b,z0,z1,c0,c1,xf))
C=(0.5,0.54)    # 17 の小鉢
P=(0.52,0.45)   # フライパンの中身（IHのバーナー上）
add('17',0,3.95,1.3,1.4,C,C,0)              # 1 完成＋大きなテロップ
add('17',3.95,6.79,1.4,1.0,C,(0.5,0.5),xf=0) # 2 完成（引く）
add('17',6.79,12.70,1.0,1.15,(0.5,0.5),C,xf=0) # 3 完成（寄る）
add('01',12.70,13.75,1.0,1.06)                # 4 にんじん
add('03',13.75,14.80,1.0,1.06)                # 4 じゃがいも（丸ごと）
add('04',14.80,15.90,1.0,1.06)                # 4 じゃがいも（スライス）
add('05',15.90,17.03,1.0,1.06)                # 4 スライスした野菜
add('07',17.03,20.56,1.0,1.06)                # 5 豚こま
add('08',20.56,21.89,1.0,1.05)                # 6 油
d=(27.04-21.89)/3
for i,n in enumerate(['11','12','13']): add(n,21.89+i*d,21.89+(i+1)*d,1.0,1.06,P,P,xf=0.15)  # 7 炒める
add('14',27.04,31.51,1.0,1.08,P,P)            # 8 A
add('14',31.51,32.58,1.08,1.2,P,P,xf=0)       # 9 煮る（寄る）
add('15',32.58,38.75,1.0,1.1,P,P)             # 10 醤油・完成
add('17',38.75,43.32,1.15,1.4,C,C)     # 11 完成（寄る）
add('17',43.32,45.08,1.4,1.45,C,C,xf=0)       # 12
add('17',45.08,46.83,1.45,1.3,C,C,xf=0)       # 13
add('17',46.83,TOTAL,1.3,1.0,C,(0.5,0.5),xf=0) # 14 完成（引く）
TEL=[(0.00,'スライサーだけ／おつまみ肉じゃが'),(3.95,'肉じゃがを／副菜にしたかった'),(6.79,'魚料理に合わせても／食べ応え'),
     (12.70,'じゃがいも 2個／にんじん 1/2本'),(17.03,'豚こま切れ肉／100〜150g'),(20.56,'サラダ油／大さじ1'),
     (21.89,'半分火が通ったら／野菜を入れて炒める'),(27.04,'顆粒和だし 小さじ1／酒 大さじ2'),(29.45,'みりん・砂糖／大さじ1ずつ'),
     (31.51,'Aを入れて／煮る'),(32.58,'アルコールが飛んだら／醤油 大さじ1〜1.5'),(38.75,'食感を残すと／肉じゃがに感じない'),
     (43.32,'これが面白い'),(45.08,'バクバク／食べれた'),(46.83,'美味しかった')]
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
