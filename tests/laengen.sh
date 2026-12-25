#!/bin/bash
cd "$HOME/rag"; export HF_HUB_OFFLINE=1; rm -f v2/laengen/*.lock v2/laengen/fertig
w() { until grep -qs FERTIG v2/kleintest/$1.log; do sleep 2; done; venv/bin/python -I v2/laengen_vek.py $2 > v2/laengen/vek_$1.log 2>&1; }
w bge cuda:1 & w ohne cuda:0 & wait
until [ -f v2/laengen/belege.json ]; do sleep 2; done
venv/bin/python v2/laengen_aus.py > v2/laengen/ergebnis.txt 2>&1; date > v2/laengen/fertig
