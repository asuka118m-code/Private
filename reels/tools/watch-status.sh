#!/bin/bash
# 使い方: bash reels/tools/watch-status.sh <status.md のパス> [最大分数=110]
# 1分ごとに GitHub を見て、status.md の1行目が変わったら終了する（Claude がすぐ次の作業に入るため）
F="$1"; MAX="${2:-110}"
cd "$(dirname "$0")/../.." || exit 1
BR=$(git rev-parse --abbrev-ref HEAD)
START=$(git show "origin/$BR:$F" 2>/dev/null | head -1)
for i in $(seq 1 "$MAX"); do
  sleep 60
  git fetch -q origin "$BR" 2>/dev/null
  NOW=$(git show "origin/$BR:$F" 2>/dev/null | head -1)
  if [ "$NOW" != "$START" ]; then echo "CHANGED: $F : $START -> $NOW"; exit 0; fi
done
echo "TIMEOUT: $F は $MAX 分変わらなかった（$START）"
