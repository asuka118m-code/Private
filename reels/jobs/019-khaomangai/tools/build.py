import sys, math, os
from PIL import Image, ImageOps, ImageDraw, ImageFont
J=sys.argv[1]; OUT=sys.argv[2]; FPS=30; TOTAL=35.0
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
C=(0.5,0.52)    # 28 の鶏のあたり
TR=(0.26,0.45)  # 28 のタレの器
SU=(0.22,0.59)  # 28 のすだち
NG=(0.5,0.57)   # 01 の刻みねぎ
add('28',0,4.04,1.05,1.18,C,C,0)              # 1 完成＋大きなテロップ
add('28',4.04,8.35,1.18,1.0,C,(0.5,0.5),xf=0) # 2 完成（引く）
add('23',8.35,10.82,1.0,1.08)                 # 3 炊飯器
add('15',10.82,12.84,1.0,1.06)                # 4 米と水
add('20',12.84,14.86,1.0,1.06)                # 4 調味料を混ぜた
d=(21.17-14.86)/3
for i,n in enumerate(['10','22','23']): add(n,14.86+i*d,14.86+(i+1)*d,1.0,1.06,xf=0.15)  # 5 鶏→のせる→炊く
add('01',21.17,22.59,1.0,1.06)                # 6 ねぎ
add('08',22.59,24.01,1.0,1.06)                # 6 タレ
add('01',24.01,25.99,1.2,1.45,NG,NG)          # 7 刻みねぎに寄る
add('24',25.99,26.80,1.0,1.05)                # 8 炊けた
add('25',26.80,27.60,1.0,1.05,xf=0.15)        # 8 切った
add('28',27.60,31.88,1.25,1.6,(0.5,0.5),TR)   # 9 タレの器に寄る
add('28',31.88,33.32,1.6,1.7,SU,SU)           # 10 すだち
add('28',33.32,TOTAL,1.1,1.0,C,(0.5,0.5))     # 11 完成
TEL=[(0.00,'火加減ゼロ／炊飯器カオマンガイ'),(4.04,'元はフライパン／火加減がめんどう'),(8.35,'だから炊飯器／放置で完了、最高'),
     (10.82,'米2合に／水と調味料を混ぜる'),(14.86,'鶏ももに塩／皮を下にのせて炊く'),(21.17,'タレは／ねぎとナンプラー'),
     (24.01,'ねぎは／3分の2本'),(25.99,'炊けたら／切ってのせる'),(27.60,'ご飯とタレだけでも／食べられた'),
     (31.88,'すだちで／さっぱり'),(33.32,'美味しかったよ')]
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
