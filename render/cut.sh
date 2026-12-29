#!/bin/bash
# 1) frames -> smooth 30 fps shots (10 source frames a second = gentle slow motion)
cd "$(dirname "$0")/out"; mkdir -p cut
I="minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"
G="eq=contrast=1.04:saturation=1.07,colorbalance=rm=.012:bm=-.012"
for s in "$@"; do R=10; [ $s = end ] && R=7.5
  ffmpeg -v error -y -framerate $R -i film1/${s}_%03d.png -vf "$I,$G,format=yuv444p" -c:v libx264 -qp 8 -preset veryfast cut/$s.mp4
done
