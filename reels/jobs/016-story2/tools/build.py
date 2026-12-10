#!/usr/bin/env python3
# 016 組み立て（台本第4版）：イラスト・アプリ録画をつなぎ、テロップを載せる → silent.mp4（012 の build.py と同じ系統）
# 使い方: build.py <作業フォルダ> <timing.json>
#   作業フォルダ: ill/(a-onigiri,b-phone,c-tamago,e-steam).jpg, vid/list.txt, frame/(base,top).png
import json, subprocess, sys, os
W, TJ = sys.argv[1], sys.argv[2]
tm = json.load(open(TJ)); S = tm['starts']; L = tm['total']
F = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def run(a): subprocess.run(a, check=True)
os.makedirs(f'{W}/seg', exist_ok=True)
FPS = 30
def still(name, img, d, z0, z1, fx=0.5, fy=0.5):
    """イラスト1枚をゆっくり寄せる（1080x1440を y=480 に置く）"""
    n = max(1, round(d * FPS))
    zp = (f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='(iw-iw/zoom)*{fx}':y='(ih-ih/zoom)*{fy}':d={n}:s=1080x1440:fps={FPS}")
    run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', img, '-f', 'lavfi', '-i', f'color=c=0xFFF1E6:s=1080x1920:r={FPS}',
         '-filter_complex', f"[0:v]scale=2160:2880,{zp}[p];[1:v][p]overlay=0:480,trim=duration={d},setpts=PTS-STARTPTS,format=yuv420p",
         '-t', str(d), '-r', str(FPS), '-c:v', 'libx264', '-crf', '18', f'{W}/seg/{name}.mp4'])
def app(name, d, req0, req1):
    """アプリ録画をスマホ枠に入れる。リクエストの区間（req0〜req1、区間の頭からの秒）は画面を薄くして「準備中」を重ねる"""
    dim = (f"drawbox=x=222:y=498:w=636:h=1376:color=0xFFF6EE@0.72:t=fill:enable='between(t,{req0},{req1})',"
           f"drawtext=fontfile={F}:text='準備中':fontsize=110:fontcolor=0xFFFFFF:box=1:boxcolor=0x9A8A7A:boxborderw=30:x=(w-text_w)/2:y=1080:enable='between(t,{req0},{req1})'")
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{W}/vid/list.txt', '-loop', '1', '-i', f'{W}/frame/base.png', '-loop', '1', '-i', f'{W}/frame/top.png',
         '-filter_complex', f"[0:v]fps={FPS},scale=636:1376:flags=lanczos,tpad=stop_mode=clone:stop_duration=3[a];[1:v][a]overlay=222:498:shortest=1[b];[b][2:v]overlay=0:0:shortest=1,trim=duration={d},setpts=PTS-STARTPTS,{dim},format=yuv420p",
         '-t', str(d), '-r', str(FPS), '-c:v', 'libx264', '-crf', '18', f'{W}/seg/{name}.mp4'])
segs = []
d = lambda a, b: round(b - a, 3)
still('s1', f'{W}/ill/a-onigiri.jpg', d(0, S[1]), 1.0, 1.12, 0.4, 0.75); segs.append('s1')        # 1 フック：おにぎりを包む
still('s2', f'{W}/ill/a-onigiri.jpg', d(S[1], S[2]), 1.4, 1.5, 0.2, 0.82); segs.append('s2')       # 2 うちもそう（おにぎりに寄る）
still('s3', f'{W}/ill/b-phone.jpg', d(S[2], S[3]), 1.05, 1.4, 0.3, 0.62); segs.append('s3')        # 3 毎日は言わない（スマホへ寄る）
app('s4', d(S[3], S[7]), d(S[3], S[4]), d(S[3], S[5])); segs.append('s4')                          # 4-7 アプリ（感想・準備中・味のメモ）
still('s8', f'{W}/ill/c-tamago.jpg', d(S[7], S[10]), 1.0, 1.12, 0.35, 0.75); segs.append('s8')     # 8-10 卵焼きの派閥・姉と私
still('s9', f'{W}/ill/c-tamago.jpg', d(S[10], S[11]), 1.4, 1.55, 0.12, 0.8); segs.append('s9')    # 11 お母さんの味はどっちも・学生の頃の賭け（卵焼きに寄る）
still('s10', f'{W}/ill/e-steam.jpg', d(S[11], L), 1.0, 1.1, 0.35, 0.8); segs.append('s10')         # 12-14 今は私の味・湯気
with open(f'{W}/seg/list.txt', 'w') as f:
    for s in segs: f.write(f"file '{s}.mp4'\n")
run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{W}/seg/list.txt', '-c', 'copy', f'{W}/seg/joined.mp4'])
s7, s11, s13 = tm['split7'], tm['split11'], tm['split13']
TEL = [(0, S[1], 'おにぎりの感想\n美味しい時だけ？'), (S[1], S[2], 'うちもそう'), (S[2], S[3], '毎日は言わない\n味が薄いは言いにくい？'),
       (S[3], S[4], '感想を送ってもらえる\nアプリに'), (S[4], S[5], 'リクエストは準備中'), (S[5], S[6], '味のメモも残してる'),
       (S[6], s7, '少ししょっぱかった'), (s7, S[7], '醤油入れすぎた'),
       (S[7], S[8], '卵焼きには\n派閥がある'), (S[8], S[9], 'うちも\n姉と私で2派'), (S[9], S[10], '姉は激甘派\n私は甘しょっぱい派'),
       (S[10], s11, '私にとってお母さんの味は\n激甘も甘しょっぱいもどっちも'), (s11, S[11], '学生の頃のお弁当は\n毎日ドキドキの賭け'),
       (S[11], S[12], '今は甘しょっぱいが\n私の味'),
       (S[12], s13, 'ガサツな私でも\n続けられるアプリ'), (s13, L, 'あじめも')]
os.makedirs(f'{W}/tl', exist_ok=True); filt = []
for i, (a0, a1, t) in enumerate(TEL):
    lines = t.split('\n'); fs = 84 if i == 0 else 76; lh = fs + 26
    y0 = 250 - lh * len(lines) // 2 - (40 if i == 3 else 0)
    for k, ln in enumerate(lines):  # 1行ずつ中央に
        fn = f'{W}/tl/{i}_{k}.txt'; open(fn, 'w').write(ln)
        filt.append(f"drawtext=fontfile={F}:textfile={fn}:fontsize={fs}:fontcolor=0x3A2A20:x=(w-text_w)/2:y={y0 + k * lh}:enable='between(t,{a0},{a1})'")
# 4行目の後半（招待制）、最後のシリーズ名と「公開準備中」
filt.append(f"drawtext=fontfile={F}:text='※いまは招待した人だけ':fontsize=44:fontcolor=0x8A7A6A:x=(w-text_w)/2:y=355:enable='between(t,{tm['split4']},{S[4]})'")
filt.append(f"drawtext=fontfile={F}:text='あじめも開発日誌 #2':fontsize=44:fontcolor=0x8A7A6A:x=(w-text_w)/2:y=110:enable='between(t,{s13},{L})'")
filt.append(f"drawtext=fontfile={F}:text='公開準備中':fontsize=52:fontcolor=0xFFFFFF:box=1:boxcolor=0xE8743B:boxborderw=18:x=(w-text_w)/2:y=1780:enable='between(t,{S[13]},{L})'")
run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/seg/joined.mp4', '-vf', ','.join(filt), '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-t', str(L), '-movflags', '+faststart', f'{W}/silent.mp4'])
print('ok', L)
