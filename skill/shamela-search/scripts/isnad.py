"""Chains of narrators, parallel hadiths and what the critics said about a narrator. Source: metadata of AuthenticIlm/Shamela4_Full_DB. Only ten editions have chains.
Build the file once: python isnad.py FOLDER_WITH_META_PARQUET. The search works without it."""
import bisect,collections,json,math,os,re,sqlite3,sys
import config as C
from textnorm import stichwort
DB=os.path.join(C.DATA,'extra','isnad.db'); W=re.compile(r'\w+')
# first page number of each edition in the database (page ids count through all books)
BOOKS={1458:1418445,683:629823,797:739426,630:593044,2859:2590731,1298:1269427,6494:6124612,602:551284,4822:4120323,617:588816}
COMMON=set('ابن ابي ابو ابا عبد الله بنت مولي رسول النبي صلي عليه وسلم ام بن قال حدثنا عن'.split())
words=lambda t:W.findall(stichwort(t or ''))
class Isnad:
    def __init__(s,S,db=None):
        s.S=S; s.db=db or DB; s.books=set(BOOKS); s.ok=os.path.exists(s.db)
        if s.ok:
            s.ok=s.q('SELECT v FROM info WHERE k="entries"')==[(S.N,)]
            if s.q('SELECT 1 FROM sqlite_master WHERE name="books"'): s.books={i for i, in s.q('SELECT id FROM books')}      # chains carried over to another library
    def q(s,sql,a=()):
        d=sqlite3.connect('file:'+s.db.replace('?','%3f')+'?mode=ro',uri=True)
        try: return d.execute(sql,a).fetchall()
        finally: d.close()
    def first(s,n):
        """A long hadith is split into several entries; the chain stands at the first."""
        r=s.S.lies(n); a=n
        while r.get('hadith_no') is not None and n-a<12:
            v=s.S.lies(a-1)
            if v['kind']!=r['kind'] or v['book_id']!=r['book_id'] or v['hadith_no']!=r['hadith_no']: break
            a-=1
        return a
    def has(s,r): return bool(s.ok and r['kind']!='ayah' and r['kind']!='footnote' and r['book_id'] in s.books and s.q('SELECT 1 FROM chain WHERE n=? LIMIT 1',(s.first(r['n']),)))
    def keys(s,n): return [k for k, in s.q('SELECT DISTINCT key FROM chain WHERE n=?',(s.first(n),))]
    def look(s,n):
        """Chains of one passage and the same hadith elsewhere."""
        n=s.first(n); K=s.q('SELECT key,ids FROM chain WHERE n=? ORDER BY id',(n,)); keys=list(dict.fromkeys(k for k,_ in K)); P={}
        for _,i in K:
            for a in json.loads(i):
                if a not in P: x=s.q('SELECT short,critics,summary FROM narrator WHERE id=?',(a,)); y=dict(json.loads(x[0][2])) if x else {}; P[a]={'id':a,'name':x[0][0] if x else None,'urteile':x[0][1] if x else 0,'rang':y.get('الرتبة عند ابن حجر'),'tod':y.get('تاريخ الوفاة')}
        G=[]
        for k in keys:
            for (m,) in s.q('SELECT DISTINCT n FROM chain WHERE key=? AND n<>? ORDER BY n',(k,n)):
                r=s.S.lies(m); G.append({x:r[x] for x in ('n','kind','book_id','title','author','death_year','era','citation','hadith_no')})
        return {'ketten':[[P[a] for a in json.loads(i)] for _,i in K],'gleiche':list({g['n']:g for g in G}.values())}
    def person(s,i=None,name=None):
        if i is None:
            w=words(name); L=[x for x in s.q('SELECT id,short,long,critics,norm FROM narrator ORDER BY critics DESC') if w and all(y in x[4].split() for y in w)]
            return {'gefunden':[{'id':a,'name':b,'lang':c,'urteile':d} for a,b,c,d,_ in L[:20]],'anzahl':len(L)}
        x=s.q('SELECT id,short,long,summary,criticism FROM narrator WHERE id=?',(int(i),))
        if not x: return {}
        a,b,c,d,e=x[0]; return {'id':a,'name':b,'lang':c,'angaben':json.loads(d),'urteile':[{'von':v,'text':t,'quelle':q} for v,L in json.loads(e) for t,q in L]}
def build(src):
    import pyarrow.parquet as pq; from kern import Suche
    S=Suche(4); rd=lambda f:pq.read_table(os.path.join(src,f+'.parquet')).to_pylist(); N={x['id']:x for x in rd('narrators')}
    os.makedirs(os.path.dirname(DB),exist_ok=True); tmp=DB+'.part'
    if os.path.exists(tmp): os.remove(tmp)
    d=sqlite3.connect(tmp); d.executescript('CREATE TABLE info(k,v); CREATE TABLE narrator(id INTEGER PRIMARY KEY,short,long,norm,summary,criticism,critics); CREATE TABLE chain(id INTEGER PRIMARY KEY,key,n,score,ids);')
    d.execute('INSERT INTO info VALUES("entries",?)',(S.N,))
    for x in N.values():
        a=json.loads(x['biography_text'] or '{}').get('summary') or []; g=json.loads(x['criticism_text'] or '{}').get('garh') or []; cl=lambda t:(t or '').replace('\u200c','').strip()
        g=[[v,[[cl(y[0]),cl(y[1])] for y in L]] for v,L in g]; d.execute('INSERT INTO narrator VALUES(?,?,?,?,?,?,?)',(x['id'],cl(x['short_name']),cl(x['long_name']),' '.join(words(x['long_name'])+words(x['short_name'])),json.dumps(a,ensure_ascii=False),json.dumps(g,ensure_ascii=False),sum(len(L) for _,L in g)))
    M={}
    def names(a):
        """Name, and with it the byname, tribe or place under which the books often mention him."""
        if a not in M:
            x=N.get(a); ok=lambda t:[y for y in words(t) if y not in COMMON and len(y)>2]
            if not x: M[a]=([],set())
            else: w=ok(x['short_name']); M[a]=(w,set(w)|{y for p in json.loads(x['biography_text'] or '{}').get('summary') or [] if p[0] in ('الكنية','النسب','اللقب') for y in ok(str(p[1])) if y not in ('ويقال','وقيل','مولاهم','يقال','والاول','اصح')})
        return M[a]
    I=collections.defaultdict(list); [I[x['book_id']].append(x) for x in rd('page_isnads')]
    for b,L in I.items():
        bk=next(x for x in S.B if x['book_id']==b); E=[]; seen=None
        for n in range(bk['start'],bk['ende']):
            r=S.lies(n)
            if r['kind']!='text': continue
            if r['hadith_no'] is not None and r['hadith_no']==seen: E[-1][2]=r['page_id_end']-BOOKS[b]; E[-1][3]|=set(words(r['text_search'])); continue
            seen=r['hadith_no']; E.append([n,r['page_id_start']-BOOKS[b],r['page_id_end']-BOOKS[b],set(words(r['text_search']))])
        df=collections.Counter(w for e in E for w in e[3]); idf=lambda w:math.log(1+len(E)/(1+df[w])); st=[e[1] for e in E]; L.sort(key=lambda x:(x['shamela_page_id'],x['id'])); best=[(0,None,None)]; ok=0
        def score(ids,ws):
            g=z=0
            for a in ids[:-1] or ids:                                       # the last name is the collector himself
                w,al=names(a)
                if w: m=max(map(idf,w)); z+=m; g+=min(m,max([idf(x) for x in al if x in ws or 'و'+x in ws] or [0]))
            return g/z if z else 0
        # assign chains to entries in reading order, best total of name matches
        dp=[{-1:(0,None)}]; R=[]
        for x in L:
            p=x['shamela_page_id']; j=bisect.bisect_right(st,p); c=[k for k in range(max(0,j-40),j) if E[k][2]>=p]; sc={k:score(x['narrator_ids'],E[k][3]) for k in c}; prev=sorted(dp[-1].items()); new={}; bz=(-1,None); i=0
            for k in c:
                while i<len(prev) and prev[i][0]<=k:
                    if prev[i][1][0]>=bz[0]: bz=(prev[i][1][0],prev[i][0])
                    i+=1
                if bz[1] is not None: new[k]=(bz[0]+sc[k],bz[1])
            if not new: m=max(prev,key=lambda q:q[1][0]); new={m[0]:(m[1][0],m[0])}; sc={}
            dp.append(new); R.append(sc)
        k=max(dp[-1],key=lambda q:dp[-1][q][0])
        for t in range(len(L)-1,-1,-1):
            s=R[t].get(k,0)
            if s>=.45: d.execute('INSERT INTO chain VALUES(?,?,?,?,?)',(L[t]['id'],L[t]['hadeeth_key'],E[k][0],round(s,3),json.dumps(L[t]['narrator_ids']))); ok+=1
            k=dp[t+1][k][1]
        print(b,bk['title'][:45],'chains',len(L),'assigned',ok,f'{100*ok/len(L):.1f} %',flush=True)
    d.executescript('CREATE INDEX a ON chain(n); CREATE INDEX b ON chain(key);'); d.commit(); d.close(); os.replace(tmp,DB); print('ready',DB,round(os.path.getsize(DB)/1e6,1),'MB')
if __name__=='__main__': build(sys.argv[1])
