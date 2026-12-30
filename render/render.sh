#!/bin/bash
# Renders every picture and film shot, then builds the hero film. Slow on a normal computer: leave it running.
# Needs: pip install bpy pillow numpy, and ffmpeg.
set -e
cd "$(dirname "$0")"; mkdir -p out/s out/hd out/film1 out/ff out/rr
mkdir -p tex; for t in marble beige grey galaxy steel kota terrazzo oak verde; do python3 bake.py $t; done
for x in kitchen lobby granite herring; do [ -f out/s/$x.png ] || python3 scenes.py $x 1440 1080 32 out/s/$x; done
python3 oldtiles.py   # printed tiles of about 2010, and the new slabs
python3 patterns.py   # our patterned wall tiles, and the plain beige old ones
python3 swatches.py   # material tiles on the home page, straight into public/tex
for a in old new; do [ -f out/ff/bath_$a.png ] || python3 flat.py bath $a 1440 1080 40 out/ff/bath_$a; done
for r in bath kitchen; do for a in old new; do [ -f out/rr/${r}_$a.png ] || python3 rooms.py $r $a 1200 1500 40 out/rr/${r}_$a; done; done
python3 scenes.py layers 900 820 16 out/s/lay 36
python3 hero.py --n 72 --w 1440 --h 810 --s 14 --out out/hd/f --frames 71
F="--w 1440 --h 810 --s 10 --out out/film1/"
python3 film.py trowel --n 36 --frames 0-35 $F
python3 film.py set --n 32 --frames 0-31 $F
python3 film.py level --n 24 --frames 0-23 $F
python3 hero.py --film --n 30 --frames 0-23 --w 1440 --h 810 --s 10 --out out/film1/end
./cut.sh trowel set level end
(cd out && python3 ../join.py)
echo "Film: render/out/cut/hero.mp4 and hero-m.mp4. Copy them to public/video, then run python3 tools/assets.py for the pictures."
