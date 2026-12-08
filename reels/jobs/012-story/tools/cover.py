#!/usr/bin/env python3
# 012 カバー（1080x1920。プロフィールで見える中央の正方形 y=420〜1500 に文字を収める）
import sys
from PIL import Image, ImageDraw, ImageFont
ill, out = sys.argv[1], sys.argv[2]
F = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
BG = (255, 241, 230); OR = (232, 116, 59); BR = (58, 42, 32)
im = Image.new('RGB', (1080, 1920), BG)
p = Image.open(ill).convert('RGB').resize((1080, 1446)); im.paste(p, (0, 474))
d = ImageDraw.Draw(im)
# 上に帯（文字を読ませる）
d.rectangle((0, 380, 1080, 1000), fill=BG)
fl = ImageFont.truetype(F, 46); fb = ImageFont.truetype(F, 92)
d.rounded_rectangle((290, 440, 790, 512), 36, fill=OR); d.text((540, 475), 'あじめも開発日誌 #1', font=fl, fill=(255, 255, 255), anchor='mm')
for k, t in enumerate(['保存したレシピ', '作ってない私が', 'アプリを作った']):
    d.text((540, 620 + k * 120), t, font=fb, fill=BR, anchor='mm')
im.save(out); print('ok')
