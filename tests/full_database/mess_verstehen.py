"""Jede zweite A-Frage (174) auf Deutsch, Arabisch, Tuerkisch durch das Sprachmodell."""
import json,os,time,sys; from concurrent.futures import ThreadPoolExecutor; from verstehen import verstehe
P=os.path.expanduser('~/rag/v2/messung/'); F=json.load(open(P+'fragen.json')); t=time.time(); O={}
def f(x):
    for i in range(3):
        try: return verstehe(x,120)
        except Exception as e: r=str(e)
    return {'fehler':r}
for l in ('de','ar','tr'):
    with ThreadPoolExecutor(6) as e: O[l]=list(e.map(f,F['A|'+l][::2]))
    json.dump(O,open(P+'verstehen.json','w'),ensure_ascii=False); print(l,len(O[l]),'Fehler',sum('fehler' in x for x in O[l]),int(time.time()-t),'s',flush=True)
