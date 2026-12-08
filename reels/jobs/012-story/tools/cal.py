# 「作っても、2週間で忘れる」：カレンダーが2週間進み、作った料理の写真が薄れていく（1080x1440、30fps）
import sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
out=sys.argv[1]; photo=sys.argv[2]; N=int(sys.argv[3]) if len(sys.argv)>3 else 117
F='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
BG=(255,241,230); OR=(232,116,59); BR=(58,42,32)
ph=Image.open(photo).convert('RGB'); w=620; ph=ph.resize((w,int(ph.height*w/ph.width)))
f1=ImageFont.truetype(F,44); f2=ImageFont.truetype(F,34); fq=ImageFont.truetype(F,180)
for i in range(N):
    t=i/(N-1); day=min(14,int(t*15.5))  # 0→14日
    im=Image.new('RGB',(1080,1440),BG); d=ImageDraw.Draw(im)
    # 写真（日がたつほど色が抜けて薄くなる）
    k=min(1,day/14)
    p=ImageEnhance.Color(ph).enhance(1-0.9*k); p=Image.blend(p,Image.new('RGB',p.size,BG),0.75*k)
    px=(1080-w)//2; im.paste(p,(px,90))
    if day>=11:
        a=min(1,(day-10)/3); c=tuple(int(BG[j]*(1-a)+BR[j]*a) for j in range(3))
        d.text((540,90+p.height//2),'？',font=fq,fill=c,anchor='mm')
    # カレンダー（2週間）
    top=90+p.height+60; cw=130; ch=120; x0=(1080-cw*7)//2
    d.rounded_rectangle((x0-20,top-20,x0+cw*7+20,top+ch*2+20),28,fill=(255,252,247),outline=(230,220,205),width=3)
    for n in range(14):
        r,cc=divmod(n,7); x=x0+cc*cw; y=top+r*ch
        done=n<day; first=(n==0)
        if first: d.ellipse((x+20,y+15,x+110,y+105),fill=OR)
        d.text((x+65,y+60),str(n+1),font=f1,fill=(255,255,255) if first else (BR if not done else (190,180,170)),anchor='mm')
        if done and not first: d.line((x+30,y+30,x+100,y+90),fill=(200,190,178),width=6)
    im.save(f'{out}/c{i:04d}.jpg',quality=92)
print('ok')
