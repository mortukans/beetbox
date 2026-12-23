#!/bin/bash
# everything that still has to be rendered, one process at a time, resumable
cd "$(dirname "$0")"; mkdir -p /tmp/bbx/icon; A=../assets
[ -f /tmp/bbx/daisy ] || { python3 produce.py only morning onion outfit && touch /tmp/bbx/daisy; }
python3 produce.py night,greenhouse beet,pea,carrot,onion,corn,aubergine,chili,mushroom 18
for g in morning night greenhouse; do for l in hole bed front mid back sky; do f=$A/backgrounds/$g/${g}_$l.png; [ $l = hole ] && f=$A/backgrounds/$g/${g}_hole_front.png; python3 -c "from PIL import Image;Image.open('$f').load()" 2>/dev/null || python3 bg.py $g $l 2.5 16; done; done
python3 icon3d.py /tmp/bbx/icon
[ -f $A/seed_mushroom.png ] || python3 items.py sprouts,seeds,can,notes,bits 24
[ -f $A/error_garden.png ] || python3 items.py illus 28
[ -f $A/diary_unknown.png ] || python3 items.py diary 20
echo ALLDONE
