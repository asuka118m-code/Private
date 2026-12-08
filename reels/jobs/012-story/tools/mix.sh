#!/bin/bash
# 012 音：voice.mp3 ＋ bgm.mp3（0.45・声で下げる）＋テロップが変わるたびのポン＋アプリのタップ音 → final.mp4
# 使い方: mix.sh <silent.mp4> <効果音フォルダ(pop.wav/tap.wav)> <出力>
set -e
V=$1; H=$2; O=$3; J=$(cd "$(dirname "$0")/.." && pwd)
L=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V")
pops="2780 3710 8310 10190 12290 14650 17090 18970 23350 27270"   # 2〜11行目の頭（03-voice-timing.md）
taps="15770 16540 17230 19210 23530"                                # 録画のタップ（スクショ・テキスト・戻る・しょうが焼き×2）
ins=""; fl=""; k=3
for d in $pops; do ins="$ins -i $H/pop.wav"; fl="$fl[$k]adelay=$d,volume=0.35[s$k];"; k=$((k+1)); done
for d in $taps; do ins="$ins -i $H/tap.wav"; fl="$fl[$k]adelay=$d,volume=0.4[s$k];"; k=$((k+1)); done
n=$((k-1)); mix="[v][bd]"; for j in $(seq 3 $n); do mix="$mix[s$j]"; done
ffmpeg -v error -y -i "$V" -i $J/voice.mp3 -i $J/bgm.mp3 $ins -filter_complex "\
[1:a]aresample=48000,aformat=channel_layouts=mono,apad=whole_dur=$L,asplit=2[v][vsc];\
[2:a]aresample=48000,atrim=0:$L,volume=0.45,afade=t=out:st=$(python3 -c "print(round($L-0.9,2))"):d=0.9[b];\
[b][vsc]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=350[bd];$fl\
${mix}amix=inputs=$((n)):duration=longest:normalize=0,atrim=0:$L,loudnorm=I=-16:TP=-1.5[aout]" \
-map 0:v -map "[aout]" -c:v copy -c:a aac -b:a 160k -ar 48000 -movflags +faststart "$O"
echo ok
