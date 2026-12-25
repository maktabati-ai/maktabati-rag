#!/bin/bash
cd "$HOME/rag"; export HF_HUB_OFFLINE=1; rm -f v2/kleintest/fertig
venv/bin/python -I v2/klein_vek.py mit cuda:1 > v2/kleintest/mit.log 2>&1 &
( until [ -f vergleich/fertig5 ]; do sleep 2; done; venv/bin/python -I v2/klein_vek.py ohne cuda:0 > v2/kleintest/ohne.log 2>&1 ) &
wait; date > v2/kleintest/fertig
