"""Laesst je Frage die Belegstelle woertlich aus dem Zieltext heraussuchen: so bevorzugt der Test keine Abschnittslaenge."""
import json, os, re, sys, urllib.request
sys.path.insert(0, os.path.expanduser('~/rag/v2'))
import pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
from text import stichwort, putz
O = os.path.expanduser('~/rag/v2/kleintest/'); Q = json.load(open(O + 'fragen.json')); T = {x['zeile']: x['text'] for x in pq.read_table(O + 'v1.parquet', columns=['zeile', 'text']).to_pylist()}
P = 'Text:\n---\n{t}\n---\nFrage: {q}\n\nKopiere aus dem Text WOERTLICH und zusammenhaengend die kuerzeste Stelle (etwa 8 bis 50 Woerter), die diese Frage beantwortet. Nichts veraendern, nichts erklaeren. Antworte nur mit der kopierten Stelle.'
def f(q):
    t = T[q['zeile']]; w = stichwort(putz(t)).split(); G = {tuple(w[i:i + 3]) for i in range(len(w) - 2)}
    for _ in range(3):
        try:
            b = json.dumps({'model': 'glimmer', 'max_tokens': 2500, 'temperature': 0.2, 'messages': [{'role': 'user', 'content': P.format(t=t, q=q['ar'])}]}).encode()
            with urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8099/v1/chat/completions', b, {'Content-Type': 'application/json'}), timeout=400) as h: s = json.load(h)['choices'][0]['message']['content']
            v = stichwort(s).split(); S = [tuple(v[i:i + 3]) for i in range(len(v) - 2)]
            if len(S) >= 4 and sum(x in G for x in S) >= .85 * len(S): return dict(q, beleg=s.strip())
        except Exception: pass
Z = os.path.expanduser('~/rag/v2/laengen/belege.json'); R = json.load(open(Z)) if os.path.exists(Z) else []; hat = {x['zeile'] for x in R}
with ThreadPoolExecutor(12) as p: R += [x for x in p.map(f, [q for q in Q if q['zeile'] not in hat]) if x]
json.dump(R, open(os.path.expanduser('~/rag/v2/laengen/belege.json'), 'w'), ensure_ascii=False); print('Belegstellen', len(R), 'von', len(Q))
