"""Search core: meaning (Nemotron vectors, int8) + keywords (BM25), filters by category, period and book, optional bonus for early works, identical passages merged.
Without a filter the HNSW index is used if it exists, otherwise an exact search. With a filter the search is always exact."""
import json,re,sqlite3,threading,time,os,pathlib,numpy as np, pyarrow.parquet as pq
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
from textnorm import suchtext,stichwort
from usearch.index import Index,search as exakt,MetricKind
import config as C
N_KORAN=6236; GRENZE=0.05
BONUS={'aus':{},'leicht':{'h0001_0300':.10,'h0301_0600':.075,'h0601_0900':.05},'stark':{'h0001_0300':.20,'h0301_0600':.15,'h0601_0900':.10}}   # share of the highest possible combined score
def int8(v): return np.rint(v*(127/np.abs(v).max())).astype(np.int8)
from gruppen import NAMEN
class Suche:
    def __init__(s,kerne=8,place=None):
        s.C=place or C; s.kerne=kerne; s.D=json.load(open(s.C.FILES))['files']; s.dstart=np.array([d['start'] for d in s.D]); s.N=sum(d['zeilen'] for d in s.D)
        s.B=[dict(b,ende=min(b['ende'],s.N)) for b in json.load(open(s.C.BOOKS,encoding='utf-8')) if b['start']<s.N]; s.bstart=np.array([b['start'] for b in s.B])
        s.M1=np.load(s.C.FLAT1,mmap_mode='r'); s.M2=np.load(s.C.FLAT2,mmap_mode='r') if os.path.exists(s.C.FLAT2) else None      # the small version works without the second file
        s.ix=None
        if os.path.exists(s.C.HNSW): s.ix=Index(ndim=1024,metric='cos',dtype='i8',connectivity=24,enable_key_lookups=False,path=s.C.HNSW,view=True); s.ix.expansion_search=800; assert len(s.ix)==s.N,'HNSW index does not fit the texts'
        s.db=pathlib.Path(s.C.KEYWORDS).as_uri()+'?mode=ro&immutable=1'; s.lok=threading.local(); s.pool=ThreadPoolExecutor(kerne); s.eigene=os.path.join(s.C.DATA,'extra','my_subjects.json')
        for k,v in (json.load(open(s.eigene,encoding='utf-8')) if os.path.exists(s.eigene) else {}).items(): s._fach(int(k),v)
        s.zaehle()
    def zaehle(s):
        s.rubriken={}
        for b in s.B: r=s.rubriken.setdefault(b['category_id'],{'id':b['category_id'],'name':b['category_ar'],'buecher':0,'eintraege':0}); r['buecher']+=1; r['eintraege']+=b['ende']-b['start']
    # ── subjects chosen by the user, kept in a file of their own (extra/my_subjects.json) ──
    def _fach(s,book_id,cid):
        """cid None: back to what the database says. Books with a subject from the library itself are never changed."""
        b=next((b for b in s.B if b['book_id']==book_id),None)
        if not b or b.get('category_source') in (None,'openiti') or cid is not None and cid not in NAMEN: return None
        o=b.setdefault('_orig',(b['category_id'],b['category_ar'],b['category_source'])); b['category_id'],b['category_ar'],b['category_source']=o if cid is None else (cid,NAMEN[cid],'hand'); return b
    def setze(s,book_id,cid):
        b=s._fach(book_id,cid)
        if b:
            d={str(x['book_id']):x['category_id'] for x in s.B if x.get('category_source')=='hand'}; os.makedirs(os.path.dirname(s.eigene),exist_ok=True)
            with open(s.eigene+'.new','w',encoding='utf-8') as f: json.dump(d,f)
            os.replace(s.eigene+'.new',s.eigene); s.zaehle()
        return b
    def con(s):
        if not hasattr(s.lok,'c'): s.lok.c=sqlite3.connect(s.db,uri=True); s.lok.c.execute('pragma mmap_size=60000000000'); s.lok.c.execute("create virtual table temp.v using fts5vocab('main','t','col')")
        return s.lok.c
    # ── filter -> ranges of running numbers ──
    def bereiche(s,rubriken=None,epochen=None,buecher=None,koran=True,bibliothek=None):
        if not(rubriken or epochen or buecher): return None if koran else [(N_KORAN,s.N)]
        L=[(0,N_KORAN)] if koran else []; buecher=set(buecher) if buecher else None
        for b in s.B:
            if (not rubriken or b['category_id'] in rubriken) and (not epochen or b['era'] in epochen) and (not buecher or b['book_id'] in buecher):
                if L and L[-1][1]==b['start']: L[-1]=(L[-1][0],b['ende'])
                else: L.append((b['start'],b['ende']))
        return L
    # ── meaning ──
    def bedeutung(s,v,ber,k=200):
        v=np.asarray(v,np.float32); q=int8(v[:1024])
        if ber is None and s.ix is None: ber=[(0,s.N)]
        if ber is None: I=s.ix.search(q,max(k,200)).keys.astype(np.int64)
        else:
            def f(r): m=exakt(s.M1[r[0]:r[1]],q,min(2*k,r[1]-r[0]),MetricKind.Cos,exact=True,threads=s.kerne if r[1]-r[0]>50000 else 1); return m.keys.astype(np.int64)+r[0],m.distances
            R=[f(r) for r in ber]      # one after the other: usearch uses all cores itself, own threads made it 40 times slower
            if not R: return np.zeros(0,np.int64),np.zeros(0)
            I=np.concatenate([r[0] for r in R]); I=I[np.argsort(np.concatenate([r[1] for r in R]),kind='stable')[:2*k]]
        M,x=(s.M2,v) if s.M2 is not None else (s.M1,v[:1024]); I=np.sort(I); w=np.asarray(M[I]).astype(np.float32); z=(w@(x/np.linalg.norm(x)))/np.linalg.norm(w,axis=1); o=np.argsort(-z,kind='stable')[:k]; return I[o],z[o]
    # ── keywords (words in more than 5 % of all entries are left out) ──
    @lru_cache(200000)
    def haeufig(s,w): r=s.con().execute("select doc from temp.v where term=? and col='x'",(w,)).fetchone(); return r[0] if r else 0
    def worte(s,x):
        w=[y for y in dict.fromkeys(re.findall(r'\w+',stichwort(x))) if s.haeufig(y)]; k=[y for y in w if s.haeufig(y)<=GRENZE*s.N]; return k if len(k)>=3 else sorted(w,key=s.haeufig)[:3]
    def stichworte(s,frage,ber,k=200):
        w=s.worte(frage)
        if not w: return np.zeros(0,np.int64)
        m='x : ('+' OR '.join(f'"{y}"' for y in w)+')'
        if ber is None: return np.array([r[0] for r in s.con().execute('select rowid from t where t match ? order by rank limit ?',(m,k))],np.int64)
        if len(ber)<=12:
            f=lambda r:s.con().execute('select rowid,rank from t where t match ? and rowid>=? and rowid<? order by rank limit ?',(m,r[0],r[1],k)).fetchall(); R=sorted((x for L in s.pool.map(f,ber) for x in L),key=lambda x:x[1]); return np.array([r[0] for r in R[:k]],np.int64)
        I=np.array([r[0] for r in s.con().execute('select rowid from t where t match ? order by rank limit 20000',(m,))],np.int64); A=np.array(ber); j=np.searchsorted(A[:,0],I,side='right')-1; return I[(j>=0)&(I<A[np.maximum(j,0),1])][:k]
    def vorkommen(s,ausdruecke,buecher):
        """Every entry in the given books that literally contains one of the expressions, in book order. Reads the texts themselves, so attached prefixes and endings are found as well (والمصلحة, للمصلحة)."""
        A=[re.sub(r'^ال(?=\w{3})','',' '.join(re.findall(r'\w+',stichwort(a)))) for a in ausdruecke]; A=[a for a in dict.fromkeys(A) if len(a)>=3]; L=[]
        if not A: return []
        for a,e in s.bereiche(buecher=buecher,koran=False):
            while a<e:
                d=int(np.searchsorted(s.dstart,a,side='right'))-1; o=int(s.dstart[d]); b=min(e,o+s.D[d]['zeilen'])
                for i,t in enumerate(s.tafel(d)['text_search'].slice(a-o,b-a).to_pylist()):
                    g=' '.join(re.findall(r'\w+',stichwort(t))); p=[g.find(x) for x in A if x in g]
                    if p: L.append((a+i,g[max(0,min(p)-120):min(p)+200]))
                a=b
        return L
    # ── combine both lists (RRF), bonus ──
    def buch(s,n): return None if n<N_KORAN else s.B[int(np.searchsorted(s.bstart,n,side='right'))-1]
    def verbund(s,listen,bonus='aus',k=60):
        P={}
        for L in listen:
            for r,n in enumerate(L[:150]): P[int(n)]=P.get(int(n),0)+1/(k+r+1)
        b=BONUS[bonus]
        if b:
            top=len(listen)/(k+1)
            for n in P: x=s.buch(n); P[n]+=top*b.get(x['era'],0) if x else 0
        return sorted(P.items(),key=lambda x:-x[1])
    # ── texts ──
    @lru_cache(64)
    def tafel(s,d): return pq.read_table(s.C.text_file(s.D[d]['datei']),memory_map=True)
    def lies(s,n):
        d=int(np.searchsorted(s.dstart,n,side='right'))-1; r=s.tafel(d).slice(int(n)-int(s.dstart[d]),1).to_pylist()[0]; r['n']=int(n); b=s.buch(n); r['era']=b['era'] if b else 'quran'
        if b and b.get('category_source') is not None: r['category_ar'],r['category_id'],r['category_source']=b['category_ar'] if b['category_id']!=41 else '',b['category_id'],b['category_source']      # openiti, shamela (same book there), modell (language model), hand (the user) or empty
        return r
    @lru_cache(400)
    def seiten(s,start,ende):
        """Page numbers of a book. Footnotes are stored at the end of each book, so they are matched by page."""
        L=[]; d=int(np.searchsorted(s.dstart,start,side='right'))-1
        while d<len(s.D) and s.D[d]['start']<ende:
            o=s.D[d]['start']; a,e=max(start,o)-o,min(ende,o+s.D[d]['zeilen'])-o; t=s.tafel(d).slice(a,e-a); g=lambda c,f:t[c].fill_null(f).to_numpy()
            L.append((np.arange(a+o,e+o),np.array([x=='footnote' for x in t['kind'].to_pylist()]),g('page_id_start',-9),g('page_id_end',-9))); d+=1
        return [np.concatenate(x) for x in zip(*L)]
    def gegenstuecke(s,r,grenze=12):
        """Footnotes of the same page for a passage, main text of the same page for a footnote."""
        b=s.buch(r['n'])
        if not b or r['page_id_start'] is None: return []
        n,f,a,e=s.seiten(b['start'],b['ende']); m=(f!=(r['kind']=='footnote'))&(a>=0)&(a<=r['page_id_end'])&(e>=r['page_id_start']); return [s.lies(int(i))['text'] for i in n[m][:grenze]]
    def suche(s,frage,vektor=None,rubriken=None,epochen=None,buecher=None,koran=True,bonus='aus',mit_stichwort=True,stichfrage=None,anzahl=10,bibliothek=None):
        """frage: question; vektor: question vector (2048) or a list of them; stichfrage: Arabic wording for the keyword search."""
        t=time.time(); ber=s.bereiche(rubriken,epochen,buecher,koran,bibliothek); L=[]; V=[] if vektor is None else vektor if isinstance(vektor,list) else [vektor]; sim={}
        for v in V: I,z=s.bedeutung(v,ber); L.append(I); [sim.__setitem__(int(a),max(float(b),sim.get(int(a),-1))) for a,b in zip(I,z)]
        for x in ([] if not mit_stichwort else [frage] if stichfrage is None else stichfrage if isinstance(stichfrage,list) else [stichfrage]): L.append(s.stichworte(x,ber))
        T=[]; gleich={}
        for n,p in s.verbund([x for x in L if len(x)],bonus)[:anzahl*6]:
            r=s.lies(n); g=stichwort(r['text_search'])[:400]
            if g in gleich:
                h=gleich[g]; h.setdefault('auch',[]).append({k:r[k] for k in ('title','author','citation','book_id')} if r['kind']!='ayah' else {'title':'القرآن','citation':r['citation']}); continue
            if len(T)==anzahl: continue
            r['wert']=p; r['naehe']=sim.get(n); gleich[g]=r; T.append(r)
        return T,time.time()-t
