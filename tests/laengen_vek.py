import sys, os, glob, time, numpy as np, pyarrow.parquet as pq, torch
from sentence_transformers import SentenceTransformer
O = os.path.expanduser('~/rag/v2/laengen/'); karte = sys.argv[1]
m = max(glob.glob(os.path.expanduser('~/.cache/huggingface/hub/models--nvidia--Nemotron-3-Embed-1B-BF16/snapshots/*')), key=lambda d: len(os.listdir(d)))
st = SentenceTransformer(m, device=karte, model_kwargs={'dtype': torch.bfloat16}, local_files_only=True); st.max_seq_length = 2048
for k in ('alt_512_50', 'absatz_320', 'absatz_480', 'absatz_200', 'absatz_800'):
    try: os.close(os.open(O + k + '.lock', os.O_CREAT | os.O_EXCL))
    except FileExistsError: continue
    T = pq.read_table(O + k + '.parquet').to_pylist(); X = ['passage: ' + t['kopf'] + '\n' + t['text_search'] for t in T]; t0 = time.time()
    D = st.encode(X, batch_size=48, normalize_embeddings=True, show_progress_bar=False); assert np.isfinite(D).all()
    np.save(O + k + '.npy', D.astype(np.float16)); print(time.strftime('%T'), k, len(X), f'{len(X)/(time.time()-t0):.0f}/s', karte, flush=True)
