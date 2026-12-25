#!/usr/bin/env python3
"""Probelauf mit rund 20 verschiedenen Buechern samt Pruefungen."""
import collections, csv, glob, json, os, random, re, sys, zipfile
sys.path.insert(0, os.path.expanduser('~/rag/v2'))
import pyarrow as pa, pyarrow.parquet as pq
from text import *
from concurrent.futures import ProcessPoolExecutor
H = os.path.expanduser('~/rag/')
def nur(t): return re.sub(r'\s+', '', t)
def shamela(d):
    m, S, F = lies_shamela(d); A = abschnitte(m, S, 'text'); B = abschnitte(m, F, 'footnote')
    q = f = 0; roh = collections.Counter()
    soll = ''.join(nur(putz(l.get('body') or '')) for l in sorted((json.loads(l) for l in open(d + '/pages.jsonl') if l.strip()), key=lambda r: r['shamela_page_id']))
    sollf = ''.join(nur(putz(l.get('footnotes') or '')) for l in sorted((json.loads(l) for l in open(d + '/pages.jsonl') if l.strip()), key=lambda r: r['shamela_page_id']))
    return m, A, B, len(soll), len(nur(''.join(x['text'][x['overlap_chars']:] for x in A))), len(sollf), len(nur(''.join(x['text'][x['overlap_chars']:] for x in B)))
def openiti(v):
    z = zipfile.ZipFile(H + 'openiti_quelle/OpenITI-pri-data_v9.zip'); N = zip_namen(z)
    m = next(r for r in csv.DictReader(open(H + 'openiti_quelle/OpenITI_metadata_2025-1-9_pri.tsv', encoding='utf-8'), delimiter='\t') if r['version_uri'] == v)
    t = lies_zip(z, m, N); meta, S, F = lies_openiti(t, m); A = abschnitte(meta, S, 'text')
    b = re.sub(r'PageV\w+?P\d+[A-Za-z]?', '', t[t.find('#Header#End#') + 12:]); b = re.sub(r'\bms\d+|~~|[#|\^]|%~%|@[A-Z]+\w*|\$|CHECK|AUTO', '', b)
    return meta, A, [], len(nur(b)), len(nur(''.join(x['text'][x['overlap_chars']:] for x in A))), 0, 0
if __name__ == '__main__':
    random.seed(11); D = [os.path.dirname(p) for p in glob.glob(H + 'shamela_quelle/[0-9]*/*/toc.jsonl')]
    K = collections.defaultdict(list)
    for d in D:
        g = os.path.getsize(d + '/pages.jsonl')
        if 2e5 < g < 1.2e7: K[d.split('/')[-2]].append(d)
    kat = sorted(K); sh = [random.choice(sorted(K[k])) for k in random.sample(kat, min(14, len(kat)))]
    R = [r for r in csv.DictReader(open(H + 'openiti_quelle/OpenITI_metadata_2025-1-9_pri.tsv', encoding='utf-8'), delimiter='\t') if 2e5 < float(r['char_length'] or 0) < 6e6]
    oi = [r['version_uri'] for r in random.sample([r for r in R if r['language'] == 'ara' and r['uncorrected_OCR'] == 'False'], 4) + random.sample([r for r in R if r['language'] == 'per'], 1) + random.sample([r for r in R if r['uncorrected_OCR'] == 'True'], 1)]
    with ProcessPoolExecutor(8) as p: E = list(p.map(shamela, sh)) + list(p.map(openiti, oi))
    alle = []
    for m, A, B, s, i, sf, fi in E:
        T = sorted(x['n_tokens'] for x in A) or [0]; alle += A + B
        print(f"{m['corpus'][:3]} {m['title'][:34]:34s} Abschn {len(A):5d} Fn {len(B):4d} | Token Median {T[len(T)//2]:3d} max {T[-1]:3d} | Text {100*i/max(s,1):6.2f}% Fn {100*fi/sf if sf else 100:6.2f}% | Kapitel {100*sum(bool(x['chapter']) for x in A)/max(len(A),1):3.0f}% Seite {100*sum(x['page_start'] is not None for x in A)/max(len(A),1):3.0f}% | Satzende {100*sum(bool(re.search(r'[.؟?!:؛»)}]$', x['text'])) for x in A)/max(len(A),1):3.0f}%")
    ov = [x for x in alle if x['overlap_chars']]; print('mit Ueberlappung', len(ov), f'{100*len(ov)/len(alle):.1f}%', 'wiederholte Zeichen', f"{100*sum(x['overlap_chars'] for x in ov)/sum(len(x['text']) for x in alle):.2f}%", 'max Token', max(x['n_tokens'] for x in alle))
    ids = [x['id'] for x in alle]; print('Abschnitte', len(alle), 'doppelte IDs', len(ids) - len(set(ids)))
    g = [len(x) for x in tok()([f"passage: {kopf(x)}\n{x['text_search']}" for x in alle])['input_ids']]; print('mit Kopf: max Token', max(g), 'ueber 512:', sum(x > 512 for x in g), '| unter 60:', sum(x['n_tokens'] < 60 for x in alle))
    os.makedirs(H + 'v2/probe', exist_ok=True); pq.write_table(pa.Table.from_pylist(alle), H + 'v2/probe/abschnitte.parquet', compression='zstd')
