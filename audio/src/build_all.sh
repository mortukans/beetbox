#!/bin/sh
# Rebuilds everything from source: about 5 minutes on one core. Needs gcc, ffmpeg, python3 with numpy, scipy (and matplotlib for pictures).
set -e; cd "$(dirname "$0")"
python3 selftest.py; python3 clash.py; python3 render.py; python3 extras.py; python3 demo.py; python3 measure.py 600 > ../build/final.txt; python3 export.py; python3 verify.py; python3 report.py
for g in morning night greenhouse; do python3 pictures.py $g; done
