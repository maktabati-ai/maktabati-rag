"""Kleintest: gleiche Buchseiten (+-60 Seiten um jede Zielstelle) fuer Version 1 und Version 2."""
import sys, os, json, glob, collections
sys.path.insert(0, os.path.expanduser('~/rag/v2'))
import numpy as np, pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc
from concurrent.futures import ProcessPoolExecutor
from text import *
H = os.path.expanduser('~/rag/'); O = H + 'v2/kleintest/'; W = 60
K = pq.read_table(H + 'vergleich/korpus.parquet', columns=['zeile', 'book_id']).to_pylist(); Q = json.load(open(H + 'vergleich/fragen.json'))
ZIEL = [K[q['ziel']]['zeile'] for q in Q]; B = sorted({int(K[q['ziel']]['book_id']) for q in Q})
FS = sorted(glob.glob(H + 'arbeit/chunks/chunks-*.parquet')); OFF = np.cumsum([0] + [pq.read_metadata(f).num_rows for f in FS])
C = ['text', 'book_id', 'page_id']
def lies(k):
    b = pq.read_table(FS[k], columns=['book_id'])['book_id']; m = np.nonzero(pc.is_in(b, pa.array(B, b.type)).to_numpy(zero_copy_only=False))[0]
    if not len(m): return []
    t = pq.read_table(FS[k], columns=C).take(pa.array(m)).to_pylist()
    for i, x in zip(m, t): x['zeile'] = int(OFF[k] + i)
    return t
def neu(a):
    d, F = a; m, S, N = lies_shamela(d); o = []
    for x, y in F:
        for art, L in (('text', S), ('footnote', N)):
            for r in abschnitte(m, [s for s in L if x <= s.seite[2] <= y], art):
                o.append({k: r[k] for k in ('book_id', 'kind', 'title', 'chapter', 'citation', 'page_id_start', 'page_id_end', 'text', 'text_search', 'n_tokens')} | {'kopf': kopf(r)})
    return o
if __name__ == '__main__':
    with ProcessPoolExecutor(14) as p:
        V = [x for t in p.map(lies, range(len(FS))) for x in t]; nach = {x['zeile']: x for x in V}
        fen = collections.defaultdict(list)
        for z in ZIEL: x = nach[z]; fen[x['book_id']].append((x['page_id'] - W, x['page_id'] + W))
        F = {}
        for b, L in fen.items():
            L.sort(); o = [list(L[0])]
            for a, e in L[1:]:
                if a <= o[-1][1]: o[-1][1] = max(e, o[-1][1])
                else: o.append([a, e])
            F[b] = o
        alt = [x for x in V if any(a <= x['page_id'] <= e for a, e in F[x['book_id']])]
        D = {int(re.match(r'\d+', p.split('/')[-1]).group()): p for p in glob.glob(H + 'shamela_quelle/[0-9]*/[0-9]*')}
        jobs = sorted(((D[b], F[b]) for b in F), key=lambda j: -os.path.getsize(j[0] + '/pages.jsonl'))
        neu_ = [x for t in p.map(neu, jobs, chunksize=1) for x in t]
    done = np.memmap(H + 'arbeit/done.u8', np.uint8, 'r'); da = np.array([done[x['zeile']] > 0 for x in alt])
    pq.write_table(pa.Table.from_pylist(alt).append_column('in_v1', pa.array(da)), O + 'v1.parquet'); pq.write_table(pa.Table.from_pylist(neu_), O + 'v2.parquet')
    vec = np.memmap(H + 'arbeit/vectors.f32', np.float32, 'r').reshape(-1, 768); np.save(O + 'v1_vek.npy', np.stack([vec[x['zeile']] for x in alt]))
    json.dump([dict(q, zeile=z) for q, z in zip(Q, ZIEL)], open(O + 'fragen.json', 'w'), ensure_ascii=False)
    print('Buecher', len(F), 'V1-Abschnitte', len(alt), 'davon online vorhanden', int(da.sum()), '| V2', len(neu_), collections.Counter(x['kind'] for x in neu_))
