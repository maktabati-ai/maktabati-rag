"""Stichwortsuche nur in Rubrik bzw. Fachgruppe des Zielbuchs."""
import json,sys,time,os,numpy as np; from concurrent.futures import ProcessPoolExecutor; import multiprocessing as mp
from gruppen import VON,G
s=None
def f(a):
    global s
    if s is None:
        from kern import Suche; s=Suche(kerne=1,gross=False)
    x,r=a; I=s.stichworte(x,s.bereiche(r,koran=False)); return np.pad(I,(0,200-len(I)),constant_values=-1)
if __name__=='__main__':
    V2=os.path.expanduser('~/rag/v2/messung/'); T=json.load(open(V2+'fragen.json')); Z=json.load(open(V2+'zielrubrik.json')); t=time.time(); J=[]
    for n,g in (('Rubrik',lambda r:[r]),('Gruppe',lambda r:G[VON[r]])): J+=[(n,k,[(x,g(r)) for x,r in zip(T[k],Z[k[0]])]) for k in ('A|ar','B|ar','C|ar','A|tr>ar')]
    with ProcessPoolExecutor(12,mp_context=mp.get_context('spawn')) as e:
        R={(n,k):list(e.map(f,L,chunksize=4)) for n,k,L in J}
    np.savez(V2+'filter_stichwort.npz',**{f'{n}|{k}':np.array(L) for (n,k),L in R.items()}); print('Stichwort fertig',int(time.time()-t),'s',flush=True)
