"""One-time preparation after the download: checks the files and builds the search files in DATA/index.
python prepare.py            small version (1024) with keyword index
python prepare.py --large    also uses the 2048 vectors
python prepare.py --hnsw     also builds the fast index for the whole library (needs about 15 GB more disk space; 33 minutes with 30 threads on our machine)
python prepare.py --parts 3  trial with the Quran and the first 3 files
Finished steps are kept, so it can be started again after an interruption."""
import argparse,json,os,signal,sqlite3,sys,time
import numpy as np, pyarrow.parquet as pq
from concurrent.futures import ProcessPoolExecutor
from textnorm import stichwort
import config as C
from words import say,num
TOTAL=11773526
def words(n):
    q=n=='quran'; t=pq.read_table(C.text_file(n),columns=['text_search']+([] if q else ['book_id'])); return n,[stichwort(x) for x in t['text_search'].to_pylist()],['quran']*len(t) if q else [f'b{x}' for x in t['book_id'].to_pylist()]
def flat(F,N,dim,out):
    if os.path.exists(out): return None
    M=np.lib.format.open_memmap(out+'.tmp','w+',np.int8,(N,dim))
    for d in F:
        v=pq.read_table(os.path.join(C.DATA,f'vectors_{dim}_int8',d['datei']+'.parquet')); i=pq.read_table(C.text_file(d['datei']),columns=['id'])
        if v['id'].combine_chunks()!=i['id'].combine_chunks(): sys.exit(f"{d['datei']}: vectors and texts do not belong together")
        M[d['start']:d['start']+d['zeilen']]=v['vector'].combine_chunks().values.to_numpy().reshape(-1,dim)
    M.flush(); del M; os.replace(out+'.tmp',out); print(say('finished: {x}',x=os.path.basename(out)),flush=True)
def keywords(F,N,threads):
    if os.path.exists(C.KEYWORDS): return None
    tmp=C.KEYWORDS+'.tmp'
    if os.path.exists(tmp): os.remove(tmp)
    c=sqlite3.connect(tmp,isolation_level=None); c.executescript("pragma page_size=8192; pragma journal_mode=off; pragma synchronous=off; pragma cache_size=-1000000; create virtual table t using fts5(x,b,content='',tokenize='unicode61'); insert into t(t,rank) values('hashsize',500000000);"); n0=0; t0=time.time()
    with ProcessPoolExecutor(threads,initializer=signal.signal,initargs=(signal.SIGINT,signal.SIG_DFL)) as e:      # Ctrl+C ends the helpers without a long error text
        for a in range(0,len(F),2*threads):                       # small groups keep memory low
            for n,x,b in e.map(words,[d['datei'] for d in F[a:a+2*threads]]):
                c.execute('begin'); c.executemany('insert into t(rowid,x,b) values(?,?,?)',zip(range(n0,n0+len(x)),x,b)); c.execute('commit'); n0+=len(x)
            print(say('keyword index: {a} of {n}',a=num(n0),n=num(N))+f' ({time.time()-t0:.0f} s)',flush=True)
    assert n0==N; c.execute("insert into t(t) values('optimize')"); c.close(); os.replace(tmp,C.KEYWORDS); print(say('finished: {x}',x=os.path.basename(C.KEYWORDS)),flush=True)
def hnsw(N,threads):
    if os.path.exists(C.HNSW): return None
    from usearch.index import Index
    M=np.load(C.FLAT1,mmap_mode='r'); i=Index(ndim=1024,metric='cos',dtype='i8',connectivity=24,expansion_add=200,enable_key_lookups=False); t=time.time()
    for a in range(0,N,200000): b=min(N,a+200000); i.add(np.arange(a,b,dtype=np.uint64),np.array(M[a:b]),threads=threads); print(f'index {b:,} of {N:,} ({time.time()-t:.0f} s)',flush=True)
    i.save(C.HNSW+'.tmp'); os.replace(C.HNSW+'.tmp',C.HNSW); print(say('finished: {x}',x=os.path.basename(C.HNSW)),flush=True)
if __name__=='__main__':
    sys.excepthook=lambda t,v,b:None if t is KeyboardInterrupt else sys.__excepthook__(t,v,b)
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('--large',action='store_true'); p.add_argument('--hnsw',action='store_true'); p.add_argument('--parts',type=int); p.add_argument('--threads',type=int,default=max(1,(os.cpu_count() or 4)-2)); a=p.parse_args()
    L=C.names(a.parts); need=['vectors_1024_int8']+(['vectors_2048_int8'] if a.large else []); miss=[f'{o}/{n}.parquet' for o in ['text']+need for n in L if not os.path.exists(os.path.join(C.DATA,o,n+'.parquet'))]
    if miss: sys.exit(f'{len(miss)} files are missing in {C.DATA}, for example {miss[:3]}')
    os.makedirs(C.INDEX,exist_ok=True); F=[]; s=0
    for n in L: z=pq.read_metadata(C.text_file(n)).num_rows; F.append({'datei':n,'start':s,'zeilen':z}); s+=z
    if a.parts is None and s!=(max([6236]+[b['ende'] for b in json.load(open(C.OWN,encoding='utf-8'))]) if os.path.exists(C.OWN) else TOTAL): sys.exit(f'{s:,} entries found, another number expected. Was the download complete?')
    if os.path.exists(C.FILES) and json.load(open(C.FILES))['files']!=F: sys.exit(f'{C.INDEX} was built from other files. Use another folder or remove it yourself.')
    json.dump({'files':F},open(C.FILES,'w')); flat(F,s,1024,C.FLAT1)
    if a.large: flat(F,s,2048,C.FLAT2)
    keywords(F,s,min(a.threads,24))
    if a.hnsw: hnsw(s,a.threads)
    print(say('finding the tafsir of every verse ...'),flush=True)
    from kern import Suche; from tafsir import Tafsir; Tafsir(Suche(min(a.threads,8))).load()
    print(say('{n} entries are ready.',n=num(s)))
