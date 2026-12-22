import sys, math, os
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter
# 024 ポークソテー：voice.mp3（42.05秒）の 03-voice-timing.md に合わせる。切り替えは各行の開始の0.1秒前（行の途中は文字数の比で見積もった区切り）
J=sys.argv[1]; OUT=sys.argv[2]; FPS=30; TOTAL=45.05   # 42.05〜45.05 は材料まとめカード（3秒）。bgm.mp3 は 45.06秒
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
CARD=42.05   # 声が終わる 42.05秒からカード
def add(n,a,b,z0=1.0,z1=1.08,c0=(0.5,0.5),c1=(0.5,0.5),xf=0.2): S.append((L(n),a,b,z0,z1,c0,c1,xf))
# 写真（frames/）：f10 = 完成（木目＋リネン）、p02〜p04・p06 = 調理台（大理石）、p05・p07〜p09 = IH コンロ
add('f10',0,3.53,1.1,1.2,(0.5,0.55),(0.5,0.55),0)        # 1 フック
add('p02',3.53,7.42,1.0,1.06)                            # 2 塊肉が安かった＋家の味
add('p02',7.42,8.52,1.2,1.3,(0.5,0.5),(0.5,0.5))         # 3 まずは筋切り
add('p03',8.52,11.61,1.1,1.25,(0.45,0.5),(0.45,0.5))     # 4 箸やフォークで刺す
add('p04',11.61,12.80,1.0,1.05)                          # 5 塩コショウを振る
add('p05',12.80,14.90,1.0,1.06)                          # 5 中火で両面を焼く
add('p07',14.90,16.70,1.0,1.05)                          # 5 （焼けた面）
add('p08',16.70,19.03,1.0,1.06)                          # 5 フタをして蒸し焼き
add('p07',19.03,22.07,1.2,1.35,(0.5,0.55),(0.5,0.55))    # 6 余分な油はふきとる
add('p06',22.07,23.53,1.0,1.05)                          # 7 タレはケチャソース
add('p06',23.53,27.62,1.15,1.3,(0.5,0.52),(0.5,0.52))    # 8 合わせて入れる
add('p06',27.62,30.68,1.3,1.2,(0.5,0.52),(0.5,0.52))     # 9 醤油は少しだけ
add('p09',30.68,32.25,1.0,1.06)                          # 10 煮絡める
add('f10',32.25,32.83,1.0,1.04)                          # 10 完成
add('f10',32.83,34.25,1.3,1.4,(0.5,0.40),(0.5,0.40))     # 11 副菜は作り置き
add('f10',34.25,36.41,1.5,1.65,(0.55,0.47),(0.55,0.47))  # 11 巾着煮は炙りチーズ
add('f10',36.41,37.78,1.0,1.06)                          # 12 家の味
add('f10',37.78,CARD,1.4,1.4,(0.33,0.56),(0.62,0.62))    # 13 ポークソテー → ご飯
TEL=[(0.00,'ポークソテー／うちはケチャソース'),(3.53,'塊肉が安かった'),(4.95,'家の味だから／作りたくなった'),(7.42,'まずは筋切り'),
     (8.52,'箸やフォークで／数か所刺す'),(11.61,'塩コショウを振る'),(12.80,'中火で両面を焼く'),(14.90,'フタをして蒸し焼き'),
     (16.70,'中までしっかり／火が入る'),(19.03,'余分な油は／ふきとる'),(22.07,'タレはケチャソース'),(23.53,'ケチャップ・ソース／酒・みりん・醤油'),
     (27.62,'醤油は少しだけ／味をしめるため'),(30.68,'しっかり煮絡める'),(32.25,'完成'),(32.83,'副菜は作り置き'),(34.25,'巾着煮は／炙りチーズに'),
     (36.41,'家の味'),(37.78,'醤油は少しだけでも'),(39.00,'ケチャソースの味で／ご飯が進む')]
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
# 最後の3秒：材料まとめカード（01-topic.md のレシピ原文どおり。範囲の表記「〜」もそのまま）
def card():
    bg=kb(L('f10'),0.5,1.0,1.0).resize((1080,1440)); bg=bg.filter(ImageFilter.GaussianBlur(28))
    can=Image.new('RGB',(1080,1920)); can.paste(bg.resize((1440,1920)).crop((180,0,1260,1920)),(0,0))
    can=Image.blend(can,Image.new('RGB',can.size,(255,255,255)),0.15)
    d=ImageDraw.Draw(can); d.rounded_rectangle((60,170,1020,1290),radius=40,fill=(255,255,255))
    ft=ImageFont.truetype(FB,64,index=0); fsub=ImageFont.truetype(FB,40,index=0); fr_=ImageFont.truetype(FB,46,index=0)
    FR='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'; fn=ImageFont.truetype(FR,46,index=0); fnote=ImageFont.truetype(FR,32,index=0)
    y=205; t='ポークソテーの材料'; d.text(((1080-d.textlength(t,font=ft))/2,y),t,font=ft,fill=TXT); y+=92
    t='2人分'; d.text(((1080-d.textlength(t,font=fsub))/2,y),t,font=fsub,fill=ACC); y+=70
    d.rectangle((500,y,579,y+6),fill=ACC); y+=36
    rows=[('豚肩ロース肉','400g',''),('塩コショウ','少々',''),('A ケチャップ','大さじ1/2〜1',''),('A ソース','大さじ1/2',''),
          ('A 酒','大さじ1',''),('A みりん','大さじ1.5〜2',''),('A 醤油','小さじ1〜大さじ1/2','味をしめる程度')]
    for a,b,n in rows:
        d.text((110,y),a,font=fn,fill=TXT); d.text((940-d.textlength(b,font=fr_),y),b,font=fr_,fill=TXT)
        assert 110+d.textlength(a,font=fn)+30<940-d.textlength(b,font=fr_)
        if n: d.text((940-d.textlength(f'（{n}）',font=fnote),y+62),f'（{n}）',font=fnote,fill=(120,105,95)); y+=44
        d.line((110,y+72,940,y+72),fill=(232,226,218),width=2); y+=88
    assert y<1200, y
    t='ポークソテーを作る日のために、保存しておいてね'; fs=ImageFont.truetype(FB,40,index=0)
    assert d.textlength(t,font=fs)<940
    d.text(((1080-d.textlength(t,font=fs))/2,1210),t,font=fs,fill=ACC)
    fs=ImageFont.truetype(FB,42,index=0)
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
