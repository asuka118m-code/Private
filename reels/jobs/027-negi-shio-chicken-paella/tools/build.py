import sys, math, os
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter
# 027 ネギ塩チキンパエリア：voice.mp3（61.75秒）の 03-voice-timing.md に合わせる。切り替えは各行の開始の0.1秒前。行の途中の切り替えは voice.mp3 の息つぎ（silencedetect -35dB）の位置
J=sys.argv[1]; OUT=sys.argv[2]; FPS=30; TOTAL=64.75   # 61.75〜64.75 は材料まとめカード（3秒）。bgm.mp3 は 64.76秒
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
CARD=61.75   # 声が終わる 61.75秒からカード
def add(n,a,b,z0=1.0,z1=1.08,c0=(0.5,0.5),c1=(0.5,0.5),xf=0.2):
    if S and S[-1][8]==n: xf=0   # 同じ写真どうしは重ねない（ずれた二重写りになるので切り替え）
    S.append((L(n),a,b,z0,z1,c0,c1,xf,n))
# 写真（frames/）：p12 = 完成（木目＋リネン）、p01 = まな板、p05 = バット、ほか = IH コンロの上のフライパン
F=(0.49,0.53); LEM=(0.47,0.52); CH=(0.60,0.60)
add('p12',0,3.90,1.0,1.1,F,F,0)                 # 1 フック
add('p12',3.90,7.27,1.2,1.3,F,F)                # 2 プチクリスマスパーティー
add('p01',7.27,9.06,1.0,1.08,(0.5,0.5),(0.5,0.5))   # 3 白ネギみじん切り（みじん切りの山まで写る）
add('p03',9.06,10.51,1.0,1.06,(0.5,0.52),(0.5,0.52))  # 4 鶏もも肉は2枚
add('p03',10.51,12.51,1.15,1.25,(0.5,0.52),(0.5,0.52),0.15)  # 4 チキンたっぷりで嬉しい
add('p02',12.51,14.96,1.0,1.08,(0.5,0.55),(0.5,0.55))  # 5 オリーブオイル
add('p03',14.96,17.71,1.0,1.08,(0.5,0.52),(0.5,0.52))  # 5 皮目から焼く
add('p04',17.71,19.65,1.0,1.08,(0.5,0.55),(0.5,0.55))  # 5 こんがり
add('p05',19.65,21.18,1.0,1.06,(0.5,0.6),(0.5,0.6))    # 5 一度取り出す
add('p05',21.18,22.90,1.15,1.25,(0.5,0.62),(0.5,0.62),0.15)  # 6 見栄えのため
add('p06',22.90,25.62,1.0,1.08,(0.5,0.52),(0.5,0.52))  # 7 ネギを軽く炒める
add('p07',25.62,27.72,1.0,1.08,(0.5,0.55),(0.5,0.55))  # 7 米を入れる
add('p08',27.72,28.91,1.0,1.05,(0.5,0.52),(0.5,0.52))  # 7 透き通るまで
add('p09',28.91,36.45,1.0,1.12,(0.5,0.5),(0.5,0.5))    # 8 ☆を入れる
add('p09',36.45,38.25,1.3,1.4,(0.5,0.5),(0.5,0.5),0.15) # 8 グツグツ（寄り）
add('p10',38.25,39.24,1.0,1.04,(0.5,0.52),(0.5,0.52))  # 8 鶏を戻す
add('p11',39.24,40.67,1.0,1.05,(0.5,0.52),(0.5,0.52))  # 8 蓋をして弱火で15分
add('p11',40.67,43.47,1.05,1.15,(0.5,0.52),(0.5,0.52),0)  # 9 蓋をしたまま10分蒸らす
add('p12',43.47,45.46,1.5,1.6,CH,CH)                   # 10 一口大に切って混ぜる（鶏に寄る）
add('p12',45.46,49.91,1.3,1.4,LEM,LEM)                 # 11 バター・青ネギ・レモン（レモン4枚と青ネギ）
add('p12',49.91,51.96,1.1,1.2,F,F)                     # 12 おこげもあって美味しすぎた
add('p12',51.96,58.19,1.5,1.7,LEM,LEM)                 # 13 レモン
add('p12',58.19,CARD,1.3,1.0,F,F)                      # 14 寄り→引き
TEL=[(0.00,'クリスマスのチキンは／ネギ塩チキンパエリア'),(3.90,'プチクリスマス／パーティーのために'),(7.27,'白ネギはみじん切り'),
     (9.06,'鶏もも肉は2枚'),(10.51,'チキンたっぷりで／嬉しいから'),(12.51,'オリーブオイルを熱して'),(14.96,'皮目から焼く'),
     (17.71,'こんがりしたら／ひっくり返す'),(19.65,'一度取り出す'),(21.18,'見栄えのため'),(22.90,'ネギを軽く炒める'),
     (25.62,'米は洗わずに'),(27.72,'透き通るまで炒める'),(28.91,'にんにく・水・白だし／鶏ガラスープの素'),(36.45,'中火〜強火で／グツグツ'),
     (38.25,'鶏を戻す'),(39.24,'蓋をして弱火で15分'),(40.67,'蓋をしたまま／10分蒸らす'),(43.47,'鶏は一口大に／切って混ぜる'),
     (45.46,'バター・青ネギ・／レモンをのせて完成'),(49.91,'おこげもあって／美味しすぎた'),(51.96,'私はレモンでさっぱり'),
     (55.18,'かけすぎって／怒られた'),(58.19,'クリスマスのチキン／ネギ塩チキンパエリアに'),(59.84,'ネギ塩チキンパエリア／してみてね')]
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
    bg=kb(L('p12'),0.5,1.0,1.0,(0.49,0.53),(0.49,0.53)).resize((1080,1440)); bg=bg.filter(ImageFilter.GaussianBlur(28))
    can=Image.new('RGB',(1080,1920)); can.paste(bg.resize((1440,1920)).crop((180,0,1260,1920)),(0,0))
    can=Image.blend(can,Image.new('RGB',can.size,(255,255,255)),0.15)
    d=ImageDraw.Draw(can); d.rounded_rectangle((40,90,1040,1262),radius=40,fill=(255,255,255))   # 027: 12点
    ft=ImageFont.truetype(FB,50,index=0); fsub=ImageFont.truetype(FB,36,index=0); fr_=ImageFont.truetype(FB,36,index=0)
    FR='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'; fn=ImageFont.truetype(FR,36,index=0); fg=ImageFont.truetype(FB,30,index=0)
    y=118; t='ネギ塩チキンパエリアの材料'; assert d.textlength(t,font=ft)<960; d.text(((1080-d.textlength(t,font=ft))/2,y),t,font=ft,fill=TXT); y+=82
    t='2〜3人分'; d.text(((1080-d.textlength(t,font=fsub))/2,y),t,font=fsub,fill=ACC); y+=56
    d.rectangle((500,y,579,y+6),fill=ACC); y+=24
    # 材料12点（基本5＋☆4＋○3）。01-topic.md のレシピ原文どおり（鶏もも肉2枚は本人承認の表記）
    rows=[('米','2合（洗わずOK）'),('鶏もも肉','2枚'),('白ネギ','1本'),
          ('☆にんにくチューブ','5cmくらい'),('☆水','500ml'),('☆白だし','大さじ1'),('☆鶏ガラスープの素','小さじ2'),
          ('塩、こしょう','適量'),('オリーブオイル','大さじ1～2'),
          ('○バター','10～20g'),('○レモン','適量'),('○青ネギ','適量')]
    assert len(rows)==12
    prev=''
    for a,b in rows:
        g=a[0] if a[0] in '☆○' else ''
        if g!=prev: y+=8
        prev=g
        if g:
            fgl=ImageFont.truetype(FB,40,index=0); d.text((95-d.textlength(g,font=fgl)/2,y-4),g,font=fgl,fill=ACC); a=a[1:]; x0=128
        else: x0=80
        d.text((x0,y),a,font=fn,fill=TXT); d.text((1000-d.textlength(b,font=fr_),y),b,font=fr_,fill=TXT)
        assert x0+d.textlength(a,font=fn)+24<1000-d.textlength(b,font=fr_), a
        d.line((80,y+58,1000,y+58),fill=(232,226,218),width=2); y+=70
    assert y<1180, y
    t='クリスマスのチキンを作る日のために、保存しておいてね'; fs=ImageFont.truetype(FB,36,index=0)
    assert d.textlength(t,font=fs)<960
    d.text(((1080-d.textlength(t,font=fs))/2,y+16),t,font=fs,fill=ACC)
    fs=ImageFont.truetype(FB,42,index=0)
    t='分量はキャプションにも書いてるよ'; w=d.textlength(t,font=fs)
    d.rounded_rectangle(((1080-w)/2-30,1300,(1080+w)/2+30,1382),radius=41,fill=(255,255,255)); d.text(((1080-w)/2,1313),t,font=fs,fill=TXT)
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
    img,a,b,z0,z1,c0,c1,xf,_=S[k]; fr=kb(img,(T-a)/(b-a),z0,z1,c0,c1)
    if k>0 and T-a<xf:
        p=S[k-1]; pf=kb(p[0],(T-p[1])/(p[2]-p[1]),*p[3:7]); fr=Image.blend(pf,fr,(T-a)/xf)
    if T<2.0: fr=badge(fr)
    can=Image.new('RGB',(1080,1920),BG); can.paste(hdr(T),(0,0)); can.paste(fr,(0,PY)); prevframe=can
    can.save(f'{OUT}/{f:05d}.jpg',quality=90)
print(N/FPS)
