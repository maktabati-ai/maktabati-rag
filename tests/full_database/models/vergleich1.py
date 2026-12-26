"""Gleiche 174 Fragen, verschiedene Sprachmodelle uebersetzen: Trefferquote in der ganzen Bibliothek (Bedeutung + Stichwort), strenger Test. Dazu: Gebiet richtig geraten?"""
import os,sys,json,glob,time,numpy as np; H=os.path.expanduser('~/'); os.environ['SHAMELA_DATA']=H+'rag/shamela-data'; os.chdir(H+'rag/v2'); sys.path[:0]=[H+'rag/v2',H+'Shamela_Rebuild/skill/shamela-search/scripts']
from kern import Suche,suchtext,stichwort; from gruppen import G,VON; from text import putz; import pyarrow.parquet as pq; from sentence_transformers import SentenceTransformer; from concurrent.futures import ThreadPoolExecutor
T0=time.time(); MO=[m for m in('glimmer','gemma31','gemma12') if os.path.exists(f'llmvergleich/verstehen_{m}.json')]; O={m:json.load(open(f'llmvergleich/verstehen_{m}.json')) for m in MO}; LG=[l for l in(os.environ['SPRACHE'],) if all(l in O[m] for m in MO)]
def sh(t): w=stichwort(t).split(); return {tuple(w[i:i+4]) for i in range(max(1,len(w)-3))}
A=json.load(open('../vergleich/fragen5.json')); zi={x['ziel']:x['zeile'] for x in json.load(open('kleintest/fragen.json'))}; v1={r['zeile']:r['text'] for r in pq.read_table('kleintest/v1.parquet',columns=['zeile','text']).to_pylist()}; Z=[sh(putz(v1[zi[x['ziel']]])) for x in A][::2]; zr=json.load(open('messung/zielrubrik.json'))['A'][::2]
m=max(glob.glob(H+'.cache/huggingface/hub/models--nvidia--Nemotron-3-Embed-1B-BF16/snapshots/*'),key=lambda d:len(os.listdir(d))); M=SentenceTransformer(m,device='cpu',local_files_only=True); S=Suche(12)
J=[(x,l,i) for x in MO for l in LG for i in range(174) if 'fehler' not in O[x][l][i]]; V=M.encode(['query: '+suchtext(O[x][l][i]['arabic']) for x,l,i in J],batch_size=16,normalize_embeddings=True).astype('float32')
D={j:S.bedeutung(v,None,150)[0].tolist() for j,v in zip(J,V)}
with ThreadPoolExecutor(12) as e: W=dict(zip(J,e.map(lambda j:S.stichworte(O[j[0]][j[1]][j[2]]['arabic'],None,150).tolist(),J)))
BG={}
def gebiet(j):
    o=O[j[0]][j[1]][j[2]]; k=tuple(sorted({r for g in o['groups'] for r in G[g]})); BG.setdefault(k,S.bereiche(list(k),koran=False)); return BG[k]
[gebiet(j) for j in J]; DF={j:S.bedeutung(v,gebiet(j),150)[0].tolist() for j,v in zip(J,V)}
with ThreadPoolExecutor(12) as e: WF=dict(zip(J,e.map(lambda j:S.stichworte(O[j[0]][j[1]][j[2]]['arabic'],gebiet(j),150).tolist(),J)))
def rang(L,g):
    for p,n in enumerate(L[:10],1):
        s=sh(S.lies(n)['text_search'])
        if len(s&g)>=.5*min(len(s),len(g)) and min(len(s),len(g))>=5: return p
    return 99
R={x:{l:np.full(174,99) for l in LG} for x in MO}
for x,l,i in J: R[x][l][i]=rang([n for n,_ in S.verbund([y for y in(D[x,l,i],W[x,l,i]) if len(y)])],Z[i])
RF={x:{l:np.full(174,99) for l in LG} for x in MO}; RB={x:{l:np.full(174,99) for l in LG} for x in MO}; RS={x:{l:np.full(174,99) for l in LG} for x in MO}
for x,l,i in J: RF[x][l][i]=rang([n for n,_ in S.verbund([y for y in(DF[x,l,i],WF[x,l,i]) if len(y)])],Z[i]); RB[x][l][i]=rang(D[x,l,i],Z[i]); RS[x][l][i]=rang(W[x,l,i],Z[i])
json.dump({x:{l:R[x][l].tolist() for l in LG} for x in MO},open('llmvergleich/raenge_'+os.environ['SPRACHE']+'.json','w')); rng=np.random.default_rng(0)
for l in LG:
    print(l)
    for x in MO:
        r=R[x][l]; g=[i for i in range(174) if 'fehler' not in O[x][l][i]]; t=f'  {x:8s} Platz1 {100*(r==1).mean():3.0f}  Top10 {100*(r<=10).mean():3.0f}  Gebiet dabei {100*np.mean([VON[zr[i]] in O[x][l][i]["groups"] for i in g]):3.0f} %  Fehler {174-len(g)}'
        if x!='glimmer': d=(r<=10)*1.-(R['glimmer'][l]<=10); b=d[rng.integers(0,174,(4000,174))].mean(1)*100; t+=f'   gegen Glimmer {100*d.mean():+.0f} [{np.quantile(b,.025):+.0f}; {np.quantile(b,.975):+.0f}]'
        print(t)
ZW=[{w for t in z for w in t} for z in Z]; QW={j:set(S.worte(O[j[0]][j[1]][j[2]]['arabic'])) for j in J}; top=lambda r:100*(r<=10).mean(); C=__import__('collections').Counter
for l in LG:
    print('\nWARUM',l)
    for x in MO:
        g=[i for i in range(174) if (x,l,i) in QW]; q=[QW[x,l,i] for i in g]; o=[O[x][l][i] for i in g]
        print(f"  {x:8s} Suchwoerter {np.mean([len(w) for w in q]):.1f}, davon in der gesuchten Stelle {100*np.mean([len(w&ZW[i])/max(1,len(w)) for i,w in zip(g,q)]):.0f} % | nur Bedeutung {top(RB[x][l]):.0f}, nur Stichwort {top(RS[x][l]):.0f}, beides {top(R[x][l]):.0f}, beides mit Filtern des Modells {top(RF[x][l]):.0f}")
        d=(RF[x][l]<=10)*1.-(R[x][l]<=10); print(f"           Gebiete je Frage {np.mean([len(a['groups']) for a in o]):.1f}, richtiges dabei {100*np.mean([VON[zr[i]] in O[x][l][i]['groups'] for i in g]):.0f} %, zuerst {100*np.mean([O[x][l][i]['groups'][0]==VON[zr[i]] for i in g]):.0f} % | Rechtsschule gesetzt {sum(bool(a.get('schools')) for a in o)}, Verfasser {sum(bool(a.get('authors')) for a in o)}, Vers {sum(bool(a.get('verses')) for a in o)}, zerlegt {sum(bool(a.get('parts')) for a in o)}, zu allgemein {sum(bool(a['broad']) for a in o)} | Filter: {int((d>0).sum())} gewonnen, {int((d<0).sum())} verloren | haeufigste {C(b for a in o for b in a['groups']).most_common(4)}")
    for x in MO[1:]:
        g=[i for i in range(174) if (x,l,i) in QW and ('glimmer',l,i) in QW]; print(f"  {x} gegen glimmer: gleiche Suchwoerter {100*np.mean([len(QW[x,l,i]&QW['glimmer',l,i])/max(1,len(QW[x,l,i]|QW['glimmer',l,i])) for i in g]):.0f} %, gleiche Gebiete {100*np.mean([set(O[x][l][i]['groups'])==set(O['glimmer'][l][i]['groups']) for i in g]):.0f} %, nur {x} findet {int(((R[x][l]<=10)&(R['glimmer'][l]>10)).sum())}, nur glimmer {int(((R[x][l]>10)&(R['glimmer'][l]<=10)).sum())}")
json.dump({f'{x}|{l}|{i}':[O[x][l][i]['arabic'],O[x][l][i]['groups'],int(R[x][l][i]),int(RF[x][l][i])] for x,l,i in J},open('llmvergleich/einzeln_'+os.environ['SPRACHE']+'.json','w'),ensure_ascii=False)
print('fertig',int(time.time()-T0),'s')
