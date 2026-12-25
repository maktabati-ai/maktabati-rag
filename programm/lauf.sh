#!/bin/bash
# Grosser Lauf: ZIEL [Zahl Probebuecher]. Nach jeder Unterbrechung einfach wieder starten.
set -e; export HF_HUB_OFFLINE=1; Z="$1"; P=~/rag/venv/bin/python; cd ~/rag/v2; mkdir -p "$Z"
[ -f "$Z/fertig.json" ] && { echo schon fertig; exit 0; }
[ -f "$Z/text_fertig.json" ] || $P lauf_zerlegen.py "$@" >> "$Z/zerlegen.log" 2>&1
$P lauf_rechnen.py "$Z" cuda:0 >> "$Z/karte0.log" 2>&1 & a=$!
$P lauf_rechnen.py "$Z" cuda:1 >> "$Z/karte1.log" 2>&1 & b=$!
r=0; wait $a || r=1; wait $b || r=1; [ $r = 0 ] || exit 1
$P lauf_pruefen.py "$Z" >> "$Z/pruefen.log" 2>&1
