import sys, math, os
from PIL import Image, ImageOps, ImageDraw, ImageFont
J=sys.argv[1]; OUT=sys.argv[2]; FPS=30; TOTAL=29.6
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
add('19-finished-close',0,1.7,1.0,1.12,(0.42,0.5),(0.42,0.55),0)
add('15-curry-added',1.7,4.98,1.0,1.18,(0.5,0.5),(0.5,0.45))
seq=['01-pepper','02-carrot','03-onion','04-chopped','05-oil','06-veg-in-pan','07-veg-sauteed']
d=(9.66-4.98)/7
for i,n in enumerate(seq): add(n,4.98+i*d,4.98+(i+1)*d,1.0,1.05,xf=0.12)
add('08-butter',9.66,10.45,1.0,1.06)
add('09-rice-added',10.45,12.94,1.0,1.12)
add('10-rice-sauteed',12.94,13.77,1.0,1.05,xf=0.15)
add('12-consomme',13.77,14.6,1.0,1.05,xf=0.15)
add('13-water-simmer',14.6,15.43,1.0,1.05,xf=0.15)
add('14-simmering',15.43,16.24,1.0,1.05,xf=0.15)
add('15-curry-added',16.24,17.05,1.05,1.1,xf=0.15)
add('16-curry-simmering',17.05,19.44,1.0,1.12)
add('17-curry-simmered',19.44,22.84,1.0,1.15)
add('18-finished-plate',22.84,25.4,1.0,1.1,(0.32,0.5),(0.34,0.55))
add('19-finished-close',25.4,TOTAL,1.12,1.0,(0.42,0.55),(0.42,0.5))
TEL=[(0.00,'残りカレー少し／リゾットで2人分'),(3.24,'1人前もなかった'),(4.98,'みじん切りにして／オリーブオイルで炒める'),
     (9.66,'バターと生米'),(11.29,'お米は洗わない'),(12.94,'うっすら透明で／コンソメと水'),(15.43,'残りのカレーで／ぐつぐつ'),
     (17.86,'水は様子を見て'),(19.44,'芯が少し残ったら／蓋をして蒸らす'),(22.84,'チーズはお好みで'),(24.25,'少しのカレーで／2人分'),
     (26.62,'残ったカレー／あなたならどうする？')]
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
