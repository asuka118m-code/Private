# usage: compfull.py fg.png plate.png out.jpg [shadow]  -- keeps original framing (fg scaled to 1080x1440)
import sys
from PIL import Image, ImageFilter
fg=Image.open(sys.argv[1]).convert('RGBA').resize((1080,1440),Image.LANCZOS)
pl=Image.open(sys.argv[2]).convert('RGB').resize((1080,1440),Image.LANCZOS)
sh=float(sys.argv[4]) if len(sys.argv)>4 else 0.3
a=fg.getchannel('A'); shadow=Image.new('L',pl.size,0); shadow.paste(a,(6,14))
shadow=shadow.filter(ImageFilter.GaussianBlur(18)).point(lambda v:int(v*sh))
pl=Image.composite(Image.new('RGB',pl.size,(60,45,30)),pl,shadow)
fg.putalpha(a.filter(ImageFilter.GaussianBlur(1.2))); pl.paste(fg,(0,0),fg); pl.save(sys.argv[3],quality=92)
