"""Alt gegen neu. Treffer (streng) = mind. die Haelfte des kuerzeren Textes (Zielstelle bzw. Abschnitt) stimmt ueberein; (Seite) = richtige Buchseite."""
import sys, os, json, re, sqlite3, collections
sys.path.insert(0, os.path.expanduser('~/rag/v2'))
import numpy as np, pyarrow.parquet as pq
from text import stichwort, putz
H = os.path.expanduser('~/rag/'); O = H + 'v2/kleintest/'; V = H + 'vergleich/'
A = pq.read_table(O + 'v1.parquet').to_pylist(); N = pq.read_table(O + 'v2.parquet').to_pylist(); Q0 = json.load(open(O + 'fragen.json'))
fuenf = os.path.exists(V + 'q5_nemotron-1b.npz'); Q = json.load(open(V + ('fragen5.json' if fuenf else 'fragen.json'))); zi = {q['ziel']: q['zeile'] for q in Q0}
LANG = ('ar', 'de', 'en', 'tr', 'fa') if fuenf else ('ar', 'de'); pre = 'q5_' if fuenf else 'q_'
q1, q2 = np.load(V + pre + 'e5-base.npz'), np.load(V + pre + 'nemotron-1b.npz')
nach = {x['zeile']: x for x in A}; ziel = [nach[zi[q['ziel']]] for q in Q]
def sh(t): w = stichwort(putz(t)).split(); return {hash(tuple(w[i:i + 4])) for i in range(max(1, len(w) - 3))}
def treffer(P, neu):
    B = collections.defaultdict(list)
    for i, x in enumerate(P): B[x['book_id']].append(i)
    st, se = [], []
    for z in ziel:
        g = sh(z['text']); a, b = set(), set()
        for i in B[z['book_id']]:
            x = P[i]; v, e = (x['page_id_start'], x['page_id_end']) if neu else (x['page_id'], x['page_id'])
            if v - 1 <= z['page_id'] <= e + 1:
                s = sh(x['text']); (v <= z['page_id'] <= e) and b.add(i)
                if len(s & g) >= .5 * min(len(s), len(g)): a.add(i)
        st.append(a); se.append(b)
    return st, se
def bm(T):
    c = sqlite3.connect(':memory:'); c.execute("create virtual table t using fts5(x, tokenize='unicode61')"); c.executemany('insert into t(rowid,x) values(?,?)', ((i, stichwort(putz(t))) for i, t in enumerate(T)))
    return [[r[0] for r in c.execute('select rowid from t where t match ? order by rank limit 150', (' OR '.join(f'"{w}"' for w in re.findall(r'\w+', stichwort(q['ar']))),))] for q in Q]
def rrf(a, b):
    o = []
    for x, y in zip(a, b):
        s = collections.defaultdict(float)
        for l in (x, y):
            for r, i in enumerate(l, 1): s[int(i)] += 1 / (60 + r)
        o.append(sorted(s, key=s.get, reverse=True)[:150])
    return o
def top(q, X, idx=None):
    S = q @ X.T; T = np.argpartition(-S, 150, axis=1)[:, :150]; T = np.take_along_axis(T, np.argsort(-np.take_along_axis(S, T, 1), axis=1), 1); return T if idx is None else idx[T]
n = lambda a: a / np.linalg.norm(a, axis=1, keepdims=True)
rang = lambda L, G: np.array([next((r for r, i in enumerate(l, 1) if int(i) in g), 999) for l, g in zip(L, G)])
mr = lambda r: np.where(r <= 10, 1 / r, 0); f = lambda r: f"{100*(r==1).mean():5.1f} {100*(r<=5).mean():5.1f} {100*(r<=10).mean():5.1f} {mr(r).mean():.3f}"
G1, S1 = treffer(A, False); G2, S2 = treffer(N, True)
idx = np.nonzero([x['in_v1'] for x in A])[0]; X1 = n(np.load(O + 'v1_vek.npy').astype(np.float32)[idx]); da = set(idx.tolist())
print(len(Q), 'Fragen | V1', len(idx), 'V2', len(N), '| Zielstelle vorhanden: V1', sum(bool(g & da) for g in G1), 'V2', sum(bool(g) for g in G2))
B1, B2 = bm([x['text'] for x in A]), bm([x['text_search'] for x in N]); E = {}
for l in LANG:
    d = top(n(q1[l]), X1, idx); E[l, 'V1 Bedeutung'] = (rang(d, G1), rang(d, S1))
    if l == 'ar': E[l, 'V1 Bedeutung+Stichwort'] = (rang(rrf(d, B1), G1), rang(rrf(d, B1), S1))
for var in ('ohne', 'mit'):
    if not os.path.exists(O + f'v2_{var}.npy'): continue
    X = np.load(O + f'v2_{var}.npy').astype(np.float32); K = n(X[:, :1024]); s = np.abs(K).max(0) / 127; K = np.round(K / s) * s
    for l in LANG:
        d = top(n(q2[l]), n(X)); E[l, f'V2 {var} Kopfzeile, voll'] = (rang(d, G2), rang(d, S2))
        d = top(n(q2[l][:, :1024]), K); E[l, f'V2 {var} Kopfzeile, 1024 int8'] = (rang(d, G2), rang(d, S2))
        if l == 'ar': h = rrf(d, B2); E[l, f'V2 {var} Kopf, 1024 int8+Stichwort'] = (rang(h, G2), rang(h, S2))
if os.path.exists(O + 'v2bge_mit.npy'):
    qb = np.load(V + pre + 'bge-m3.npz'); X = n(np.load(O + 'v2bge_mit.npy').astype(np.float32))
    for l in LANG:
        d = top(n(qb[l]), X); E[l, 'V2 mit Kopfzeile, bge-m3'] = (rang(d, G2), rang(d, S2))
        if l == 'ar': h = rrf(d, B2); E[l, 'V2 mit Kopf, bge-m3+Stichwort'] = (rang(h, G2), rang(h, S2))
print(f"{'':42s}| streng: Platz1 Top5 Top10 MRR | Seite")
for l in LANG:
    for (a, b), (x, y) in E.items():
        if a == l: print(f'{l} {b:39s}| {f(x)} | {f(y)}')
rng = np.random.default_rng(0); I = rng.integers(0, len(Q), (4000, len(Q))); print('\nGewinn V2 gegen V1 (Platz 1, Prozentpunkte, 95%-Bereich)')
for l in LANG:
    alt = E[l, 'V1 Bedeutung'][0] == 1
    for (a, b), (x, y) in E.items():
        if a == l and b.startswith('V2') and ('1024' in b or 'bge' in b) and 'Stich' not in b: d = 100. * ((x == 1).astype(float) - alt); m = d[I].mean(1); print(f'  {l} {b:32s} {d.mean():+.1f} [{np.quantile(m,.025):+.1f}; {np.quantile(m,.975):+.1f}]')
