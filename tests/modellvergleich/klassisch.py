"""Trefferquoten nur fuer Fragen zu klassischen Werken (Autor gestorben bis 1000 H) und uebrige, mit Unsicherheit."""
import glob, json, os, re, sqlite3, collections
import numpy as np, pyarrow.parquet as pq
H = os.path.expanduser('~/rag/'); O = H + 'vergleich/'
K = pq.read_table(O+'korpus.parquet', columns=['text','zeile','book_id','title']).to_pylist(); Q = json.load(open(O+'fragen.json'))
M = {}
for p in glob.glob(H+'shamela_quelle/[0-9]*/*/book_metadata.json'):
    m = json.load(open(p)); M[int(m['book_id'])] = m
def tod(q):
    m = M.get(int(K[q['ziel']]['book_id'])) or {}; v = m.get('main_author_death_hijri')
    return int(v) if v and 0 < int(v) < 1500 else None
T = [tod(q) for q in Q]; kl = np.array([t is not None and t <= 1000 for t in T]); print('Fragen', len(Q), 'klassisch', kl.sum(), 'uebrige/unbekannt', (~kl).sum())
def gut(z):
    s = {z}
    for j in (z-1, z+1):
        if 0 <= j < len(K) and K[j]['book_id'] == K[z]['book_id'] and abs(K[j]['zeile']-K[z]['zeile']) == 1: s.add(j)
    return s
G = [gut(q['ziel']) for q in Q]
D = re.compile('[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06DC\u06DF-\u06E4\u06E7\u06E8\u06EA-\u06ED\u0640]')
nm = lambda t: re.sub(r'\s+',' ',re.sub('[أإآٱ]','ا',D.sub('',t)).replace('ة','ه').replace('ى','ي')).strip()
c = sqlite3.connect(':memory:'); c.execute("create virtual table t using fts5(x, tokenize='unicode61')"); c.executemany('insert into t(rowid,x) values(?,?)', ((i,nm(k['text'])) for i,k in enumerate(K)))
B = [[r[0] for r in c.execute('select rowid from t where t match ? order by rank limit 100', (' OR '.join(f'"{x}"' for x in re.findall(r'\w+', nm(q['ar']))),))] for q in Q]
def rrf(a, b):
    o = []
    for x, y in zip(a, b):
        s = collections.defaultdict(float)
        for l in (x, y):
            for r, i in enumerate(l, 1): s[int(i)] += 1/(60+r)
        o.append(sorted(s, key=s.get, reverse=True)[:100])
    return o
rang = lambda L: np.array([next((r for r, i in enumerate(l, 1) if int(i) in g), 999) for l, g in zip(L, G)])
E = {'BM25 | ar': rang(B)}
for p in sorted(glob.glob(O+'vek_*.npy')):
    n, v = os.path.basename(p)[4:-4].rsplit('_', 1)
    if not os.path.exists(O+f'q_{n}.npz'): continue
    X = np.load(p).astype(np.float32); X /= np.linalg.norm(X, axis=1, keepdims=True); q = np.load(O+f'q_{n}.npz')
    for l in ('ar', 'de'):
        L = np.argsort(-(q[l]@X.T), axis=1)[:, :100]; E[f'{n} {v} | {l}'] = rang(L)
        if l == 'ar': E[f'{n} {v} + BM25 | ar'] = rang(rrf(L, B))
f = lambda r: f"{100*(r==1).mean():5.1f} {100*(r<=5).mean():5.1f} {100*(r<=10).mean():5.1f} {np.where(r<=10,1/r,0).mean():.3f}"
print(f"{'':32s}| klassisch: Platz1 Top5 Top10 MRR | uebrige | alle")
for n, r in sorted(E.items(), key=lambda x: (x[0].split('| ')[1], -np.where(x[1][kl]<=10, 1/x[1][kl], 0).mean())): print(f"{n:32s}| {f(r[kl])} | {f(r[~kl])} | {f(r)}")
rng = np.random.default_rng(0); I = rng.integers(0, len(Q), (4000, len(Q))); mr = lambda r: np.where(r<=10, 1/r, 0)
for l in ('ar', 'de'):
    N = [n for n in E if n.endswith('ohne | '+l)]; b = max(N, key=lambda n: mr(E[n]).mean()); print(f'\nAbstand zum besten ({b}), alle Fragen, MRR mit 95%-Bereich')
    for n in N:
        d = mr(E[b])-mr(E[n]); s = d[I].mean(1); print(f"  {n:26s} -{d.mean():.3f}  [{np.quantile(s,.025):.3f}; {np.quantile(s,.975):.3f}]")
