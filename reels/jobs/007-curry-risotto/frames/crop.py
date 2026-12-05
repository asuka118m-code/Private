import json,sys,glob
from PIL import Image, ImageOps
S=sys.argv[1]; W,H=1080,1440
C=json.load(open(f'{S}/circles2.json'))
def save(im,box,f):
    im.crop(box).resize((W,H),Image.LANCZOS).save(f'{S}/crop/{f}',quality=92)
for f,(x,y,r) in C.items():
    im=ImageOps.exif_transpose(Image.open(f)).convert('RGB'); w,h=im.size
    R=r*(0.93 if f.startswith('05') else 1.0)
    ch=min(2*R,h); cw=ch*3/4
    if cw>w: cw=w; ch=cw*4/3
    l=min(max(x-cw/2,0),w-cw); t=min(max(y-ch/2,0),h-ch)
    save(im,(int(l),int(t),int(l+cw),int(t+ch)),f)
for f in ['01-pepper.jpg','02-carrot.jpg','03-onion.jpg','04-chopped.jpg']:
    im=ImageOps.exif_transpose(Image.open(f)).convert('RGB'); w,h=im.size
    cw=w*0.86; ch=cw*4/3; l=(w-cw)/2; t=min(max(h*0.56-ch/2,0),h-ch)
    save(im,(int(l),int(t),int(l+cw),int(t+ch)),f)
fs=sorted(glob.glob(f'{S}/crop/*.jpg'))
sheet=Image.new('RGB',(270*6,360*3),'black')
for i,p in enumerate(fs): sheet.paste(Image.open(p).resize((270,360)),((i%6)*270,(i//6)*360))
sheet.save(f'{S}/crop_sheet.jpg'); print(len(fs))
