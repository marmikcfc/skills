#!/bin/bash
# Builds v3/<key>/final-loom.mp4 for each key given: the owner's Atmee bubble says the intro + line 1, then every later line.
cd ~/bysicle-demos/replies
C=me/atmee-avatars/clips; D=$C/openers; V=~/voice-weight-lab/outputs/bicycle-replies-v2-2026-12-08
PY=~/.pyenv/versions/3.10.13/bin/python3
for key in "$@"; do
  K=$D/keys/$key; rm -rf $K; mkdir -p $K
  join() { out=$1; shift; printf "file '%s'\n" "$@" > $K/list.txt
    ffmpeg -v error -y -f concat -safe 0 -i $K/list.txt -c:v libx264 -preset veryfast -crf 18 -c:a aac -ar 48000 "$out"; }
  parts=(); for p in $PWD/$D/mp4/$key-p*.mp4; do parts+=("$p"); done
  [ ${#parts[@]} -gt 0 ] || { echo "$key: no opener clips"; continue; }
  join $K/opener.mp4 "${parts[@]}"
  missing=0
  for w in $V/$key-[0-9]*.wav; do n=${w##*-}; n=${n%.wav}; [ "$n" = 1 ] && continue
    if [ -f $D/mp4/$key-l$n.mp4 ]; then ln -sf $PWD/$D/mp4/$key-l$n.mp4 $K/clip_$n.mp4
    elif [ -f $D/mp4/$key-l$n-a.mp4 ] && [ -f $D/mp4/$key-l$n-b.mp4 ]; then join $K/clip_$n.mp4 $PWD/$D/mp4/$key-l$n-a.mp4 $PWD/$D/mp4/$key-l$n-b.mp4
    else echo "$key: missing line $n"; missing=1; fi
  done
  [ $missing = 0 ] || continue
  $PY -I bubble_mix.py runs-v3/$key $K $V v3/$key/final-loom.mp4 loom $C/listen_a.mp4 $K/opener.mp4 joined \
    && echo "$key ok $(ffprobe -v error -show_entries format=duration -of csv=p=0 v3/$key/final-loom.mp4)s" || echo "$key: mix failed"
done
