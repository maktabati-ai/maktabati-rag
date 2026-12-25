"""Listen mischen: Filter + Stichwort + Bonus, in derselben Form wie exakt_*.npz."""
import os,json,numpy as np; from kern import Suche,V2
P=V2+'messung/'; q=np.load(P+'fragen.npz'); K=list(q.files); W=np.load(P+'filter_stichwort.npz'); s=Suche.__new__(Suche); s.B=json.load(open('buecher.json')); s.bstart=np.array([b['start'] for b in s.B]); E={n:np.load(P+f'exakt_{f}.npz')['I'] for n,f in (('Rubrik','nur_Rubrik'),('Gruppe','Gruppe'))}
def bau(n,bonus):
    o=0; R=[]
    for k in K:
        for i in range(len(q[k])):
            L=[E[n][o+i]]; 
            if f'{n}|{k}' in W.files: L.append(W[f'{n}|{k}'][i])
            r=[a for a,_ in s.verbund([[int(y) for y in x if y>=0] for x in L],bonus)][:200]; R.append(r+[-1]*(200-len(r)))
        o+=len(q[k])
    return np.array(R)
for n,b,z in (('Rubrik','aus','Rubrik+St'),('Gruppe','aus','Gruppe+St'),('Gruppe','leicht','Gruppe+St+leicht'),('Gruppe','stark','Gruppe+St+stark')): np.savez(P+f'exakt_{z}.npz',I=bau(n,b)); print(z,flush=True)
