import sys, os, glob, time, numpy as np, pyarrow.parquet as pq, torch
from transformers import AutoConfig
from sentence_transformers import SentenceTransformer
karte = sys.argv[1]; m = max(glob.glob(os.path.expanduser('~/.cache/huggingface/hub/models--nvidia--Nemotron-3-Embed-1B-BF16/snapshots/*')), key=lambda d: len(os.listdir(d)))
T = pq.read_table(os.path.expanduser('~/rag/v2/laengen/absatz_320.parquet'), columns=['text_search', 'n_tokens']).to_pylist(); T = [T[i] for i in np.random.default_rng(1).permutation(len(T))[:1536]]; X = ['passage: ' + t['text_search'] for t in T]; tk = sum(t['n_tokens'] for t in T)
ref = None; E0 = time.time()
for attn, B in [a.split(':') for a in sys.argv[2:]]:
    try:
        if 'st' not in globals() or alt != attn:
            st = None; torch.cuda.empty_cache(); st = SentenceTransformer(m, device=karte, model_kwargs={'dtype': torch.bfloat16, 'attn_implementation': attn}, local_files_only=True); alt = attn; st.encode(X[:32], batch_size=16)
        torch.cuda.reset_peak_memory_stats(); torch.cuda.synchronize(); t0 = time.time(); D = st.encode(X, batch_size=int(B), normalize_embeddings=True, show_progress_bar=False); dt = time.time() - t0
        ref = D if ref is None else ref; c = (D * ref).sum(1); print(f'{karte} {attn:6s} Stapel {B:>4s}: {len(X)/dt:6.1f} Abschnitte/s {tk/dt:8.0f} Token/s | Aehnlichkeit min {c.min():.5f} | Speicher {torch.cuda.max_memory_allocated(karte)/1e9:.1f} GB', flush=True)
    except Exception as e: print(karte, attn, B, 'FEHLER', repr(e)[:160], flush=True); torch.cuda.empty_cache()
    if time.time() - E0 > 85: break
