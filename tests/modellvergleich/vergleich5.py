#!/usr/bin/env python3
"""Vergleicht Suchmodelle auf demselben Testset. Zwei Rechenprozesse, einer je R9700."""
import glob, json, os, re, sys, time, traceback
import multiprocessing as mp
import numpy as np, pyarrow.parquet as pq

O = os.path.expanduser('~/rag/vergleich/')
DIA = re.compile('[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06DC\u06DF-\u06E4\u06E7\u06E8\u06EA-\u06ED\u0640]')
ohne = lambda x: DIA.sub('', x)
# Name -> (Modell, Frage-Vorspann, Text-Vorspann); None = Vorgabe des Modells
M = {
 'e5-base':     ('intfloat/multilingual-e5-base', 'query: ', 'passage: '),
 'e5-large':    ('intfloat/multilingual-e5-large', 'query: ', 'passage: '),
 'bge-m3':      ('BAAI/bge-m3', '', ''),
 'arctic-l-v2': ('Snowflake/snowflake-arctic-embed-l-v2.0', 'query: ', ''),
 'qwen3-0.6b':  ('Qwen/Qwen3-Embedding-0.6B', 'Instruct: Given a question, retrieve relevant passages from classical Islamic Arabic books that answer the question\nQuery:', ''),
 'gemma-2':     ('google/embeddinggemma-2', 'task: search result | query: ', 'title: none | text: '),
 'nemotron-1b': ('nvidia/Nemotron-3-Embed-1B-BF16', 'query: ', 'passage: '),
 'granite-311m':('ibm-granite/granite-embedding-311m-multilingual-r2', '', ''),
}

def worker(karte, jobs, out):
    import torch
    from sentence_transformers import SentenceTransformer
    K = pq.read_table(O + 'korpus.parquet', columns=['text'])['text'].to_pylist()
    FR = os.environ.get('NUR_FRAGEN'); Q = json.load(open(O + 'fragen5.json')) if FR else []
    while True:
        j = jobs.get()
        if j is None: return
        name, var = j
        try:
            m, qp, dp = M[name]
            m = max(glob.glob(os.path.expanduser('~/.cache/huggingface/hub/models--' + m.replace('/', '--') + '/snapshots/*')), key=lambda d: len(os.listdir(d)))
            dt = torch.bfloat16 if name in ('gemma-2', 'nemotron-1b', 'qwen3-0.6b') else torch.float16
            st = SentenceTransformer(m, device=karte, model_kwargs={'dtype': dt}, local_files_only=True)
            st.max_seq_length = 512 if name.startswith('e5') else 640
            if FR:
                q = {l: st.encode([qp + x[l] for x in Q], batch_size=64, normalize_embeddings=True).astype(np.float32) for l in ('de', 'ar', 'en', 'tr', 'fa')}
                np.savez(O + f'q5_{name}.npz', **q); out.put((name, 'fragen', karte, 0, 0, None)); del st; torch.cuda.empty_cache(); continue
            T = [dp + (ohne(x) if var == 'ohne' else x) for x in K]
            st.encode(T[:64], batch_size=64)
            t = time.time()
            D = st.encode(T, batch_size=96, normalize_embeddings=True, show_progress_bar=False).astype(np.float32)
            t = time.time() - t
            if not np.isfinite(D).all(): raise RuntimeError('ungueltige Werte')
            np.save(O + f'vek_{name}_{var}.npy', D.astype(np.float16))
            out.put((name, var, karte, len(T) / t, D.shape[1], None))
            del st, D; torch.cuda.empty_cache()
        except Exception as e:
            traceback.print_exc()
            out.put((name, var, karte, 0, 0, f'{type(e).__name__}: {str(e)[:200]}'))

if __name__ == '__main__':
    J = [tuple(x.split(':')) for x in sys.argv[1:]] or [(n, v) for v in ('ohne', 'mit') for n in M]
    c = mp.get_context('spawn'); jobs, out = c.Queue(), c.Queue()
    for j in J: jobs.put(j)
    KA = os.environ.get('KARTEN', 'cuda:0,cuda:1').split(',')
    for _ in KA: jobs.put(None)
    P = [c.Process(target=worker, args=(k, jobs, out)) for k in KA]
    [p.start() for p in P]
    f = open(O + 'tempo.jsonl', 'a')
    for _ in J:
        r = out.get(); print(time.strftime('%T'), r, flush=True); f.write(json.dumps(r) + '\n'); f.flush()
    [p.join() for p in P]
