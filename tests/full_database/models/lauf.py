"""100 eigene Fragen x 3 Sprachen durch ein Sprachmodell. Aufruf: lauf.py NAME PORT ohne|mit  (Nachdenken)"""
import json,os,sys,time,urllib.request; N,P,D=sys.argv[1:]; os.environ['LLM_URL']=f'http://127.0.0.1:{P}/v1'; sys.path.insert(0,os.path.expanduser('~/Shamela_Rebuild/skill/shamela-search/scripts')); import verstehen; from concurrent.futures import ThreadPoolExecutor
if D=='ohne':
    R=urllib.request.Request
    class Q(R):
        def __init__(s,url,data=None,*a,**k):
            if data and b'"messages"' in data: d=json.loads(data); d['thinking_budget_tokens']=0; data=json.dumps(d).encode()
            super().__init__(url,data,*a,**k)
    urllib.request.Request=Q; verstehen.Request=Q
F=json.load(open('fragen.json')); t=time.time(); O={}
def f(x):
    for i in range(3):
        try: return verstehen.verstehe(x,240)
        except Exception as e: r=repr(e)[:200]
    return {'fehler':r}
for l in('de','tr','ar'):
    with ThreadPoolExecutor(6) as e: O[l]=list(e.map(f,[q[l] for q in F]))
    json.dump(O,open(f'verstehen_{N}.json','w'),ensure_ascii=False); print(N,l,len(O[l]),'Fehler',sum('fehler' in x for x in O[l]),int(time.time()-t),'s',flush=True)
