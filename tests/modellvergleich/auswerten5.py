#!/usr/bin/env python3
"""Trefferquoten je Modell. Treffer = Zielabschnitt oder direkt anschliessender Abschnitt im selben Buch."""
import glob, json, os, re, sqlite3
import numpy as np, pyarrow.parquet as pq
O = os.path.expanduser('~/rag/vergleich/')
K = pq.read_table(O+'korpus.parquet', columns=['text','zeile','book_id']).to_pylist(); Q = json.load(open(O+'fragen5.json'))
def gut(z):
    s = {z}
    for j in (z-1, z+1):
        if 0 <= j < len(K) and K[j]['book_id']==K[z]['book_id'] and abs(K[j]['zeile']-K[z]['zeile'])==1: s.add(j)
    return s
G = [gut(q['ziel']) for q in Q]
def rang(L): return np.array([next((r for r,i in enumerate(l,1) if int(i) in g), 999) for l,g in zip(L,G)])
def zeile(n, L):
    r = rang(L); return f"{n:32s} Platz1 {100*(r==1).mean():5.1f}%  Top5 {100*(r<=5).mean():5.1f}%  Top10 {100*(r<=10).mean():5.1f}%  MRR10 {np.where(r<=10,1/r,0).mean():.3f}"
D = re.compile('[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06DC\u06DF-\u06E4\u06E7\u06E8\u06EA-\u06ED\u0640]')
nm = lambda t: re.sub(r'\s+',' ',re.sub('[أإآٱ]','ا',D.sub('',t)).replace('ة','ه').replace('ى','ي')).strip()
c = sqlite3.connect(':memory:'); c.execute("create virtual table t using fts5(x, tokenize='unicode61')"); c.executemany('insert into t(rowid,x) values(?,?)', ((i,nm(k['text'])) for i,k in enumerate(K)))
def bm(q):
    w = re.findall(r'\w+', nm(q)); return [r[0] for r in c.execute('select rowid from t where t match ? order by rank limit 100', (' OR '.join(f'"{x}"' for x in w),))]
B = [bm(q['ar']) for q in Q]
def rrf(*L):
    o = []
    for z in zip(*L):
        s = {}
        for l in z:
            for r,i in enumerate(l,1): s[int(i)] = s.get(int(i),0)+1/(60+r)
        o.append(sorted(s,key=s.get,reverse=True)[:100])
    return o
print(len(Q),'Fragen,',len(K),'Abschnitte; statistische Unschaerfe ca. +-%.0f Punkte'%(100*1.96*(.25/len(Q))**.5)); print(zeile('Stichwort (BM25) arabisch',B))
for p in sorted(glob.glob(O+'vek_*.npy')):
    n,v = os.path.basename(p)[4:-4].rsplit('_',1)
    if not os.path.exists(O+f'q5_{n}.npz'): continue
    E = np.load(p).astype(np.float32); q = np.load(O+f'q5_{n}.npz')
    for l in ('de','ar','en','tr','fa'):
        L = np.argsort(-(q[l]@E.T),axis=1)[:,:100]; print(zeile(f'{n} {v} Vokale, {l}',L))
        if l=='ar': print(zeile(f'{n} {v} + BM25, ar',rrf(L,B)))
