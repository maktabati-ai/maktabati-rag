"""Search program with a small web page, only for this computer. Start: python server.py, then open http://127.0.0.1:8600"""
import os,sys,re,json,time,threading,traceback; import config as C; from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from kern import Suche,BONUS,suchtext,stichwort; from gruppen import G,VON; import verstehen,antworten
import torch; from sentence_transformers import SentenceTransformer
HOST=[h.strip() for h in os.environ.get('HOST','127.0.0.1').split(',') if h.strip()]; PORT=int(os.environ.get('PORT','8600'))
ERLAUBT={f'{h}:{PORT}' for h in ('127.0.0.1','localhost',*HOST,*os.environ.get('EXTRA_HOSTS','').split(',')) if h}|{h.strip() for h in os.environ.get('EXTRA_HOSTS','').split(',') if h.strip()}
def modell():
    p=C.model_path() or sys.exit('Embedding model not found. Run check.py'); g=os.environ.get('DEVICE') or ('cuda' if torch.cuda.is_available() else 'cpu')
    return SentenceTransformer(p,device=g,model_kwargs={'dtype':torch.bfloat16 if g!='cpu' else torch.float32,'attn_implementation':'sdpa'},local_files_only=True)
from tafsir import Tafsir; from isnad import Isnad
S=Suche(kerne=int(os.environ.get('THREADS') or min(8,os.cpu_count() or 4))); M=modell(); SP=threading.Lock(); TF=Tafsir(S); IS=Isnad(S); threading.Thread(target=TF.load,daemon=True).start()
arabisch=lambda x:sum('\u0600'<=c<='\u06ff' for c in x)>len(x)*.4 and not any(c in 'پچژگی' for c in x)
def vektor(T):
    with SP: return list(M.encode(['query: '+(suchtext(x) if arabisch(x) else x) for x in T],normalize_embeddings=True).astype('float32'))
FELD=('n','kind','book_id','title','author','death_year','era','category_ar','chapter','hadith_no','citation','text','naehe','auch')
SCHULE={'hanafi':14,'maliki':15,'shafii':16,'hanbali':17}
def rubriken(d):
    r={int(x) for x in d.get('rubriken') or []}
    for g in d.get('gruppen') or []: r|=set(G[g])
    return sorted(r) or None
def aufbereiten(r): return {**{k:r.get(k) for k in FELD},'fussnoten':S.gegenstuecke(r) if r['kind']!='ayah' else [],'kette':IS.has(r)}
def teil(f,ar,rub,d,k,weg=()):
    T=ANFRAGEN(f,ar); st=ar[:1] if ar else [f] if arabisch(f) else []
    R,t=S.suche(f,vektor(T),rub,d.get('epochen') or None,[int(x) for x in d.get('buecher') or []] or None,bool(d.get('koran',True)),d.get('bonus') if d.get('bonus') in BONUS else 'aus',bool(st),st,min(k+len(weg),60))
    return [aufbereiten(r) for r in R if r['n'] not in weg][:k],t,T
def suche(d):
    """Simple question: one result list. Question with several parts: one list per part, every passage only once."""
    f=(d.get('frage') or '').strip()[:2000]; v=d.get('verstanden') or {}; assert f,'Frage fehlt'; k=min(max(int(d.get('anzahl',10)),1),50); wahl=rubriken(d); selbst=bool(d.get('selbst'))
    L=[]; weg=set(); z=0
    for name in [str(x) for x in v.get('authors') or []][:2] if not d.get('buecher') and v.get('arabic') else []:      # a named scholar: his own books first
        b=buecherliste({'author':name},40)
        if 0<b['anzahl']<=40: A,t,T=teil(str(v['arabic'])[:500],[str(v['arabic'])[:500]],wahl,{**d,'koran':False,'buecher':[x['book_id'] for x in b['buecher']]},max(6,k//2)); weg|={x['n'] for x in A}; z+=t; L.append({'eigen':name,'zahl':b['anzahl'],'treffer':A,'anfragen':T})
    if not d.get('buecher') and not wahl and not d.get('epochen'):                                                    # a verse: the fixed tafsirs first
        for key in TF.verses([x for x in v.get('verses') or [] if isinstance(x,dict)]) or [k for k in ((int(a),int(b)) for a,b in re.findall(r'(?<!\d)(\d{1,3}):(\d{1,3})(?!\d)',f)[:2]) if k in TF.V]:
            t0=time.time(); A=[aufbereiten(S.lies(n)) for n in TF.look(key,vektor([str(v.get('arabic') or f)[:500]])[0]) if n not in weg]; weg|={x['n'] for x in A}; z+=time.time()-t0
            if A: r=S.lies(TF.V[key][0]); L.append({'vers':r['citation'],'sure':r['surah_name'],'wortlaut':r['text'],'treffer':A,'anfragen':[]})
    P=[p for p in v.get('parts') or [] if isinstance(p,dict) and str(p.get('arabic','')).strip()][:4]
    if len(P)<2:
        A,t,T=teil(f,[x for x in [v.get('arabic'),*(v.get('queries') or [])] if isinstance(x,str) and x.strip()][:4],wahl,d,k,weg); return {'teile':L+[{'frage':None,'andere':bool(L),'treffer':A,'anfragen':T}],'sekunden':round(z+t,2)}
    for p in P:
        g=[x for x in p.get('groups') or [] if x in G]; rub=wahl; A,t,T=teil(str(p['arabic'])[:500],[str(p['arabic'])[:500]],rub,d,max(4,k//2),weg); weg|={x['n'] for x in A}; z+=t; L.append({'frage':str(p.get('question',''))[:500],'gruppen':[] if selbst else g,'treffer':A,'anfragen':T})
    return {'teile':L,'sekunden':round(z,2)}
tuerkisch=lambda x:any(c in 'ğışĞİŞ' for c in x)
def ANFRAGEN(f,ar):
    """Arabic wording plus the original question. Not for Turkish: asked directly, the embedding model finds almost nothing there."""
    return [f] if not ar else ar[:1] if arabisch(f) or tuerkisch(f) else [ar[0],f]
def umgebung(d):
    n=int(d['n']); b=S.buch(n); a,e=(0,min(6236,S.N)) if b is None else (b['start'],b['ende']); return {'stellen':[{k:S.lies(i).get(k) for k in ('n','kind','citation','text','chapter')} for i in range(max(a,n-3),min(e,n+4)) if S.lies(i)['kind']==S.lies(n)['kind']]}
def glatt(x): return ' '.join(re.findall(r'\w+',stichwort(x)))
def woertlich(text,zitat):
    """Is the quotation literally there? Vowel marks and punctuation are ignored; gaps (...) are allowed, the order must be right."""
    t=' '+glatt(text)+' '; p=0; T=[x for x in (glatt(x) for x in re.split(r'…|\.{2,}',str(zitat))) if x]
    for x in T:
        i=t.find(' '+x+' ',p)
        if i<0: return False
        p=i+len(x)
    return bool(T)
def zitate(d): return {'zitate':[{'n':int(z['n']),'zitat':str(z['zitat']),'woertlich':0<=int(z['n'])<S.N and woertlich(S.lies(int(z['n']))['text'],z['zitat'])} for z in d['zitate'][:30]]}
def antwort(d): return antworten.antworte(str(d['frage'])[:2000],[S.lies(int(n)) for n in d['stellen'][:20] if 0<=int(n)<S.N],woertlich)
AR=str.maketrans({**dict(zip('بتثجحخدذرزسشصضطظفقكلمنه','btTjhxdDrzsSsdtzfqklmnh')),'غ':'g'})
def geruest(t,latein,wy=False):
    """Consonants only, so that "Tabari", "al-Buchari" or "Bukhari" finds the Arabic name."""
    R=[]
    for w in t.split():
        if latein:
            for a,b in (('dsch','j'),('sch','S'),('sh','S'),('kh','x'),('ch','x'),('th','T'),('dh','D'),('gh','g'),('dj','j'),('ph','f')): w=w.replace(a,b)
            w=re.sub('i$','y',w) if wy else w; w=re.sub(r"[^bcdfghjklmnpqrstvxzSTDwy]" if wy else r"[^bcdfghjklmnpqrstvxzSTD]",'',w).replace('c','j')
        else: w=re.sub(r'[^a-zA-Z]','',re.sub('^(وال|بال|ال|لل)','',w).replace('ة','').translate({**AR,1608:'w',1610:'y'} if wy else AR))
        w=w.lower().replace('q','k').replace('z','s') if latein else w.lower().replace('q','k').replace('z','s')
        w=re.sub('h$','',re.sub(r'(.)\1+',r'\1',w))
        if w: R.append(w)
    return R
GER=None
def buecherliste(d,grenze=60):
    """Find books by words of the author's name and of the title (Arabic, spelling variants are treated alike; Latin letters are matched roughly). "text" looks in both, "category" is a category id."""
    global GER
    w=glatt(d.get('author') or '').split(); t=glatt(d.get('title') or '').split(); q=str(d.get('text') or '')[:200]; kat=d.get('category')
    L=[b for b in S.B if (w or t or q.strip() or kat) and all(x in glatt(b['author'] or '') for x in w) and all(x in glatt(b['title']) for x in t) and (not kat or b['category_id']==kat)]
    if q.strip():
        if re.search('[a-zA-Z]',q):
            if GER is None: GER={b['book_id']:(set(geruest(glatt(b['author'] or ''),False)),set(geruest(glatt(b['title']),False))) for b in S.B}
            import unicodedata; z=unicodedata.normalize('NFKD',q.lower()); z=''.join(c for c in z if not unicodedata.combining(c)); z=re.sub(r"\b(al|as|ar|at|an|ad|az|ash|asch|ibn|b)[- ]",' ',z) if len(z.split())+z.count('-')>1 else z
            G=geruest(re.sub(r"[^a-z ]",' ',re.sub("['’ʿʾ`]",'',z)),True); ibn=bool(re.search(r'\bibn\b',q.lower()))
            L=[b for b in L if G and all(g in GER[b['book_id']][0]|GER[b['book_id']][1] for g in G)]; H=geruest(re.sub(r"[^a-z ]",' ',re.sub("['’ʿʾ`]",'',z)),True,True)
            def vorn(b): a=glatt(b['author'] or ''); n=[geruest(x,False,True) for x in a.split()]; return -sum([h] in n for h in H)*2-sum(g in GER[b['book_id']][0] for g in G)-3*(ibn and any(x=='ابن' and y in [[h] for h in H] for x,y in zip(a.split(),n[1:])))
        else: W=glatt(q).split(); L=[b for b in L if all(x in glatt((b['author'] or '')+' '+b['title']) for x in W)]; vorn=lambda b:0
        L.sort(key=lambda b:(vorn(b),b['start']-b['ende']))                 # large works first
    return {'anzahl':len(L),'buecher':[{k:b[k] for k in ('book_id','title','author','death_year','category_ar')} for b in L[:min(int(d.get('grenze') or grenze),400)]]}
def vorkommen(d):
    L=S.vorkommen([str(x)[:200] for x in d['ausdruecke'][:20]],[int(x) for x in d['buecher'][:40]]); ab=max(int(d.get('ab',0)),0)
    return {'anzahl':len(L),'ab':ab,'stellen':[{k:r[k] for k in ('n','kind','book_id','title','author','death_year','era','citation','chapter')}|{'auszug':z} for r,z in ((S.lies(n),z) for n,z in L[ab:ab+60])]}
def tafsir(d):
    k=(int(d['surah']),int(d['ayah']))
    if k not in TF.V: return {'fehler':'no such verse','treffer':[]}
    r=S.lies(TF.V[k][0]); return {'vers':r['citation'],'sure':r['surah_name'],'wortlaut':r['text'],'treffer':[aufbereiten(S.lies(n)) for n in TF.look(k,vektor([str(d.get('frage') or 'تفسير '+r['text_search'])[:500]])[0])]}
def isnad(d): return IS.look(int(d['n'])) if IS.ok and 0<=int(d['n'])<S.N else {'ketten':[],'gleiche':[]}
def person(d): return IS.person(d.get('id'),str(d.get('name') or '')[:200]) if IS.ok else {}
def start(d): return {'llm':verstehen.da(),'auswahl':len(S.B) if os.path.exists(C.OWN) else 0,'isnad':IS.ok,'gruppen':[{'id':g,'rubriken':[S.rubriken[r] for r in L if r in S.rubriken]} for g,L in G.items()],'schulen':SCHULE,'eintraege':S.N,'buecher':len(S.B)}
WEGE={'/api/start':start,'/api/suche':suche,'/api/umgebung':umgebung,'/api/zitate':zitate,'/api/buecher':buecherliste,'/api/vorkommen':vorkommen,'/api/tafsir':tafsir,'/api/isnad':isnad,'/api/person':person,'/api/antwort':antwort,'/api/verstehen':lambda d:verstehen.verstehe(d['frage'][:2000])}
class H(BaseHTTPRequestHandler):
    def log_message(s,*a): pass                       # questions are never written to a log
    def aus(s,c,b,t='application/json; charset=utf-8'):
        s.send_response(c); [s.send_header(*x) for x in (('Content-Type',t),('Content-Length',str(len(b))),('Cache-Control','no-store'),('X-Content-Type-Options','nosniff'),('Content-Security-Policy',"default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'"))]; s.end_headers(); s.wfile.write(b)
    def ok(s): return s.headers.get('Host','').lower() in ERLAUBT or s.aus(403,b'{"fehler":"Host nicht erlaubt"}')
    def do_GET(s):
        if s.ok() is not True: return
        if s.path.split('?')[0] in('/','/index.html'): s.aus(200,open(os.path.join(C.HERE,'page.html'),'rb').read(),'text/html; charset=utf-8')
        else: s.aus(404,b'{}')
    def do_POST(s):
        if s.ok() is not True: return
        if s.path not in WEGE or 'application/json' not in s.headers.get('Content-Type','') or int(s.headers.get('Content-Length',0))>100000: return s.aus(400,b'{}')
        try: s.aus(200,json.dumps(WEGE[s.path](json.loads(s.rfile.read(int(s.headers['Content-Length'])))),ensure_ascii=False).encode())
        except Exception as e:
            if s.path!='/api/verstehen': traceback.print_exc()
            s.aus(500,json.dumps({'fehler':type(e).__name__}).encode())
if __name__=='__main__': 
    L=[ThreadingHTTPServer((h,PORT),H) for h in HOST]      # one listener per address
    for x in L[1:]: threading.Thread(target=x.serve_forever,daemon=True).start()
    print('ready: '+' '.join(f'http://{h}:{PORT}' for h in HOST),flush=True); L[0].serve_forever()
