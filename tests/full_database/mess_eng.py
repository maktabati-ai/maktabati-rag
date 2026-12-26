"""Trefferquote, wenn die Suche richtig eingegrenzt ist: ganze Bibliothek, Epoche, Fachgebiet, Fachgebiet+Epoche, Verfasser, einzelnes Buch. Echtes Suchprogramm (kern.py). Aufruf: mess_eng.py shamela|openiti"""
import os,sys,json,time,numpy as np; W=sys.argv[1]; H=os.path.expanduser('~/rag/v2/'); os.chdir(H); os.environ['SHAMELA_DATA']=os.path.expanduser(f'~/rag/{W}-data'); sys.path[:0]=[H,os.path.expanduser('~/Shamela_Rebuild/skill/shamela-search/scripts')]
from kern import Suche,stichwort; from concurrent.futures import ThreadPoolExecutor; import pyarrow as pa,pyarrow.parquet as pq
T0=time.time(); S=Suche(12); BU={b['book_id']:b for b in S.B}; sh=lambda w,n:{tuple(w[i:i+n]) for i in range(max(1,len(w)-n+1))}; Q=[]
if W=='shamela':
    from text import putz
    A=json.load(open('../vergleich/fragen5.json')); zi={x['ziel']:x['zeile'] for x in json.load(open('kleintest/fragen.json'))}; v1={r['zeile']:r for r in pq.read_table('kleintest/v1.parquet').to_pylist()}; z=np.load('messung/fragen.npz')
    for i,x in enumerate(A): t=v1[zi[x['ziel']]]; Q.append(dict(b=t['book_id'],s=sh(stichwort(putz(t['text'])).split(),4),sp='ar',t={'orig':x['ar']},v={'orig':z['A|ar'][i],'de':z['A|de'][i]}))
    def treffer(w,q): s=sh(w,4); m=min(len(s),len(q['s'])); return m>=5 and len(s&q['s'])>=.5*m
else:
    z=np.load('messung_openiti/fragen.npz'); K={b['book_key']:b['book_id'] for b in S.B}
    for i,x in enumerate(json.load(open('messung_openiti/fragen_roh.json'))): Q.append(dict(b=K[x['buch']],s=sh(stichwort(x['beleg']).split(),3),sp=x['spr'],t={'orig':x['orig']},v={'orig':z['orig'][i],'de':z['de'][i]}))
    def treffer(w,q): return len(sh(w,3)&q['s'])>=.8*len(q['s'])
VF={}; [VF.setdefault(b['author'],[]).append(b['book_id']) for b in S.B if (b['author'] or '').strip(' -')]
def filt(q):
    b=BU[q['b']]; c=[b['category_id']]; e=[b['era']]; ohne=b['category_id'] in(None,41); k=dict(koran=False)
    return {'alles':{}, 'Epoche':dict(epochen=e,**k),'Fachgebiet':None if ohne else dict(rubriken=c,**k),'Fachgebiet+Epoche':None if ohne else dict(rubriken=c,epochen=e,**k),'Verfasser':dict(buecher=VF.get(b['author'],[q['b']]),**k),'Buch':dict(buecher=[q['b']],**k)}
FF=[filt(q) for q in Q]; NAM=list(FF[0]); L={}
def ber(f): return S.bereiche(**f) if f else None
def sw(a): i,n=a; f=FF[i][n]; return (i,n),[] if f is None else S.stichworte(Q[i]['t']['orig'],ber(f),150).tolist()
with ThreadPoolExecutor(12) as e: ST=dict(e.map(sw,[(i,n) for n in NAM for i in range(len(Q))]))
print(W,len(Q),'Fragen, Stichwort fertig',int(time.time()-T0),'s',flush=True)
for n in NAM:
    for i,q in enumerate(Q):
        f=FF[i][n]
        for l in('orig','de'):
            a=[] if f is None else S.bedeutung(q['v'][l],ber(f),150)[0].tolist(); L[n,l,i]=a[:10]
            if l=='orig': L[n,'orig+St',i]=[x for x,_ in S.verbund([y for y in(a,ST[i,n]) if len(y)])][:10]
    print(n,int(time.time()-T0),'s',flush=True)
need=np.unique([x for v in L.values() for x in v]); TX={}
def lade(j):
    d=S.D[j]; k=need[(need>=d['start'])&(need<d['start']+d['zeilen'])]; return {} if not len(k) else {int(i):stichwort(t).split() for i,t in zip(k,pq.read_table(S.C.text_file(d['datei']),columns=['text_search'])['text_search'].take(pa.array(k-d['start'])).to_pylist())}
with ThreadPoolExecutor(8) as e: [TX.update(x) for x in e.map(lade,range(len(S.D)))]
R={k:next((p for p,i in enumerate(v,1) if treffer(TX[i],Q[k[2]])),99) for k,v in L.items()}
json.dump([[*k,r] for k,r in R.items()],open(f'messung/eng_{W}.json','w')); rng=np.random.default_rng(0)
gr=[np.median([sum(b-a for a,b in ber(f[n])) if f[n] else S.N for f in FF if f[n] is not None]) for n in NAM]
for sp in('ar','fa'):
    J=[i for i,q in enumerate(Q) if q['sp']==sp]
    if not J: continue
    print(f'\n{W}, {sp}: {len(J)} Fragen, Platz1 / Top10 (ohne Fachgebiet: {sum(FF[i]["Fachgebiet"] is None for i in J)}, zaehlen als Fehler)')
    for l in('orig+St','orig','de'):
        for n,g in zip(NAM,gr):
            x=np.array([R[n,l,i] for i in J]); d=(x<=10)*1.-(np.array([R['alles',l,i] for i in J])<=10); b=d[rng.integers(0,len(d),(3000,len(d)))].mean(1)*100
            print(f'  {l:8s}{n:18s}{100*(x<=1).mean():4.0f} / {100*(x<=10).mean():3.0f}   Gewinn {100*d.mean():+.0f} [{np.quantile(b,.025):+.0f}; {np.quantile(b,.975):+.0f}]   Median Eintraege {int(g):,}')
if W=='openiti':
    print('\nFachgebiet nach Herkunft, arabisch orig+St')
    for h in('openiti','shamela','modell'): J=[i for i,q in enumerate(Q) if q['sp']=='ar' and BU[q['b']]['category_source']==h]; print(f'  {h} {len(J)}:',*(f"{n} {100*np.mean([R[n,'orig+St',i]<=10 for i in J]):.0f}" for n in('alles','Fachgebiet')))
print('fertig',int(time.time()-T0),'s')
