import sys, math, os
from PIL import Image, ImageOps, ImageDraw, ImageFont
J=sys.argv[1]; OUT=sys.argv[2]; FPS=30; TOTAL=29.9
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
# shots: (image, start, end, z0, z1, c0, c1, crossfade_in)  -- 03-voice-timing.md の開始秒に合わせる
S=[]
def add(n,a,b,z0=1.0,z1=1.08,c0=(0.5,0.5),c1=(0.5,0.5),xf=0.2): S.append((L(n),a,b,z0,z1,c0,c1,xf))
F=(0.47,0.55)  # 20 の鯖のあたり
add('20',0,2.57,1.15,1.25,F,F,0)            # 1 完成＋大きなテロップ
add('20',2.57,3.80,1.35,1.45,F,(0.47,0.53))  # 2 完成（19 の代わりに 20 の寄り）
add('01',3.80,6.60,1.0,1.1)                  # 2→3 鯖
add('02',6.60,9.75,1.0,1.12)                 # 3 開いた鯖
d=(10.82-9.75)/3
for i,n in enumerate(['03','04','05']): add(n,9.75+i*d,9.75+(i+1)*d,1.0,1.05,xf=0.1)   # 4 チーズを挟む
add('06',10.82,11.72,1.0,1.06,xf=0.12)       # 5 小麦粉
add('07',11.72,12.61,1.0,1.06,xf=0.12)       # 5 水と油
add('09',12.61,15.58,1.0,1.15,(0.5,0.5),(0.55,0.45))  # 6（08 の代わりに 09 だけ）
add('10',15.58,16.53,1.0,1.06,xf=0.12)       # 7 パン粉
add('11',16.53,17.47,1.0,1.08,xf=0.12)       # 7 マジックソルト（12 の代わり）
d=(21.75-17.47)/4
for i,n in enumerate(['13','14','16','18']): add(n,17.47+i*d,17.47+(i+1)*d,1.0,1.07,xf=0.15)  # 8 衣→焼く
add('20',21.75,24.88,1.3,1.5,F,F)            # 9 完成（寄り）
add('11',24.88,26.54,1.2,1.5,(0.5,0.45),(0.52,0.42))  # 10 緑の粒に寄る
add('20',26.54,TOTAL,1.0,1.15,(0.5,0.5),F)   # 11 完成（最初の 20 へループ）
TEL=[(0.00,'鯖チーズの衣／卵0個'),(2.57,'鯖チーズは／ときめきの言葉'),(4.96,'臭みはダメだから／塩をふって10分'),
     (9.75,'チーズを挟む'),(10.82,'衣は小麦粉と水と油'),(12.61,'卵はもったいない／めんどくさい'),(15.58,'パン粉に／マジックソルト'),
     (17.47,'カリカリまで触らない／剥がれないコツ'),(21.75,'酒飲みの味って／言われた'),(24.88,'マジックソルト／入れすぎた'),
     (26.54,'マヨネーズも／美味しそう')]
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
