"""Two libraries with the same embedding model searched as one: Shamela and a second one (OpenITI). Both stay separate on disk.
Running numbers: the first library keeps its own, those of the second are shifted by the size of the first. The Quran is only taken from the first.
Search by meaning: similarities are comparable, so both lists are merged by similarity. Keyword scores are not comparable, so both lists are merged in turns."""
from itertools import zip_longest
import json,os,numpy as np
import config as C
from kern import Suche,N_KORAN
NAMES=('shamela','openiti')
class Chains:
    """Chains of narrators in both libraries. Parallel hadiths are listed from the first library, without the hadith the chain was taken from."""
    def __init__(s,first,second,shift): s.A,s.Z,s.O=first,second,shift; s.ok=first.ok or second.ok; s.start={b['book_id']:b['start'] for b in json.load(open(os.path.join(C.HERE,'books.json'),encoding='utf-8'))} if os.path.exists(os.path.join(C.DATA,'package.json')) else None
    def number(s,n):      # the chains of the second library name their source by its number in the complete first library
        if s.start is None: return n
        b=s.A.S.buch(n); return n if b is None else s.start[b['book_id']]+n-b['start']
    def has(s,r): return s.Z.has(dict(r,n=r['n']-s.O)) if r['n']>=s.O else s.A.has(r)
    def look(s,n):
        if n<s.O: return s.A.look(n)
        if not s.Z.ok: return {'ketten':[],'gleiche':[]}
        m=s.Z.first(n-s.O); src={a for a, in s.Z.q('SELECT source FROM chain WHERE n=?',(m,))}; G=[]
        for k in s.Z.keys(m):
            for (a,) in s.A.q('SELECT DISTINCT n FROM chain WHERE key=? ORDER BY n',(k,)):
                if s.number(a) not in src: r=s.A.S.lies(a); G.append({x:r[x] for x in ('n','kind','book_id','title','author','death_year','era','citation','hadith_no')})
        return {'ketten':s.Z.look(m)['ketten'],'gleiche':list({g['n']:g for g in G}.values())}
    def person(s,*a): return (s.A if s.A.ok else s.Z).person(*a)
class Both(Suche):
    def __init__(s,first,second):
        s.A,s.Z,s.O=first,second,first.N; s.N=first.N+second.N; s.pool=first.pool
        s.B=[dict(b,bibliothek=NAMES[0]) for b in first.B]+[dict(b,start=b['start']+s.O,ende=b['ende']+s.O,bibliothek=NAMES[1]) for b in second.B]; s.bstart=np.array([b['start'] for b in s.B])
        assert len({b['book_id'] for b in s.B})==len(s.B),'book numbers of the two libraries overlap'
        s.zaehle()
    def zaehle(s):
        s.rubriken={k:dict(v) for k,v in s.A.rubriken.items()}
        for k,v in s.Z.rubriken.items(): r=s.rubriken.setdefault(k,dict(v,buecher=0,eintraege=0)); r['buecher']+=v['buecher']; r['eintraege']+=v['eintraege']
    def setze(s,book_id,cid):
        b=s.Z.setze(book_id,cid) or s.A.setze(book_id,cid)
        if b: next(x for x in s.B if x['book_id']==book_id).update({k:b[k] for k in ('category_id','category_ar','category_source')}); s.zaehle()
        return b
    def teil(s,n): return (s.A,0) if n<s.O else (s.Z,s.O)
    def bereiche(s,rubriken=None,epochen=None,buecher=None,koran=True,bibliothek=None):
        """(ranges in the first, ranges in the second, is the Quran wanted). None = the whole library, [] = nothing."""
        f=bool(rubriken or epochen or buecher); a=s.A.bereiche(rubriken,epochen,buecher,koran); z=s.Z.bereiche(rubriken,epochen,buecher,False) if f else None
        if bibliothek==NAMES[0]: z=[]
        if bibliothek==NAMES[1]: a=[(0,N_KORAN)] if koran else []
        return a,z
    def bedeutung(s,v,ber,k=200):
        a,z=ber if ber is not None else (None,None); I,x=s.A.bedeutung(v,a,k); J,y=s.Z.bedeutung(v,z,k); m=J>=N_KORAN; I=np.concatenate([I,J[m]+s.O]); x=np.concatenate([x,y[m]]); o=np.argsort(-x,kind='stable')[:k]; return I[o],x[o]
    def stichworte(s,frage,ber,k=200):
        a,z=ber if ber is not None else (None,None); q=s.pool.submit(s.Z.stichworte,frage,z,k) if len(z or [1])==1 or len(z)>12 else None      # large searches at the same time, small ones already use the pool themselves
        I=s.A.stichworte(frage,a,k); J=q.result() if q else s.Z.stichworte(frage,z,k); J=J[J>=N_KORAN]+s.O
        return np.array([x for p in zip_longest(I.tolist(),J.tolist()) for x in p if x is not None][:k],np.int64)
    def vorkommen(s,ausdruecke,buecher): return s.A.vorkommen(ausdruecke,buecher)+[(n+s.O,t) for n,t in s.Z.vorkommen(ausdruecke,buecher)] if buecher else []
    def lies(s,n):
        t,o=s.teil(int(n)); r=t.lies(int(n)-o); r['n']=int(n); r['bibliothek']=NAMES[bool(o)]
        if r['kind']!='ayah' and not r['citation']:                       # the source has no page numbers: chapter and number instead
            nr=r.get('hadith_no') if r.get('hadith_no') is not None else r.get('entry_no'); r['citation']='، '.join([x for x in (r.get('chapter'),f'رقم {nr}' if nr is not None else None) if x]+['بلا رقم صفحة'])
        return r
    def gegenstuecke(s,r,grenze=12): t,o=s.teil(r['n']); return t.gegenstuecke(dict(r,n=r['n']-o),grenze)
