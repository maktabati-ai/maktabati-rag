#!/bin/bash
# Wartet auf Fragen und Modelle, rechnet die Fragen, wertet aus
cd "$HOME/rag"; export HF_HUB_OFFLINE=1; V=venv/bin/python
while systemctl --user -q is-active rag-fragen; do sleep 3; done
systemctl --user stop rag-fragen-llm
KARTEN=cuda:0 $V -I vergleich/vergleich.py gemma-2:ohne bge-m3:mit gemma-2:mit qwen3-0.6b:mit > vergleich/lauf2.log 2>&1
while systemctl --user -q is-active rag-vergleich1; do sleep 3; done
NUR_FRAGEN=1 $V -I vergleich/vergleich.py {e5-base,bge-m3,gemma-2,qwen3-0.6b,e5-large,nemotron-1b,granite-311m,arctic-l-v2}:x > vergleich/lauf3.log 2>&1
$V -I vergleich/auswerten.py > vergleich/ergebnis.txt 2>&1; date > vergleich/fertig
