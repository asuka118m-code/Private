#!/bin/bash
# 009 仕上げ：録画（vid/list.txt）＋スマホ枠＋テロップ → silent.mp4、声・BGM・タップ音 → final.mp4
# 使い方: build.sh <作業フォルダ(vid/ がある所)> <スマホ枠フォルダ(base.png/top.png)> <効果音フォルダ(tap.wav/pop.wav)>
set -e
W=$1; M=$2; H=$3; J=$(cd "$(dirname "$0")/.." && pwd); F=/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf; L=28.8
cd "$W"; rm -rf tl; mkdir tl; i=0; filt=""
while IFS='|' read -r s e txt; do i=$((i+1)); printf '%b' "$txt" > tl/$i.txt
  filt="$filt,drawtext=fontfile=$F:textfile=tl/$i.txt:fontsize=72:fontcolor=0x3A2A20:line_spacing=20:x=(w-text_w)/2:y=245:enable='between(t,$s,$e)'"
done <<'EOF'
0|2.93|インスタのレシピ\nスクショで止まってない？
2.93|5.72|キャプションを\n貼るだけ
5.72|11.43|「レシピ名：」で区切れば\nまとめて入る
11.43|13.03|整えて取り込む
13.03|14.24|2件見つかった
14.24|16.79|材料も分量も\n分かれてる
16.79|17.97|まとめて登録
17.97|20.47|A・Bの印も\n色つきで残る
20.47|24.86|量らない私の\n自作アプリ あじめも
24.86|28.8|保存したレシピ\nどこに置いてる？
EOF
ffmpeg -v error -y -f concat -safe 0 -i vid/list.txt -loop 1 -i $M/base.png -loop 1 -i $M/top.png -filter_complex "[0:v]fps=30,scale=636:1376:flags=lanczos[app];[1:v][app]overlay=222:498:shortest=1[a];[a][2:v]overlay=0:0:shortest=1,format=yuv420p${filt}" -c:v libx264 -pix_fmt yuv420p -crf 18 -r 30 -t $L -movflags +faststart silent.mp4
# タップ音（録画のタップ時刻）と、2件が出たときのポン
taps="1950 3100 4300 12420 16900 17520 24880"; ins=""; fl=""; k=3
for d in $taps; do ins="$ins -i $H/tap.wav"; fl="$fl[$k]adelay=$d,volume=0.4[s$k];"; k=$((k+1)); done
ins="$ins -i $H/pop.wav"; fl="$fl[$k]adelay=13050,volume=0.5[s$k];"; n=$k
mix="[v][bd]"; for j in $(seq 3 $n); do mix="$mix[s$j]"; done
ffmpeg -v error -y -i silent.mp4 -i $J/voice.mp3 -i $J/bgm.mp3 $ins -filter_complex "\
[1:a]aresample=48000,aformat=channel_layouts=mono,apad=whole_dur=$L,asplit=2[v][vsc];\
[2:a]aresample=48000,atrim=0:$L,volume=0.45,afade=t=out:st=$(python3 -c "print(round($L-0.9,2))"):d=0.9[b];\
[b][vsc]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=350[bd];$fl\
${mix}amix=inputs=$((n)):duration=longest:normalize=0,atrim=0:$L,loudnorm=I=-16:TP=-1.5[aout]" \
-map 0:v -map "[aout]" -c:v copy -c:a aac -b:a 160k -ar 48000 -movflags +faststart final.mp4
