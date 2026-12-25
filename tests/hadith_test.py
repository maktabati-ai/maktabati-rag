import sys,os,glob,json,random,collections,statistics as st
sys.path.insert(0,os.path.expanduser('~/rag/v2')); import text
from hadith_pruefung import markiere
from concurrent.futures import ProcessPoolExecutor
def f(d):
    m,S,F=text.lies_shamela(d); m['book_id']=int(m['book_id']); alt=len(text.abschnitte(m,S,'text')); markiere(m,S); H=[s.h for s in S if s.h is not None]; A=text.abschnitte(m,S,'text')
    n=lambda t:''.join(t.split()); a=n(''.join(s.text for s in S)); b=n(''.join(x['text'][x['overlap_chars']:] for x in A)); g=[x for x in A if x['hadith_no'] is not None]
    lauf=sum(1 for i,x in enumerate(g) if not i or g[i-1]['hadith_no']!=x['hadith_no'] or g[i-1]['seq']!=x['seq']-1)
    return dict(b=d.split('/')[-1][:42],hadithe=len(H),alt=alt,neu=len(A),mit_nr=len(g),geteilt=len(g)-lauf,voll=round(100*len(b)/len(a),2),dopp=len(A)-len({x['id'] for x in A}),mx=max(x['n_tokens'] for x in A),med=int(st.median(x['n_tokens'] for x in g)) if g else 0,klein=sum(x['n_tokens']<20 for x in A)),[x for x in A if x['hadith_no'] in (1,2)][:2]
if __name__=='__main__':
    R=[r for r in json.load(open('hadith_buecher.json')) if r.get('klasse')=='klar']; random.seed(5); ids=[1458,1481,683,8151,1220,1637,5413,6494]+[r['id'] for r in random.sample([r for r in R if r['worte']<400000],32)]
    D=[glob.glob(os.path.expanduser(f'~/rag/shamela_quelle/06*/{i}__*'))[0] for i in ids]
    with ProcessPoolExecutor(24) as p: X=list(p.map(f,D))
    for r,_ in X[:14]: print(r)
    T=[r for r,_ in X]; print('Summe',{k:sum(r[k] for r in T) for k in ('hadithe','alt','neu','mit_nr','geteilt','dopp','klein')},'Text min %',min(r['voll'] for r in T),'max Token',max(r['mx'] for r in T))
    for x in X[0][1]+X[1][1][:1]: print('\n',x['title'][:40],'| Nr',x['hadith_no'],'|',x['citation'],'|',x['chapter'][:80],'|',x['n_tokens'],'\n',x['text'][:330])
