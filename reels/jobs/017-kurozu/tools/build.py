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
# shots: (image, start, end, z0, z1, c0, c1, crossfade_in)  -- 03-voice-timing.md（第2版台本）の各行の開始秒に合わせる
S=[]
def add(n,a,b,z0=1.0,z1=1.08,c0=(0.5,0.5),c1=(0.5,0.5),xf=0.2): S.append((L(n),a,b,z0,z1,c0,c1,xf))
F=(0.47,0.58)   # 31・32 の黒酢あんのあたり
G=(0.52,0.45)   # 11 の刻み生姜
B=(0.32,0.45)   # 30 のブロッコリー
add('31',0,4.26,1.05,1.18,F,F,0)              # 1 完成＋大きなテロップ
add('32',4.26,5.70,1.0,1.1,(0.5,0.5),F)       # 2 完成
add('13',5.70,8.48,1.0,1.08)                  # 3 切った野菜
add('13',8.48,9.62,1.1,1.25,xf=0)             # 4 寄り
add('13',9.62,10.66,1.25,1.3,xf=0)            # 5 レンジ
add('14',10.66,11.70,1.0,1.06)                # 5
d=(15.60-11.70)/3
for i,n in enumerate(['11','17','19']): add(n,11.70+i*d,11.70+(i+1)*d,1.0,1.06,xf=0.15)  # 6 下味→片栗粉→丸める
add('11',15.60,16.56,1.3,1.5,G,G)             # 7 生姜に寄る
add('11',16.56,18.78,1.5,1.6,G,G,xf=0)        # 8 寄り
d=(23.02-18.78)/4
for i,n in enumerate(['14','15','19','20']): add(n,18.78+i*d,18.78+(i+1)*d,1.0,1.06,xf=0.15)  # 9 焼き目→揚げ焼き
add('28',23.02,25.06,1.0,1.08)                # 10 タレ
add('30',25.06,27.10,1.0,1.06)                # 10 とろみ
add('30',27.10,29.88,1.2,1.5,(0.5,0.5),B)     # 11 ブロッコリーに寄る
add('28',29.88,31.87,1.2,1.35)                # 12 お酢（タレ）寄り
add('31',31.87,33.32,1.0,1.08,(0.5,0.5),F)    # 13 完成
add('32',33.32,TOTAL,1.0,1.1,(0.5,0.5),F)     # 14 完成（最初の 31 へループ）
TEL=[(0.00,'野菜6種／黒酢ゼロの黒酢あん'),(4.26,'だから黒酢あん「風」'),(5.70,'野菜いっぱい／食べたかった'),
     (8.48,'手抜きは2つ'),(9.62,'①野菜は先に／レンジで3〜4分'),(11.70,'②豚こまは／ぎゅっと丸める'),
     (15.60,'生姜は刻み'),(16.56,'すりおろし／切らしてた'),(18.78,'野菜は焼き目／豚こまは揚げ焼き'),
     (23.02,'油を拭いて／タレでとろみ'),(27.10,'ブロッコリー／100gくらい追加'),(29.88,'お酢は／気持ち多めが好き'),
     (31.87,'白ごまは／かけ忘れた'),(33.32,'でも美味しかった')]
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
