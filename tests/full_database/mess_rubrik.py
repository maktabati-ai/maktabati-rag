"""Genaue Suche (int8 2048) nur in der Rubrik des Zielbuchs. Nimmt an, dass die Rubrik richtig gewaehlt wurde."""
import json,sys,os,time,numpy as np,torch,pyarrow.parquet as pq; sys.path.insert(0,'.')
V=json.load(open('paket/vektoren.json'))['dateien']; C=np.full(sum(x['zeilen'] for x in V),-1,np.int32); BK={}; NAME={}
for x in V:
    if x['datei']=='koran': continue
    t=pq.read_table(f"shamela/text/{x['datei']}.parquet",columns=['book_id','category_id','category_ar']); c=t['category_id'].to_numpy(); C[x['start']:x['start']+x['zeilen']]=c
    u,i=np.unique(t['book_id'].to_numpy(),return_index=True); n=t['category_ar'].take(i).to_pylist(); [(BK.__setitem__(int(b),int(c[j])),NAME.__setitem__(int(c[j]),m)) for b,j,m in zip(u,i,n)]
u,n=np.unique(C,return_counts=True); print(len(u)-1,'Rubriken'); [print(int(a),NAME.get(int(a),'Koran'),int(b)) for a,b in sorted(zip(u,n),key=lambda z:-z[1])[:45]]
H=os.path.expanduser('~/rag/'); A=json.load(open(H+'vergleich/fragen5.json')); zi={x['ziel']:x['zeile'] for x in json.load(open('kleintest/fragen.json'))}; v={r['zeile']:r['book_id'] for r in pq.read_table('kleintest/v1.parquet',columns=['zeile','book_id']).to_pylist()}
Z={'A':[v[zi[x['ziel']]] for x in A],'B':[x['book_id'] for x in json.load(open('laengen/fair_fragen.json'))],'C':[x['book_id'] for x in json.load(open('hadith/fragen.json'))]}
q=np.load('messung/fragen.npz'); K=list(q.files); d='cuda:1'; Q=torch.tensor(np.concatenate([q[k] for k in K]),device=d); qc=torch.tensor(np.concatenate([[BK[int(b)] for b in Z[k[0]]] for k in K]),device=d); CC=torch.tensor(C,device=d)
M=np.load('paket/index/flach_2048.npy',mmap_mode='r'); B=torch.full((len(Q),200),-9.,device=d); I=torch.zeros((len(Q),200),dtype=torch.long,device=d); t=time.time()
for a in range(0,len(M),250000):
    X=torch.nn.functional.normalize(torch.from_numpy(np.array(M[a:a+250000])).to(d).float(),dim=1); S=Q@X.T; S.masked_fill_(qc[:,None]!=CC[a:a+len(X)][None],-9.); s,i=S.topk(200,dim=1); s,j=torch.cat([B,s],1).topk(200,dim=1); I=torch.cat([I,i+a],1).gather(1,j); B=s
np.savez('messung/exakt_nur_Rubrik.npz',I=I.cpu().numpy()); print('fertig',int(time.time()-t),'s')
