# 023 完成写真（16・17）：小皿（白地に黒縁）と巾着2個を楕円で切り抜き、明るい木目＋ベージュリネン
# （017 の plate-table、少し斜め）に置く。料理と器の形・並び・角度はそのまま。
# 色：皿の白い所で白さをそろえ（電球の黄色みを 70% 戻す）、彩度を少し上げる。
# usage: dish.py in.jpg out.jpg cx,cy,rx,ry scale [rot]
import sys, numpy as np, cv2
from PIL import Image, ImageOps, ImageFilter, ImageEnhance
T='/home/user/Private/reels/jobs/023-kinchaku/tools/plate-table.png'
im=ImageOps.exif_transpose(Image.open(sys.argv[1])).convert('RGB'); a=np.array(im).astype(float)
cx,cy,rx,ry=map(int,sys.argv[3].split(',')); sc=float(sys.argv[4]); rot=float(sys.argv[5]) if len(sys.argv)>5 else 7
m=np.zeros(a.shape[:2],np.uint8); cv2.ellipse(m,(cx,cy),(rx,ry),0,0,360,255,-1)
hsv=cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_RGB2HSV)
white=(m>0)&(hsv[...,2]>175)&(hsv[...,1]<70)
mean=a[white].mean(0); g=mean.mean()/mean; g=1+(g-1)*0.7
a=(a*g).clip(0,255)
dish=Image.fromarray(a.astype(np.uint8)); dish=ImageEnhance.Color(dish).enhance(1.10)
box=(cx-rx-4,cy-ry-4,cx+rx+4,cy+ry+4)
d=dish.crop(box); dm=Image.fromarray(m).crop(box).filter(ImageFilter.GaussianBlur(1.2))
W2,H2=int(d.width*sc),int(d.height*sc); d=d.resize((W2,H2),Image.LANCZOS); dm=dm.resize((W2,H2),Image.LANCZOS)
bg=Image.open(T).convert('RGB').rotate(rot,Image.BICUBIC,expand=False)
f=max(1080/bg.width,1440/bg.height)*1.25; bg=bg.resize((int(bg.width*f),int(bg.height*f)),Image.LANCZOS)
l=(bg.width-1080)//2; u=(bg.height-1440)//2; bg=bg.crop((l,u,l+1080,u+1440))
x=(1080-W2)//2; y=int(1440*0.53-H2/2)
sh=Image.new('L',(1080,1440),0); sh.paste(dm,(x+14,y+22)); sh=sh.filter(ImageFilter.GaussianBlur(18)).point(lambda v:int(v*0.38))
bg=Image.composite(Image.new('RGB',bg.size,(60,45,32)),bg,sh); bg.paste(d,(x,y),dm)
bg.save(sys.argv[2],quality=93)
print('white mean',mean.round(1),'gain',g.round(3))
