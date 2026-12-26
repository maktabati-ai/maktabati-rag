"""174 Fragen je Sprache durch ein Sprachmodell (gleiche Anweisung wie im Suchprogramm). Aufruf: verstehen_lauf.py glimmer|gemma31|gemma12 PORT"""
import json,os,sys,time; N,P=sys.argv[1:]; os.environ['LLM_URL']=f'http://127.0.0.1:{P}/v1'; sys.path.insert(0,os.path.expanduser('~/Shamela_Rebuild/skill/shamela-search/scripts')); from verstehen import verstehe; from concurrent.futures import ThreadPoolExecutor
F=json.load(open('../messung/fragen.json')); t=time.time(); O={}
def f(x):
    for i in range(3):
        try: return verstehe(x,240)
        except Exception as e: r=repr(e)[:200]
    return {'fehler':r}
for l in('de','tr','ar'):
    with ThreadPoolExecutor(6) as e: O[l]=list(e.map(f,F['A|'+l][::2]))
    json.dump(O,open(f'verstehen_{N}.json','w'),ensure_ascii=False); print(N,l,len(O[l]),'Fehler',sum('fehler' in x for x in O[l]),int(time.time()-t),'s',flush=True)
