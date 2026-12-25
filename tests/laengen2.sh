#!/bin/bash
cd "$HOME/rag"; export HF_HUB_OFFLINE=1; rm -f v2/laengen/fertig_alle; G=$HOME/ki/modelle/nemochonk-strata-ultra/models/glimmer
$HOME/ki/llama.cpp/b13649/llama-b13649/llama-server -m $G/Muse-Glimmer-1.5-30B-UD-Q4_K_XL.gguf --device Vulkan1 -ngl 999 -fit off -fa on -ctk q8_0 -ctv q8_0 -ub 1024 -np 12 --kv-unified -c 49152 --reasoning-effort low --alias glimmer --host 127.0.0.1 --port 8099 > fragen_llm.log 2>&1 &
P=$!; for i in $(seq 120); do curl -sf http://127.0.0.1:8099/health >/dev/null && break; sleep 1; done
venv/bin/python v2/laengen_beleg.py > v2/laengen/beleg.log 2>&1; kill $P; wait $P 2>/dev/null
until [ -f v2/laengen/fertig ]; do sleep 2; done
venv/bin/python v2/laengen_aus.py > v2/laengen/ergebnis_alle.txt 2>&1; date > v2/laengen/fertig_alle
