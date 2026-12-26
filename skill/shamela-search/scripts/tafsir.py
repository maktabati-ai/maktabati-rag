"""Questions about a verse: look it up in a fixed list of tafsirs (tafsirs.json). A tafsir follows the order of the Quran, so the place is found by aligning the whole Quran text with the whole book. The verse itself always comes from the Quran text in the database, never from the language model."""
import bisect,hashlib,json,os,re,threading,numpy as np
import config as C
from textnorm import stichwort
RESULT=re.compile(r'والصواب من|الصواب في ذلك|اولي الاقوال|اولي هذه الاقوال|اولي التاويل|اولي القولين|اولي ذلك|والراجح|والصحيح|القول الصحيح|والاظهر|والاصح|والمختار|والاول اصح|والاول اولي|والاول اظهر|والحاصل|والظاهر ان')      # the author gives his own result
HEAD=re.compile(r'سورة [^\[\]()]{2,25}\((\d+)\) ?: ?(?:الآيات|الآية|آية|آيَةً|الآيَاتُ) (\d+)(?: ?(?:الى|إلى) (\d+))?'); DIG=str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789')      # headings with sura and verse, where an edition has them
def norm(t): return ' '.join(w for w in re.findall(r'\w+',stichwort(t)) if not w.isdigit())
class Texts:
    """The normalised texts of one book, read from the disk when needed."""
    def __init__(s,blob,at): s.blob=blob; s.at=at
    def __len__(s): return len(s.at)-1
    def __getitem__(s,i): return s.blob[s.at[i]:s.at[i+1]].tobytes().decode()
class Tafsir:
    def __init__(s,S):
        s.S=S; s.lock=threading.Lock(); s.books=None; s.V={}; n=sum(1 for _ in range(min(6236,S.N)))
        for i,x in enumerate(S.tafel(0).slice(0,n).to_pylist()): s.V[x['surah'],x['ayah']]=(i,norm(x['text_search']),x['surah_name'])
    def files(s):
        """Where the finished alignment is kept. The name changes with the library, the list of tafsirs and this program, so an old one is never used."""
        h=hashlib.sha256()
        for f in (s.S.C.FILES,s.S.C.BOOKS,os.path.join(C.HERE,'tafsirs.json'),os.path.join(C.HERE,'textnorm.py'),os.path.abspath(__file__)): h.update(open(f,'rb').read())
        p=os.path.join(s.S.C.DATA,'index','tafsir_'+h.hexdigest()[:12]); return p+'.json',p+'.txt'
    def read(s,B):
        j,t=s.files()
        if not (os.path.exists(j) and os.path.exists(t)): return None
        try:
            M=json.load(open(j)); assert os.path.getsize(t)==M['size']; blob=np.memmap(t,dtype=np.uint8,mode='r') if M['size'] else np.zeros(0,np.uint8)
            return [(B[x['book']],Texts(blob,x['at']),[tuple(y) for y in x['places']]) for x in M['books']]
        except (ValueError,KeyError,AssertionError,OSError): return None
    def write(s,L):
        j,t=s.files(); M=[]; o=0
        try:
            with open(t+'.new','wb') as f:
                for b,T,P in L:
                    at=[o]
                    for x in T: o+=f.write(x.encode()); at.append(o)
                    M.append({'book':b['book_id'],'at':at,'places':[[int(v),int(e)] for v,e in P]})
            with open(j+'.new','w') as f: json.dump({'size':o,'books':M},f)
            os.replace(t+'.new',t); os.replace(j+'.new',j)
        except OSError: pass                                              # a folder that cannot be written to: then it is worked out at every start
    def load(s):
        with s.lock:
            if s.books is None: s.books=s.read({b['book_id']:b for b in s.S.B})
            if s.books is None:
                B={b['book_id']:b for b in s.S.B}; L=[]
                for i in json.load(open(os.path.join(C.HERE,'tafsirs.json'),encoding='utf-8'))['books']:
                    if i not in B: continue
                    a,e=B[i]['start'],B[i]['ende']; T=[]; H=[]
                    while a<e:
                        d=int(np.searchsorted(s.S.dstart,a,side='right'))-1; o=int(s.S.dstart[d]); b=min(e,o+s.S.D[d]['zeilen']); t=s.S.tafel(d).slice(a-o,b-a); T+=[norm(x) if k=='text' else '' for x,k in zip(t['text_search'].to_pylist(),t['kind'].to_pylist())]; H+=[(int(m[1]),int(m[2]),int(m[3] or m[2]),a-B[i]['start']+z) for z,(x,k) in enumerate(zip(t['text'].to_pylist(),t['kind'].to_pylist())) if k=='text' for m in HEAD.finditer(x.translate(DIG))]; a=b
                    L.append((B[i],T,s.align(T,H)))
                s.write(L); s.books=s.read(B) or L
        return s.books
    def verses(s,wanted):
        """wanted: [{'surah','ayah','words'}] from the language model. Only what the Quran text confirms is used."""
        R=[]
        for w in wanted[:2]:
            t=norm(str(w.get('words',''))); k=(w.get('surah'),w.get('ayah')); has=lambda v:t and (' '+t+' ' in ' '+v+' ' or (len(t)>=4 and t in v))
            if k in s.V and has(s.V[k][1]): R.append(k); continue
            H=[q for q,v in s.V.items() if has(v[1])]; H=[q for q in H if q[0]==k[0]] or H
            if 0<len(H)<=3: R.append(H[0])
        return list(dict.fromkeys(R))
    def align(s,T,H=()):
        """Where each verse is explained: the longest run of verse quotations that is in the order of the Quran in both the verse and the book. Quotations out of order (cross references) drop out."""
        W=[]; own=[]
        for i,w,_ in s.V.values(): W+=w.split(); own+=[i]*len(w.split())
        G={}
        for n in (3,2):
            for k in range(len(W)-n+1):
                if n==2 and own[k]!=own[k+1]: continue
                g=(W[k],W[k+1],W[k+2]) if n==3 else (W[k],W[k+1]); G[g]=-1 if g in G and G[g]!=own[k] else own[k]
        G={g:v for g,v in G.items() if v>=0}; P={}
        for e,t in enumerate(T):
            w=t.split()
            for g in zip(w,w[1:],w[2:]):
                if g in G: P[G[g],e]=P.get((G[g],e),0)+1
            for g in zip(w,w[1:]):
                if g in G: P[G[g],e]=P.get((G[g],e),0)+.3
        for su,x,y,e in H:
            for a in range(x,min(y,x+60)+1):
                if (su,a) in s.V: P[s.V[su,a][0],e]=20
        L=sorted(P); m=len(T)+1; F=[(0,-1)]*(m+1); prev=[-1]*len(L)
        for k,(v,e) in enumerate(L):
            q=e+1; b=(0,-1)
            while q: b=max(b,F[q]); q&=q-1
            prev[k]=b[1]; c=(b[0]+(P[v,e] if P[v,e]==20 else min(P[v,e],6)),k); q=e+1
            while q<=m: F[q]=max(F[q],c); q+=q&-q
        q=m; b=(0,-1)
        while q: b=max(b,F[q]); q&=q-1
        k=b[1]; C=[]
        while k>=0: C.append(L[k]); k=prev[k]
        return C[::-1]                                                    # (verse, entry), both ascending
    def place(s,book,key):
        """Range of entries that explain this verse in one book, or None."""
        b,T,C=book; v,vt,_=s.V[key]; w=vt.split()
        i=bisect.bisect_left(C,(v,-1)); j=bisect.bisect_left(C,(v+1,-1)); lo=C[i-1] if i else None; hi=C[j] if j<len(C) else None
        if i==j and not (lo and hi and v-lo[0]<=8 and hi[0]-v<=8): return None
        if j==i and lo: lo=C[bisect.bisect_left(C,(lo[0],-1))]            # no quotation of its own: start where the verse before begins
        a=C[i][1] if j>i else lo[1] if lo else hi[1]; A=max(0,(lo[1] if lo else a)-2); Z=min(len(T),max(hi[1] if hi else a,a)+3)
        q=[' '.join(w[k:k+4]) for k in range(0,len(w),4)][:12]; q=[x for x in q if len(x)>=8] or [vt]
        O=[e for e in range(A,Z) if any(x in T[e] for x in q)]
        if O: a=min(a,O[0])
        z=max([a]+[e for _,e in C[i:j]]+O); nx=[e for _,e in C[j:j+400] if e>z]
        end=min(len(T),z+7,(nx[0] if nx[0]>z+1 else nx[0]+1) if nx else len(T))
        return b['start']+a,b['start']+end
    def look(s,key,vector,per_book=2):
        """Per tafsir the best matching passages; if the author states his own result, that passage is included."""
        R=[]
        for book in s.load():
            r=s.place(book,key)
            if not r: continue
            T=book[1]; o=book[0]['start']; I,_=s.S.bedeutung(vector,[r],r[1]-r[0]); I=[int(i) for i in I if T[int(i)-o]]
            if not I: continue
            m=[i for i in I if RESULT.search(T[i-o])]; c=[I[0]]+([m[0]] if m else [])+I[1:]; R+=sorted(list(dict.fromkeys(c))[:per_book])
        return R
