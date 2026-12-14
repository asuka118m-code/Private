import sys
from PIL import Image, ImageDraw, ImageFont
J,OUT=sys.argv[1],sys.argv[2]
BG=(245,241,235); ACC=(231,115,59); TXT=(52,38,30)
FB='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'; FR='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
ph=Image.open(f'{J}/frames/28-cover.jpg').convert('RGB').resize((1080,1440),Image.LANCZOS)
c=Image.new('RGB',(1080,1920),BG); c.paste(ph,(0,240)); d=ImageDraw.Draw(c)
d.rectangle((90,1240,989,1659),fill=(255,255,255),outline=ACC,width=5)
f1=ImageFont.truetype(FB,92); f2=ImageFont.truetype(FR,46)
lines=['火加減ゼロ','炊飯器カオマンガイ']
x=(1080-max(d.textlength(s,font=f1) for s in lines))/2
for i,s in enumerate(lines): d.text((x,1288+i*120-12),s,font=f1,fill=TXT)
s='放置で完了（米2合・3〜4人分）'; d.text(((1080-d.textlength(s,font=f2))/2,1560-8),s,font=f2,fill=ACC)
c.save(OUT); c.resize((540,960)).save(OUT.replace('.png','-s.png'))
