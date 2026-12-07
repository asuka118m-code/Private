import sys, math, os
from PIL import Image, ImageOps, ImageDraw, ImageFont
J=sys.argv[1]; OUT=sys.argv[2]; FPS=30; TOTAL=29.4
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
# shots: (image, start, end, z0, z1, c0, c1, crossfade_in)
S=[]
def add(n,a,b,z0=1.0,z1=1.08,c0=(0.5,0.5),c1=(0.5,0.5),xf=0.2): S.append((L(n),a,b,z0,z1,c0,c1,xf))
add('12',0,1.6,1.15,1.25,(0.45,0.5),(0.45,0.52),0)
add('01',1.6,3.22,1.0,1.1)
add('02',3.22,7.82,1.0,1.15)
add('03',7.82,11.05,1.0,1.15,(0.5,0.45),(0.5,0.42))
add('04',11.05,12.91,1.0,1.08)
add('07',12.91,13.63,1.0,1.05,xf=0.12)
add('08',13.63,14.35,1.0,1.05,xf=0.12)
d=(17.37-14.35)/4
for i,(n,z) in enumerate([('05',1.0),('06',1.0),('09',1.2),('10',1.0)]): add(n,14.35+i*d,14.35+(i+1)*d,z,z+0.05,xf=0.12)
add('11',17.37,20.36,1.0,1.12)
add('12',20.36,21.79,1.0,1.08)
add('13',21.79,24.3,1.0,1.1)
add('12',24.3,26.61,1.0,1.08,(0.5,0.5),(0.45,0.5))
add('12',26.61,TOTAL,1.25,1.15,(0.45,0.52),(0.45,0.5))
TEL=[(0.00,'一晩寝かせる塩豚／私は10分でやめた'),(3.22,'無性に塊肉を／煮込みたくなったら'),(7.82,'フォークで穴をあけて／塩をもみ込む'),
     (11.05,'めんどくさくて／10分放置'),(12.91,'水気をふいて鍋へ'),(14.35,'生姜と長ネギの青いところ／ひたひたの水で強火'),
     (17.37,'アクを取って／蓋をして弱火で40分'),(20.36,'切ったらポッサム'),(21.79,'サンチュがなくてレタス／コチュジャンとサムジャン'),
     (26.61,'塩豚、何日寝かせる？')]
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
