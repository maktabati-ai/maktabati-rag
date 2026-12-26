"""Zweite Auswertung (nach dem ersten Ergebnis hinzugenommen): Antwort aus der gefragten Quelle selbst (Buecher des Verfassers, der Rechtsschule, der Epoche, des Fachgebiets) statt nur ein Bericht darueber."""
import json,os,sys,numpy as np,re
H=os.path.expanduser('~/'); os.environ['SHAMELA_DATA']=H+'rag/shamela-data'; sys.path.insert(0,H+'Shamela_Rebuild/skill/shamela-search/scripts'); import config as C
B=[b for b in json.load(open(C.BOOKS))]; st=np.array([b['start'] for b in B]); o=np.argsort(st); B=[B[i] for i in o]; st=st[o]
F=json.load(open('fragen.json')); L=json.load(open('treffer2.json'))['L']; N={(r[0],r[1]):r[2] for x in('noten_alle.json','noten_ohne.json') for r in json.load(open(x))}; rng=np.random.default_rng(0)
def aus(i,n):
    if n<6236: return False
    b=B[int(np.searchsorted(st,n,side='right'))-1]; q=F[i]; return (not q['rub'] or b['category_id'] in q['rub']) and (not q['ep'] or b['era'] in q['ep']) and (not q['bu'] or b['book_id'] in q['bu'])
def tr(i,g,k,t,sel): return any(N.get((i,n))==2 and (not sel or aus(i,n)) for n in L[f'{i}|{g}|{k}'][:t])
A=[('alle',range(59))]+[(a,[i for i,q in enumerate(F) if q['art']==a]) for a in dict.fromkeys(q['art'] for q in F)]+[('Verfasser+Einzelwerk',[i for i,q in enumerate(F) if q['bu']])]
for a,I in A:
    print(a,len(I))
    for g in('alles','eng','ohne'):
        if g=='ohne' and not all(f'{i}|ohne|ar beides' in L for i in I): continue
        for k,ts in(('ar beides',(1,3,10)),('ar Bedeutung',(1,3,5))): print(f'  {g:6s}{k:13s}','irgendwer: '+' / '.join(f'{100*np.mean([tr(i,g,k,t,0) for i in I]):.0f}' for t in ts),'  aus der gefragten Quelle selbst: '+' / '.join(f'{100*np.mean([tr(i,g,k,t,1) for i in I]):.0f}' for t in ts),' (Top',ts,')')
    for g in('eng','ohne'):
        if g=='ohne' and not all(f'{i}|ohne|ar beides' in L for i in I): continue
        d=np.array([tr(i,g,'ar beides',10,1)*1.-tr(i,'alles','ar beides',10,1) for i in I]); b=d[rng.integers(0,len(d),(4000,len(d)))].mean(1)*100; print(f'  Gewinn {g}, Quelle selbst, Top10: {100*d.mean():+.0f} [{np.quantile(b,.025):+.0f}; {np.quantile(b,.975):+.0f}]')
