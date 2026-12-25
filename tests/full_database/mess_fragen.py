"""Fragevektoren fuer die drei Testsaetze (Nemotron, 2048, normiert)."""
import os,sys,json,glob,torch,numpy as np; sys.path.insert(0,os.path.expanduser('~/rag/v2')); from text import suchtext
from sentence_transformers import SentenceTransformer
H=os.path.expanduser('~/rag/'); m=max(glob.glob(os.path.expanduser('~/.cache/huggingface/hub/models--nvidia--Nemotron-3-Embed-1B-BF16/snapshots/*')),key=lambda d:len(os.listdir(d)))
st=SentenceTransformer(m,device='cuda:1',model_kwargs={'dtype':torch.bfloat16,'attn_implementation':'sdpa'},local_files_only=True)
A=json.load(open(H+'vergleich/fragen5.json')); tr=json.load(open('tuerkisch.json')); [q.__setitem__('tr>ar',tr[f'tr{i}']) for i,q in enumerate(A)]
S={'A':(A,('ar','de','en','fa','tr','tr>ar')),'B':(json.load(open('laengen/fair_fragen.json')),('ar','de')),'C':(json.load(open('hadith/fragen.json')),('ar','de'))}; O={}; T={}
for k,(Q,L) in S.items():
    for l in L: T[f'{k}|{l}']=[q[l] for q in Q]; O[f'{k}|{l}']=st.encode(['query: '+(suchtext(x) if l in ('ar','tr>ar') else x) for x in T[f'{k}|{l}']],batch_size=32,normalize_embeddings=True).astype(np.float32); print(k,l,O[f'{k}|{l}'].shape)
os.makedirs('messung',exist_ok=True); np.savez('messung/fragen.npz',**O); json.dump(T,open('messung/fragen.json','w'),ensure_ascii=False)
z=np.load(H+'vergleich/q5_nemotron-1b.npz'); print('gleich wie frueher (Kosinus min)',min((O['A|ar']*(z['ar']/np.linalg.norm(z['ar'],axis=1,keepdims=True))).sum(1)))
