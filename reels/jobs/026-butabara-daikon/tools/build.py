import sys, math, os
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter
# 026 豚バラと薄切り大根の黒胡椒煮詰め：voice.mp3（40.25秒）の 03-voice-timing.md に合わせる。切り替えは各行の開始の0.1秒前。行の途中の切り替えは voice.mp3 の息つぎ（silencedetect -35dB）の位置
J=sys.argv[1]; OUT=sys.argv[2]; FPS=30; TOTAL=43.25   # 40.25〜43.25 は材料まとめカード（3秒）。bgm.mp3 は 43.26秒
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
CARD=40.25   # 声が終わる 40.25秒からカード
def add(n,a,b,z0=1.0,z1=1.08,c0=(0.5,0.5),c1=(0.5,0.5),xf=0.2): S.append((L(n),a,b,z0,z1,c0,c1,xf))
# 写真（frames/）：p10・p12 = 完成（木目＋リネン）、p01〜p04 = まな板と大理石の調理台、p05〜p09 = IH コンロの上のフライパン
add('p10',0,3.79,1.0,1.1,(0.45,0.5),(0.45,0.5),0)        # 1 フック
add('p01',3.79,5.40,1.0,1.06)                            # 2 大根が余ってた
add('p12',5.40,7.57,1.0,1.08,(0.5,0.5),(0.5,0.5))        # 3 豚バラと煮詰めた
add('p02',7.57,10.02,1.05,1.15,(0.5,0.55),(0.5,0.55))    # 4 薄い半月切り
add('p03',10.02,11.70,1.05,1.12,(0.5,0.5),(0.5,0.5))     # 5 豚バラ450gは（切る前）
add('p04',11.70,12.58,1.1,1.16,(0.5,0.55),(0.5,0.55))    # 5 食べやすく切る（切ったところ）
add('p05',12.58,15.30,1.0,1.08,(0.5,0.5),(0.5,0.5))      # 6 豚肉を炒めて／焼き色がついたら（焼き色は作り足さない）
add('p06',15.30,17.44,1.0,1.08,(0.5,0.52),(0.5,0.52))    # 6 大根も入れて、さっと炒める
add('p07',17.44,23.90,1.0,1.1,(0.5,0.52),(0.5,0.52))     # 7 水・白だし・みりん → 鶏がらスープの素
add('p08',23.90,24.80,1.0,1.04,(0.5,0.48),(0.5,0.48))    # 7 全部入れて（煮汁たっぷり）
add('p08',24.80,25.95,1.3,1.4,(0.5,0.45),(0.5,0.45))     # 7 煮汁がなくなるまで（寄り）
add('p09',25.95,26.98,1.0,1.05,(0.5,0.48),(0.5,0.48))    # 7 煮詰めるだけ（煮汁がなくなったところ）
add('p08',26.98,30.31,1.0,1.06,(0.5,0.48),(0.5,0.48))    # 8 途中で味見（煮詰め途中＝煮汁あり。完成写真にしない）
add('p09',30.31,33.14,1.25,1.45,(0.5,0.45),(0.5,0.45))   # 9 ブラックペッパーを好きなだけ（黒胡椒に寄る）
add('p10',33.14,33.82,1.9,2.0,(0.40,0.66),(0.40,0.66),0.15)  # 10 濃い味！（豚バラ大根に寄る）
add('p10',33.82,36.09,2.0,2.05,(0.40,0.66),(0.39,0.66),0)       # 11 白米とも合うかも（豚バラ大根のまま。ごはんに寄らない）
add('p10',36.09,CARD,1.8,1.0,(0.40,0.65),(0.45,0.5),0.15)       # 12 寄り→引き
TEL=[(0.00,'余った大根は／煮詰めて黒胡椒'),(3.79,'大根が余ってた'),(5.40,'豚バラと煮詰めた'),(7.57,'大根は薄い半月切り'),
     (10.02,'豚バラは食べやすく'),(12.58,'豚肉を炒める'),(14.60,'焼き色がついたら／大根もさっと'),
     (17.44,'水・白だし・みりん'),(22.00,'鶏がらスープの素'),(23.90,'全部入れて'),(24.80,'煮汁がなくなるまで／煮詰めるだけ'),
     (26.98,'足りなければ／鶏がらか塩で'),(30.31,'ブラックペッパーを／好きなだけ'),(33.14,'濃い味！'),(33.82,'白米とも合うかも'),
     (36.09,'余った大根で／作ってみてね')]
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
    bg=kb(L('p10'),0.5,1.0,1.0,(0.45,0.5),(0.45,0.5)).resize((1080,1440)); bg=bg.filter(ImageFilter.GaussianBlur(28))
    can=Image.new('RGB',(1080,1920)); can.paste(bg.resize((1440,1920)).crop((180,0,1260,1920)),(0,0))
    can=Image.blend(can,Image.new('RGB',can.size,(255,255,255)),0.15)
    d=ImageDraw.Draw(can); d.rounded_rectangle((40,90,1040,1250),radius=40,fill=(255,255,255))   # 026: 8点なのでパネルを短く
    ft=ImageFont.truetype(FB,50,index=0); fsub=ImageFont.truetype(FB,36,index=0); fr_=ImageFont.truetype(FB,38,index=0)
    FR='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'; fn=ImageFont.truetype(FR,38,index=0); fg=ImageFont.truetype(FB,30,index=0)
    y=118; t='豚バラと薄切り大根の黒胡椒煮詰めの材料'; assert d.textlength(t,font=ft)<960; d.text(((1080-d.textlength(t,font=ft))/2,y),t,font=ft,fill=TXT); y+=82
    t='2人分'; d.text(((1080-d.textlength(t,font=fsub))/2,y),t,font=fsub,fill=ACC); y+=56
    d.rectangle((500,y,579,y+6),fill=ACC); y+=24
    # 材料8点（基本4＋A4）。01-topic.md のレシピ原文どおり（豚バラブロック肉は本人指定で「豚バラ肉」表記）
    rows=[('豚バラ肉','450g'),('大根','正味400g'),('青ネギの小口切り','お好みで'),('粗びき黒こしょう（ブラックペッパー）','好きなだけ'),
          ('A 水','300cc'),('A 白だし','大さじ5'),('A みりん','50cc'),('A 鶏がらスープの素','小さじ1/2')]
    assert len(rows)==8
    prev=''
    for a,b in rows:
        if a[:2] in ('A ','B ','C ') and (a[0]!=prev): y+=8
        prev=a[0] if a[:2] in ('A ','B ','C ') else ''
        if a[:2] in ('A ','B ','C '):
            d.rounded_rectangle((76,y+6,114,y+44),radius=8,fill=ACC); d.text((95-d.textlength(a[0],font=fg)/2,y+5),a[0],font=fg,fill=(255,255,255)); a=a[2:]; x0=128
        else: x0=80
        d.text((x0,y),a,font=fn,fill=TXT); d.text((1000-d.textlength(b,font=fr_),y),b,font=fr_,fill=TXT)
        assert x0+d.textlength(a,font=fn)+24<1000-d.textlength(b,font=fr_), a
        d.line((80,y+64,1000,y+64),fill=(232,226,218),width=2); y+=100
    assert y<1160, y
    t='余った大根で作る日のために、保存しておいてね'; fs=ImageFont.truetype(FB,36,index=0)
    assert d.textlength(t,font=fs)<960
    d.text(((1080-d.textlength(t,font=fs))/2,y+20),t,font=fs,fill=ACC)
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
    img,a,b,z0,z1,c0,c1,xf=S[k]; fr=kb(img,(T-a)/(b-a),z0,z1,c0,c1)
    if k>0 and T-a<xf:
        p=S[k-1]; pf=kb(p[0],(T-p[1])/(p[2]-p[1]),*p[3:7]); fr=Image.blend(pf,fr,(T-a)/xf)
    if T<2.0: fr=badge(fr)
    can=Image.new('RGB',(1080,1920),BG); can.paste(hdr(T),(0,0)); can.paste(fr,(0,PY)); prevframe=can
    can.save(f'{OUT}/{f:05d}.jpg',quality=90)
print(N/FPS)
