"""Genaue Suche (2048 int8) nur in der Fachgruppe des Zielbuchs, alle 4.486 Fragen."""
import json,os,time,numpy as np,torch,pyarrow.parquet as pq; from gruppen import VON,G
V2=os.path.expanduser('~/rag/v2/'); H=os.path.expanduser('~/rag/'); B=json.load(open('buecher.json')); os.chdir(V2); N=11773526; GN=list(G); C=np.full(N,-1,np.int32); bk={}
for b in B: C[b['start']:b['ende']]=GN.index(VON[b['category_id']]); bk[b['book_id']]=b['category_id']
A=json.load(open(H+'vergleich/fragen5.json')); zi={x['ziel']:x['zeile'] for x in json.load(open('kleintest/fragen.json'))}; v={r['zeile']:r['book_id'] for r in pq.read_table('kleintest/v1.parquet',columns=['zeile','book_id']).to_pylist()}
Z={'A':[v[zi[x['ziel']]] for x in A],'B':[x['book_id'] for x in json.load(open('laengen/fair_fragen.json'))],'C':[x['book_id'] for x in json.load(open('hadith/fragen.json'))]}
json.dump({k:[bk[int(b)] for b in L] for k,L in Z.items()},open('messung/zielrubrik.json','w'))
q=np.load('messung/fragen.npz'); K=list(q.files); d='cuda:1'; Q=torch.tensor(np.concatenate([q[k] for k in K]),device=d); qc=torch.tensor(np.concatenate([[GN.index(VON[bk[int(b)]]) for b in Z[k[0]]] for k in K]),device=d); CC=torch.tensor(C,device=d)
M=np.load('paket/index/flach_2048.npy',mmap_mode='r'); W=torch.full((len(Q),200),-9.,device=d); I=torch.zeros((len(Q),200),dtype=torch.long,device=d); t=time.time()
for a in range(0,N,250000):
    X=torch.nn.functional.normalize(torch.from_numpy(np.array(M[a:a+250000])).to(d).float(),dim=1); S=Q@X.T; S.masked_fill_(qc[:,None]!=CC[a:a+len(X)][None],-9.); s,i=S.topk(200,dim=1); s,j=torch.cat([W,s],1).topk(200,dim=1); I=torch.cat([I,i+a],1).gather(1,j); W=s
np.savez('messung/exakt_Gruppe.npz',I=I.cpu().numpy()); print('Vektoren fertig',int(time.time()-t),'s',flush=True)
