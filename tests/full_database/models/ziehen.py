"""Zieht zufaellige Textstellen aus Shamela (feste Zufallszahl 2612), ein Buch hoechstens einmal, mindestens 60 Woerter. Ohne Ansehen des Inhalts."""
import os,sys,json,numpy as np; H=os.path.expanduser('~/'); os.environ['SHAMELA_DATA']=H+'rag/shamela-data'; sys.path.insert(0,H+'Shamela_Rebuild/skill/shamela-search/scripts'); from kern import Suche
S=Suche(4); r=np.random.default_rng(2612); L=[]; B=set(); v=0
while len(L)<125:
    n=int(r.integers(6236,S.N)); v+=1; x=S.lies(n)
    if x.get('book_id') in B or len(x['text_search'].split())<60: continue
    B.add(x['book_id']); L.append({'n':n,'buch':x.get('book_title') or x.get('title'),'zitat':x.get('citation'),'text':x['text']})
json.dump(L,open('stellen.json','w'),ensure_ascii=False,indent=0); print('gezogen',len(L),'Versuche',v,'Felder',list(x))
