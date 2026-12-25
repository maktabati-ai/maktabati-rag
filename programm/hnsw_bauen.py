"""HNSW-Index (usearch, Kosinus, int8) ueber die 1024er Vektoren. Schluessel = laufende Nummer wie im Stichwortindex. Bei der Suche von der SSD lesbar (view)."""
import numpy as np, time, os
from usearch.index import Index
M=np.load('paket/index/flach_1024.npy',mmap_mode='r'); G=len(M); assert G==11773526; Z='paket/index/shamela_1024.usearch'
i=Index(ndim=1024,metric='cos',dtype='i8',connectivity=24,expansion_add=200,enable_key_lookups=False); t=time.time()
for a in range(0,G,200000):
    b=min(G,a+200000); i.add(np.arange(a,b,dtype=np.uint64),np.array(M[a:b]),threads=30); print(b,f'{b/(time.time()-t):.0f}/s',flush=True)
assert len(i)==G; i.save(Z+'.bau'); os.replace(Z+'.bau',Z); print('HNSW FERTIG',int(time.time()-t),'s',os.path.getsize(Z)/1e9,'GB',flush=True)
