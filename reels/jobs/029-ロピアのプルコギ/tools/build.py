import sys, math, os
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter
# 029 ロピアのプルコギ：voice.mp3（38.52秒）の 03-voice-timing.md に合わせる。切り替えは各行の開始の0.1秒前。行の途中の切り替えは voice.mp3 の息つぎ（silencedetect -35dB）の位置
J=sys.argv[1]; OUT=sys.argv[2]; FPS=30; TOTAL=41.52   # 38.52〜41.52 は材料まとめカード（3秒）。bgm.mp3 は 41.52秒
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
CARD=38.52   # 声が終わる 38.52秒からカード
def add(n,a,b,z0=1.0,z1=1.08,c0=(0.5,0.5),c1=(0.5,0.5),xf=0.2):
    if S and S[-1][8]==n: xf=0   # 同じ写真どうしは重ねない
    S.append((L(n),a,b,z0,z1,c0,c1,xf,n))
# 写真（frames/）：p04・p05 = 完成（木目＋リネン）、p01〜p03 = IH コンロの上
F=(0.5,0.5); C=(0.5,0.55); BUL=(0.59,0.57); SIDE=(0.68,0.43); SALAD=(0.50,0.37); RICE=(0.38,0.50); SAUCE=(0.50,0.53)
add('p04',0,2.0,1.0,1.38,F,BUL,0)                      # 1 冒頭0〜2秒：完成品の動くカット（仮組み C：強い寄りの押し込み。要確認1）
add('p04',2.0,4.17,1.38,1.25,BUL,F,0)                  # 1 フック（引き戻し）
add('p05',4.17,8.27,1.0,1.08,F,F)                      # 2 飲みに行ってて凝ったものが作れない
add('p01',8.27,11.37,1.0,1.06,C,C)                     # 2 市販のプルコギで手抜きレシピ
add('p01',11.37,14.16,1.15,1.25,C,C,0)                 # 3 プルコギを炒める
add('p02',14.16,17.47,1.0,1.08,C,C)                    # 4 にんにく・オイスターソース・醤油
add('p02',17.47,19.94,1.5,1.6,SAUCE,SAUCE,0)           # 5 量は気持ち♡（にんにくとソースに寄る）
add('p03',19.94,21.49,1.0,1.06,C,C)                    # 6 炒め合わせたら完成
add('p05',21.49,24.36,1.0,1.08,F,F)                    # 7 海苔ご飯とワンプレート
add('p04',24.36,26.85,1.5,1.6,SIDE,SIDE)               # 8 さつま揚げの甘辛煮・豆腐チヂミ
add('p04',26.85,28.67,1.5,1.6,SIDE,SALAD,0)            # 8 サラダ・ヒラマサの炙り醤油
add('p04',28.67,31.20,1.6,1.5,BUL,BUL,0)               # 9 さらに美味しく（プルコギに寄る）
add('p04',31.20,33.48,1.5,1.5,BUL,RICE,0)              # 9 ご飯が進む（ご飯へ）
add('p05',33.48,CARD,1.0,1.1,F,F)                      # 10 締め
TEL=[(0.00,'ロピアのプルコギに／3つ足すだけ'),(4.17,'飲みに行ってて／凝ったものが作れない'),(8.27,'市販のプルコギで／手抜きレシピ'),
     (11.37,'プルコギを炒める'),(14.16,'にんにく・オイスターソース／醤油'),(16.97,'これだけ'),(17.47,'量は気持ち♡'),
     (19.94,'炒め合わせたら完成'),(21.49,'海苔ご飯とワンプレート'),(24.36,'さつま揚げの甘辛煮・／豆腐チヂミ'),(26.85,'サラダ・／ヒラマサの炙り醤油'),
     (28.67,'さらに美味しく'),(31.20,'ご飯が進む'),(33.48,'凝ったものが作れない日は'),(36.07,'プルコギに3つ足すだけ')]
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
    bg=kb(L('p04'),0.5,1.0,1.0,F,F).resize((1080,1440)); bg=bg.filter(ImageFilter.GaussianBlur(28))
    can=Image.new('RGB',(1080,1920)); can.paste(bg.resize((1440,1920)).crop((180,0,1260,1920)),(0,0))
    can=Image.blend(can,Image.new('RGB',can.size,(255,255,255)),0.15)
    d=ImageDraw.Draw(can); d.rounded_rectangle((40,300,1040,1060),radius=40,fill=(255,255,255))   # 029: 4点
    ft=ImageFont.truetype(FB,50,index=0); fr_=ImageFont.truetype(FB,40,index=0)
    FR='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'; fn=ImageFont.truetype(FR,40,index=0)
    y=340; t='ロピアのプルコギ手抜きアレンジの材料'; assert d.textlength(t,font=ft)<960; d.text(((1080-d.textlength(t,font=ft))/2,y),t,font=ft,fill=TXT); y+=90   # 人数は書かない（量は不明）
    d.rectangle((500,y,579,y+6),fill=ACC); y+=40
    # 材料4点（02-script.md の材料まとめカードどおり。プルコギの量は空欄、調味料は気持ち♡）
    rows=[('ロピアのプルコギ',''),('にんにく','気持ち♡'),('オイスターソース','気持ち♡'),('醤油','気持ち♡')]
    for a,b in rows:
        x0=80
        d.text((x0,y),a,font=fn,fill=TXT); d.text((1000-d.textlength(b,font=fr_),y),b,font=fr_,fill=ACC)
        d.line((80,y+68,1000,y+68),fill=(232,226,218),width=2); y+=96
    assert y<960, y
    t='凝ったものが作れない日のために、保存しておいてね'; fs=ImageFont.truetype(FB,36,index=0)
    assert d.textlength(t,font=fs)<960
    d.text(((1080-d.textlength(t,font=fs))/2,y+30),t,font=fs,fill=ACC)
    fs=ImageFont.truetype(FB,42,index=0)
    t='材料はキャプションにも書いてるよ'; w=d.textlength(t,font=fs)
    d.rounded_rectangle(((1080-w)/2-30,1100,(1080+w)/2+30,1182),radius=41,fill=(255,255,255)); d.text(((1080-w)/2,1113),t,font=fs,fill=TXT)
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
