"""Search program with a small web page, only for this computer. Start: python server.py, then open http://127.0.0.1:8600"""
import os,sys,re,json,time,threading,traceback; import config as C; from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from kern import Suche,BONUS,suchtext,stichwort; from gruppen import G,VON,NAMEN; import verstehen,antworten
import torch; from sentence_transformers import SentenceTransformer
HOST=[h.strip() for h in os.environ.get('HOST','127.0.0.1').split(',') if h.strip()]; PORT=int(os.environ.get('PORT','8600'))
ERLAUBT={f'{h}:{PORT}' for h in ('127.0.0.1','localhost',*HOST,*os.environ.get('EXTRA_HOSTS','').split(',')) if h}|{h.strip() for h in os.environ.get('EXTRA_HOSTS','').split(',') if h.strip()}
def memory():
    """Memory of the computer in GB."""
    try:
        if os.name!='nt': return os.sysconf('SC_PAGE_SIZE')*os.sysconf('SC_PHYS_PAGES')/1e9
        import ctypes
        class Z(ctypes.Structure): _fields_=[('n',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(f'x{i}',ctypes.c_ulonglong) for i in range(7)]
        z=Z(); z.n=ctypes.sizeof(z); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(z)); return z.x0/1e9
    except Exception: return 0
def small(g):
    """bfloat16 needs 2 GB less memory and finds the same. Processors without instructions for it are up to 5 times slower with long questions, so there it is only used when memory is short. PRECISION=16 or 32 decides it by hand."""
    w=os.environ.get('PRECISION')
    if g!='cpu' or w in ('16','32'): return g!='cpu' or w=='16'
    try:
        if torch.cpu._is_avx512_bf16_supported(): return True
    except Exception: pass
    return 0<memory()<13
def modell():
    p=C.model_path() or sys.exit('Embedding model not found. Run check.py'); g=os.environ.get('DEVICE') or ('cuda' if torch.cuda.is_available() else 'cpu')
    return SentenceTransformer(p,device=g,model_kwargs={'dtype':torch.bfloat16 if small(g) else torch.float32,'attn_implementation':'sdpa'},local_files_only=True)
from tafsir import Tafsir; from verse import Verses; from isnad import Isnad
KERNE=int(os.environ.get('THREADS') or min(8,os.cpu_count() or 4)); S=S1=Suche(kerne=KERNE); ZWEI=None
if C.SECOND:
    if not os.path.exists(C.Place(C.SECOND).FLAT1): sys.exit(f'SECOND_DATA: no prepared library in {C.SECOND}. Run prepare.py for it first, see references/setup.md')
    from both import Both,NAMES as ZWEI; S=Both(S1,Suche(KERNE,C.Place(C.SECOND)))      # second library, tafsirs and chains stay with the first
M=modell(); SP=threading.Lock(); TF=Tafsir(S1); IS=Isnad(S1); TF2=None
if ZWEI:
    from both import Chains; TF2=Tafsir(S.Z); IS=Chains(IS,Isnad(S.Z,os.path.join(S.Z.C.DATA,'extra','isnad.db')),S.O)
threading.Thread(target=lambda:[t.load() for t in (TF,TF2) if t],daemon=True).start()
def tafsire(key,v,d): return [n+S.O for n in TF2.look(key,v)] if wo(d)=='openiti' or TF2 and not TF.load() and wo(d)!='shamela' else TF.look(key,v)      # the same five works in both libraries: for a search in both, the editions of the first are used
arabisch=lambda x:sum('\u0600'<=c<='\u06ff' for c in x)>len(x)*.4 and not any(c in 'پچژگی' for c in x)
persisch=lambda x:sum('\u0600'<=c<='\u06ff' for c in x)>len(x)*.4 and not arabisch(x)      # Persian or another language in Arabic script
wo=lambda d:d.get('bibliothek') if ZWEI and not d.get('buecher') and d.get('bibliothek') in ZWEI else None
LAST={}      # the last vectors: the text of a verse is needed several times
def vektor(T):
    T=['query: '+(suchtext(x) if arabisch(x) else x) for x in T]
    with SP:
        new=[x for x in dict.fromkeys(T) if x not in LAST]; found=dict(zip(new,M.encode(new,normalize_embeddings=True).astype('float32'))) if new else {}; r=[found[x] if x in found else LAST[x] for x in T]
        LAST.update(found)
        while len(LAST)>200: LAST.pop(next(iter(LAST)))
    return r
FELD=('n','kind','book_id','title','author','death_year','era','category_ar','chapter','hadith_no','citation','text','naehe','auch','bibliothek','ocr_raw','book_key','category_source')
SCHULE={'hanafi':14,'maliki':15,'shafii':16,'hanbali':17}
def rubriken(d):
    r={int(x) for x in d.get('rubriken') or []}
    for g in d.get('gruppen') or []: r|=set(G[g])
    return sorted(r) or None
def aufbereiten(r): return {**{k:r.get(k) for k in FELD},'fussnoten':S.gegenstuecke(r) if r['kind']!='ayah' else [],'kette':IS.has(r)}
def teil(f,ar,rub,d,k,weg=()):
    T=ANFRAGEN(f,ar); st=ar[:1] if ar else [f] if arabisch(f) else []
    if ZWEI and persisch(f): st=[*st,f]                                                                             # Persian works are found mainly by keywords
    R,t=S.suche(f,vektor(T),rub,d.get('epochen') or None,[int(x) for x in d.get('buecher') or []] or None,bool(d.get('koran',True)),d.get('bonus') if d.get('bonus') in BONUS else 'aus',bool(st),st,min(k+len(weg),60),wo(d))
    return [aufbereiten(r) for r in R if r['n'] not in weg][:k],t,T
VS=Verses(TF.V)
def suche(d):
    """Simple question: one result list. Question with several parts: one list per part, every passage only once."""
    if d.get('sammlungen') and not d.get('buecher'): d={**d,'buecher':sammelbuecher(d['sammlungen']),'koran':False}
    f=(d.get('frage') or '').strip()[:2000]; v=d.get('verstanden') or {}; assert f,'Frage fehlt'; k=min(max(int(d.get('anzahl',10)),1),50); wahl=rubriken(d); selbst=bool(d.get('selbst'))
    L=[]; weg=set(); z=0
    for name in [str(x) for x in v.get('authors') or []][:2] if not d.get('buecher') and v.get('arabic') else []:      # a named scholar: his own books first
        gr=80 if ZWEI and not wo(d) else 40; b=buecherliste({'author':name,'bibliothek':wo(d)},gr)
        if 0<b['anzahl']<=gr: A,t,T=teil(str(v['arabic'])[:500],[str(v['arabic'])[:500]],wahl,{**d,'koran':False,'buecher':[x['book_id'] for x in b['buecher']]},max(6,k//2)); weg|={x['n'] for x in A}; z+=t; L.append({'eigen':name,'zahl':b['anzahl'],'treffer':A,'anfragen':T})
    VK,VZ,nur=VS.keys(f); VT='تفسير '+' '.join(S.lies(TF.V[key][0])['text_search'] for key in VK) if VK and nur else None      # verses written in the question; VT = search text if nothing else is asked
    if not d.get('buecher') and not wahl and not d.get('epochen'):                                                    # a verse: the fixed tafsirs first
        for key in VK or TF.verses([x for x in v.get('verses') or [] if isinstance(x,dict)]):
            t0=time.time(); A=[aufbereiten(S.lies(n)) for n in tafsire(key,vektor(['تفسير '+S.lies(TF.V[key][0])['text_search'][:500] if VT else str(v.get('arabic') or f)[:500]])[0],d) if n not in weg]; weg|={x['n'] for x in A}; z+=time.time()-t0
            if A or VK: r=S.lies(TF.V[key][0]); L.append({'vers':r['citation'],'sure':r['surah_name'],'wortlaut':r['text'],'treffer':A,'anfragen':[],**({'verse_gesamt':VZ} if VZ>len(VK) else {})})
    P=[p for p in v.get('parts') or [] if isinstance(p,dict) and str(p.get('arabic','')).strip()][:4]
    if len(P)<2:
        A,t,T=teil(VT or f,[VT[:500]] if VT else [x for x in [v.get('arabic'),*(v.get('queries') or [])] if isinstance(x,str) and x.strip()][:4],wahl,d,k,weg); return {'teile':L+[{'frage':None,'andere':bool(L),'treffer':A,'anfragen':T}],'sekunden':round(z+t,2)}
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
def zitat(n,z):
    """Not confirmed only because the first word has "and"/"so" (wa-, fa-) attached in the passage: say how it stands there. It is never confirmed silently: the letter can belong to the word."""
    t=S.lies(n)['text'] if 0<=n<S.N else ''; w=woertlich(t,z); k=re.sub(r'^\W+','',z); r={'n':n,'zitat':z,'woertlich':w}
    if 0<=n<S.N and S.lies(n)['kind']=='footnote': r['fussnote']=True
    if not w and k: r.update(next(({'dort':b+k} for b in 'وف' if woertlich(t,b+k)),{}))
    return r
def zitate(d): return {'zitate':[zitat(int(z['n']),str(z['zitat'])) for z in d['zitate'][:30]]}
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
    L=[b for b in S.B if (w or t or q.strip() or kat or d.get('alle')) and all(x in glatt(b['author'] or '') for x in w) and all(x in glatt(b['title']) for x in t) and (not kat or b['category_id']==kat) and (not d.get('bibliothek') or b.get('bibliothek')==d['bibliothek'])]
    if q.strip():
        if re.search('[a-zA-Z]',q):
            if GER is None: GER={b['book_id']:(set(geruest(glatt(b['author'] or ''),False)),set(geruest(glatt(b['title']),False))) for b in S.B}
            import unicodedata; z=unicodedata.normalize('NFKD',q.lower()); z=''.join(c for c in z if not unicodedata.combining(c)); z=re.sub(r"\b(al|as|ar|at|an|ad|az|ash|asch|ibn|b)[- ]",' ',z) if len(z.split())+z.count('-')>1 else z
            G=geruest(re.sub(r"[^a-z ]",' ',re.sub("['’ʿʾ`]",'',z)),True); ibn=bool(re.search(r'\bibn\b',q.lower()))
            L=[b for b in L if G and all(g in GER[b['book_id']][0]|GER[b['book_id']][1] for g in G)]; H=geruest(re.sub(r"[^a-z ]",' ',re.sub("['’ʿʾ`]",'',z)),True,True)
            def vorn(b): a=glatt(b['author'] or ''); n=[geruest(x,False,True) for x in a.split()]; return -sum([h] in n for h in H)*2-sum(g in GER[b['book_id']][0] for g in G)-3*(ibn and any(x=='ابن' and y in [[h] for h in H] for x,y in zip(a.split(),n[1:])))
        else: W=glatt(q).split(); L=[b for b in L if all(x in glatt((b['author'] or '')+' '+b['title']) for x in W)]; vorn=lambda b:0
        L.sort(key=lambda b:(vorn(b),b['start']-b['ende']))                 # large works first
    return {'anzahl':len(L),'buecher':[{k:b[k] for k in ('book_id','title','author','death_year','category_ar')}|({'bibliothek':b['bibliothek']} if ZWEI else {}) for b in L[:min(int(d.get('grenze') or grenze),400)]]}
# ── the user sorts books into subjects himself (page /subjects) ──
def fachliste(d):
    """Books whose subject does not come from the library itself. source: none, modell, shamela, hand or empty for all."""
    L=[b for b in S.B if b.get('category_source') not in (None,'openiti')]; z={k:sum((b['category_source'] or 'none')==k for b in L) for k in ('none','modell','shamela','hand')}; q=d.get('source'); W=glatt(str(d.get('text') or '')[:200]).lower().split(); kat=d.get('category')
    if q: L=[b for b in L if (b['category_source'] or 'none')==q]
    if kat: L=[b for b in L if b['category_id']==kat]
    if W: L=[b for b in L if all(w in (glatt(f"{b['title']} {b['author'] or ''}")+' '+str(b.get('title_lat') or '')+' '+str(b.get('author_lat') or '')).lower() for w in W)]
    L.sort(key=lambda b:b['start']-b['ende']); a=max(0,int(d.get('ab') or 0)); return {'namen':NAMEN,'zahlen':z,'anzahl':len(L),'buecher':[{k:b.get(k) for k in ('book_id','title','title_lat','author','death_year','category_id','category_source','category_guess')}|{'eintraege':b['ende']-b['start']} for b in L[a:a+30]]}
def fachprobe(d):
    b=next(b for b in S.B if b['book_id']==int(d['book_id'])); n=b['ende']-b['start']; return {'stellen':[S.lies(x)['text'][:700] for x in sorted({b['start']+min(n-1,2),b['start']+n//2})]}
FL=threading.Lock()
def fachsetzen(d):
    c=d.get('category_id')
    with FL: b=S.setze(int(d['book_id']),None if c is None else int(c))
    return {k:b[k] for k in ('book_id','category_id','category_source')} if b else {'fehler':'not allowed'}
# ── own collections: named lists of books, kept in extra/my_collections.json (page /collections). Not in the small public selection, which strangers share ──
KLEIN=os.path.exists(C.OWN) and S.N<1000000 and not os.path.exists(os.path.join(C.DATA,'package.json')); SDAT=os.path.join(C.DATA,'extra','my_collections.json'); SL=threading.Lock(); NACH={b['book_id']:b for b in S.B}
def sammlungen(): return json.load(open(SDAT,encoding='utf-8')) if not KLEIN and os.path.exists(SDAT) else []
def sammelbuecher(I): return sorted({x for c in sammlungen() if c['id'] in I for x in c['books']}) or [-1]      # an empty collection finds nothing instead of everything
def sammeln(d):
    """op: create (name, books), add, remove (id, books), rename (id, name), delete (id), nothing = only show. Always returns the list, with "id" also the books of that collection."""
    op=d.get('op'); i=d.get('id'); name=' '.join(str(d.get('name') or '').split())[:80]; neu=[int(x) for x in d.get('books') or []]; neu=[x for x in dict.fromkeys(neu) if x in NACH]
    if op and KLEIN: return {'fehler':'not available here'}
    with SL:
        L=sammlungen(); c=next((c for c in L if c['id']==i),None)
        if op in ('create','rename') and (not name or any(x['name']==name and x is not c for x in L)): return {'fehler':'name'}
        if op and op!='create' and not c: return {'fehler':'unknown collection'}
        if op=='create': i=max([x['id'] for x in L],default=0)+1; c={'id':i,'name':name,'books':neu}; L.append(c)
        elif op=='add': c['books']+=[x for x in neu if x not in set(c['books'])]
        elif op=='remove': c['books']=[x for x in c['books'] if x not in set(neu)]
        elif op=='rename': c['name']=name
        elif op=='delete': L.remove(c); c=None
        elif op: return {'fehler':'unknown op'}
        if op:
            os.makedirs(os.path.dirname(SDAT),exist_ok=True)
            with open(SDAT+'.new','w',encoding='utf-8') as f: json.dump(L,f,ensure_ascii=False)
            os.replace(SDAT+'.new',SDAT)
    return {'sammlungen':[{'id':x['id'],'name':x['name'],'anzahl':sum(b in NACH for b in x['books'])} for x in L]}|({'id':i,'buecher':[{k:NACH[b].get(k) for k in ('book_id','title','author','death_year','category_ar','bibliothek')} for b in c['books'] if b in NACH]} if c else {})
def vorkommen(d):
    L=S.vorkommen([str(x)[:200] for x in d['ausdruecke'][:20]],[int(x) for x in d['buecher'][:40]]); ab=max(int(d.get('ab',0)),0)
    return {'anzahl':len(L),'ab':ab,'stellen':[{k:r[k] for k in ('n','kind','book_id','title','author','death_year','era','citation','chapter')}|{'auszug':z} for r,z in ((S.lies(n),z) for n,z in L[ab:ab+60])]}
def tafsir(d):
    k=(int(d['surah']),int(d['ayah']))
    if k not in TF.V: return {'fehler':'no such verse','treffer':[]}
    r=S.lies(TF.V[k][0]); return {'vers':r['citation'],'sure':r['surah_name'],'wortlaut':r['text'],'treffer':[aufbereiten(S.lies(n)) for n in tafsire(k,vektor([str(d.get('frage') or 'تفسير '+r['text_search'])[:500]])[0],d)]}
def isnad(d): return IS.look(int(d['n'])) if IS.ok and 0<=int(d['n'])<S.N else {'ketten':[],'gleiche':[]}
def person(d): return IS.person(d.get('id'),str(d.get('name') or '')[:200]) if IS.ok else {}
def paket():
    p=[json.load(open(f))['id'].split('-')[0] if os.path.exists(f:=os.path.join(x,'package.json')) else '' for x in (C.DATA,C.SECOND) if x]; q=[x for x in p if x!='quran']
    return (q[0] if len(set(q))==1 and q[0] else 'own') if any(p) else None
NACHLADEN=bool(os.environ.get('MAKTABATI_START'))
def nachladen(d):
    """Back to the page for choosing books: the search program ends with code 75, start.py takes over."""
    if not NACHLADEN: return {'fehler':'not available here'}
    threading.Timer(.6,lambda:os._exit(75)).start(); return {'ok':True}
def verbinden(d):
    """What an AI program needs to use the books on this computer: the finished settings with the right paths."""
    if os.environ.get('SPACE_ID'): return {'fehler':'not available here'}
    p=sys.executable; m=os.path.join(C.HERE,'mcp_server.py'); e={} if PORT==8600 else {'SHAMELA_URL':f'http://127.0.0.1:{PORT}'}; k=lambda o:' '.join(f'{o} {a}={b}' for a,b in e.items())+(' ' if e else '')
    return {'json':json.dumps({'mcpServers':{'shamela':dict({'command':p,'args':[m]},**({'env':e} if e else {}))}},indent=2,ensure_ascii=False),'claude':f'claude mcp add shamela {k("-e")}-- "{p}" "{m}"','codex':f'codex mcp add shamela {k("--env")}-- "{p}" "{m}"'}
def teile():
    """What is on this computer: per library the kind of selection and the number of books."""
    R=[]
    for lib,k,x in [('shamela',S1,C.DATA)]+([('openiti',S.Z,S.Z.C.DATA)] if ZWEI else []):
        f=os.path.join(x,'package.json'); R.append({'lib':lib,'art':'demo' if KLEIN and lib=='shamela' else json.load(open(f))['id'].split('-')[0] if os.path.exists(f) else 'all','n':len(k.B)})
    return R
def facetten():
    Z={}
    for b in S.B: k=(b.get('bibliothek') or 'shamela',b['category_id'],b['era']); Z[k]=Z.get(k,0)+1
    return [[*k,n] for k,n in Z.items()]
PAKET=paket()      # only part of the library, see package.py
def start(d): return {'paket':PAKET,'llm':verstehen.da_schnell(),'auswahl':len(S.B) if KLEIN else 0,'lokal':'' if os.environ.get('SPACE_ID') else 'app' if os.environ.get('MAKTABATI_APP') else 'zip','bibliotheken':list(ZWEI or []) if S1.B else [],'sammlungen':None if KLEIN else sammeln({})['sammlungen'],'isnad':IS.ok,'ordnen':any(b.get('category_source') not in (None,'openiti') for b in S.B),'gruppen':[{'id':g,'rubriken':[S.rubriken[r] for r in L if r in S.rubriken]} for g,L in G.items() if any(r in S.rubriken for r in L)],'schulen':{k:r for k,r in SCHULE.items() if r in S.rubriken},'epochen':sorted({b['era'] for b in S.B}),'nachladen':NACHLADEN,'teile':teile(),'facetten':facetten(),'eintraege':S.N-(6236 if ZWEI else 0),'buecher':len(S.B)}
WEGE={'/api/nachladen':nachladen,'/api/verbinden':verbinden,'/api/collections':sammeln,'/api/subjects':fachliste,'/api/subjects/sample':fachprobe,'/api/subjects/set':fachsetzen,'/api/start':start,'/api/suche':suche,'/api/umgebung':umgebung,'/api/zitate':zitate,'/api/buecher':buecherliste,'/api/vorkommen':vorkommen,'/api/tafsir':tafsir,'/api/isnad':isnad,'/api/person':person,'/api/antwort':antwort,'/api/verstehen':lambda d:verstehen.verstehe(d['frage'][:2000])}
# online connection for AI programs (MCP over HTTP, address /mcp), only where MCP_HTTP=1 is set
MCP=None
if os.environ.get('MCP_HTTP')=='1':
    import mcp_server as MCP; MCP.URL=f'http://127.0.0.1:{PORT}'
DEMO=f'This is the public online demo: only {len(S.B)} well-known works and the complete Quran are installed, not the whole library. If something is not found, say that it may stand in works that are not installed here.' if KLEIN else ''      # only said where the demo library is installed
def mcp_antwort(m):
    r={'jsonrpc':'2.0','id':m['id']}
    try:
        e=MCP.antwort(m)
        if m.get('method')=='initialize' and DEMO: e['instructions']+='\n\nIMPORTANT: '+DEMO
        if m.get('method')=='tools/list': e={'tools':[{**x,'description':(DEMO+' '+x['description']).strip(),'annotations':{'readOnlyHint':True,'openWorldHint':False}} for x in e['tools']]}
        r['result']=e
    except LookupError: r['error']={'code':-32601,'message':'Method not found'}
    return r
class H(BaseHTTPRequestHandler):
    def log_message(s,*a): pass                       # questions are never written to a log
    def aus(s,c,b,t='application/json; charset=utf-8'):
        s.send_response(c); [s.send_header(*x) for x in (('Content-Type',t),('Content-Length',str(len(b))),('Cache-Control','no-store'),('X-Content-Type-Options','nosniff'),('Content-Security-Policy',"default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'"))]; s.end_headers(); s.wfile.write(b)
    def ok(s): return s.headers.get('Host','').lower() in ERLAUBT or s.aus(403,b'{"fehler":"Host nicht erlaubt"}')
    def do_GET(s):
        if s.ok() is not True: return
        if s.path.split('?')[0] in('/','/index.html'): s.aus(200,open(os.path.join(C.HERE,'page.html'),'rb').read(),'text/html; charset=utf-8')
        elif s.path.split('?')[0]=='/subjects': s.aus(200,open(os.path.join(C.HERE,'subjects.html'),'rb').read(),'text/html; charset=utf-8')
        elif s.path.split('?')[0]=='/collections': s.aus(200,open(os.path.join(C.HERE,'collections.html'),'rb').read(),'text/html; charset=utf-8')
        else: s.aus(405 if MCP and s.path.split('?')[0]=='/mcp' else 404,b'{}')
    def mcp(s):
        n=int(s.headers.get('Content-Length',0))
        if not 0<n<=100000: return s.aus(400,b'{}')
        try: m=json.loads(s.rfile.read(n)); assert isinstance(m,dict)
        except Exception: return s.aus(400,b'{}')
        if 'id' not in m or 'method' not in m: return s.aus(202,b'')       # notifications need no answer
        try: s.aus(200,json.dumps(mcp_antwort(m),ensure_ascii=False).encode())
        except Exception as e: traceback.print_exc(); s.aus(500,b'{}')
    def do_POST(s):
        if s.ok() is not True: return
        if MCP and s.path.split('?')[0]=='/mcp': return s.mcp()
        if s.path not in WEGE or 'application/json' not in s.headers.get('Content-Type','') or int(s.headers.get('Content-Length',0))>100000: return s.aus(400,b'{}')
        if s.path in ('/api/nachladen','/api/verbinden') and s.client_address[0]!='127.0.0.1': return s.aus(403,b'{}')      # only from this computer
        try: s.aus(200,json.dumps(WEGE[s.path](json.loads(s.rfile.read(int(s.headers['Content-Length'])))),ensure_ascii=False).encode())
        except Exception as e:
            if s.path!='/api/verstehen': traceback.print_exc()
            s.aus(500,json.dumps({'fehler':type(e).__name__}).encode())
if __name__=='__main__': 
    L=[ThreadingHTTPServer((h,PORT),H) for h in HOST]      # one listener per address
    for x in L[1:]: threading.Thread(target=x.serve_forever,daemon=True).start()
    if not os.environ.get('MAKTABATI_START'): print('ready: '+' '.join(f'http://{h}:{PORT}' for h in HOST),flush=True)
    try: L[0].serve_forever()
    except KeyboardInterrupt: pass
