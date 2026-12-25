"""Von Anfang bis Ende: Frage → Sprachmodell → Suche. Aufruf: mess_ende.py de. Zaehlt gesuchten Wortlaut in irgendeiner Ausgabe (wie mess_auswertung, Satz A)."""
import sys,json,os,time,numpy as np,pyarrow.parquet as pq; from kern import *; from gruppen import G,VON; from text import putz
l=sys.argv[1]; P=V2+'messung/'; H=os.path.expanduser('~/rag/'); F=json.load(open(P+'fragen.json'))['A|'+l][::2]; O=json.load(open(P+'verstehen.json'))[l]; q=np.load(P+'fragen.npz')['A|'+l][::2]; zr=json.load(open(P+'zielrubrik.json'))['A'][::2]
SM={'hanafi':14,'maliki':15,'shafii':16,'hanbali':17}
def sh(t): w=stichwort(t).split(); return {tuple(w[i:i+4]) for i in range(max(1,len(w)-3))}
A=json.load(open(H+'vergleich/fragen5.json')); zi={x['ziel']:x['zeile'] for x in json.load(open(V2+'kleintest/fragen.json'))}; v1={r['zeile']:r['text'] for r in pq.read_table(V2+'kleintest/v1.parquet',columns=['zeile','text']).to_pylist()}; Z=[sh(putz(v1[zi[x['ziel']]])) for x in A][::2]
gut=[i for i,o in enumerate(O) if 'fehler' not in o]; print(l,'Fragen',len(gut),'von',len(O),'| Zielgruppe zuerst genannt',round(100*np.mean([O[i]['groups'][0]==VON[zr[i]] for i in gut])),'% unter den gewaehlten',round(100*np.mean([VON[zr[i]] in O[i]['groups'] for i in gut])),'% Gruppen im Mittel',round(np.mean([len(O[i]['groups']) for i in gut]),1),'| als allgemein markiert',sum(O[i]['broad'] for i in gut),flush=True)
from sentence_transformers import SentenceTransformer; import torch,glob
m=SentenceTransformer(max(glob.glob(os.path.expanduser('~/.cache/huggingface/hub/models--nvidia--Nemotron-3-Embed-1B-BF16/snapshots/*')),key=lambda d:len(os.listdir(d))),device='cuda:1',model_kwargs={'dtype':torch.bfloat16,'attn_implementation':'sdpa'},local_files_only=True); enc=lambda T:m.encode(['query: '+suchtext(x) for x in T],batch_size=32,normalize_embeddings=True).astype(np.float32)
va=enc([O[i]['arabic'] for i in gut]); S=Suche(kerne=6); R={}; t=time.time()
def rang(I,g):
    for p,n in enumerate(I[:10],1):
        s=TXT.setdefault(int(n),None) or sh(S.lies(int(n))['text_search']); TXT[int(n)]=s
        if len(s&g)>=.5*min(len(s),len(g)) and min(len(s),len(g))>=5: return p
    return 999
TXT={}
for a,i in enumerate(gut):
    o=O[i]; TXT.clear(); r=sorted({x for g in o['groups'] for x in G[g]}); ber=S.bereiche(r); D=lambda v,b:S.bedeutung(v,b)[0]
    d0,a0,s0=D(q[i],None),D(va[a],None),S.stichworte(o['arabic'],None); a1,s1=D(va[a],ber),S.stichworte(o['arabic'],ber); z=lambda L,b='aus':[n for n,_ in S.verbund(L,b)]; rs=set(r)
    def weich(L,x):
        P=S.verbund(L); t=len(L)/61; f=lambda n:(S.buch(n) or {'category_id':3})['category_id'] in rs; return [n for n,_ in sorted(((n,p+x*t*f(n)) for n,p in P),key=lambda y:-y[1])]
    V={'3 arabisch + Stichwort, alles':z([a0,s0]),'11 = 3 + Originalfrage':z([a0,s0,d0]),'12 = 3 + Gruppenlisten':z([a0,s0,a1,s1]),'13 = 3 + Gruppe weich 0.05':weich([a0,s0],.05),'14 = 3 + Gruppe weich 0.15':weich([a0,s0],.15),'15 = 11 + Gruppe weich 0.05':weich([a0,s0,d0],.05),'16 = 11 + Bonus leicht':z([a0,s0,d0],'leicht'),'17 = 3 + Bonus leicht':z([a0,s0],'leicht')}
    for k,I in V.items(): R.setdefault(k,[]).append(rang(I,Z[i]))
for k,x in R.items(): x=np.array(x); print(f'{l} {k:34s} Platz1 {100*np.mean(x==1):5.1f}  Top5 {100*np.mean(x<=5):5.1f}  Top10 {100*np.mean(x<=10):5.1f}')
json.dump(R,open(P+f'ende2_{l}.json','w')); print(l,'fertig',int(time.time()-t),'s')
