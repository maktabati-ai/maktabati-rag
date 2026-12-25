import json,os,numpy as np,pyarrow.parquet as pq
O=os.path.expanduser('~/rag/vergleich/'); K=pq.read_table(O+'korpus.parquet',columns=['zeile','book_id']).to_pylist(); Q=json.load(open(O+'fragen.json'))
def gut(z): return {z}|{j for j in (z-1,z+1) if 0<=j<len(K) and K[j]['book_id']==K[z]['book_id'] and abs(K[j]['zeile']-K[z]['zeile'])==1}
G=[gut(q['ziel']) for q in Q]; X=np.load(O+'vek_nemotron-1b_ohne.npy').astype(np.float32); q=np.load(O+'q_nemotron-1b.npz')
n=lambda a:a/np.linalg.norm(a,axis=1,keepdims=True)
def f(S):
    T=np.argpartition(-S,10,axis=1)[:,:10]; T=np.take_along_axis(T,np.argsort(-np.take_along_axis(S,T,1),axis=1),1)
    r=np.array([next((k for k,i in enumerate(l,1) if int(i) in g),999) for l,g in zip(T,G)]); return f"P1 {100*(r==1).mean():.1f} Top10 {100*(r<=10).mean():.1f} MRR {np.where(r<=10,1/r,0).mean():.3f}"
for d in (2048,1024,768,512,256):
    A=n(X[:,:d]); s=np.abs(A).max(0)/127; I=np.round(A/s).astype(np.int8).astype(np.float32)*s; b=np.sign(A)
    for l in ('ar','de'):
        k=n(q[l][:,:d]); sb=k@b.T; c=np.argpartition(-sb,100,axis=1)[:,:100]; R=np.full_like(sb,-9.); np.put_along_axis(R,c,np.take_along_axis(k@I.T,c,1),1)
        print(d,l,'| voll',f(k@A.T),f'| int8 ({d} Byte)',f(k@I.T),f'| binaer {d//8} Byte + int8-Nachsortieren',f(R),flush=True)
