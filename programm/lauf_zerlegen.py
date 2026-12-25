"""Schritt 1: alle Shamela-Buecher zerlegen -> ZIEL/text/teil-NNNNN.parquet, Koran -> ZIEL/text/koran.parquet. Fortsetzbar.
Aufruf: lauf_zerlegen.py ZIEL [Zahl der Buecher fuer eine Probe]"""
import sys, os, glob, json, time, random, collections, pyarrow as pa, pyarrow.parquet as pq
os.environ['TOKENIZERS_PARALLELISM'] = 'false'; os.chdir(os.path.expanduser('~/rag/v2')); sys.path.insert(0, os.getcwd())
import text, lauf_gemein as g; from hadith_pruefung import markiere
from concurrent.futures import ProcessPoolExecutor, as_completed
ZIEL = os.path.abspath(sys.argv[1]) + '/'
def buch(d):
    m, H, F = text.lies_shamela(d); m['book_id'] = int(m['book_id']); markiere(m, H); A = text.abschnitte(m, H, 'text'); z = collections.Counter(c for s in H for c in s.text if c.isalnum())
    z.subtract(c for x in A for c in x['text'][x['overlap_chars']:] if c.isalnum())
    return A + text.abschnitte(m, F, 'footnote'), sum(abs(v) for v in z.values())
def teil(a):
    nr, buecher = a; R, info = [], []
    for b in buecher:
        A, fehlt = buch(g.QUELLE + b); R += A; info.append([b, len(A), fehlt])
    assert all(x['n_tokens'] <= text.MAXI for x in R); fremd = {k for x in R for k in x} - set(g.SCHEMA.names) - {'file_name'}; assert not fremd, fremd
    p = f'{ZIEL}text/teil-{nr:05d}'; T = pa.Table.from_pylist(R, schema=g.SCHEMA)
    g.sicher(p + '.parquet', lambda f: pq.write_table(T, f, compression='zstd', row_group_size=g.SCHEIBE)); g.sicher_json(p + '.json', dict(zeilen=len(R), ids=g.listensumme(x['id'] for x in R), datei=g.summe(p + '.parquet'), buecher=info)); return nr, len(R), info
if __name__ == '__main__':
    os.makedirs(ZIEL + 'text', exist_ok=True); regeln = {n: g.summe(n) for n in ('text.py', 'hadith_pruefung.py', 'hadith_buecher.json', 'koran.py', 'koran_medina.py')}; P = ZIEL + 'plan.json'
    if os.path.exists(P):
        plan = json.load(open(P)); assert plan['regeln'] == regeln, 'Regeln wurden seit dem Start veraendert, bitte nicht mischen'
    else:
        D = sorted(d[len(g.QUELLE):-len('/pages.jsonl')] for d in glob.glob(g.QUELLE + '[0-9]*/*/pages.jsonl'))
        if len(sys.argv) > 2: random.seed(11); D = sorted(random.sample([d for d in D if os.path.getsize(g.QUELLE + d + '/pages.jsonl') < 3e6], int(sys.argv[2])))
        T, akt, n = [], [], 0; grenze = 1e6 if len(sys.argv) > 2 else 3e7
        for d in D:
            akt.append(d); n += os.path.getsize(g.QUELLE + d + '/pages.jsonl')
            if n >= grenze: T.append(akt); akt, n = [], 0
        if akt: T.append(akt)
        plan = dict(regeln=regeln, buecher=len(D), teile=T); g.sicher_json(P, plan)
    for x in glob.glob(ZIEL + 'text/*.tmp'): os.remove(x)
    if not os.path.exists(ZIEL + 'text/koran.json'):
        from koran import lies_koran, kopf_koran
        K = [dict(k, text_embed=kopf_koran(k) + '\n' + k['text_search']) for k in lies_koran()]; assert len(K) == 6236
        g.sicher(ZIEL + 'text/koran.parquet', lambda f: pq.write_table(pa.Table.from_pylist(K), f, compression='zstd')); g.sicher_json(ZIEL + 'text/koran.json', dict(zeilen=len(K), ids=g.listensumme(k['id'] for k in K), datei=g.summe(ZIEL + 'text/koran.parquet')))
    offen = [(i, t) for i, t in enumerate(plan['teile']) if not os.path.exists(f'{ZIEL}text/teil-{i:05d}.json')]; gr = lambda t: sum(os.path.getsize(g.QUELLE + b + '/pages.jsonl') for b in t); offen.sort(key=lambda a: -gr(a[1]))
    print(time.strftime('%T'), 'Teile gesamt', len(plan['teile']), 'schon fertig', len(plan['teile']) - len(offen), flush=True); t0 = time.time()
    with ProcessPoolExecutor(32) as p:
        for j, r in enumerate(as_completed([p.submit(teil, a) for a in offen]), 1):
            r.result()
            if j % 20 == 0 or j == len(offen): print(time.strftime('%T'), j, 'von', len(offen), f'{time.time() - t0:.0f}s', flush=True)
    J = [json.load(open(f'{ZIEL}text/teil-{i:05d}.json')) for i in range(len(plan['teile']))]; ids = set(); n = 0
    for f in [f'teil-{i:05d}' for i in range(len(J))] + ['koran']: q = pq.read_table(f'{ZIEL}text/{f}.parquet', columns=['id'])['id'].to_pylist(); n += len(q); ids.update(bytes.fromhex(x.replace('-', '')) for x in q)
    assert len(ids) == n, f'doppelte IDs: {n - len(ids)}'; b = [y for x in J for y in x['buecher']]; assert len(b) == plan['buecher']
    e = dict(zeilen=n, buecher=len(b), ohne_eintrag=[x[0] for x in b if not x[1]], buchstaben_abweichend=[x for x in b if x[2]]); g.sicher_json(ZIEL + 'text_fertig.json', e); print('ZERLEGEN FERTIG', n, 'Eintraege,', len(b), 'Buecher, doppelte IDs 0, ohne Eintrag', len(e['ohne_eintrag']), ', Buchstaben abweichend', e['buchstaben_abweichend'][:10], flush=True)
