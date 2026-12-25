"""Genaue Suche (ohne Index) ueber alle Eintraege auf den Grafikkarten: FP16 2048, int8 2048, int8 1024. Je Frage die besten 200."""
import sys,os,json,time,numpy as np,torch; sys.path.insert(0,'.'); import lauf_gemein as g
art,karte=sys.argv[1],sys.argv[2]; q=np.load('messung/fragen.npz'); K=list(q.files); Q=torch.tensor(np.concatenate([q[k] for k in K]),device=karte); D=1024 if '1024' in art else 2048; Q=torch.nn.functional.normalize(Q[:,:D],dim=1)
V=json.load(open('paket/vektoren.json'))['dateien']; V=[(x['datei'],x['start'],x['zeilen']) for x in V]; G=sum(x[2] for x in V); t=time.time()
def teile():
    if art=='fp16':
        for d,s,m in V:
            for v in range(0,m,g.SCHEIBE): yield s+v,np.load(f'shamela/vek/{d}-{v:07d}.npy')
    else:
        M=np.load(f'paket/index/flach_{D}.npy',mmap_mode='r')
        for a in range(0,G,250000): yield a,np.array(M[a:a+250000])
B=torch.full((len(Q),200),-9.,device=karte); I=torch.zeros((len(Q),200),dtype=torch.long,device=karte); n=0
for a,x in teile():
    X=torch.nn.functional.normalize(torch.from_numpy(x).to(karte).float(),dim=1); s,i=(Q@X.T).topk(min(200,len(X)),dim=1); s,j=torch.cat([B,s],1).topk(200,dim=1); I=torch.cat([I,i+a],1).gather(1,j); B=s; n+=len(x)
assert n==G==11773526; np.savez(f'messung/exakt_{art}.npz',**{'schluessel':np.array(K),'I':I.cpu().numpy(),'S':B.cpu().numpy()}); print(art,'fertig',n,int(time.time()-t),'s')
