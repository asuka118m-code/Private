import sys, math, os
from PIL import Image, ImageOps, ImageDraw, ImageFont
J=sys.argv[1]; OUT=sys.argv[2]; FPS=30; TOTAL=62.9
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
F=(0.47,0.58)   # 31・32 の黒酢あんのあたり
G=(0.52,0.45)   # 11 の刻み生姜
B=(0.32,0.45)   # 30 のブロッコリー
add('31',0,3.91,1.05,1.18,F,F,0)              # 1 完成＋大きなテロップ
add('32',3.91,7.29,1.0,1.1,(0.5,0.5),F)       # 2 完成（普通のお酢だから「風」）
add('13',7.29,9.70,1.0,1.08)                  # 3 切った野菜
add('13',9.70,15.99,1.08,1.3,xf=0)            # 4 野菜の分量（寄っていく）
add('30',15.99,18.89,1.2,1.5,(0.5,0.5),B)     # 4 ブロッコリー100gくらい
add('13',18.89,20.48,1.0,1.06)                # 5 手抜きは2つ
add('13',20.48,22.00,1.1,1.2,xf=0.1)          # 6 レンジ
add('14',22.00,23.48,1.0,1.06)                # 6
add('11',23.48,26.85,1.0,1.06,xf=0.15)        # 7 豚こま300g・下味
add('17',26.85,30.63,1.0,1.06,xf=0.15)        # 7 砂糖・にんにく → 片栗粉
add('19',30.63,33.44,1.0,1.06,xf=0.15)        # 7 ぎゅっと丸める
add('11',33.44,37.55,1.3,1.5,G,G)             # 8 生姜に寄る
add('11',37.55,39.95,1.5,1.6,G,G,xf=0)        # 9 寄り
d=(44.49-39.95)/4
for i,n in enumerate(['14','15','19','20']): add(n,39.95+i*d,39.95+(i+1)*d,1.0,1.06,xf=0.15)  # 10 焼き目→揚げ焼き
add('28',44.49,52.64,1.0,1.15)                # 11 タレ B
add('28',52.64,55.00,1.15,1.2,xf=0)           # 12 油を拭いてタレ
add('30',55.00,57.35,1.0,1.06)                # 12 とろみ
add('28',57.35,59.31,1.2,1.35)                # 13 お酢（タレ）寄り
add('31',59.31,60.88,1.0,1.08,(0.5,0.5),F)    # 14 完成
add('32',60.88,TOTAL,1.0,1.1,(0.5,0.5),F)     # 15 完成（最初の 31 へループ）
TEL=[(0.00,'野菜6種の黒酢あん／黒酢ゼロ'),(3.91,'普通のお酢だから／黒酢あん「風」'),(7.29,'野菜いっぱい／食べたかった'),
     (9.70,'にんじん1〜2本／なす2本'),(11.66,'れんこん100〜150g／玉ねぎ1個'),(14.31,'パプリカ1個／ブロッコリー100g'),
     (18.89,'手抜きは2つ'),(20.48,'①野菜は先にレンジ／600Wで3〜4分'),
     (23.48,'②豚こま300g／酒・醤油 各大さじ1'),(26.85,'砂糖小さじ2くらい／にんにくチューブ1cm'),(30.63,'片栗粉大さじ2〜3／ぎゅっと丸める'),
     (33.44,'生姜はチューブ1.5cm／今回は刻み'),(37.55,'すりおろし／切らしてた'),(39.95,'野菜は焼き目／豚こまは揚げ焼き'),
     (44.49,'タレ 砂糖・醤油・酢／各大さじ2'),(47.60,'みりん・酒・水／各大さじ1'),(49.80,'オイスターソース・片栗粉／各小さじ1'),
     (52.64,'油を拭いて／タレでとろみ'),(57.35,'お酢は／気持ち多めが好き'),(59.31,'白ごまは／かけ忘れた'),(60.88,'でも美味しかった')]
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
