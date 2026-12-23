#!/bin/bash
cd "$(dirname "$0")"; while pgrep -f "queue.sh" >/dev/null; do sleep 4; done
rm -f ../assets/characters/night/night_pea.json; python3 produce.py night pea 18
python3 produce.py eyes night/pea night/corn night/chili greenhouse/beet greenhouse/pea greenhouse/corn greenhouse/chili; echo ALLDONE2
