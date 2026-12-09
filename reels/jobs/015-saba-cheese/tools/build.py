import sys, math, os
from PIL import Image, ImageOps, ImageDraw, ImageFont
J=sys.argv[1]; OUT=sys.argv[2]; FPS=30; TOTAL=31.1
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
# shots: (image, start, end, z0, z1, c0, c1, crossfade_in)  -- 03-voice-timing.md（第2版台本）の開始秒に合わせる
S=[]
def add(n,a,b,z0=1.0,z1=1.08,c0=(0.5,0.5),c1=(0.5,0.5),xf=0.2): S.append((L(n),a,b,z0,z1,c0,c1,xf))
F=(0.47,0.55)  # 20 の鯖のあたり
add('20',0,3.99,1.15,1.28,F,F,0)            # 1 完成＋大きなテロップ
add('20',3.99,5.20,1.35,1.45,F,(0.47,0.53))  # 2 完成の寄り
add('01',5.20,8.60,1.0,1.1)                  # 2→3 鯖
add('02',8.60,11.40,1.0,1.12)                # 3 開いた鯖
d=(12.44-11.40)/3
for i,n in enumerate(['03','04','05']): add(n,11.40+i*d,11.40+(i+1)*d,1.0,1.05,xf=0.1)   # 4 チーズを挟む
d=(14.99-12.44)/3
for i,n in enumerate(['06','07','09']): add(n,12.44+i*d,12.44+(i+1)*d,1.0,1.06,xf=0.12)  # 5 卵なしの衣（粉・水と油・混ぜる）
add('10',14.99,15.92,1.0,1.06,xf=0.12)       # 6 パン粉
add('11',15.92,16.85,1.0,1.08,xf=0.12)       # 6 マジックソルト
d=(22.11-16.85)/4
for i,n in enumerate(['13','14','16','18']): add(n,16.85+i*d,16.85+(i+1)*d,1.0,1.07,xf=0.15)  # 7 衣→焼く
add('20',22.11,25.58,1.3,1.5,F,F)            # 8 完成（寄り）
add('11',25.58,27.47,1.2,1.5,(0.5,0.45),(0.52,0.42))  # 9 緑の粒に寄る
add('20',27.47,TOTAL,1.0,1.15,(0.5,0.5),F)   # 10 完成（最初の 20 へループ）
TEL=[(0.00,'鯖チーズの衣／卵0個'),(3.99,'鯖チーズは／ときめきの言葉'),(6.50,'臭みはダメだから／塩をふって10分'),
     (11.40,'チーズを挟む'),(12.44,'卵はもったいない／めんどくさい'),(14.99,'パン粉に／マジックソルト'),
     (16.85,'油は大さじ3〜4／触らないのがコツ'),(22.11,'酒飲みの味って／言われた'),(25.58,'マジックソルト／入れすぎた'),
     (27.47,'マヨネーズも／美味しそう')]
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
