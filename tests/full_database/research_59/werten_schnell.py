"""Bewertet jedes Paar Frage/Stelle blind (ohne Suchart und Rang) mit dem lokalen Sprachmodell. 2 = beantwortet die Frage, 1 = Thema, keine Antwort, 0 = passt nicht."""
import json,urllib.request,random,os; from concurrent.futures import ThreadPoolExecutor
F=json.load(open('fragen.json')); D=json.load(open('treffer.json')); P=sorted({(int(k.split('|')[0]),n) for k,v in D['L'].items() for n in v[:10 if 'beides' in k else 5]}); random.Random(1).shuffle(P); P=[tuple(x) for x in json.load(open('probe.json'))] if os.environ.get('PROBE') else P
S={'type':'object','properties':{'note':{'type':'integer','enum':[0,1,2]}},'required':['note']}
SYS='''Du bewertest Treffer einer Suche in klassischen arabischen Büchern. Beurteile nur, ob die STELLE die FRAGE beantwortet, nicht ob ihre Aussage richtig ist.
2 = Im Text der Stelle selbst steht eine Antwort auf die Frage oder auf ihren Kern. Fragt jemand nach einer bestimmten Rechtsschule, einem Verfasser, einer Zeit oder einem Werk, muss die Antwort von dort stammen oder ihnen ausdrücklich zugeschrieben sein. Angaben zu Buch und Verfasser zählen dabei mit.
1 = Die Stelle behandelt das Thema, beantwortet die Frage aber nicht, oder sie gibt nur die Ansicht anderer wieder.
0 = Die Stelle behandelt etwas anderes, oder es ist nur eine Überschrift, ein Inhaltsverzeichnis oder eine Quellenangabe.
Sei streng. Im Zweifel die kleinere Note.'''
def note(p):
    i,n=p; t=D['T'][str(n)]; u=f"FRAGE: {F[i]['de']}\n{F[i]['ar']}\n\nBUCH: {t['titel']}\nVERFASSER: {t['autor']} (gest. {t['tod'] or 'unbekannt'} n. H.)\nFACHGEBIET: {t['rub']}\nKAPITEL: {t['kap'][:200]}\nSTELLE:\n{t['t'][:3500]}"
    d=dict(model='glimmer',temperature=0,max_tokens=400,messages=[dict(role='system',content=SYS),dict(role='user',content=u)],response_format={'type':'json_schema','json_schema':{'name':'n','schema':S}},thinking_budget_tokens=0)
    for v in range(3):
        try:
            a=json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8090/v1/chat/completions',json.dumps(d).encode(),{'Content-Type':'application/json'}),timeout=180))['choices'][0]['message']['content']; x=json.loads(a); return p,x['note'],x.get('begruendung','')
        except Exception as e: f=repr(e)[:150]
    return p,None,f
R=[]
with ThreadPoolExecutor(int(os.environ.get('N','4'))) as e:
    for k,x in enumerate(e.map(note,P)):
        R.append([*x[0],x[1],x[2]])
        if k%200==0: print(k,len(P),flush=True); json.dump(R,open('noten_'+os.environ.get('AUS','alle')+'.json','w'),ensure_ascii=False)
json.dump(R,open('noten_'+os.environ.get('AUS','alle')+'.json','w'),ensure_ascii=False); print('fertig',len(R),'ohne Note',sum(r[2] is None for r in R))
