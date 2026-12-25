#!/bin/bash
# 027（025・026と同じ）仕上げの音量合わせ（2回目のloudnorm）。mix.sh の出力を測った値で -16 LUFS・TP -1.5 にそろえる
# 使い方: finish.sh <mix.sh の出力> <final.mp4>
set -e
M=$(ffmpeg -hide_banner -i "$1" -af loudnorm=I=-16:TP=-1.6:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
g(){ echo "$M" | python3 -c "import sys,json;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i "$1" -c:v copy -af "loudnorm=I=-16:TP=-1.6:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000" -c:a aac -b:a 160k -movflags +faststart "$2"
