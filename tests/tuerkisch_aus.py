import os; os.environ['NUR_FUNKTIONEN'] = '1'
import sys, json, glob, torch; src = open(os.path.expanduser('~/rag/v2/klein_aus2.py')).read().split("G1, S1 = treffer(A, False)")[0]; exec(src)
from sentence_transformers import SentenceTransformer
G2, S2 = treffer(N, True); X = n(np.load(O + 'v2_mit.npy').astype(np.float32)); T = json.load(open(os.path.expanduser('~/rag/v2/tuerkisch.json'))); I = [i for i in range(len(Q)) if f'tr{i}' in T]
m = max(glob.glob(os.path.expanduser('~/.cache/huggingface/hub/models--nvidia--Nemotron-3-Embed-1B-BF16/snapshots/*')), key=lambda d: len(os.listdir(d)))
st = SentenceTransformer(m, device='cuda:1', model_kwargs={'dtype': torch.bfloat16}, local_files_only=True); q = st.encode(['query: ' + T[f'tr{i}'] for i in I], normalize_embeddings=True); g = [G2[i] for i in I]
print(len(I), 'tuerkische Fragen | Platz1 Top5 Top10 MRR'); print('direkt            ', f(rang(top(n(q2['tr'][I]), X), g))); d = top(n(q), X); print('ins Arab. uebers. ', f(rang(d, g))); print('Original arabisch ', f(rang(top(n(q2['ar'][I]), X), g)))
a = top(n(q2['tr'][I]), X); print('beides kombiniert ', f(rang(rrf(a, d), g)))
