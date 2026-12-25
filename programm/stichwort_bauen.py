"""Stichwortindex (SQLite FTS5, BM25) aus derselben Liste wie die Vektoren. rowid = laufende Nummer: Koran zuerst, dann teil-00000 ...
Spalte x = stichwort(text_search) (ohne Vokalzeichen, Buchstaben vereinheitlicht), Spalte b = Buchkennung fuer den Filter. Ohne gespeicherten Text (content='')."""
import sys,os,glob,json,time,sqlite3; sys.path.insert(0,os.path.expanduser('~/rag/v2'))
import pyarrow.parquet as pq
from concurrent.futures import ProcessPoolExecutor
from text import stichwort
Z='shamela/text/'; ZIEL='paket/index/shamela_stichwort.db'; N=['koran']+[f'teil-{i:05d}' for i in range(486)]
def f(n):
    k=n=='koran'; t=pq.read_table(f'{Z}{n}.parquet',columns=['id','text_search']+([] if k else ['book_id','kind']))
    b=['quran']*len(t) if k else [f'b{x}' for x in t['book_id'].to_pylist()]; a=['ayah']*len(t) if k else t['kind'].to_pylist()
    return n,t['id'].to_pylist(),[stichwort(x) for x in t['text_search'].to_pylist()],b,a
if __name__=='__main__':
    tmp=ZIEL+'.bau'
    if os.path.exists(tmp): os.remove(tmp)
    c=sqlite3.connect(tmp,isolation_level=None); c.executescript("pragma page_size=8192; pragma journal_mode=off; pragma synchronous=off; pragma cache_size=-4000000; create table zeile(n integer primary key,id text,datei text,buch text,art text); create virtual table t using fts5(x,b,content='',tokenize='unicode61'); insert into t(t,rank) values('hashsize',1000000000);")
    n0=0; t0=time.time(); it=iter(N); W=24; L=[]
    with ProcessPoolExecutor(W) as e:
        for n in it:
            L.append(e.submit(f,n))
            if len(L)>=40 or n==N[-1]:
                while L and (len(L)>=40 or n==N[-1]):
                    d,ids,x,b,a=L.pop(0).result(); r=range(n0,n0+len(ids)); c.execute('begin'); c.executemany('insert into zeile values(?,?,?,?,?)',zip(r,ids,[d]*len(ids),b,a)); c.executemany('insert into t(rowid,x,b) values(?,?,?)',zip(r,x,b)); c.execute('commit'); n0+=len(ids); print(d,n0,f'{n0/(time.time()-t0):.0f}/s',flush=True)
    c.execute("insert into t(t) values('optimize')"); print('optimiert',int(time.time()-t0),flush=True)
    c.execute("create unique index zeile_id on zeile(id)"); assert n0==11773526==c.execute('select count(*) from zeile').fetchone()[0]; c.execute("insert into t(t) values('integrity-check')"); c.close(); os.replace(tmp,ZIEL); print('FERTIG',n0,int(time.time()-t0),'s',os.path.getsize(ZIEL)/1e9,'GB',flush=True)
