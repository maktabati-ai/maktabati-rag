"""Parts of the libraries. Downloads only the data files that contain matching books, keeps the matching entries and deletes the rest at once.
python package.py shamela classical FOLDER      Finished files are kept, so it can be started again after an interruption."""
import json,os,shutil,sqlite3,sys
from concurrent.futures import ThreadPoolExecutor
from words import say,num
HERE=os.path.dirname(os.path.abspath(__file__)); DATASET={'shamela':'Maktabati/shamela-v2','openiti':'Maktabati/openiti-v2'}; QURAN=6236; VEC='vectors_1024_int8'
upto=lambda y:lambda b:bool(b['death_year']) and b['death_year']<=y
PACKAGES={'classical':upto(1300),'early':upto(600),'hadith':lambda b:b['category_id'] in (3,6,7),'quran':lambda b:False}      # authors who died up to 1300 or 600 AH; tafsir, hadith collections and commentaries; only the Quran (when only the other library is wanted)
def books(lib):
    if lib=='shamela': return sorted(json.load(open(os.path.join(HERE,'books.json'),encoding='utf-8')),key=lambda b:b['start'])
    d=json.load(open(os.path.join(HERE,'books_openiti.json'),encoding='utf-8')); return [dict(zip(d['columns'],r)) for r in d['rows']]
def files(lib): return json.load(open(os.path.join(HERE,f'files_{lib}.json')))
def choose(lib,name,out=None):
    """The books of a package. Any other name is a choice of the user, stored in the folder out."""
    if name=='quran': return []
    B=books(lib)
    if name=='all': return B
    if name in PACKAGES: return [b for b in B if PACKAGES[name](b)]
    w=set(json.load(open(os.path.join(out,'selection.json')))); return [b for b in B if b['book_id'] in w]
def gb(L): return sum(b['ende']-b['start'] for b in L)*3.0e-6      # space on the disk when finished
def file_books(L,F):
    """Which of these books stand in which data file."""
    return {f['datei']:tuple(b['book_id'] for b in L if b['start']<f['start']+f['zeilen'] and b['ende']>f['start']) for f in F}
def build(lib,name,out,old=None):
    """old: folder of an earlier choice. Files with the same books are taken from there instead of downloading them again."""
    os.environ['HF_HUB_DISABLE_PROGRESS_BARS']='1'
    import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
    from huggingface_hub import hf_hub_download,HfApi
    rev=HfApi().dataset_info(DATASET[lib]).sha; L=choose(lib,name,out); ids=pa.array([b['book_id'] for b in L],pa.int64()); tmp=os.path.join(out,'download'); mark=os.path.join(out,'package.json')
    if os.path.exists(mark) and json.load(open(mark))['revision']!=rev: rev=json.load(open(mark))['revision']      # an interrupted download goes on with the same version
    for d in ('text',VEC,'extra'): os.makedirs(os.path.join(out,d),exist_ok=True)
    json.dump({'id':name,'books':len(L),'revision':rev},open(mark,'w'))
    def get(path): return hf_hub_download(DATASET[lib],path,repo_type='dataset',revision=rev,local_dir=tmp)
    if lib!='shamela':                                         # the short list is only for choosing, the full details come with the data
        full={b['book_id']:b for b in json.load(open(get('books.json'),encoding='utf-8'))}
        if any(full[b['book_id']]['start']!=b['start'] or full[b['book_id']]['ende']!=b['ende'] for b in L): sys.exit('The library has changed. Please download the search program again.')
        L=[full[b['book_id']] for b in L]
    F=files(lib); now=file_books(L,F); before={}
    try:
        k=json.load(open(os.path.join(old,'package.json'))) if old and os.path.abspath(old)!=os.path.abspath(out) else {}
        if k.get('revision')==rev: before=file_books(choose(lib,k['id'],old),F)
    except (OSError,ValueError): pass
    want=[]
    for f in F:
        n=sum(max(0,min(b['ende'],f['start']+f['zeilen'])-max(b['start'],f['start'])) for b in L)
        if f['datei']=='quran' or n: want.append((f['datei'],n or QURAN))
    done=[0]
    def one(w):
        f,n=w; o=[os.path.join(out,d,f+'.parquet') for d in ('text',VEC)]
        if not all(map(os.path.exists,o)) and before.get(f)==now[f]:
            for x in o:
                q=os.path.join(old,os.path.relpath(x,out))
                if os.path.exists(q): shutil.copy(q,x+'.tmp'); os.replace(x+'.tmp',x)
        if not all(map(os.path.exists,o)):
            p=[get(f'{d}/{f}.parquet') for d in ('text',VEC)]; t,v=map(pq.read_table,p)
            if t['id'].combine_chunks()!=v['id'].combine_chunks(): sys.exit(f'{f}: vectors and texts do not belong together')
            if f!='quran': m=pc.is_in(t['book_id'],value_set=ids.cast(t.schema.field('book_id').type)); t,v=t.filter(m),v.filter(m)
            if len(t)!=n: sys.exit(f'{f}: {len(t)} entries found, {n} expected')
            for x,y in zip((t,v),o): pq.write_table(x,y+'.tmp',compression='zstd',row_group_size=10000); os.replace(y+'.tmp',y)
            for x in p: os.remove(x)
        done[0]+=1
        if done[0]%10==0 or done[0]==len(want): print('     '+say('{a} of {n} files',a=done[0],n=len(want)),flush=True)
    with ThreadPoolExecutor(4) as e: list(e.map(one,want))
    s=np.array([b['start'] for b in L]); N=[]; n=QURAN
    for b in L: m=b['ende']-b['start']; N.append(dict(b,start=n,ende=n+m)); n+=m
    x=os.path.join(out,'extra','isnad.db'); shutil.copy(get('extra/isnad.db'),x+'.tmp'); d=sqlite3.connect(x+'.tmp')      # chains of narrators: new numbers, chains of missing books removed
    def number(k):
        i=int(np.searchsorted(s,k,side='right'))-1; return N[i]['start']+k-L[i]['start'] if i>=0 and k<L[i]['ende'] else None
    R=[(number(k),i) for i,k in d.execute('SELECT rowid,n FROM chain')]; d.executemany('UPDATE chain SET n=? WHERE rowid=?',[r for r in R if r[0] is not None]); d.executemany('DELETE FROM chain WHERE rowid=?',[(i,) for k,i in R if k is None])
    d.execute("UPDATE info SET v=? WHERE k='entries'",(n,)); d.commit(); d.execute('VACUUM'); d.close(); os.replace(x+'.tmp',x)
    json.dump(N,open(os.path.join(out,'books.json.tmp'),'w',encoding='utf-8'),ensure_ascii=False); os.replace(os.path.join(out,'books.json.tmp'),os.path.join(out,'books.json')); shutil.rmtree(tmp); print('     '+say('{n} books',n=num(len(L))),flush=True)
if __name__=='__main__': build(*sys.argv[1:4])
