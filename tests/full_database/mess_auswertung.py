"""Trefferquote an der ganzen Datenbank. A: 348 Fragen, richtige Stelle (Buch+Seite+Wortlaut) bzw. gleicher Wortlaut in irgendeiner Ausgabe. B/C: Beleg in den ersten N Token der Treffer."""
import sys,os,json,glob,collections,numpy as np,pyarrow.parquet as pq,pyarrow as pa; sys.path.insert(0,'.'); from text import stichwort,putz
H=os.path.expanduser('~/rag/'); V=json.load(open('paket/vektoren.json'))['dateien']; ST=np.array([x['start'] for x in V]); q=np.load('messung/fragen.npz'); K=list(q.files); AB=dict(zip(K,np.cumsum([0]+[len(q[k]) for k in K])[:-1].tolist())); LEN={k:len(q[k]) for k in K}
D={os.path.basename(p)[6:-4]:np.load(p)['I'] for p in glob.glob('messung/exakt_*.npz')}; D.update({os.path.basename(p)[5:-4]:np.load(p)['I'] for p in glob.glob('messung/hnsw_*.npz')})
D={n:x for n,x in D.items() if n in os.environ.get('NUR',','.join(D)).split(',')}
W={(k,gr):np.load(p)['I'] for k in K for gr in os.environ.get('GR','0.02,0.05,0.1,1.0').split(',') if os.path.exists(p:=f"messung/voll_{gr}_{k.replace('|','_').replace('>','_')}.npz")}
def rrf(a,b):
    o=[]
    for x,y in zip(a,b):
        s=collections.defaultdict(float)
        for l in (x,y):
            for r,i in enumerate(l,1):
                if i>=0: s[int(i)]+=1/(60+r)
        o.append(sorted(s,key=s.get,reverse=True)[:150])
    return o
L={}
for k in K:
    for n,I in D.items():
        x=I[AB[k]:AB[k]+LEN[k]]; L[k,n]=x[:,:150].tolist()
        for gr in os.environ.get('GR','0.02,0.05,0.1,1.0').split(','):
            if (k,gr) in W and n not in('fp16','nur_Rubrik'): L[k,f'{n} + St. {gr}']=rrf(x[:,:150],W[k,gr][:,:150])
    for gr in os.environ.get('GR','0.02,0.05,0.1,1.0').split(','):
        if (k,gr) in W: L[k,f'nur Stichwort {gr}']=W[k,gr][:,:150].tolist()
tief={k:(20 if k[0]=='A' else 90) for k in K}; need=np.unique([i for (k,_),R in L.items() for r in R for i in r[:tief[k]] if i>=0]); print('Eintraege nachgelesen',len(need)); TX={}
from concurrent.futures import ThreadPoolExecutor
def lade(j):
    m=need[(need>=ST[j])&(need<ST[j]+V[j]['zeilen'])]
    if not len(m): return {}
    ko=V[j]['datei']=='koran'; t=pq.read_table(f"shamela/text/{V[j]['datei']}.parquet",columns=['text_search']+([] if ko else ['book_id','page_id_start','page_id_end','n_tokens'])).take(pa.array(m-ST[j])).to_pylist()
    return {int(i):(r['text_search'],r.get('book_id',-1),r.get('page_id_start',-9),r.get('page_id_end',-9),r.get('n_tokens') or max(1,int(len(r['text_search'])/3.3))) for i,r in zip(m,t)}
with ThreadPoolExecutor(8) as e: [TX.update(d) for d in e.map(lade,range(len(V)))]
def sh(t,n): w=stichwort(t).split(); return {tuple(w[i:i+n]) for i in range(max(1,len(w)-n+1))}
S4={}; S3={}
A=json.load(open(H+'vergleich/fragen5.json')); zi={x['ziel']:x['zeile'] for x in json.load(open('kleintest/fragen.json'))}; v1={r['zeile']:r for r in pq.read_table('kleintest/v1.parquet').to_pylist()}; Z=[v1[zi[x['ziel']]] for x in A]; G=[sh(putz(z['text']),4) for z in Z]
BL={'B':[sh(x['beleg'],3) for x in json.load(open('laengen/fair_fragen.json'))],'C':[sh(x['beleg'],3) for x in json.load(open('hadith/fragen.json'))]}; BUD=(500,1000,2000,4000)
def s_(c,i,n):
    if i not in c: c[i]=sh(TX[i][0],n)
    return c[i]
def rangA(R):
    a,b=[],[]
    for z,g,r in zip(Z,G,R):
        x=y=999
        for p,i in enumerate(r[:20],1):
            s=s_(S4,i,4)
            if len(s&g)>=.5*min(len(s),len(g)) and min(len(s),len(g))>=5:
                y=min(y,p); t=TX[i]
                if t[1]==z['book_id'] and t[2]-1<=z['page_id']<=t[3]+1: x=min(x,p)
        a.append(x); b.append(y)
    return np.array(a),np.array(b)
def budget(R,B):
    o=np.zeros((len(R),4))
    for a,(r,b) in enumerate(zip(R,B)):
        tok,hat=0,set()
        for i in r[:90]:
            if tok>=BUD[-1]: break
            t=TX[i]; w=t[0].split(); nt=t[4]
            for j,bu in enumerate(BUD):
                if tok<bu: teil=w if tok+nt<=bu else w[:int(len(w)*(bu-tok)/nt)]; o[a,j]=max(o[a,j],len((hat|(sh(' '.join(teil),3)&b))&b)>=.8*len(b))
            hat|=s_(S3,i,3)&b; tok+=nt
    return o
E={}; print('\nA: 348 Fragen | genaue Stelle: Platz1 Top5 Top10 | gleicher Wortlaut in irgendeiner Ausgabe: Platz1 Top5 Top10')
f=lambda r:' '.join(f'{100*(r<=n).mean():5.1f}' for n in (1,5,10))
for (k,n),R in L.items():
    if k[0]=='A': a,b=rangA(R); E[k,n]=b; print(f'{k[2:]:6s} {n:28s} | {f(a)} | {f(b)}')
for s,t in (('B','714 Fragen aus zufaelligen Stellen'),('C','485 Fragen aus Hadithbuechern')):
    print(f'\n{s}: {t} | Beleg in den ersten 500 1000 2000 4000 Token')
    for (k,n),R in L.items():
        if k[0]==s: o=budget(R,BL[s]); E[k,n]=o; print(f'{k[2:]:6s} {n:28s} | '+' '.join(f'{100*x:5.1f}' for x in o.mean(0)))
import pickle; pickle.dump(E,open('messung/einzeln'+os.environ.get('ENDE','')+'.pkl','wb'))
