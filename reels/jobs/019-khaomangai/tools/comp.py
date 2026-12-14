# usage: comp.py fg.png plate.png out.jpg width_frac cx cy [shadow]
import sys
from PIL import Image, ImageFilter
fg=Image.open(sys.argv[1]).convert('RGBA'); pl=Image.open(sys.argv[2]).convert('RGB').resize((1080,1440),Image.LANCZOS)
wf,cx,cy=map(float,sys.argv[4:7]); sh=float(sys.argv[7]) if len(sys.argv)>7 else 0.35
bb=fg.getchannel('A').point(lambda a:255 if a>20 else 0).getbbox(); fg=fg.crop(bb)
w=int(1080*wf); h=int(fg.height*w/fg.width); fg=fg.resize((w,h),Image.LANCZOS)
x=int(1080*cx-w/2); y=int(1440*cy-h/2)
a=fg.getchannel('A'); shadow=Image.new('L',pl.size,0); shadow.paste(a,(x+6,y+14))
shadow=shadow.filter(ImageFilter.GaussianBlur(18)).point(lambda v:int(v*sh))
dark=Image.new('RGB',pl.size,(60,45,30)); pl=Image.composite(dark,pl,shadow)
# soften alpha edge slightly
a2=a.filter(ImageFilter.GaussianBlur(1.2)); fg.putalpha(a2)
pl.paste(fg,(x,y),fg); pl.save(sys.argv[3],quality=92)
