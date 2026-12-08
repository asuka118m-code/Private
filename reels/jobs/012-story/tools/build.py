#!/usr/bin/env python3
# 012 組み立て：イラスト・カレンダー・アプリ録画をつなぎ、テロップを載せる → silent.mp4
# 使い方: build.py <作業フォルダ> <timing.json（各行の開始秒と全長）>
#   作業フォルダ: ill/(a-pile,b-pause,d-turn,e-steam).png, cal/c*.jpg, vid/list.txt, frame/(base,top).png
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
def cal(name, d):
    run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{W}/cal/c%04d.jpg', '-f', 'lavfi', '-i', f'color=c=0xFFF1E6:s=1080x1920:r={FPS}',
         '-filter_complex', f"[0:v]tpad=stop_mode=clone:stop_duration=5[c];[1:v][c]overlay=0:480,trim=duration={d},setpts=PTS-STARTPTS,format=yuv420p",
         '-t', str(d), '-r', str(FPS), '-c:v', 'libx264', '-crf', '18', f'{W}/seg/{name}.mp4'])
def app(name, d):
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{W}/vid/list.txt', '-loop', '1', '-i', f'{W}/frame/base.png', '-loop', '1', '-i', f'{W}/frame/top.png',
         '-filter_complex', f"[0:v]fps={FPS},scale=636:1376:flags=lanczos,tpad=stop_mode=clone:stop_duration=3[a];[1:v][a]overlay=222:498:shortest=1[b];[b][2:v]overlay=0:0:shortest=1,trim=duration={d},setpts=PTS-STARTPTS,format=yuv420p",
         '-t', str(d), '-r', str(FPS), '-c:v', 'libx264', '-crf', '18', f'{W}/seg/{name}.mp4'])
# 行の開始秒 S[0..10]
segs = []
d = lambda a, b: round(b - a, 3)
still('s1', f'{W}/ill/a-pile.png', d(0, S[1]), 1.0, 1.12, 0.6, 0.7); segs.append('s1')        # 1 フック：カードの山
still('s2', f'{W}/ill/a-pile.png', d(S[1], S[2]), 1.25, 1.32, 0.45, 0.75); segs.append('s2')   # 2 私はゼロ（山に寄る）
still('s3', f'{W}/ill/b-pause.png', d(S[2], S[3]), 1.05, 1.45, 0.3, 0.62); segs.append('s3')   # 3 止めるのが面倒（スマホへ寄る）
cal('s4', d(S[3], S[5])); segs.append('s4')                                                    # 4-5 2週間で忘れる
still('s6', f'{W}/ill/d-turn.png', d(S[5], S[6]), 1.0, 1.1, 0.4, 0.8); segs.append('s6')       # 6 じゃあ自分で作れば
app('s7', d(S[6], S[10])); segs.append('s7')                                                   # 7-10 アプリの実画面
still('s11', f'{W}/ill/e-steam.png', d(S[10], L), 1.0, 1.08, 0.35, 0.8); segs.append('s11')    # 11 湯気
with open(f'{W}/seg/list.txt', 'w') as f:
    for s in segs: f.write(f"file '{s}.mp4'\n")
run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{W}/seg/list.txt', '-c', 'copy', f'{W}/seg/joined.mp4'])
TEL = ['保存したレシピ\nまだ1回も作ってない？', '私はゼロ', '止めて見るのが面倒\nキャプションはコピー不可',
       '作っても\n2週間で忘れる', 'レパートリーが\n永遠に増えない', 'じゃあ\n自分で作ればいいじゃん', 'URLもスクショも\nすぐ保存',
       '作った料理も\nレシピになる', '作ってあげた人から\n感想やリクエストが届く', 'お母さんの味は\n自分で作っていくもの', 'ガサツな私でも続く\nあじめも']
os.makedirs(f'{W}/tl', exist_ok=True); filt = []
ends = S[1:] + [L]
for i, t in enumerate(TEL):
    lines = t.split('\n'); fs = 84 if i == 0 else 76; lh = fs + 26
    y0 = 250 - lh * len(lines) // 2 - (40 if i == 8 else 0)
    for k, ln in enumerate(lines):  # 1行ずつ中央に
        fn = f'{W}/tl/{i}_{k}.txt'; open(fn, 'w').write(ln)
        filt.append(f"drawtext=fontfile={F}:textfile={fn}:fontsize={fs}:fontcolor=0x3A2A20:x=(w-text_w)/2:y={y0 + k * lh}:enable='between(t,{S[i]},{ends[i]})'")
# 9行目の注記（招待制）、11行目の「公開準備中」
filt.append(f"drawtext=fontfile={F}:text='※いまは招待した人だけ':fontsize=40:fontcolor=0x8A7A6A:x=(w-text_w)/2:y=355:enable='between(t,{S[8]},{S[9]})'")
filt.append(f"drawtext=fontfile={F}:text='公開準備中':fontsize=52:fontcolor=0xFFFFFF:box=1:boxcolor=0xE8743B:boxborderw=18:x=(w-text_w)/2:y=1780:enable='between(t,{S[10]},{L})'")
run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/seg/joined.mp4', '-vf', ','.join(filt), '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-t', str(L), '-movflags', '+faststart', f'{W}/silent.mp4'])
print('ok', L)
