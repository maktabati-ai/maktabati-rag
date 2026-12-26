"""100 eigene Fragen (von Claude): Trefferquote je Sprachmodell, ganze Bibliothek Shamela. Treffer = gezogene Stelle oder gleicher Wortlaut in anderer Ausgabe. Aufruf: auswerten.py SPRACHE"""
import os,sys,json,glob,time,numpy as np,torch; H=os.path.expanduser('~/'); l=sys.argv[1]; E=H+'rag/v2/eigene/'; os.environ['SHAMELA_DATA']=H+'rag/shamela-data'; os.chdir(H+'rag/v2'); sys.path[:0]=[H+'rag/v2',H+'Shamela_Rebuild/skill/shamela-search/scripts']
from kern import Suche,suchtext,stichwort; from gruppen import G,VON; from sentence_transformers import SentenceTransformer; from concurrent.futures import ThreadPoolExecutor
T=time.time(); S=Suche(12); F=json.load(open(E+'fragen.json')); K=len(F); MO=[m for m in('glimmer_mit','glimmer','gemma31','gemma12') if os.path.exists(E+f'verstehen_{m}.json') and l in json.load(open(E+f'verstehen_{m}.json'))]; O={m:json.load(open(E+f'verstehen_{m}.json'))[l] for m in MO}
def sh(t): w=stichwort(t).split(); return {tuple(w[i:i+4]) for i in range(max(1,len(w)-3))}
Z=[sh(S.lies(q['n'])['text_search']) for q in F]; B=[S.buch(q['n']) for q in F]; ZR=[VON[b['category_id']] for b in B]; ZW=[{w for t in z for w in t} for z in Z]
J=[('direkt',i,q[l]) for i,q in enumerate(F)]+[(m,i,O[m][i]['arabic']) for m in MO for i in range(K) if 'fehler' not in O[m][i]]
p=max(glob.glob(H+'.cache/huggingface/hub/models--nvidia--Nemotron-3-Embed-1B-BF16/snapshots/*'),key=lambda d:len(os.listdir(d))); M=SentenceTransformer(p,device='cpu',model_kwargs={'dtype':torch.float32,'attn_implementation':'sdpa'},local_files_only=True)
V=M.encode(['query: '+(suchtext(x) if l=='ar' or m!='direkt' else x) for m,i,x in J],batch_size=16,normalize_embeddings=True).astype('float32'); del M; assert len(V)==len(J) and np.isfinite(V).all() and abs(np.linalg.norm(V,axis=1)-1).max()<.01,'Vektoren kaputt'; print('Vektoren',int(time.time()-T),'s',file=sys.stderr)
CA={}
def sn(n):
    if n not in CA: CA[n]=sh(S.lies(n)['text_search'])
    return CA[n]
def rang(L,i):
    for r,n in enumerate(L[:10],1):
        if n==F[i]['n']: return r
        s=sn(n); g=Z[i]
        if len(s&g)>=.5*min(len(s),len(g)) and min(len(s),len(g))>=5: return r
    return 99
ver=lambda *A:[n for n,_ in S.verbund([a for a in A if len(a)])]
with ThreadPoolExecutor(8) as e: ST=list(e.map(lambda j:S.stichworte(j[2],None,150).tolist() if l=='ar' or j[0]!='direkt' else [],J))
R={}; BE=[S.bedeutung(v,None,150)[0].tolist() for v in V]; print('Suche',int(time.time()-T),'s',file=sys.stderr)
AL={n for d,w in zip(BE,ST) for L in(d,w,ver(d,w)) for n in L[:10]}
with ThreadPoolExecutor(12) as e: list(e.map(sn,sorted(AL)))
print('Texte',len(AL),int(time.time()-T),'s',file=sys.stderr)
for (m,i,x),d,w in zip(J,BE,ST):
    for a,L in(('Bedeutung',d),('Stichwort',w),('beides',ver(d,w))): R.setdefault((m,a),np.full(K,99))[i]=rang(L,i)
for (m,i,x),v in zip(J,V):   # eingegrenzt auf Buch und Fachgebiet der gesuchten Stelle (exakte Suche, nur Bedeutung)
    for a,b in(('im Fachgebiet',S.bereiche([B[i]['category_id']],koran=False)),('im Buch',S.bereiche(None,None,[B[i]['book_id']],koran=False))): R.setdefault((m,a),np.full(K,99))[i]=rang(S.bedeutung(v,b,150)[0].tolist(),i)
rg=np.random.default_rng(0); q=lambda r:100*(r<=10).mean(); print(f'SPRACHE {l}, {K} Fragen, Prozent')
for m in ['direkt']+MO:
    r=R[m,'beides']; t=f"  {m:12s} beides Platz1 {100*(r==1).mean():3.0f} Top10 {q(r):3.0f} | nur Bedeutung {q(R[m,'Bedeutung']):3.0f} nur Stichwort {q(R[m,'Stichwort']):3.0f} | nur Bedeutung, Fachgebiet {q(R[m,'im Fachgebiet']):3.0f} Buch {q(R[m,'im Buch']):3.0f}"
    if m in MO:
        ok=[i for i in range(K) if 'fehler' not in O[m][i]]; W=[set(S.worte(O[m][i]['arabic'])) for i in ok]; t+=f" | Gebiet richtig {100*np.mean([ZR[i] in O[m][i]['groups'] for i in ok]):.0f} Suchwoerter {np.mean([len(w) for w in W]):.1f} davon in Stelle {100*np.mean([len(w&ZW[i])/max(1,len(w)) for i,w in zip(ok,W)]):.0f} zu allgemein {sum(bool(O[m][i]['broad']) for i in ok)} Fehler {K-len(ok)}"
    if m!='glimmer' and 'glimmer' in MO: d=(r<=10)*1.-(R['glimmer','beides']<=10); b=d[rg.integers(0,K,(4000,K))].mean(1)*100; t+=f" | gegen glimmer {100*d.mean():+.0f} [{np.quantile(b,.025):+.0f}; {np.quantile(b,.975):+.0f}]"
    print(t)
json.dump({f'{m}|{a}':r.tolist() for (m,a),r in R.items()},open(E+f'raenge_{l}.json','w')); print('fertig',int(time.time()-T),'s')
