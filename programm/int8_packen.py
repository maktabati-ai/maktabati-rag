"""int8-Pakete aus den FP16-Originalen. Je Vektor: (kuerzen auf D, normieren,) q = runden(v * 127 / max|v|). Vergleich immer mit Kosinus; keine Zusatzdatei noetig.
Gleiche Dateien und Reihenfolge wie text/. Dazu flache Arbeitsdateien fuer Index und Messung."""
import sys,os,json,glob,time,numpy as np; sys.path.insert(0,os.path.expanduser('~/rag/v2'))
import pyarrow as pa, pyarrow.parquet as pq, lauf_gemein as g
from concurrent.futures import ProcessPoolExecutor
Z='shamela/'; P='paket/'; DIM=(2048,1024); N=['koran']+[f'teil-{i:05d}' for i in range(486)]; FLACH={D:f'{P}index/flach_{D}.npy' for D in DIM}
def f(a):
    n,start=a; ids=pq.read_table(f'{Z}text/{n}.parquet',columns=['id'])['id']; m=len(ids); V=np.concatenate([np.load(f'{Z}vek/{n}-{v:07d}.npy') for v in range(0,m,g.SCHEIBE)]).astype(np.float32); assert V.shape==(m,2048); r={}
    for D in DIM:
        x=V[:,:D]; x=x/np.linalg.norm(x,axis=1,keepdims=True); q=np.rint(x*(127/np.abs(x).max(1,keepdims=True))).astype(np.int8); y=q.astype(np.float32); cos=(x*y).sum(1)/np.linalg.norm(y,axis=1); assert np.isfinite(cos).all() and cos.min()>.995,(n,D,cos.min())
        T=pa.table({'id':ids.combine_chunks(),'vector':pa.FixedSizeListArray.from_arrays(pa.array(q.reshape(-1)),D)}); p=f'{P}vektoren_{D}_int8/{n}.parquet'
        g.sicher(p,lambda h: pq.write_table(T,h,compression='none',use_dictionary=False,write_statistics=False,row_group_size=10000))
        R=pq.read_table(p); assert R['id'].to_pylist()==ids.to_pylist() and np.array_equal(R['vector'].combine_chunks().flatten().to_numpy().reshape(m,D),q)
        M=np.load(FLACH[D],mmap_mode='r+'); M[start:start+m]=q; M.flush(); r[D]=(float(cos.min()),float(cos.mean())); r[f's{D}']=g.summe(p)
    return n,start,m,r
if __name__=='__main__':
    t0=time.time(); L=[json.load(open(f'{Z}text/{n}.json'))['zeilen'] for n in N]; S=np.cumsum([0]+L); G=int(S[-1]); assert G==11773526
    for D in DIM: np.lib.format.open_memmap(FLACH[D],mode='w+',dtype=np.int8,shape=(G,D)).flush()
    with ProcessPoolExecutor(10) as e: R=list(e.map(f,zip(N,S[:-1].tolist())))
    g.sicher_json(P+'vektoren.json',dict(zeilen=G,dateien=[dict(datei=n,start=s,zeilen=m,sha256_2048=r['s2048'],sha256_1024=r['s1024']) for n,s,m,r in R]))
    for D in DIM: print(D,'kleinste Kosinus-Uebereinstimmung',min(r[D][0] for *_,r in R),'Mittel',np.average([r[D][1] for *_,r in R],weights=L))
    print('INT8 FERTIG',G,int(time.time()-t0),'s',flush=True)
