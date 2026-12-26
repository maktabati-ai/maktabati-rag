"""Bewertet Gemma dieselben Stellen anders als Glimmer? Uebereinstimmung und Folgen fuer die Kernzahlen."""
import json,sys,os,numpy as np; H=os.path.expanduser('~/'); sys.path.insert(0,H+'Shamela_Rebuild/skill/shamela-search/scripts'); os.environ['SHAMELA_DATA']=H+'rag/shamela-data'; import config as C
R='../recherche/'; F=json.load(open(R+'fragen.json')); L=json.load(open(R+'treffer.json'))['L']; g={(r[0],r[1]):r[2] for r in json.load(open(R+'noten_alle.json'))}; N={'glimmer':g}
for x in('gemma12','gemma31'):
    if os.path.exists(f'noten_{x}.json'): N[x]={(r[0],r[1]):r[2] for r in json.load(open(f'noten_{x}.json'))}
P=[tuple(x) for x in json.load(open(R+'probe.json'))]; M=json.load(open(R+'probe_meine.json')); B=sorted(json.load(open(C.BOOKS)),key=lambda b:b['start']); st=np.array([b['start'] for b in B])
def aus(i,n):
    if n<6236: return False
    b=B[int(np.searchsorted(st,n,side='right'))-1]; q=F[i]; return (not q['rub'] or b['category_id'] in q['rub']) and (not q['ep'] or b['era'] in q['ep']) and (not q['bu'] or b['book_id'] in q['bu'])
for x,n in N.items():
    k=[p for p in n if p in g and n[p] is not None]; print(f"{x}: {len(n)} Stellen, 'beantwortet' {100*np.mean([n[p]==2 for p in k]):.0f} %, gleich wie Glimmer {100*np.mean([(n[p]==2)==(g[p]==2) for p in k]):.0f} %, gleich wie Claude {sum((n[p]==2)==(m==2) for p,m in zip(P,M) if p in n)} von {sum(p in n for p in P)}")
    if not all((i,z) in n for i in range(59) for a in('alles','eng') for z in L[f'{i}|{a}|ar beides'][:10]): print('  noch nicht vollstaendig'); continue
    for a in('alles','eng'):
        h=lambda I,s:100*np.mean([any(n[i,z]==2 and (not s or aus(i,z)) for z in L[f'{i}|{a}|ar beides'][:10]) for i in I]); print(f"  {a:6s} Top10 irgendein Buch {h(range(59),0):.0f}, gefragte Quelle {h(range(59),1):.0f}, 21 Gelehrte/Werke eigene Buecher {h([i for i in range(59) if F[i]['bu']],1):.0f}")
