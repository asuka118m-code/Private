import sys, math, os
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter
# 025 具だくさんオムレツ：voice.mp3（52.15秒）の 03-voice-timing.md に合わせる。切り替えは各行の開始の0.1秒前（行の途中は文字数の比で見積もった区切り）
J=sys.argv[1]; OUT=sys.argv[2]; FPS=30; TOTAL=55.15   # 52.15〜55.15 は材料まとめカード（3秒）。bgm.mp3 は 55.15秒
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
CARD=52.15   # 声が終わる 52.15秒からカード
def add(n,a,b,z0=1.0,z1=1.08,c0=(0.5,0.5),c1=(0.5,0.5),xf=0.2): S.append((L(n),a,b,z0,z1,c0,c1,xf))
# 写真（frames/）：p16・p17 = 完成（木目＋リネン）、p01〜p06 = まな板と大理石の調理台、p07〜p15 = IH コンロ、g1〜g4 = 卵の工程の生成カット（コンロの上）
add('p17',0,3.96,1.0,1.1,(0.42,0.5),(0.42,0.5),0)       # 1 フック
add('p16',3.96,8.36,1.0,1.08,(0.45,0.5),(0.5,0.5))      # 2 卵が有り余ってた＋家庭の味
add('p01',8.36,9.33,1.0,1.06)                            # 3 まずは野菜
add('p02',9.33,10.40,1.1,1.18)                           # 4 玉ねぎ
add('p04',10.40,11.10,1.1,1.18)                          # 4 にんじん
add('p06',11.10,11.93,1.1,1.18,(0.5,0.6),(0.5,0.6))      # 4 えのき
add('p07',11.93,13.85,1.0,1.06,(0.5,0.52),(0.5,0.52))    # 5 ひき肉に塩コショウ
add('p09',13.85,16.01,1.0,1.06,(0.5,0.58),(0.5,0.58))    # 5 脂が出るから油はいらない
add('p10',16.01,17.66,1.0,1.06,(0.5,0.6),(0.5,0.6))      # 6 8割火が通ったら野菜
add('p11',17.66,20.79,1.0,1.06,(0.5,0.62),(0.5,0.62))    # 6 冷凍ポテトを凍ったまま
add('p11',20.79,23.30,1.25,1.4,(0.5,0.62),(0.5,0.62))    # 7 楽だし油も吸う
add('p12',23.30,26.66,1.0,1.08,(0.5,0.62),(0.5,0.62))    # 8 バッチグー／9 崩す
add('p13',26.66,30.05,1.5,1.65,(0.45,0.5),(0.45,0.5))    # 9 ケチャップと砂糖を煮立たせる
add('p13',30.05,32.13,1.05,1.0,(0.5,0.55),(0.5,0.55))    # 9 絡める
add('p14',32.13,33.70,1.0,1.06)                          # 10 B
add('p15',33.70,35.49,1.0,1.06)                          # 10 具の完成
add('g1',35.49,40.41,1.0,1.08,(0.5,0.45),(0.5,0.45))     # 11 卵を流す
add('g2',40.41,41.81,1.0,1.06,(0.5,0.5),(0.5,0.5))       # 12 外から大きく混ぜる
add('g3',41.81,43.77,1.0,1.06,(0.5,0.48),(0.5,0.48))     # 12 具をのせる
add('g4',43.77,44.44,1.05,1.1,(0.55,0.4),(0.55,0.4))     # 12 包む
add('p17',44.44,46.31,1.0,1.06,(0.45,0.5),(0.45,0.5))    # 13 ケチャップをかけて完成
add('p17',46.31,47.72,1.4,1.5,(0.35,0.55),(0.35,0.55))   # 14 おいしかったって
add('p17',47.72,CARD,1.35,1.35,(0.33,0.56),(0.6,0.58))   # 15 オムレツ → ごはん
TEL=[(0.00,'オムレツの具に／冷凍ポテト'),(3.96,'卵が有り余ってた'),(5.86,'家庭の味の／オムレツに'),(8.36,'まずは野菜'),
     (9.33,'玉ねぎ・にんじん・／えのきはみじん切り'),(11.93,'ひき肉は塩コショウで炒める'),(13.95,'脂が出るから／油はいらない'),
     (16.01,'8割火が通ったら'),(17.76,'野菜と冷凍ポテトを／凍ったまま全部'),(20.79,'楽だし／油とかも吸ってくれる'),(23.30,'バッチグー！'),
     (24.18,'ポテトを崩しながら炒める'),(26.66,'空いたところで／ケチャップと砂糖'),(28.75,'フツフツ煮立たせて／酸味を飛ばす'),(30.05,'全体に絡める'),
     (32.13,'マヨ・コンソメ・ソース／カレー粉・しょうゆ'),(35.49,'卵はマヨとめんつゆで溶く'),(37.76,'油をひいたフライパンに／一気に流す'),
     (40.41,'外から大きく混ぜる'),(41.81,'ふわとろで具をのせて'),(43.77,'卵で包む'),(44.44,'ケチャップをかけて完成'),
     (46.31,'おいしかったって！'),(47.72,'ごはんおかわり／してくれた')]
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
    bg=kb(L('p17'),0.5,1.0,1.0).resize((1080,1440)); bg=bg.filter(ImageFilter.GaussianBlur(28))
    can=Image.new('RGB',(1080,1920)); can.paste(bg.resize((1440,1920)).crop((180,0,1260,1920)),(0,0))
    can=Image.blend(can,Image.new('RGB',can.size,(255,255,255)),0.15)
    d=ImageDraw.Draw(can); d.rounded_rectangle((40,90,1040,1690),radius=40,fill=(255,255,255))
    ft=ImageFont.truetype(FB,58,index=0); fsub=ImageFont.truetype(FB,36,index=0); fr_=ImageFont.truetype(FB,38,index=0)
    FR='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'; fn=ImageFont.truetype(FR,38,index=0); fg=ImageFont.truetype(FB,30,index=0)
    y=118; t='具だくさんオムレツの材料'; d.text(((1080-d.textlength(t,font=ft))/2,y),t,font=ft,fill=TXT); y+=82
    t='2人分'; d.text(((1080-d.textlength(t,font=fsub))/2,y),t,font=fsub,fill=ACC); y+=56
    d.rectangle((500,y,579,y+6),fill=ACC); y+=24
    # 材料18点（基本9＋A2＋B5＋C2）。01-topic.md のレシピ原文どおり、範囲の「〜」もそのまま
    rows=[('牛豚ひき肉','150〜200g'),('玉ねぎ','1/2個'),('にんじん','1/3本'),('えのき','1/2袋'),('冷凍ポテト','適量（冷凍のまま）'),
          ('卵','3〜4個'),('塩コショウ','少々'),('サラダ油（卵焼く用）','大さじ1'),('ケチャップ（仕上げ用）','お好みで'),
          ('A ケチャップ','大さじ2'),('A 砂糖','小さじ1'),
          ('B マヨネーズ','小さじ2'),('B コンソメ（顆粒）','小さじ1'),('B ウスターソース（または中濃ソース）','小さじ2'),('B カレー粉','小さじ1/2〜1'),('B しょうゆ','小さじ1'),
          ('C マヨネーズ','大さじ1'),('C めんつゆ（3倍濃縮）','小さじ1〜2')]
    assert len(rows)==18
    prev=''
    for a,b in rows:
        if a[:2] in ('A ','B ','C ') and (a[0]!=prev): y+=8
        prev=a[0] if a[:2] in ('A ','B ','C ') else ''
        if a[:2] in ('A ','B ','C '):
            d.rounded_rectangle((76,y+6,114,y+44),radius=8,fill=ACC); d.text((95-d.textlength(a[0],font=fg)/2,y+5),a[0],font=fg,fill=(255,255,255)); a=a[2:]; x0=128
        else: x0=80
        d.text((x0,y),a,font=fn,fill=TXT); d.text((1000-d.textlength(b,font=fr_),y),b,font=fr_,fill=TXT)
        assert x0+d.textlength(a,font=fn)+24<1000-d.textlength(b,font=fr_), a
        d.line((80,y+60,1000,y+60),fill=(232,226,218),width=2); y+=68
    assert y<1600, y
    t='具だくさんオムレツを作る日のために、保存しておいてね'; fs=ImageFont.truetype(FB,36,index=0)
    assert d.textlength(t,font=fs)<960
    d.text(((1080-d.textlength(t,font=fs))/2,y+20),t,font=fs,fill=ACC)
    fs=ImageFont.truetype(FB,42,index=0)
    t='分量はキャプションにも書いてるよ'; w=d.textlength(t,font=fs)
    d.rounded_rectangle(((1080-w)/2-30,1730,(1080+w)/2+30,1812),radius=41,fill=(255,255,255)); d.text(((1080-w)/2,1743),t,font=fs,fill=TXT)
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
