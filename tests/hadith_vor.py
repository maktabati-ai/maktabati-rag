import sys,os,glob,json,random; os.chdir(os.path.expanduser('~/rag/v2'))
sys.path.insert(0,os.path.expanduser('~/rag/v2')); import text, pyarrow as pa, pyarrow.parquet as pq
from hadith_pruefung import markiere
from concurrent.futures import ProcessPoolExecutor
def f(d):
    m,S,F=text.lies_shamela(d); m['book_id']=int(m['book_id']); k=lambda A:[dict(text_search=x['text_search'],kopf=text.kopf(x),n_tokens=x['n_tokens'],book_id=m['book_id'],hadith_no=x['hadith_no']) for x in A]
    a=k(text.abschnitte(m,S,'text')); w=text.suchtext('\n'.join(s.text for s in S)).split(); markiere(m,S); return a,k(text.abschnitte(m,S,'text')),(m['book_id'],w)
if __name__=='__main__':
    R=[r for r in json.load(open('hadith_buecher.json')) if r.get('klasse')=='klar']; random.seed(5); ids=[1458,1481,683,8151,1220,1637,5413,6494]+[r['id'] for r in random.sample([r for r in R if r['worte']<400000],32)]
    with ProcessPoolExecutor(24) as p: X=list(p.map(f,[glob.glob(os.path.expanduser(f'~/rag/shamela_quelle/06*/{i}__*'))[0] for i in dict.fromkeys(ids)]))
    for n,i in (('normal',0),('hadith',1)): T=[y for x in X for y in x[i]]; pq.write_table(pa.Table.from_pylist(T),f'hadith/{n}.parquet'); print(n,len(T),sum(t['n_tokens'] for t in T))
    W=[x[2] for x in X if len(x[2][1])>800]; r=random.Random(9); g=[len(w)**.5 for b,w in W]; o=[]
    for i in range(520): b,w=r.choices(W,g)[0]; s=r.randrange(0,len(w)-350); o.append(dict(nr=i,book_id=b,text=' '.join(w[s:s+350])))
    json.dump(o,open('hadith/stellen.json','w'),ensure_ascii=False)
