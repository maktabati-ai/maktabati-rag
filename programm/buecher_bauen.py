"""Buecherliste: ein Eintrag je Buch mit Rubrik, Epoche und Lage in der laufenden Nummerierung. era: pre_islamic, h0001_0300, h0301_0600, h0601_0900, h0901_1300, h1301_plus, contemporary, unknown."""
import json,os,sys
from concurrent.futures import ProcessPoolExecutor
import pyarrow.parquet as pq, numpy as np
V2=os.path.expanduser('~/rag/v2/'); SP=['book_id','title','author','death_year','category_id','category_ar','book_type','language']
def f(d):
    t=pq.read_table(f"{V2}shamela/text/{d['datei']}.parquet",columns=SP); b=t['book_id'].to_numpy(); s=np.flatnonzero(np.r_[True,b[1:]!=b[:-1]]); e=np.r_[s[1:],len(b)]
    return [dict(t.slice(int(x),1).to_pylist()[0],start=d['start']+int(x),ende=d['start']+int(y)) for x,y in zip(s,e)]
def era(r,neg):
    y=r['death_year']; a=r['author'] or ''
    if r['book_id'] in neg: return 'pre_islamic'
    if y is None: return 'unknown' if a in('','-') or a.startswith('مجهول') else 'contemporary'
    return next(n for g,n in ((300,'h0001_0300'),(600,'h0301_0600'),(900,'h0601_0900'),(1300,'h0901_1300'),(9999,'h1301_plus')) if y<=g)
if __name__=='__main__':
    D=[d for d in json.load(open(V2+'paket/vektoren.json'))['dateien'] if d['datei']!='koran']; neg={int(k) for k,m in json.load(open(V2+'ohne_todesjahr_meta.json')).items() if m['main_author_death_hijri']<0}; B=[]
    with ProcessPoolExecutor(16) as p:
        for L in p.map(f,D,chunksize=8):
            for r in L:
                if B and B[-1]['book_id']==r['book_id'] and B[-1]['ende']==r['start']: B[-1]['ende']=r['ende']
                else: B.append(r)
    ids=[r['book_id'] for r in B]; print('Buecher',len(set(ids)),'Stuecke',len(B),'Eintraege',sum(r['ende']-r['start'] for r in B))
    for r in B: r['era']=era(r,neg)
    json.dump(B,open('buecher.json','w'),ensure_ascii=False); import collections; print(collections.Counter(r['era'] for r in B)); k=1; 
    for a,b in zip(B,B[1:]): k+=a['category_id']!=b['category_id'] or a['ende']!=b['start']
    print('zusammenhaengende Rubrikbereiche',k)
