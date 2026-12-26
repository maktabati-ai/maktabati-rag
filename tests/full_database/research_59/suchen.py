"""59 Recherchefragen: ganze Bibliothek / eingegrenzt, je Bedeutung, Stichwort, beides (arabisch) und deutsch nach Bedeutung. Speichert die ersten 10 verschiedenen Treffer."""
import os,sys,json,glob,time; H=os.path.expanduser('~/'); os.environ['SHAMELA_DATA']=H+'rag/shamela-data'; sys.path.insert(0,H+'Shamela_Rebuild/skill/shamela-search/scripts')
from kern import Suche,suchtext; from sentence_transformers import SentenceTransformer; from concurrent.futures import ThreadPoolExecutor
F=json.load(open('fragen.json')); m=max(glob.glob(H+'.cache/huggingface/hub/models--nvidia--Nemotron-3-Embed-1B-BF16/snapshots/*'),key=lambda d:len(os.listdir(d))); M=SentenceTransformer(m,device='cpu',local_files_only=True)
va=M.encode(['query: '+suchtext(q['ar']) for q in F],normalize_embeddings=True).astype('float32'); vd=M.encode(['query: '+q['de'] for q in F],normalize_embeddings=True).astype('float32'); S=Suche(10); T0=time.time(); print('Vektoren da',flush=True)
def los(a):
    i,eng=a; q=F[i]; f=dict(rubriken=q['rub'],epochen=q['ep'],buecher=q['bu'],koran=False) if eng else {}; o={}
    o['ar Bedeutung']=S.suche(q['ar'],va[i],mit_stichwort=False,**f)[0]; o['ar Stichwort']=S.suche(q['ar'],None,**f)[0]; o['ar beides']=S.suche(q['ar'],va[i],**f)[0]; o['de Bedeutung']=S.suche(q['de'],vd[i],mit_stichwort=False,**f)[0]; return i,eng,o
L={}; TX={}
with ThreadPoolExecutor(4) as e:
    for i,eng,o in e.map(los,[(i,g) for i in range(len(F)) for g in(0,1)]):
        for k,R in o.items(): L[f"{i}|{'eng' if eng else 'alles'}|{k}"]=[r['n'] for r in R]; TX.update({r['n']:dict(t=r['text'],titel=r.get('title') or 'القرآن',autor=r.get('author') or '',tod=r.get('death_year'),rub=r.get('category_ar') or '',ort=r['citation'],kap=str(r.get('chapter') or r.get('heading') or '')) for r in R})
json.dump(dict(L=L,T=TX),open('treffer.json','w'),ensure_ascii=False); print('fertig',int(time.time()-T0),'s',len(TX),'Stellen',len({(k.split('|')[0],n) for k,v in L.items() for n in v}),'Paare')
