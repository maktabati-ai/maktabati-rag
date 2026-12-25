#!/bin/bash
cd "$HOME/rag"; export HF_HUB_OFFLINE=1; rm -f v2/hadith/fertig v2/hadith/*.lock; G=$HOME/ki/modelle/nemochonk-strata-ultra/models/glimmer; S=""
TOKENIZERS_PARALLELISM=false venv/bin/python v2/hadith_vor.py > v2/hadith/vor.log 2>&1
for k in 1 2; do $HOME/ki/llama.cpp/b13649/llama-b13649/llama-server -m $G/Muse-Glimmer-1.5-30B-UD-Q4_K_XL.gguf --device Vulkan$k -ngl 999 -fit off -fa on -ctk q8_0 -ctv q8_0 -ub 1024 -np 12 --kv-unified -c 49152 --reasoning-budget 0 --alias glimmer --host 127.0.0.1 --port $((8100-k)) > fragen_llm_$k.log 2>&1 & S="$S $!"; done
for p in 8098 8099; do for i in $(seq 120); do curl -sf http://127.0.0.1:$p/health >/dev/null && break; sleep 1; done; done
venv/bin/python v2/hadith_fragen.py > v2/hadith/fragen.log 2>&1; kill $S; wait $S 2>/dev/null
venv/bin/python -I v2/hadith_vek.py cuda:0 hadith > v2/hadith/vek0.log 2>&1 & A=$!; venv/bin/python -I v2/hadith_vek.py cuda:1 normal > v2/hadith/vek1.log 2>&1 & wait $A $!
venv/bin/python v2/hadith_aus.py > v2/hadith/ergebnis.txt 2> v2/hadith/aus.err; date > v2/hadith/fertig
