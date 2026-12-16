#!/bin/bash
# Rebuilds each run.mp4 if missing, then its final-loom.mp4; three names at a time.
cd ~/bysicle-demos/replies
V=~/voice-weight-lab/outputs/bicycle-replies-v2-2026-12-08; PY=~/.pyenv/versions/3.10.13/bin/python3
one() { k=$1; [ -s runs-v3/$k/run.mp4 ] || $PY -I unmix.py runs-v3/$k v3/$k/final.mp4 $V >/dev/null 2>&1; ./loom_all.sh $k 2>&1 | grep -E " ok |missing|failed|no opener"; }
export -f one; export V PY
ls v3 | grep ^reply- | while read k; do [ -s v3/$k/final-loom.mp4 ] || echo $k; done | xargs -P 2 -I{} bash -c 'one {}'
