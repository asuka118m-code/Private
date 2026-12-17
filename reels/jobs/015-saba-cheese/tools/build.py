import sys, math, os
from PIL import Image, ImageOps, ImageDraw, ImageFont
J=sys.argv[1]; OUT=sys.argv[2]; FPS=30; TOTAL=41.8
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
# shots: (image, start, end, z0, z1, c0, c1, crossfade_in)  -- 03-voice-timing.md（第3版台本・2026-12-17 音声）の開始秒に合わせる
S=[]
def add(n,a,b,z0=1.0,z1=1.08,c0=(0.5,0.5),c1=(0.5,0.5),xf=0.2): S.append((L(n),a,b,z0,z1,c0,c1,xf))
F=(0.47,0.55)  # 20 の鯖のあたり
def seq(names,a,b,z1=1.06,xf=0.12):
    d=(b-a)/len(names)
    for i,n in enumerate(names): add(n,a+i*d,a+(i+1)*d,1.0,z1,xf=xf)
add('20',0,3.86,1.15,1.28,F,F,0)              # 1 完成＋大きなテロップ
add('20',3.86,5.10,1.35,1.45,F,(0.47,0.53))   # 2 完成の寄り
add('01',5.10,8.10,1.0,1.1)                   # 2→3 鯖（小さいの4切れ）
add('02',8.10,13.49,1.0,1.12)                 # 4 塩・水気をとる（開いた鯖）
seq(['03','04','05'],13.49,15.84,1.05,0.1)    # 4 スライスチーズ2枚を挟む
add('06',15.84,18.34,1.0,1.06,xf=0.12)        # 5 卵はもったいない・めんどくさい（小麦粉）
seq(['07','09'],18.34,22.35)                  # 6 A：小麦粉・水・サラダ油を混ぜる
seq(['13','14','16'],22.35,25.81,1.07,0.15)   # 6 ねっちゃりまとわせて、パン粉をギュッ
seq(['10','11'],25.81,27.42,1.08)             # 7 緑はマジックソルト
add('18',27.42,29.59,1.0,1.08,xf=0.15)        # 8 サラダ油は大さじ3〜4くらい（フライパン）
add('18',29.59,32.71,1.12,1.3,(0.5,0.5),(0.5,0.45),xf=0.1)  # 9 触らないのがコツ（寄り）
add('20',32.71,36.18,1.3,1.5,F,F)             # 10 完成（寄り）
add('11',36.18,38.20,1.2,1.5,(0.5,0.45),(0.52,0.42))  # 11 緑の粒に寄る
add('20',38.20,TOTAL,1.0,1.15,(0.5,0.5),F)    # 12 完成（最初の 20 へループ）
TEL=[(0.00,'鯖チーズの衣／卵0個'),(3.86,'鯖チーズは／ときめきの言葉'),(6.34,'サバ／小さいの4切れ'),
     (8.10,'臭みはダメだから／塩小さじ1弱で10分'),(13.49,'スライスチーズ／2枚を挟む'),(15.84,'卵はもったいない／めんどくさい'),
     (18.34,'小麦粉大さじ4・水大さじ4／サラダ油小さじ1'),(22.35,'ねっちゃり／パン粉をギュッ'),(25.81,'緑は／マジックソルト'),
     (27.42,'サラダ油は／大さじ3〜4くらい'),(29.59,'カリカリまで／触らないのがコツ'),(32.71,'酒飲みの味って／言われた'),
     (36.18,'マジックソルト／入れすぎた'),(38.20,'マヨネーズも／美味しそう')]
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
