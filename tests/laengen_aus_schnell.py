"""Wie oft ist die Belegstelle in den ersten N Token der Treffer enthalten? Gleiche Textmenge fuer alle Laengen, daher fair."""
import sys, os, json, re, sqlite3, collections
sys.path.insert(0, os.path.expanduser('~/rag/v2'))
import numpy as np, pyarrow.parquet as pq
from text import stichwort
H = os.path.expanduser('~/rag/'); O = H + 'v2/laengen/'; R = json.load(open(O + 'belege_schnell.json')); alle = [q['ziel'] for q in json.load(open(H + 'vergleich/fragen.json'))]
ix = [alle.index(q['ziel']) for q in R]; Z = np.load(H + 'vergleich/q_nemotron-1b.npz'); n = lambda a: a / np.linalg.norm(a, axis=1, keepdims=True); BUD = (500, 1000, 2000, 4000)
def g3(t): w = stichwort(t).split(); return {tuple(w[i:i + 3]) for i in range(len(w) - 2)}
B = [g3(q['beleg']) for q in R]; print(len(R), 'Fragen mit Belegstelle; Anteil mit Beleg in den ersten N Token der Treffer'); E = {}
for k in ('alt_512_50', 'absatz_200', 'absatz_320', 'absatz_480', 'absatz_800'):
    T = pq.read_table(O + k + '.parquet').to_pylist(); X = n(np.load(O + k + '.npy').astype(np.float32)); G = {}
    c = sqlite3.connect(':memory:'); c.execute("create virtual table t using fts5(x, tokenize='unicode61')"); c.executemany('insert into t(rowid,x) values(?,?)', ((i, stichwort(t['text_search'])) for i, t in enumerate(T)))
    for l in ('ar', 'de', 'ar+Stichwort'):
        S = n(Z[l[:2]][ix]) @ X.T; L = np.argsort(-S, axis=1)[:, :150]; r = np.zeros((len(R), len(BUD)))
        for a in range(len(R)):
            o = L[a].tolist()
            if '+' in l:
                b = [x[0] for x in c.execute('select rowid from t where t match ? order by rank limit 150', (' OR '.join(f'"{w}"' for w in re.findall(r'\w+', stichwort(R[a]['ar']))),))]; s = collections.defaultdict(float)
                for z in (o, b):
                    for j, i in enumerate(z, 1): s[i] += 1 / (60 + j)
                o = sorted(s, key=s.get, reverse=True)
            tok, hat = 0, set()
            for i in o:
                rest = BUD[-1] - tok
                if rest <= 0: break
                w = T[i]['text_search'].split(); nt = T[i]['n_tokens']
                for bi, bu in enumerate(BUD):          # letzter Abschnitt wird am Budget abgeschnitten
                    if tok < bu: teil = w if tok + nt <= bu else w[:int(len(w) * (bu - tok) / nt)]; r[a, bi] = max(r[a, bi], len((hat | (g3(' '.join(teil)) & B[a])) & B[a]) >= .8 * len(B[a]))
                hat |= g3(T[i]['text_search']) & B[a]; tok += nt
        E[k, l] = r; print(f'{k:12s} {l:13s}', '  '.join(f'{b}: {100*r[:, i].mean():5.1f}%' for i, b in enumerate(BUD)), flush=True)
rng = np.random.default_rng(0); I = rng.integers(0, len(R), (4000, len(R))); print('\nAbstand zu 512/50 (Prozentpunkte, 95%-Bereich) bei 1000 und 2000 Token')
for (k, l), r in E.items():
    if k != 'alt_512_50':
        o = []
        for b in (1, 2): d = 100 * (r[:, b] - E['alt_512_50', l][:, b]); m = d[I].mean(1); o.append(f'{d.mean():+.1f} [{np.quantile(m,.025):+.1f}; {np.quantile(m,.975):+.1f}]')
        print(f'  {k:12s} {l:13s}', ' | '.join(o))
