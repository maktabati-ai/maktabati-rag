import json,numpy as np,collections
F=json.load(open('fragen.json')); L=json.load(open('treffer.json'))['L']; N={(r[0],r[1]):r[2] for r in json.load(open('noten_alle.json'))}; rng=np.random.default_rng(0); n=len(F); G={}
for g in('alles','eng'):
    for k in('ar Bedeutung','ar Stichwort','ar beides','de Bedeutung'): G[g,k]=[[N.get((i,x)) for x in L[f'{i}|{g}|{k}'][:10 if 'beides' in k else 5]] for i in range(n)]
def z(X,I,t): return np.array([any(v==2 for v in X[i][:t]) for i in I])
def zeile(I):
    for (g,k),X in G.items():
        p=np.mean([sum(v==2 for v in X[i][:5])/5 for i in I])*100; print(f"  {g:6s}{k:14s} Platz1 {100*z(X,I,1).mean():3.0f}  Top3 {100*z(X,I,3).mean():3.0f}  Top5 {100*z(X,I,5).mean():3.0f}  "+(f"Top10 {100*z(X,I,10).mean():3.0f}  " if 'beides' in k else ' '*11)+f"brauchbar unter ersten 5: {p:3.0f} %")
print('alle',n); zeile(range(n))
for t in(1,3,5):
    d=z(G['eng','ar beides'],range(n),t)*1.-z(G['alles','ar beides'],range(n),t); b=d[rng.integers(0,n,(4000,n))].mean(1)*100; print(f'  eng gegen alles, beides, Top{t}: {100*d.mean():+.0f} [{np.quantile(b,.025):+.0f}; {np.quantile(b,.975):+.0f}]')
p=np.array([[sum(v==2 for v in G[g,'ar beides'][i]) for g in('alles','eng')] for i in range(n)]); d=p[:,1]-p[:,0]; b=d[rng.integers(0,n,(4000,n))].mean(1); print('  brauchbare Stellen unter 10:',p.mean(0).round(1),'Unterschied',d.mean().round(1),np.quantile(b,[.025,.975]).round(1))
for a in dict.fromkeys(q['art'] for q in F): I=[i for i,q in enumerate(F) if q['art']==a]; print(a,len(I)); zeile(I)
print('nichts unter 10, eng:',[F[i]['de'] for i in range(n) if not z(G['eng','ar beides'],[i],10)[0]])
