# usage: inplace.py cutout.png plate.png out.jpg [scale] [dy]
import sys
from PIL import Image, ImageFilter
fg=Image.open(sys.argv[1]).convert('RGBA'); pl=Image.open(sys.argv[2]).convert('RGB').resize((1080,1440),Image.LANCZOS)
sc=float(sys.argv[4]) if len(sys.argv)>4 else 1.0; dy=float(sys.argv[5]) if len(sys.argv)>5 else 0
w=int(1080*sc); h=int(1440*sc); fg=fg.resize((w,h),Image.LANCZOS)
x=(1080-w)//2; y=int((1440-h)/2+dy*1440)
a=fg.getchannel('A'); sh=Image.new('L',pl.size,0); sh.paste(a,(x+5,y+10)); sh=sh.filter(ImageFilter.GaussianBlur(12)).point(lambda v:int(v*0.35))
pl=Image.composite(Image.new('RGB',pl.size,(60,45,30)),pl,sh); pl.paste(fg,(x,y),fg); pl.save(sys.argv[3],quality=92)
