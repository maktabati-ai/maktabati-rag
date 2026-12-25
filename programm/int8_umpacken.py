"""Schreibt die int8-Pakete platzsparend: Woerterbuchkodierung mit 256 Werten = genau ein Byte je Zahl. Inhalt wird gegen die flache Datei geprueft."""
import json,time,os,numpy as np,pyarrow as pa,pyarrow.parquet as pq,lauf_gemein as g
from concurrent.futures import ProcessPoolExecutor
P='paket/'
def f(x):
    o={}
    for D in (2048,1024):
        p=f"{P}vektoren_{D}_int8/{x['datei']}.parquet"; t=pq.read_table(p); M=np.load(f'{P}index/flach_{D}.npy',mmap_mode='r')[x['start']:x['start']+x['zeilen']]
        ids=pq.read_table(f"shamela/text/{x['datei']}.parquet",columns=['id'])['id'].to_pylist()
        T=pa.table({'id':pa.array(ids),'vector':pa.FixedSizeListArray.from_arrays(pa.array(np.array(M).reshape(-1)),D)})
        g.sicher(p,lambda h: pq.write_table(T,h,compression={'id':'zstd','vector.list.element':'none'},use_dictionary=['vector.list.element'],dictionary_pagesize_limit=1<<22,write_statistics=False,row_group_size=10000))
        R=pq.read_table(p); assert R['id'].to_pylist()==ids and np.array_equal(R['vector'].combine_chunks().flatten().to_numpy().reshape(-1,D),M); assert os.path.getsize(p)<x['zeilen']*(D*1.05+60)+200000,(p,os.path.getsize(p)); o[D]=g.summe(p)
    return o
if __name__=='__main__':
    t=time.time(); J=json.load(open(P+'vektoren.json'))
    with ProcessPoolExecutor(8) as e:
        for x,o in zip(J['dateien'],e.map(f,J['dateien'])): x['sha256_2048'],x['sha256_1024']=o[2048],o[1024]
    g.sicher_json(P+'vektoren.json',J); print('UMGEPACKT',int(time.time()-t),'s',flush=True)
