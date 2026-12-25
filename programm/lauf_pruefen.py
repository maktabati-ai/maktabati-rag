"""Schritt 3: jede Datei nachpruefen: Pruefsummen, gleiche Reihenfolge von Text und Vektor, Zahl, Laenge."""
import sys, os, json, numpy as np, pyarrow.parquet as pq
sys.path.insert(0, os.path.expanduser('~/rag/v2')); import lauf_gemein as g; from concurrent.futures import ProcessPoolExecutor
ZIEL = os.path.abspath(sys.argv[1]) + '/'
def f(n):
    j = json.load(open(f'{ZIEL}text/{n}.json')); p = f'{ZIEL}text/{n}.parquet'; assert g.summe(p) == j['datei'], p; sp = 'text_embed' if n == 'koran' else 'text_search'; T = pq.read_table(p, columns=['id', sp]); assert len(T) == j['zeilen']; k = 0
    for v in range(0, len(T), g.SCHEIBE):
        q = f'{ZIEL}vek/{n}-{v:07d}'; J = json.load(open(q + '.json')); X = T.slice(v, g.SCHEIBE); D = np.load(q + '.npy'); assert g.summe(q + '.npy') == J['datei'] and g.listensumme(X['id'].to_pylist()) == J['ids'] and g.listensumme(X[sp].to_pylist()) == J['texte'], q
        assert D.shape == (len(X), 2048) and D.dtype == np.float16 and np.isfinite(D).all() and abs(np.linalg.norm(D.astype(np.float32), axis=1) - 1).max() < 2e-3, q; k += len(X)
    return k
if __name__ == '__main__':
    N = ['koran'] + [f'teil-{i:05d}' for i in range(len(json.load(open(ZIEL + 'plan.json'))['teile']))]
    with ProcessPoolExecutor(24) as p: n = sum(p.map(f, N))
    assert n == json.load(open(ZIEL + 'text_fertig.json'))['zeilen']; g.sicher_json(ZIEL + 'fertig.json', dict(zeilen=n)); print('ALLES GEPRUEFT', n, 'Eintraege, Text und Vektoren passen zusammen', flush=True)
