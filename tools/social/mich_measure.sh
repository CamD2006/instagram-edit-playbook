#!/bin/zsh
# mich_measure.sh <clip id>... : measure every frame of social clips where Michael scores > 0.6 with a face of
# 100 px or more (pick them from index.json michael_andre.ranges), with clean_measure.py in the MediaPipe venv.
# Then run mich_runs.py and mich_sheets.py, and check every frame of every run by eye.
HERE=${0:A:h}
SOCIAL_DIR=${SOCIAL_DIR:-~/UFCR_STOCK/ufcr_social}
PY=${MP_PY:-~/UFCR_ANDRE_SWAP/.venv_mp/bin/python}
mkdir -p $SOCIAL_DIR/michael_clean
for id in "$@"; do
  out=$SOCIAL_DIR/michael_clean/soc_$id.npz
  [ -s $out ] && continue
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $SOCIAL_DIR/$id.mp4)
  nice -n 10 $PY $HERE/../michael/clean_measure.py $SOCIAL_DIR/$id.mp4 0 $dur $out >> $SOCIAL_DIR/michael_clean/measure.log 2>&1
done
