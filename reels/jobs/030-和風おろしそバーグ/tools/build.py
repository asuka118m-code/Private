import sys, math, os
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter
# 030 和風おろしそバーグ：voice.mp3（65.65秒）の 03-voice-timing.md に合わせる。切り替えは各行の開始の0.1秒前。行の途中の切り替えは voice.mp3 の息つぎ（silencedetect -35dB）の位置
J=sys.argv[1]; OUT=sys.argv[2]; FPS=30; TOTAL=68.65   # 65.65〜68.65 は材料まとめカード（3秒）。bgm.mp3 は 68.65秒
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
CARD=65.65   # 声が終わる 65.65秒からカード
def add(n,a,b,z0=1.0,z1=1.08,c0=(0.5,0.5),c1=(0.5,0.5),xf=0.2):
    if S and S[-1][8]==n: xf=0   # 同じ写真どうしは重ねない
    S.append((L(n),a,b,z0,z1,c0,c1,xf,n))
# 写真（frames/）：p10 = 完成（木目＋リネン）、p01・p02 = 耐熱容器（大理石の台）、p03〜p08 = IH コンロの上のフライパン。p09 は使わない（frames/README.md）
F=(0.5,0.5); C=(0.5,0.55); MAYO=(0.54,0.56); HB=(0.35,0.47); RICE=(0.60,0.55); KIN=(0.74,0.45); POTA=(0.37,0.33); MAI=(0.55,0.37); SAL=(0.62,0.29)   # p10 の上の位置（グリッドで測った）
add('p10',0,2.0,1.0,1.45,F,HB,0)                      # 1 冒頭0〜2秒：完成品の動くカット（完成写真への強い寄り）
add('p10',2.0,3.95,1.45,1.2,HB,F,0)                    # 1 フック（引き戻し）
add('p02',3.95,6.39,1.0,1.08,C,C)                      # 2 玉ねぎはみじん切り
add('p02',6.39,10.12,1.2,1.3,C,C,0)                    # 2 レンジ600Wで3分
add('p01',10.12,12.80,1.0,1.08,C,C)                    # 2 パン粉・牛乳
add('p01',12.80,15.04,1.15,1.22,C,C,0)                 # 2 塩こしょう・冷ます
add('p01',15.04,17.10,1.6,1.75,MAYO,MAYO,0)            # 3 マヨネーズも足した（黄色い塊に寄る）
add('p02',17.10,19.40,1.1,1.2,C,C)                     # 4 本当は溶き卵も1個
add('p02',19.40,21.06,1.2,1.3,C,C,0)                   # 4 入れ忘れた
add('p03',21.06,24.67,1.0,1.1,C,C)                     # 5 ボウルじゃなくてフライパンへ
add('p04',24.67,28.90,1.0,1.08,C,C)                    # 6 洗い物が減る／7 肉をほぐす
add('p05',28.90,30.38,1.0,1.06,C,C)                    # 7 玉ねぎたちをのせる
add('p06',30.38,32.77,1.0,1.06,C,C)                    # 7 白っぽくなるまで混ぜる
add('p07',32.77,33.83,1.0,1.04,C,C)                    # 7 3等分に丸めて並べる
add('p08',33.83,36.45,1.0,1.08,C,C)                    # 8 中火で両面5分（焼いている写真は無い：要確認5）
add('p08',36.45,38.10,1.3,1.4,C,C,0)                   # 8 水大さじ3
add('p08',38.10,41.02,1.4,1.2,C,C,0)                   # 8 蓋をして弱火で8〜9分
add('p10',41.02,43.37,1.6,1.75,HB,HB)                  # 9 大葉と大根おろし
add('p10',43.37,44.70,1.0,1.08,F,F)                    # 10 フライパンの汁に（ソースを作る写真は無い：要確認5）
add('p10',44.70,46.94,1.5,1.6,HB,HB,0)                 # 10 ポン酢・砂糖
add('p10',46.94,50.21,1.6,1.2,HB,F,0)                  # 10 醤油・煮詰めてかけたら完成
add('p10',50.21,51.35,1.2,1.25,F,F,0)                  # 11 美味しかった
add('p10',51.35,53.45,1.5,1.65,HB,HB,0)                # 12 卵を入れ忘れたから
add('p10',53.45,54.99,1.65,1.8,HB,HB,0)                # 12 肉肉しい味に
add('p10',54.99,56.05,1.0,1.05,F,F,0)                  # 13 副菜は
add('p10',56.05,57.55,1.8,1.85,KIN,KIN,0)              # 13 ちくわとにんじんのきんぴら
add('p10',57.55,58.60,1.8,1.85,POTA,POTA,0)            # 13 サバのポテサラ
add('p10',58.60,59.92,1.8,1.85,MAI,MAI,0)              # 13 舞茸のチーズ焼き
add('p10',59.92,60.19,1.8,1.8,SAL,SAL,0)               # 13 サラダ
add('p10',60.19,62.80,1.0,1.06,F,F,0)                  # 14 洗い物を減らしたい日は
add('p03',62.80,CARD,1.0,1.08,C,C)                     # 14 フライパンで混ぜるだけ
TEL=[(0.00,'ボウルを洗わない／和風おろしそバーグ'),(2.45,'フライパンで／混ぜるだけ'),(3.95,'玉ねぎはみじん切り'),(6.39,'レンジ600Wで3分'),(10.12,'パン粉・牛乳'),
     (12.80,'塩こしょう少々／冷ましておく'),(15.04,'マヨネーズも足した'),(17.10,'本当は溶き卵も1個'),(19.40,'入れ忘れた'),(21.06,'ボウルじゃなくて／フライパンへ'),
     (24.67,'洗い物が減る'),(26.10,'肉をほぐす'),(28.90,'玉ねぎたちをのせる'),(30.38,'白っぽくなるまで混ぜる'),(32.77,'3等分に丸めて／そのまま並べる'),
     (33.83,'中火で両面5分'),(36.45,'水大さじ3'),(38.10,'蓋をして／弱火で8〜9分'),(41.02,'大葉と大根おろし'),(43.37,'フライパンの汁に'),
     (44.70,'ポン酢大さじ2・／砂糖小さじ2'),(46.94,'醤油小さじ1・／煮詰めてかけたら完成'),(50.21,'美味しかった'),(51.35,'卵を入れ忘れたから'),(53.45,'肉肉しい味に'),
     (54.99,'副菜は'),(56.05,'ちくわとにんじんの／きんぴら'),(57.55,'サバのポテサラ'),(58.60,'舞茸のチーズ焼き'),(59.92,'サラダ'),
     (60.19,'洗い物を減らしたい日は'),(62.80,'フライパンで／混ぜるだけ')]
for _,s in TEL: assert all(len(x)<=15 for x in s.split('／')), s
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
    bg=kb(L('p10'),0.5,1.0,1.0,F,F).resize((1080,1440)); bg=bg.filter(ImageFilter.GaussianBlur(28))
    can=Image.new('RGB',(1080,1920)); can.paste(bg.resize((1440,1920)).crop((180,0,1260,1920)),(0,0))
    can=Image.blend(can,Image.new('RGB',can.size,(255,255,255)),0.15)
    d=ImageDraw.Draw(can); d.rounded_rectangle((40,170,1040,1500),radius=40,fill=(255,255,255))   # 030: 13行
    ft=ImageFont.truetype(FB,50,index=0); fr_=ImageFont.truetype(FB,36,index=0)
    FR='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'; fn=ImageFont.truetype(FR,36,index=0)
    y=205; t='和風おろしそバーグの材料'; d.text(((1080-d.textlength(t,font=ft))/2,y),t,font=ft,fill=TXT); y+=72
    t='2人分'; d.text(((1080-d.textlength(t,font=fn))/2,y),t,font=fn,fill=TXT); y+=60
    d.rectangle((500,y,579,y+6),fill=ACC); y+=28
    # 13行（02-script.md・06-caption.md の材料どおり。溶き卵は要確認1の案で仮置き、マヨネーズは量を書かない）
    rows=ROWS
    for a,b in rows:
        x0=80
        d.text((x0,y),a,font=fn,fill=TXT); d.text((1000-d.textlength(b,font=fr_),y),b,font=fr_,fill=ACC)
        assert d.textlength(a,font=fn)+d.textlength(b,font=fr_)<880, (a,b)
        d.line((80,y+62,1000,y+62),fill=(232,226,218),width=2); y+=76
    assert y<1400, y
    t='洗い物を減らしたい日のために、保存しておいてね'; fs=ImageFont.truetype(FB,36,index=0)
    assert d.textlength(t,font=fs)<960
    d.text(((1080-d.textlength(t,font=fs))/2,y+20),t,font=fs,fill=ACC)
    fs=ImageFont.truetype(FB,42,index=0)
    t='分量はキャプションにも書いてるよ'; w=d.textlength(t,font=fs)
    d.rounded_rectangle(((1080-w)/2-30,1540,(1080+w)/2+30,1622),radius=41,fill=(255,255,255)); d.text(((1080-w)/2,1553),t,font=fs,fill=TXT)
    return can
ROWS=[('合挽き肉','300g'),('玉ねぎ','1/2個（100g）'),('パン粉','大さじ5'),('牛乳','大さじ1'),('塩・こしょう','少々'),('溶き卵','1個分（私は入れ忘れた）'),
      ('マヨネーズ（私は足した）',''),('大根おろし','適量'),('青しそ','適量'),('ポン酢','大さじ2'),('砂糖','小さじ2'),('醤油','小さじ1'),('水','大さじ3（分量外）')]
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
    img,a,b,z0,z1,c0,c1,xf,_=S[k]; fr=kb(img,(T-a)/(b-a),z0,z1,c0,c1)
    if k>0 and T-a<xf:
        p=S[k-1]; pf=kb(p[0],(T-p[1])/(p[2]-p[1]),*p[3:7]); fr=Image.blend(pf,fr,(T-a)/xf)
    if T<2.0: fr=badge(fr)
    can=Image.new('RGB',(1080,1920),BG); can.paste(hdr(T),(0,0)); can.paste(fr,(0,PY)); prevframe=can
    can.save(f'{OUT}/{f:05d}.jpg',quality=90)
print(N/FPS)
