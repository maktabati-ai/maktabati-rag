#!/bin/bash
cd "$HOME/rag"; rm -f v2/laengen/schnell_fertig; G=$HOME/ki/modelle/nemochonk-strata-ultra/models/glimmer
$HOME/ki/llama.cpp/b13649/llama-b13649/llama-server -m $G/Muse-Glimmer-1.5-30B-UD-Q4_K_XL.gguf --device Vulkan2 -ngl 999 -fit off -fa on -ctk q8_0 -ctv q8_0 -ub 1024 -np 12 --kv-unified -c 49152 --reasoning-budget 0 --alias glimmer --host 127.0.0.1 --port 8098 > fragen_llm2.log 2>&1 &
P=$!; for i in $(seq 120); do curl -sf http://127.0.0.1:8098/health >/dev/null && break; sleep 1; done
venv/bin/python v2/beleg_schnell.py > v2/laengen/schnell.log 2>&1; kill $P; wait $P 2>/dev/null
