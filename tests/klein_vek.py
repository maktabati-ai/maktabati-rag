import sys, os, glob, time, numpy as np, pyarrow.parquet as pq, torch
from sentence_transformers import SentenceTransformer
O = os.path.expanduser('~/rag/v2/kleintest/'); var, karte = sys.argv[1:3]
T = pq.read_table(O + 'v2.parquet', columns=['kopf', 'text_search', 'n_tokens']).to_pylist()
m = max(glob.glob(os.path.expanduser('~/.cache/huggingface/hub/models--nvidia--Nemotron-3-Embed-1B-BF16/snapshots/*')), key=lambda d: len(os.listdir(d)))
st = SentenceTransformer(m, device=karte, model_kwargs={'dtype': torch.bfloat16}, local_files_only=True); st.max_seq_length = 1024
X = ['passage: ' + (t['kopf'] + '\n' if var == 'mit' else '') + t['text_search'] for t in T]
o = np.argsort([-t['n_tokens'] for t in T]); D = None; t0 = time.time()
l = [len(x) for x in st.tokenizer([X[i] for i in o[:2000]])['input_ids']]; print('laengste Abschnitte: Token max', max(l), 'Median', int(np.median(l)), flush=True)
for a in range(0, len(o), 4096):
    i = o[a:a + 4096]; v = st.encode([X[j] for j in i], batch_size=96, normalize_embeddings=True, show_progress_bar=False)
    if D is None: D = np.zeros((len(X), v.shape[1]), np.float32)
    D[i] = v; n = a + len(i); print(time.strftime('%T'), n, 'von', len(X), f'{n/(time.time()-t0):.0f}/s', flush=True)
assert np.isfinite(D).all() and (np.linalg.norm(D, axis=1) > .9).all(); np.save(O + f'v2_{var}.npy', D.astype(np.float16)); print('FERTIG', flush=True)
