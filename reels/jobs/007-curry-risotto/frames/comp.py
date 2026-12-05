import json,sys,glob
from PIL import Image, ImageOps, ImageDraw, ImageFilter
S=sys.argv[1]; W,H=1080,1440
bg=Image.open(f'{S}/comp/bg.jpg')
C=json.load(open(f'{S}/circles2.json'))
D=960; cx,cy=W//2,H//2+20
def place(img,mask):
    out=bg.copy()
    sh=Image.new('L',(W,H),0); sh.paste(mask,(cx-D//2+12,cy-D//2+22)); sh=sh.filter(ImageFilter.GaussianBlur(28))
    dark=Image.new('RGB',(W,H),(60,45,30)); out=Image.composite(dark,out,sh.point(lambda v:int(v*0.55)))
    out.paste(img,(cx-D//2,cy-D//2),mask); return out
m=Image.new('L',(D*4,D*4),0); ImageDraw.Draw(m).ellipse((0,0,D*4-1,D*4-1),fill=255); cmask=m.resize((D,D),Image.LANCZOS)
for f,(x,y,r) in C.items():
    im=ImageOps.exif_transpose(Image.open(f)).convert('RGB')
    rr=int(r*(0.93 if f.startswith('05') else 0.99))
    im.crop((x-rr,y-rr,x+rr,y+rr)).resize((D,D),Image.LANCZOS).pipe if False else None
    place(im.crop((x-rr,y-rr,x+rr,y+rr)).resize((D,D),Image.LANCZOS),cmask).save(f'{S}/comp/{f}',quality=92)
fs=sorted(glob.glob(f'{S}/comp/[01]*.jpg'))
sheet=Image.new('RGB',(270*6,360*3),'black')
for i,p in enumerate(fs):
    sheet.paste(Image.open(p).resize((270,360)),((i%6)*270,(i//6)*360))
sheet.save(f'{S}/comp_sheet.jpg')
