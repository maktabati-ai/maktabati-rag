"""Schritt 2: Vektoren rechnen, je 10.000 Eintraege eine Datei (FP16, 2048). Fortsetzbar; beide Karten teilen sich die Arbeit ueber Sperren, die beim Absturz von selbst verschwinden.
Aufruf: lauf_rechnen.py ZIEL cuda:0"""
import sys, os, glob, json, time, fcntl, numpy as np, torch, pyarrow.parquet as pq
os.environ['TOKENIZERS_PARALLELISM'] = 'true'; sys.path.insert(0, os.path.expanduser('~/rag/v2')); import lauf_gemein as g
from sentence_transformers import SentenceTransformer
ZIEL = os.path.abspath(sys.argv[1]) + '/'; karte = sys.argv[2]; assert os.path.exists(ZIEL + 'text_fertig.json'); os.makedirs(ZIEL + 'vek', exist_ok=True)
m = max(glob.glob(os.path.expanduser('~/.cache/huggingface/hub/models--nvidia--Nemotron-3-Embed-1B-BF16/snapshots/*')), key=lambda d: len(os.listdir(d)))
st = SentenceTransformer(m, device=karte, model_kwargs={'dtype': torch.bfloat16, 'attn_implementation': 'sdpa'}, local_files_only=True); st.max_seq_length = 2048
A = [('koran', 0)] + [(f[:-5], v) for f in sorted(os.listdir(ZIEL + 'text')) if f.startswith('teil-') and f.endswith('.json') for v in range(0, json.load(open(ZIEL + 'text/' + f))['zeilen'], g.SCHEIBE)]
if karte.endswith('1'): A = A[::-1]               # die zweite Karte faengt hinten an
n0 = t0 = 0; t0 = time.time(); alt = None
for i, (f, v) in enumerate(A):
    p = f'{ZIEL}vek/{f}-{v:07d}'
    if os.path.exists(p + '.json'): continue
    with open(p + '.sperre', 'w') as s:
        try: fcntl.flock(s, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError: continue
        if os.path.exists(p + '.json'): continue
        if alt != f: sp = 'text_embed' if f == 'koran' else 'text_search'; T = pq.read_table(f'{ZIEL}text/{f}.parquet', columns=['id', sp]); alt = f
        X = T.slice(v, g.SCHEIBE); ids, tx = X['id'].to_pylist(), X[sp].to_pylist()
        D = st.encode(['passage: ' + x for x in tx], batch_size=8, convert_to_tensor=True, normalize_embeddings=False, show_progress_bar=False).float(); D = torch.nn.functional.normalize(D, dim=1).cpu().numpy()
        assert D.shape == (len(ids), 2048) and np.isfinite(D).all() and abs(np.linalg.norm(D, axis=1) - 1).max() < 1e-3
        g.sicher(p + '.npy', lambda h: np.save(h, D.astype(np.float16))); g.sicher_json(p + '.json', dict(zeilen=len(ids), ids=g.listensumme(ids), texte=g.listensumme(tx), datei=g.summe(p + '.npy'), modell=os.path.basename(m)))
        n0 += len(ids); print(time.strftime('%T'), karte, f, v, f'{n0 / (time.time() - t0):.0f}/s', 'fertig', sum(x.endswith('.json') for x in os.listdir(ZIEL + 'vek')), 'von', len(A), flush=True)
print('RECHNEN FERTIG', karte, flush=True)
