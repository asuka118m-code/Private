import sys, math, os
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter
# 023 巾着煮：voice.mp3（49.01秒）の 03-voice-timing.md に合わせる。切り替えは各行の開始の0.1秒前（行の途中は文字数の比で見積もった区切り）
J=sys.argv[1]; OUT=sys.argv[2]; FPS=30; TOTAL=52.0   # 49.0〜52.0 は材料まとめカード（3秒）。bgm.mp3 は 52.01秒
OW,OH=1080,1440; PY=440; BG=(245,241,235); ACC=(231,115,59); TXT=(52,38,30)
FB='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
font=ImageFont.truetype(FB,70,index=0); fsm=ImageFont.truetype(FB,58,index=0)
def L(n):
    p=f'{J}/frames/{n}.jpg'
    return ImageOps.exif_transpose(Image.open(p)).convert('RGB')
def kb(img,t,z0,z1,c0=(0.5,0.5),c1=(0.5,0.5)):
    e=0.5-0.5*math.cos(math.pi*min(max(t,0),1)); z=z0+(z1-z0)*e
    cx=c0[0]+(c1[0]-c0[0])*e; cy=c0[1]+(c1[1]-c0[1])*e
    W,H=img.size; bh=min(H,W*4/3); bw=bh*3/4; w,h=bw/z,bh/z
    l=min(max(cx*W-w/2,0),W-w); u=min(max(cy*H-h/2,0),H-h)
    return img.crop((l,u,l+w,u+h)).resize((OW,OH),Image.BILINEAR)
S=[]
CARD=49.0   # 声が終わる 49.01秒からカード
def add(n,a,b,z0=1.0,z1=1.08,c0=(0.5,0.5),c1=(0.5,0.5),xf=0.2): S.append((L(n),a,b,z0,z1,c0,c1,xf))
# 写真（frames/）：f16・f17 = 完成（木目＋リネン）、p01〜p10 = 調理台（大理石）、p11〜p15 = コンロ（写り込み除去）
add('f16',0,4.06,1.15,1.25,(0.5,0.53),(0.5,0.53),0)     # 1 フック
add('p02',4.06,5.95,1.0,1.06)                            # 2 タッパーに余ったぶり大根
add('p01',5.95,8.77,1.0,1.06)                            # 2 目についた豆腐とひじき
add('p01',8.77,10.80,1.25,1.35,(0.33,0.50),(0.33,0.50))  # 3 木綿豆腐は水切り
add('p01',10.80,12.79,1.3,1.4,(0.73,0.47),(0.73,0.47))   # 3 ひじきは戻して水気を切る
add('p02',12.79,14.10,1.1,1.2)                           # 3 ぶり大根は刻む
add('p06',14.10,15.64,1.0,1.06)                          # 4 ボウルに全部
add('p07',15.64,18.35,1.0,1.08)                          # 4 柚子胡椒を加えて混ぜる
add('p08',18.35,24.32,1.0,1.2)                           # 5 味変
add('p03',24.32,25.30,1.0,1.04)                          # 6 次は油揚げ
add('p04',25.30,26.92,1.0,1.06)                          # 7 菜箸でコロコロ
add('p05',26.92,29.82,1.0,1.08)                          # 7 半分に切って袋状に
add('p09',29.82,31.58,1.0,1.06)                          # 8 8割くらいまで詰める
add('p10',31.58,33.23,1.0,1.06)                          # 8 爪楊枝で閉じる
add('p11',33.23,35.80,1.0,1.06)                          # 9 煮汁も無駄にしたくない（固まった煮汁）
add('p12',35.80,39.60,1.0,1.08)                          # 10 煮汁と水を中火で温める
add('p13',39.60,40.87,1.0,1.04)                          # 10 巾着を並べる
add('p14',40.87,41.95,1.0,1.04)                          # 10 煮詰める
add('p15',41.95,43.06,1.0,1.05)                          # 10 煮汁がなくなるまで
add('f16',43.06,43.99,1.0,1.05)                          # 11 これで完成
add('f17',43.99,46.94,1.0,1.1)                           # 12 柚子胡椒がピリリ
add('f16',46.94,CARD,1.15,1.3,(0.5,0.53),(0.5,0.53))     # 13 大根の食感も
TEL=[(0.00,'ぶり大根リメイク／巾着煮'),(4.06,'余ったぶり大根に'),(5.95,'目についた／豆腐とひじき'),
     (8.77,'木綿豆腐は水切り／ひじきは戻して水気を切る'),(12.79,'ぶり大根は刻む'),(14.10,'ボウルに全部／柚子胡椒を加えて混ぜる'),
     (18.35,'柚子胡椒で味変／ぶり大根感をなくす'),(21.58,'なるべく同じ味が／続かないように'),(24.32,'次は油揚げ'),
     (25.30,'菜箸でコロコロ'),(26.92,'半分に切って／袋状に広げる'),(29.82,'具は8割くらいまで'),(31.58,'口は爪楊枝で閉じる'),
     (33.23,'煮汁も／無駄にしたくない'),(35.80,'煮汁と水を／中火で温める'),(39.60,'巾着を並べる'),(40.87,'煮汁がなくなるまで／煮詰める'),
     (43.06,'完成'),(43.99,'柚子胡椒がピリリ／美味しかった'),(46.94,'大根の食感も／良かった')]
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
# 冒頭2秒：保存する理由（フックの声・テロップは変えない。写真の上に帯で出す）
fb=ImageFont.truetype(FB,52,index=0)
def badge(fr):
    d=ImageDraw.Draw(fr); t='材料と分量は最後にまとめてるよ'; w=d.textlength(t,font=fb)
    x=(1080-w)/2; d.rounded_rectangle((x-36,50,x+w+36,150),radius=50,fill=(255,255,255)); d.text((x,66),t,font=fb,fill=ACC)
    return fr
# 最後の3秒：材料まとめカード（01-topic.md のレシピ原文どおり、全部「適量」。数字の分量は作らない）
def card():
    bg=kb(L('f16'),0.5,1.0,1.0).resize((1080,1440)); bg=bg.filter(ImageFilter.GaussianBlur(28))
    can=Image.new('RGB',(1080,1920)); can.paste(bg.resize((1440,1920)).crop((180,0,1260,1920)),(0,0))
    can=Image.blend(can,Image.new('RGB',can.size,(255,255,255)),0.15)
    d=ImageDraw.Draw(can); d.rounded_rectangle((60,170,1020,1290),radius=40,fill=(255,255,255))
    ft=ImageFont.truetype(FB,64,index=0); fsub=ImageFont.truetype(FB,40,index=0); fr_=ImageFont.truetype(FB,48,index=0)
    FR='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'; fn=ImageFont.truetype(FR,48,index=0); fnote=ImageFont.truetype(FR,34,index=0)
    y=205; t='巾着煮の材料'; d.text(((1080-d.textlength(t,font=ft))/2,y),t,font=ft,fill=TXT); y+=92
    t='ぶり大根リメイク'; d.text(((1080-d.textlength(t,font=fsub))/2,y),t,font=fsub,fill=ACC); y+=70
    d.rectangle((500,y,579,y+6),fill=ACC); y+=36
    rows=[('油揚げ','適量',''),('木綿豆腐','適量',''),('ひじき（乾燥）','適量',''),('余ったぶり大根','適量',''),
          ('ぶり大根の煮汁','適量',''),('水','適量','煮汁を伸ばす用'),('柚子胡椒','適量','')]
    for a,b,n in rows:
        d.text((110,y),a,font=fn,fill=TXT)
        if n: d.text((110+d.textlength(a,font=fn)+20,y+12),f'（{n}）',font=fnote,fill=(120,105,95))
        d.text((940-d.textlength(b,font=fr_),y),b,font=fr_,fill=TXT)
        d.line((110,y+72,940,y+72),fill=(232,226,218),width=2); y+=88
    assert y<1200, y
    t='巾着煮を作る日のために、保存しておいてね'; fs=ImageFont.truetype(FB,42,index=0)
    d.text(((1080-d.textlength(t,font=fs))/2,1210),t,font=fs,fill=ACC)
    t='分量はキャプションにも書いてるよ'; w=d.textlength(t,font=fs)
    d.rounded_rectangle(((1080-w)/2-30,1320,(1080+w)/2+30,1402),radius=41,fill=(255,255,255)); d.text(((1080-w)/2,1333),t,font=fs,fill=TXT)
    return can
CARDIMG=card()
os.makedirs(OUT,exist_ok=True); N=int(round(TOTAL*FPS))
for f in range(N):
    T=f/FPS
    if T>=CARD:
        c=CARDIMG
        if T-CARD<0.25:
            p=prevframe; c=Image.blend(p,CARDIMG,(T-CARD)/0.25)
        c.save(f'{OUT}/{f:05d}.jpg',quality=90); continue
    k=max(i for i,s in enumerate(S) if s[1]<=T+1e-9)
    img,a,b,z0,z1,c0,c1,xf=S[k]; fr=kb(img,(T-a)/(b-a),z0,z1,c0,c1)
    if k>0 and T-a<xf:
        p=S[k-1]; pf=kb(p[0],(T-p[1])/(p[2]-p[1]),*p[3:7]); fr=Image.blend(pf,fr,(T-a)/xf)
    if T<2.0: fr=badge(fr)
    can=Image.new('RGB',(1080,1920),BG); can.paste(hdr(T),(0,0)); can.paste(fr,(0,PY)); prevframe=can
    can.save(f'{OUT}/{f:05d}.jpg',quality=90)
print(N/FPS)
