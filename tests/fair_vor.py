"""Zufaellige Stellen aus dem fortlaufenden Originaltext (gleiche Seiten wie im Laengentest), unabhaengig von Seiten- und Abschnittsgrenzen."""
import sys, os, json, glob, collections, re, random
sys.path.insert(0, os.path.expanduser('~/rag/v2')); import pyarrow.parquet as pq, text
from concurrent.futures import ProcessPoolExecutor
H = os.path.expanduser('~/rag/'); W = 20; N = 600; LEN = 350
def f(a):
    b, d, F = a; m, S, _ = text.lies_shamela(d); o = []
    for x, y in F:
        w = text.suchtext('\n'.join(s.text for s in S if x <= s.seite[2] <= y)).split()
        if len(w) >= 2 * LEN: o.append((b, w))
    return o
if __name__ == '__main__':
    A = {x['zeile']: x for x in pq.read_table(H + 'v2/kleintest/v1.parquet', columns=['zeile', 'book_id', 'page_id']).to_pylist()}; F = collections.defaultdict(list)
    for q in json.load(open(H + 'v2/kleintest/fragen.json')): x = A[q['zeile']]; F[x['book_id']].append((x['page_id'] - W, x['page_id'] + W))
    for b, L in F.items():
        o = []
        for a, e in sorted(L):
            if o and a <= o[-1][1]: o[-1] = (o[-1][0], max(e, o[-1][1]))
            else: o.append((a, e))
        F[b] = o
    D = {int(re.match(r'\d+', p.split('/')[-1]).group()): p for p in glob.glob(H + 'shamela_quelle/[0-9]*/[0-9]*')}
    with ProcessPoolExecutor(14) as p: G = [x for r in p.map(f, [(b, D[b], F[b]) for b in F]) for x in r]
    rnd = random.Random(7); o = []
    for i in range(N * 5 // 4):
        b, w = G[i % len(G)]; s = rnd.randrange(0, len(w) - LEN); o.append(dict(nr=i, book_id=b, text=' '.join(w[s:s + LEN])))
    rnd.shuffle(o); json.dump(o, open(H + 'v2/laengen/fair_stellen.json', 'w'), ensure_ascii=False); print(len(G), 'Textbereiche,', len(o), 'Stellen')
