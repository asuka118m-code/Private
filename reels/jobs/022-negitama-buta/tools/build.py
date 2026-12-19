import sys, math, os
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter
# 022 ネギ玉豚：voice.mp3（48.46秒）の 03-voice-timing.md に合わせる。切り替えは各行の開始の0.1秒前（行の途中は無音の位置）
J=sys.argv[1]; OUT=sys.argv[2]; FPS=30; TOTAL=51.5   # 48.5〜51.5 は材料まとめカード（3秒）。bgm.mp3 は 51.46秒
OW,OH=1080,1440; PY=440; BG=(245,241,235); ACC=(231,115,59); TXT=(52,38,30)
FB='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
font=ImageFont.truetype(FB,70,index=0); fsm=ImageFont.truetype(FB,58,index=0)
# 生成カットがまだ無いときの仮（下書き専用。owner-final ではすべて実物に差し替わっていること）
FALLBACK={'g_egg':'gen/g_tare.png','g_oil':'frames/p10.jpg','g_eggbowl':'frames/p05.jpg','f11':'photos/11.jpg'}
MISSING=[]
def L(n):
    for p in (f'{J}/frames/{n}.jpg',f'{J}/gen/{n}.png',f'{J}/gen/{n}.jpg'):
        if os.path.exists(p): return ImageOps.exif_transpose(Image.open(p)).convert('RGB')
    MISSING.append(n); return ImageOps.exif_transpose(Image.open(f'{J}/{FALLBACK[n]}')).convert('RGB')
def kb(img,t,z0,z1,c0=(0.5,0.5),c1=(0.5,0.5)):
    e=0.5-0.5*math.cos(math.pi*min(max(t,0),1)); z=z0+(z1-z0)*e
    cx=c0[0]+(c1[0]-c0[0])*e; cy=c0[1]+(c1[1]-c0[1])*e
    W,H=img.size; bh=min(H,W*4/3); bw=bh*3/4; w,h=bw/z,bh/z
    l=min(max(cx*W-w/2,0),W-w); u=min(max(cy*H-h/2,0),H-h)
    return img.crop((l,u,l+w,u+h)).resize((OW,OH),Image.BILINEAR)
S=[]
CARD=48.5   # 声が終わる 48.46秒のすぐ後からカード
def add(n,a,b,z0=1.0,z1=1.08,c0=(0.5,0.5),c1=(0.5,0.5),xf=0.2): S.append((L(n),a,b,z0,z1,c0,c1,xf))
D=(0.42,0.58)   # 完成写真（gen/f11.png）のネギ玉豚
add('f11',0,3.79,1.25,1.35,D,D,0)                  # 1 完成＋フック
add('f11',3.79,6.90,1.0,1.1)                       # 2 インスタで見て
add('p01',6.90,8.42,1.0,1.06)                      # 3 長ねぎ1本
add('p02',8.42,9.31,1.0,1.05)                      # 3 縦半分
add('p03',9.31,10.19,1.0,1.06)                     # 3 斜め切り
add('p04',10.19,12.73,1.0,1.08)                    # 4 豚肉＋片栗粉
add('p05',12.73,14.05,1.0,1.06)                    # 4 まぶした
add('g_eggbowl',14.05,15.63,1.0,1.06)              # 5 卵1個を溶く
add('p06',15.63,18.81,1.0,1.06)                    # 6 醤油
add('p07',18.81,20.68,1.0,1.06)                    # 6 酒・みりん
add('p08',20.68,22.42,1.0,1.06)                    # 6 砂糖
add('p09',22.42,24.84,1.0,1.06)                    # 6 オイスターソース
add('p10',24.84,27.56,1.0,1.08)                    # 7 濃いめのタレ
add('g_oil',27.56,32.02,1.0,1.08)                  # 8 油を熱したフライパン（にんにくは描かない）
add('g_negi',32.02,35.82,1.15,1.0)                 # 9 豚を炒めてネギ
add('g_tare',35.82,36.78,1.0,1.05)                 # 10 タレを絡めて
add('g_egg',36.78,39.60,1.0,1.06)                  # 10 溶き卵＋蓋 → 11 卵に火が通ったら
add('f11',39.60,40.25,1.15,1.2,D,D)                # 11 完成
add('f11',40.25,41.54,1.2,1.35,D,D,xf=0)           # 12 七味はお好みで
add('g_tare',41.54,44.67,1.0,1.08)                 # 13 フライパン一つで完了
add('f11',44.67,46.53,1.0,1.1)                     # 14 めっちゃ美味しかった
add('f11',46.53,CARD,1.3,1.15,D,D)                # 15 ネギの味も
TEL=[(0.00,'フライパン1つ／ネギ玉豚'),(3.79,'インスタ見てて／美味しそうだった'),
     (6.90,'長ねぎ 1本（約100g）／縦半分→斜め切り'),(10.19,'豚肉 約230g／片栗粉をまぶす'),(14.05,'卵 1個／溶いておく'),
     (15.63,'タレ：醤油／大さじ1＋小さじ2/3〜'),(18.81,'酒・みりん／大さじ1ずつ'),(20.68,'砂糖／小さじ2〜2.5'),
     (22.42,'オイスターソース／小さじ1〜1.5'),(24.84,'ご飯に合うように／濃いめに'),(27.56,'油を熱して／にんにく 1片（5g）'),
     (32.02,'豚肉を炒めて／火が通ったらネギ'),(35.82,'タレを絡めて／溶き卵を回し入れ→蓋'),(38.52,'卵に火が通ったら／完成'),
     (40.25,'七味は／お好みで'),(41.54,'フライパン一つで／完了'),(44.67,'めっちゃ／美味しかった'),(46.53,'ネギの味も／楽しめた')]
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
# 最後の3秒：材料まとめカード（分量は 01-topic.md のレシピ原文どおり。スクショ・保存用）
def card():
    bg=kb(L('f11'),0.5,1.0,1.0).resize((1080,1440)); bg=bg.filter(ImageFilter.GaussianBlur(28))
    can=Image.new('RGB',(1080,1920)); can.paste(bg.resize((1440,1920)).crop((180,0,1260,1920)),(0,0))
    can=Image.blend(can,Image.new('RGB',can.size,(255,255,255)),0.15)
    d=ImageDraw.Draw(can); d.rounded_rectangle((60,150,1020,1500),radius=40,fill=(255,255,255))
    ft=ImageFont.truetype(FB,64,index=0); fh=ImageFont.truetype(FB,46,index=0); fr_=ImageFont.truetype(FB,48,index=0)
    FR='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'; fn=ImageFont.truetype(FR,48,index=0)
    y=185; t='ネギ玉豚の材料（2人分）'; d.text(((1080-d.textlength(t,font=ft))/2,y),t,font=ft,fill=TXT); y+=108
    d.rectangle((500,y,579,y+6),fill=ACC); y+=34
    rows=[('豚肉','約230g'),('片栗粉','豚肉にまぶす'),('長ねぎ','1本（約100g）'),('卵','1個'),('ニンニク','1片（5g）'),
          None,('醤油','大さじ1＋小さじ2/3〜'),('酒','大さじ1'),('みりん','大さじ1'),('砂糖','小さじ2〜2.5'),('オイスターソース','小さじ1〜1.5'),
          'S',('七味','お好みで')]
    for r in rows:
        if r is None or r=='S':
            y+=10; d.text((110,y),'タレ' if r is None else '仕上げ',font=fh,fill=ACC); y+=66; continue
        d.text((110,y),r[0],font=fn,fill=TXT); d.text((940-d.textlength(r[1],font=fr_),y),r[1],font=fr_,fill=TXT)
        d.line((110,y+68,940,y+68),fill=(232,226,218),width=2); y+=80
    assert y<1400, y
    t='ネギ玉豚を作る日のために、保存しておいてね'; fs=ImageFont.truetype(FB,42,index=0)
    d.text(((1080-d.textlength(t,font=fs))/2,1420),t,font=fs,fill=ACC)
    return can
CARDIMG=card()
if MISSING: print('DRAFT: 仮の画像を使用 ->',MISSING)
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
