"""Verfasser- und Werkfragen noch einmal, eingegrenzt, aber ohne den Namen in der Frage."""
import json
F=json.load(open('fragen.json')); I=[i for i,q in enumerate(F) if q['art'] in('Verfasser','Einzelwerk')]
N=['ما علاج الرياء؟','ما المسائل التي يُكفَّر فيها الفلاسفة؟','أقسام المصلحة: الضروريات والحاجيات والتحسينات','ما حكم طلاق الثلاث بلفظ واحد؟','هل يتعارض العقل الصريح والنقل الصحيح؟','تغير الفتوى بتغير الأزمنة والأمكنة','العسل ومنافعه والتداوي به','إبطال القياس وأدلته','العمل بالحديث الضعيف في فضائل الأعمال','ما تعريف البدعة؟','ما مقاصد الشريعة الضرورية؟','علاقة العصبية بالملك والدولة','ما شروط الإمامة والخلافة؟','ما مسافة القصر في السفر؟','شرح حديث إنما الأعمال بالنيات','من المغضوب عليهم ولا الضالين؟','بيع الذهب بالذهب','محمد بن إسحاق صاحب المغازي','ما علة الربا؟','ما تعريف البيان؟','سبب الخلاف في الوضوء من مس الذكر']
assert len(N)==len(I); import os,sys,glob; H=os.path.expanduser('~/'); os.environ['SHAMELA_DATA']=H+'rag/shamela-data'; sys.path.insert(0,H+'Shamela_Rebuild/skill/shamela-search/scripts')
from kern import Suche,suchtext; from sentence_transformers import SentenceTransformer
m=max(glob.glob(H+'.cache/huggingface/hub/models--nvidia--Nemotron-3-Embed-1B-BF16/snapshots/*'),key=lambda d:len(os.listdir(d))); V=SentenceTransformer(m,device='cpu',local_files_only=True).encode(['query: '+suchtext(x) for x in N],normalize_embeddings=True).astype('float32'); S=Suche(14); D=json.load(open('treffer.json'))
for i,x,v in zip(I,N,V):
    for k,a in (('ar Bedeutung',False),('ar beides',True)):
        R=S.suche(x,v,mit_stichwort=a,buecher=F[i]['bu'],koran=False)[0]; D['L'][f'{i}|ohne|{k}']=[r['n'] for r in R]
        for r in R: D['T'][str(r['n'])]=dict(t=r['text'],titel=r.get('title') or '',autor=r.get('author') or '',tod=r.get('death_year'),rub=r.get('category_ar') or '',ort=r['citation'],kap='')
json.dump(D,open('treffer2.json','w'),ensure_ascii=False); A={(r[0],r[1]) for r in json.load(open('noten_alle.json'))}; P=sorted({(int(k.split('|')[0]),n) for k,v in D['L'].items() if '|ohne|' in k for n in v}-A); json.dump(P,open('probe_ohne.json','w')); print(len(P),'neue Paare')
