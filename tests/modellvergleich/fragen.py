#!/usr/bin/env python3
"""Baut das Testset: Zielstellen, Nachbarn derselben Buecher und Zufallsabschnitte,
dazu je eine deutsche und eine arabische Frage (lokales Modell auf Port 8099)."""
import glob, json, os, random, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pyarrow as pa, pyarrow.parquet as pq

H = os.path.expanduser('~/rag/')
OUT = H + 'vergleich/'
random.seed(7); rng = np.random.default_rng(7)
fs = sorted(glob.glob(H + 'arbeit/chunks/chunks-*.parquet'))[:-1]     # letztes Paket = Koranverse
off = np.cumsum([0] + [pq.read_metadata(f).num_rows for f in fs])
N = int(off[-1]); ZIEL = int(sys.argv[1]) if len(sys.argv) > 1 else 420
C = ['id', 'text', 'title', 'author', 'page', 'book_id', 'category_name_ar', 'n_tokens', 'sha256']

ziel = np.sort(rng.choice(N, ZIEL, replace=False))
nah = np.unique(np.clip(np.concatenate([ziel + d for d in range(-12, 13)]), 0, N - 1))
alle = np.unique(np.concatenate([nah, rng.choice(N, 28000, replace=False)]))

def lies(k):
    r = alle[(alle >= off[k]) & (alle < off[k + 1])]
    if not len(r): return []
    t = pq.read_table(fs[k], columns=C).take(pa.array(r - off[k])).to_pylist()
    for z, x in zip(r, t): x['zeile'] = int(z)
    return t
with ThreadPoolExecutor(6) as p:
    korpus = [x for t in p.map(lies, range(len(fs))) for x in t]
pos = {x['zeile']: i for i, x in enumerate(korpus)}

P = """Hier ist ein Ausschnitt aus dem arabischen Buch «{t}»:

---
{x}
---

Formuliere EINE Frage, die ein Leser ohne Kenntnis dieses Ausschnitts stellen koennte und die genau dieser Ausschnitt konkret beantwortet.
Regeln: Die Frage muss fuer sich allein verstaendlich sein und die entscheidenden Namen oder Begriffe nennen. Kein Verweis auf "den Text", "den Autor" oder "den Ausschnitt". Nicht woertlich abschreiben, eigene Worte benutzen.
Gib dieselbe Frage auf Deutsch und auf Arabisch (ohne Vokalzeichen).
Enthaelt der Ausschnitt keine klare Aussage (Inhaltsverzeichnis, Namensliste, Bruchstueck), setze "geeignet" auf false.
Antworte nur mit JSON: {{"geeignet": true, "de": "...", "ar": "..."}}"""

pq.write_table(pa.Table.from_pylist(korpus), OUT + 'korpus.tmp'); os.replace(OUT + 'korpus.tmp', OUT + 'korpus.parquet')
print('Korpus geschrieben', len(korpus), flush=True)
import threading; schloss = threading.Lock(); proto = open(OUT + 'fragen.jsonl', 'w')

def frage(z):
    x = korpus[pos[int(z)]]
    if len(x['text']) < 250: return None
    b = json.dumps({'model': 'glimmer', 'max_tokens': 2000, 'temperature': 0.7, 'messages': [
        {'role': 'user', 'content': P.format(t=x['title'], x=x['text'])}]}).encode()
    try:
        r = urllib.request.Request('http://127.0.0.1:8099/v1/chat/completions', b, {'Content-Type': 'application/json'})
        with urllib.request.urlopen(r, timeout=300) as f: s = json.load(f)['choices'][0]['message']['content']
        j = json.loads(re.search(r'\{.*\}', s, re.S).group())
        if j.get('geeignet') and j.get('de') and j.get('ar'):
            q = {'ziel': pos[int(z)], 'de': j['de'].strip(), 'ar': j['ar'].strip()}
            with schloss: proto.write(json.dumps(q, ensure_ascii=False) + '\n'); proto.flush()
            return q
    except Exception as e:
        return {'fehler': f'{type(e).__name__}: {e}'}
with ThreadPoolExecutor(12) as p: Q = list(p.map(frage, ziel))
F = [q for q in Q if q and 'fehler' in q]; G = [q for q in Q if q and 'de' in q]
json.dump(G, open(OUT + 'fragen.json', 'w'), ensure_ascii=False, indent=1)
print(f'Korpus {len(korpus):,}, Ziele {ZIEL}, brauchbare Fragen {len(G)}, Fehler {len(F)}', F[:2])
for q in random.sample(G, min(6, len(G))):
    print('-', q['de'], '|', q['ar'], '| Buch:', korpus[q['ziel']]['title'][:50])
