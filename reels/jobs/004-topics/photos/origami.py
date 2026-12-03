import sys, math
from PIL import Image, ImageDraw, ImageFilter, ImageFont
D=sys.argv[1]
WIDTH,HEIGHT=900,1200
bg=Image.open(f'{D}/final/s01.jpg').convert('RGB').resize((WIDTH,HEIGHT))
bg=bg.filter(ImageFilter.GaussianBlur(28))
bg=Image.blend(bg, Image.new('RGB',(WIDTH,HEIGHT),(246,243,238)), 0.55)
W=260; x0=(WIDTH-W)//2; y0=110
def P(x,y): return (x0+x*W, y0+y*W)
FRONT=(244,236,222); BACK=(226,206,176); EDGE=(196,178,150); ORANGE=(232,116,59); TXT=(58,42,32)
font=ImageFont.truetype('/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf',46)
fsm=ImageFont.truetype('/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf',40)
def rect(a,b): return [P(0,a),P(1,a),P(1,b),P(0,b)]
ll=lambda s:[P(0,s),P(0,s+1),P(1,s+1)]       # lower-left triangle of square s (s=0 top)
ur=lambda s:[P(0,s),P(1,s),P(1,s+1)]
B=[P(0,2),P(1,2),P(1,3)]; C=[P(0,2),P(1,2),P(1,1)]; Dt=[P(0,2),P(0,1),P(1,1)]
E=[P(0,1),P(0,0),P(1,0)]; F=[P(0,1),P(1,1),P(1,0)]
def reflect(pts,a,b,t):
    ax,ay=a; bx,by=b; dx,dy=bx-ax,by-ay; L=math.hypot(dx,dy); ux,uy=dx/L,dy/L
    out=[]
    c=math.cos(math.pi*t)
    for x,y in pts:
        px,py=x-ax,y-ay; along=px*ux+py*uy; ppx,ppy=px-along*ux,py-along*uy
        out.append((ax+along*ux+ppx*c, ay+along*uy+ppy*c))
    return out, c
def shadow(img,poly):
    sh=Image.new('L',img.size,0); ImageDraw.Draw(sh).polygon([(x+6,y+10) for x,y in poly],fill=70)
    sh=sh.filter(ImageFilter.GaussianBlur(10)); img.paste((120,100,80),(0,0),sh)
def poly(dr,pts,fill): dr.polygon(pts,fill=fill,outline=EDGE,width=3)
def filling(dr,cx,cy,s=1):
    dr.ellipse([cx-62*s,cy-40*s,cx+62*s,cy+40*s],fill=(150,186,110))
    dr.ellipse([cx-44*s,cy-28*s,cx+44*s,cy+28*s],fill=(168,128,96))
    dr.ellipse([cx-18*s,cy-12*s,cx+20*s,cy+10*s],fill=(240,230,190))
def arrow(dr,a,b):
    dr.line([a,b],fill=ORANGE,width=8)
    ang=math.atan2(b[1]-a[1],b[0]-a[0])
    for s in (2.6,-2.6):
        dr.line([b,(b[0]+28*math.cos(ang+s),b[1]+28*math.sin(ang+s))],fill=ORANGE,width=8)
def label(dr,n,text):
    cx,cy=120,1080
    if n:
        dr.ellipse([cx-40,cy-40,cx+40,cy+40],fill=ORANGE); dr.text((cx,cy),str(n),font=font,fill='white',anchor='mm')
    dr.rounded_rectangle([180,1040,820,1120],radius=40,fill=(255,255,255))
    dr.text((500,1080),text,font=fsm,fill=TXT,anchor='mm')
steps=[ # static polys, moving tri, fold line a,b, step label, arrow(a,b)
 ([rect(0,2), ur(2)], ll(2), P(0,2),P(1,3), (1,'下の角を斜めに折る'), (P(0.25,2.9),P(0.85,2.35))),
 ([rect(0,2)], B, P(0,2),P(1,2), (2,'そのまま上に折る'), (P(0.8,2.75),P(0.8,1.6))),
 ([rect(0,1), ll(1)], C, P(0,2),P(1,1), (3,'斜めに折る'), (P(0.85,1.35),P(0.25,1.9))),
 ([rect(0,1)], Dt, P(0,1),P(1,1), (4,'上に折る'), (P(0.2,1.75),P(0.2,0.6))),
 ([ur(0)], E, P(0,1),P(1,0), (5,'斜めに折って、端をとめる'), (P(0.2,0.25),P(0.75,0.75))),
]
frames=[]
def draw_state(statics, mover=None, flt=None, lab=None, arr=None, fill_pt=None, stackmark=False):
    img=bg.copy(); dr=ImageDraw.Draw(img)
    for p in statics: shadow(img,p)
    dr=ImageDraw.Draw(img)
    for p in statics: poly(dr,p,BACK if len(p)==3 and p is not statics[-1] or (len(p)==3 and stackmark) else FRONT)
    if fill_pt: filling(dr,*fill_pt)
    if mover:
        pts,c=mover; shadow(img,pts); dr=ImageDraw.Draw(img)
        poly(dr,pts,FRONT if c>0 else BACK)
    if arr: arrow(dr,*arr)
    if lab: label(dr,*lab)
    return img
fps=30
# intro: full strip with filling
img=draw_state([rect(0,3)],fill_pt=P(0.35,2.62),lab=(0,'具は下のはしにのせる')); 
img2=img.copy(); ImageDraw.Draw(img2)
for _ in range(int(0.7*fps)): frames.append(img)
for i,(statics,tri,a,b,lab,arr) in enumerate(steps):
    hold=draw_state(statics+[tri], lab=lab, arr=arr, fill_pt=P(0.35,2.62) if i==0 else None, stackmark=(i>0))
    for _ in range(int(0.35*fps)): frames.append(hold)
    n=int(0.55*fps)
    for k in range(n+1):
        t=k/n; t=0.5-0.5*math.cos(math.pi*t)
        pts,c=reflect(tri,a,b,t)
        frames.append(draw_state(statics,(pts,c),lab=lab,fill_pt=P(0.35,2.62) if (i==0 and c>0) else None))
# final
cx=sum(x for x,y in F)/3; cy=sum(y for x,y in F)/3
n=int(0.5*fps)
for k in range(n+int(0.8*fps)):
    t=min(1,k/n); t=0.5-0.5*math.cos(math.pi*t); sc=1+0.9*t
    tx=cx+(WIDTH/2-cx)*t; ty=cy+(540-cy)*t
    pts=[(tx+(x-cx)*sc, ty+(y-cy)*sc) for x,y in F]
    img=bg.copy(); shadow(img,pts); dr=ImageDraw.Draw(img); poly(dr,pts,BACK)
    label(dr,0,'三角の完成'); frames.append(img)
for j,f in enumerate(frames): f.save(f'{D}/ori/o{j:04d}.jpg',quality=90)
print(len(frames), len(frames)/fps)
