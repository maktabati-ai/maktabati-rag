"""Suche ueber den HNSW-Index: wie viel der genauen Suche findet er wieder, wie schnell? Danach Nachordnen mit den 2048er Vektoren."""
import numpy as np,time,sys
from usearch.index import Index
q=np.load('messung/fragen.npz'); K=list(q.files); Q=np.concatenate([q[k] for k in K]); i8=lambda a:np.rint(a*(127/np.abs(a).max(1,keepdims=True))).astype(np.int8)
n=lambda a:a/np.linalg.norm(a,axis=1,keepdims=True); Q1=i8(n(Q[:,:1024])); Q2=n(Q); X=np.load('messung/exakt_int8_1024.npz')['I']; F=np.load('messung/exakt_fp16.npz')['I']
def rec(I,T,k): return 100*np.mean([len(set(a[:k].tolist())&set(b[:k].tolist()))/k for a,b in zip(I,T)])
ix=Index(ndim=1024,metric='cos',dtype='i8',connectivity=24,enable_key_lookups=False,path='paket/index/shamela_1024.usearch',view=True); print(ix,flush=True); M=np.load('paket/index/flach_2048.npy',mmap_mode='r'); g=np.arange(len(Q)); np.random.default_rng(0).shuffle(g); E=g[:200]
for ef in (200,400,800,1600):
    ix.expansion_search=ef; t=time.time(); I=ix.search(Q1,200,threads=24).keys.astype(np.int64); dt=time.time()-t; z=[]
    for a in E: t=time.time(); ix.search(Q1[a],200,threads=1); z.append(time.time()-t)
    print(f'ef {ef:5d} wiedergefunden gegen genaue 1024er Suche Top10 {rec(I,X,10):.1f}% Top100 {rec(I,X,100):.1f}% | eine Frage, ein Kern: Median {1000*np.median(z):.1f} ms',flush=True)
    if ef in (400,800):
        t=time.time(); R=[]
        for a,r in enumerate(I): r=r[r>=0]; v=np.asarray(M[np.sort(r)]).astype(np.float32); s=(v@Q2[a])/np.linalg.norm(v,axis=1); R.append(np.pad(np.sort(r)[np.argsort(-s)],(0,200-len(r)),constant_values=-1))
        R=np.array(R); print(f'   nachgeordnet mit 2048 int8: gegen genaue FP16-Suche Top10 {rec(R,F,10):.1f}% Top100 {rec(R,F,100):.1f}% ({1000*(time.time()-t)/len(Q):.1f} ms je Frage)',flush=True)
        if ef==800: np.savez('messung/hnsw_Index 1024 klein.npz',I=I); np.savez('messung/hnsw_Index + 2048 gross.npz',I=R)
