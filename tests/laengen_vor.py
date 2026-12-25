"""Gleiche Seiten (+-20 um jede Zielstelle), nur Haupttext, fuenf Arten der Zerlegung."""
import sys, os, json, glob, collections, re
sys.path.insert(0, os.path.expanduser('~/rag/v2'))
import pyarrow as pa, pyarrow.parquet as pq, numpy as np, text
from concurrent.futures import ProcessPoolExecutor
H = os.path.expanduser('~/rag/'); W = 20
def fest(m, S):                                    # wie Version 1: je Seite 512 Token, 50 Ueberlappung
    B = collections.OrderedDict(); o = []
    for s in S: B.setdefault(s.seite[2], []).append(s)
    for pid, L in B.items():
        t = text.suchtext('\n'.join(s.text for s in L)); e = text.tok()(t, add_special_tokens=False, return_offsets_mapping=True)['offset_mapping']; i = 0
        while i < len(e):
            j = min(i + 505, len(e)); o.append(dict(text_search=t[e[i][0]:e[j - 1][1]], kopf=text.kopf({'chapter': ' > '.join(L[0].kapitel), 'title': m['title']}), n_tokens=j - i, book_id=m['book_id'], p1=pid, p2=pid))
            if j == len(e): break
            i = j - 50
    return o
def neu(a):
    d, F = a; m, S, _ = text.lies_shamela(d); R = collections.defaultdict(list)
    for x, y in F:
        T = [s for s in S if x <= s.seite[2] <= y]; R['alt_512_50'] += fest(m, T)
        for z, mx in ((200, 250), (320, 400), (480, 560), (800, 950)):
            text.ZIEL, text.MAXI = z, mx
            R[f'absatz_{z}'] += [dict(text_search=r['text_search'], kopf=text.kopf(r), n_tokens=r['n_tokens'], book_id=r['book_id'], p1=r['page_id_start'], p2=r['page_id_end']) for r in text.abschnitte(m, T, 'text')]
    return dict(R)
if __name__ == '__main__':
    A = {x['zeile']: x for x in pq.read_table(H + 'v2/kleintest/v1.parquet', columns=['zeile', 'book_id', 'page_id']).to_pylist()}; f = collections.defaultdict(list)
    for q in json.load(open(H + 'v2/kleintest/fragen.json')): x = A[q['zeile']]; f[x['book_id']].append((x['page_id'] - W, x['page_id'] + W))
    F = {}
    for b, L in f.items():
        o = []
        for a, e in sorted(L):
            if o and a <= o[-1][1]: o[-1][1] = max(e, o[-1][1])
            else: o.append([a, e])
        F[b] = o
    D = {int(re.match(r'\d+', p.split('/')[-1]).group()): p for p in glob.glob(H + 'shamela_quelle/[0-9]*/[0-9]*')}
    G = collections.defaultdict(list)
    with ProcessPoolExecutor(14) as p:
        for r in p.map(neu, sorted(((D[b], F[b]) for b in F), key=lambda j: -os.path.getsize(j[0] + '/pages.jsonl'))):
            for k, v in r.items(): G[k] += v
    for k, v in G.items(): pq.write_table(pa.Table.from_pylist(v), H + f'v2/laengen/{k}.parquet'); n = [x['n_tokens'] for x in v]; print(k, len(v), 'Token Median', int(np.median(n)), 'max', max(n), 'Summe', sum(n))
