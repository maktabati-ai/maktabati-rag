#!/bin/bash
# Nach dem Hauptvergleich: Fragen uebersetzen (eigenes Hilfsmodell), alle Modelle in 5 Sprachen auswerten
cd "$HOME/rag"; export HF_HUB_OFFLINE=1; V=venv/bin/python; rm -f vergleich/fertig5
until [ -f vergleich/fertig ]; do sleep 3; done
G=$HOME/ki/modelle/nemochonk-strata-ultra/models/glimmer
$HOME/ki/llama.cpp/b13649/llama-b13649/llama-server -m $G/Muse-Glimmer-1.5-30B-UD-Q4_K_XL.gguf --device Vulkan1 -ngl 999 -fit off -fa on -ctk q8_0 -ctv q8_0 -ub 2048 -b 4096 -np 12 --kv-unified -c 98304 --reasoning-effort low --alias glimmer --host 127.0.0.1 --port 8099 > fragen_llm.log 2>&1 &
P=$!; for i in $(seq 120); do curl -sf http://127.0.0.1:8099/health >/dev/null && break; sleep 1; done
$V -I vergleich/uebersetzen.py > vergleich/uebersetzen.log 2>&1
kill $P; wait $P 2>/dev/null
NUR_FRAGEN=1 $V -I vergleich/vergleich5.py {e5-base,bge-m3,gemma-2,qwen3-0.6b,e5-large,nemotron-1b,granite-311m,arctic-l-v2}:x > vergleich/lauf4.log 2>&1
$V -I vergleich/auswerten5.py > vergleich/ergebnis5.txt 2>&1; date > vergleich/fertig5
