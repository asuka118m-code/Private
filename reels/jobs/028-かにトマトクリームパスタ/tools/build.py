import sys, math, os
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter
# 028 蟹のトマトクリームパスタ：voice.mp3（61.17秒）の 03-voice-timing.md に合わせる。切り替えは各行の開始の0.1秒前。行の途中の切り替えは voice.mp3 の息つぎ（silencedetect -35dB）の位置
J=sys.argv[1]; OUT=sys.argv[2]; FPS=30; TOTAL=64.17   # 61.17〜64.17 は材料まとめカード（3秒）。bgm.mp3 は 64.17秒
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
CARD=61.17   # 声が終わる 61.17秒からカード
def add(n,a,b,z0=1.0,z1=1.08,c0=(0.5,0.5),c1=(0.5,0.5),xf=0.2):
    if S and S[-1][8]==n: xf=0   # 同じ写真どうしは重ねない（ずれた二重写りになるので切り替え）
    S.append((L(n),a,b,z0,z1,c0,c1,xf,n))
# 写真（frames/）：p12 = 完成（木目＋リネン）、p01・p02 = 木のまな板、p03〜p11 = IH コンロの上、p13・p14 = 食卓全体（元写真のまま。w は全体が見えるよう上下をぼかしで埋めたもの）
F=(0.5,0.5); CRAB=(0.40,0.47); C=(0.5,0.52)
add('p12',0,3.60,1.0,1.08,F,F,0)                       # 1 フック
add('p13w',3.60,5.25,1.0,1.05,F,F)                     # 2 クリスマスパーティー本番（食卓全体）
add('p13',5.25,7.93,1.0,1.12,(0.5,0.6),(0.5,0.6),0.15) # 2 平日だったから土曜に
add('p14',7.93,10.70,1.5,1.6,(0.47,0.76),(0.17,0.62))  # 3 鹿のロースト→ヒラマサの炙りカルパッチョ
add('p14w',10.70,12.52,1.0,1.05,F,F,0.15)              # 3 副菜も頑張った
add('p01',12.52,13.85,1.0,1.06,C,C)                    # 4 にんにく1かけ
add('p02',13.85,14.58,1.0,1.05,C,C,0.12)               # 4 みじん切り
add('p03',14.58,17.35,1.0,1.08,C,C)                    # 5 オリーブオイルと弱火
add('p04',17.35,18.40,1.0,1.05,C,C,0.15)               # 5 香りが出たら（ふつふつ）
add('p05',18.40,22.20,1.0,1.10,C,C,0.15)               # 5 トマト缶・砂糖・塩・コンソメ
add('p05',22.20,25.15,1.2,1.3,C,C,0)                   # 5 中火／6 混ぜながら10分煮込む
add('p09',25.15,26.02,1.0,1.04,C,C,0.15)               # 6 その間にパスタを茹でる（湯）
add('p10',26.02,27.40,1.0,1.06,C,C,0.12)               # 6 パスタ投入
add('p06',27.40,33.90,1.0,1.12,C,C)                    # 7 品切れ→牛乳とクリームチーズで代用（クリーム投入後）
add('p06',33.90,36.85,1.2,1.3,C,C,0)                   # 7 それっぽく／8 順番を間違えた
add('p06',36.85,37.95,1.35,1.45,C,C,0)                 # 8 クリームが先
add('p07',37.95,40.06,1.0,1.08,C,C,0.15)               # 8 カニ缶は汁ごと（あとから）
add('p08',40.06,42.95,1.0,1.08,C,C)                    # 9 粉チーズ・味見（ソース完成）
add('p11',42.95,44.63,1.0,1.06,C,C,0.15)               # 9 黒胡椒とパスタを混ぜる
add('p12',44.63,46.49,1.0,1.08,F,F)                    # 10 盛り付けてパセリで完成
add('p12',46.49,49.55,1.5,1.6,CRAB,CRAB,0)             # 11 カニの風味（蟹の身に寄る）
add('p13w',49.55,53.08,1.0,1.05,F,F)                   # 12 他のおかずもあるのに2人前
add('p12',53.08,55.80,1.15,1.0,F,F)                    # 12 ボリューミーすぎて腹パン（引き）
add('p12',55.80,CARD,1.0,1.1,F,F,0)                    # 13 締め
TEL=[(0.00,'生クリームの代わりに牛乳で／蟹のトマトクリームパスタ'),(3.60,'クリスマスパーティー本番'),(5.25,'平日だったから土曜に'),
     (7.93,'鹿のロースト／ヒラマサの炙りカルパッチョ'),(10.70,'副菜も頑張った'),(12.52,'にんにくはみじん切り'),
     (14.58,'オリーブオイルと弱火'),(17.35,'香りが出たら'),(18.40,'トマト缶・砂糖・塩／コンソメ'),(22.20,'中火'),
     (23.18,'混ぜながら10分煮込む'),(25.15,'その間にパスタを茹でる'),(27.40,'生クリームはどこも品切れ'),(29.40,'牛乳と／クリームチーズで代用'),
     (33.90,'それっぽくした'),(34.75,'順番を間違えた'),(36.85,'クリームが先'),(37.95,'カニ缶はあとから／汁ごと'),
     (40.06,'粉チーズを入れて味見'),(42.95,'黒胡椒とパスタを混ぜる'),(44.63,'盛り付けて／パセリで完成'),(46.49,'カニの風味で／めっちゃ美味しかった'),
     (49.55,'他のおかずもあるのに／2人前'),(53.08,'ボリューミーすぎて腹パン'),(55.80,'生クリームがない日は'),(58.30,'蟹のトマトクリームパスタ／にしてみてね')]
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
    d=ImageDraw.Draw(can); d.rounded_rectangle((40,90,1040,1262),radius=40,fill=(255,255,255))   # 028: 13点
    ft=ImageFont.truetype(FB,50,index=0); fsub=ImageFont.truetype(FB,36,index=0); fr_=ImageFont.truetype(FB,36,index=0)
    FR='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'; fn=ImageFont.truetype(FR,36,index=0); fg=ImageFont.truetype(FB,30,index=0)
    y=118; t='蟹のトマトクリームパスタの材料'; assert d.textlength(t,font=ft)<960; d.text(((1080-d.textlength(t,font=ft))/2,y),t,font=ft,fill=TXT); y+=82
    t='2人分'; d.text(((1080-d.textlength(t,font=fsub))/2,y),t,font=fsub,fill=ACC); y+=56
    d.rectangle((500,y,579,y+6),fill=ACC); y+=24
    # 材料13点（02-script.md の材料まとめカードどおり）
    rows=[('スパゲッティ','200g'),('にんにく','1かけ'),('オリーブオイル','大さじ1'),('カットトマト缶','1缶（400g）'),
          ('砂糖','小さじ1'),('塩','ふたつまみ'),('コンソメキューブ','1個'),('カニ缶','1缶（100g・汁ごと）'),
          ('牛乳','100ml'),('クリームチーズ','30gぐらい'),('粉チーズ','大さじ2'),('黒胡椒','お好み'),('乾燥パセリ','お好み')]
    assert len(rows)==13
    fno=ImageFont.truetype(FB,28,index=0)
    for a,b in rows:
        x0=80
        d.text((x0,y),a,font=fn,fill=TXT); d.text((1000-d.textlength(b,font=fr_),y),b,font=fr_,fill=TXT)
        assert x0+d.textlength(a,font=fn)+24<1000-d.textlength(b,font=fr_), a
        if a=='クリームチーズ':   # 牛乳100ml＋クリームチーズ30gぐらいで生クリーム100ccの代わり
            t='牛乳＋クリームチーズで生クリーム100ccの代わり'; d.text((1000-d.textlength(t,font=fno),y+50),t,font=fno,fill=ACC); y+=40
        d.line((80,y+56,1000,y+56),fill=(232,226,218),width=2); y+=64
    assert y<1180, y
    t='生クリームが売り切れの日のために、保存しておいてね'; fs=ImageFont.truetype(FB,36,index=0)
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
