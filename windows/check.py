"""Checks the installed Windows program: demo library, search, then a small choice from both libraries through the page for choosing books.
    python check.py <folder of the installed program>
    Always run it with an empty SHAMELA_DATA too: only then the search files are built from the beginning."""
import json,os,re,signal,subprocess,sys,time,urllib.request as u
A=os.path.abspath(sys.argv[1]); START=[os.path.join(A,'python','python.exe'),os.path.join(A,'app','start.py')] if os.name=='nt' else [sys.executable,os.path.join(A,'start.py')]
env=dict(os.environ,PYTHONUTF8='1',PYTHONUNBUFFERED='1',MAKTABATI_APP='1',PYTHONNOUSERSITE='1'); env.setdefault('SHAMELA_PYTHON',START[0]); PORT=env.get('PORT','8600')
def post(url,d): return json.load(u.urlopen(u.Request(url,json.dumps(d).encode(),{'Content-Type':'application/json'}),timeout=120))
def api(w,d): return post(f'http://127.0.0.1:{PORT}/api/{w}',d)
def run(name,args,minutes,chosen=None):
    log=open(name+'.log','w+',encoding='utf-8'); t=time.time(); p=subprocess.Popen(START+args,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=os.name!='nt'); sent=not chosen
    text=lambda:open(name+'.log',encoding='utf-8',errors='replace').read()
    try:
        while True:
            assert p.poll() is None,f'{name}: the program ended\n'+text()[-3000:]
            assert time.time()-t<minutes*60,f'{name}: not ready after {minutes} minutes\n'+text()[-3000:]
            if not sent and (m:=re.search(r'http://127\.0\.0\.1:\d+/\S+/',text())): print('choice sent',post(m.group(0)+'ok',chosen),flush=True); sent=True
            if sent:
                try: s=api('start',{}); break
                except OSError: pass
            time.sleep(2)
        print(f"{name}: open after {time.time()-t:.0f} s, {s['buecher']} books, package {s['paket']}, text for {s['lokal']}",flush=True)
        yield s
    finally:
        if os.name=='nt': subprocess.run(['taskkill','/F','/T','/PID',str(p.pid)],capture_output=True)
        else: os.killpg(p.pid,signal.SIGTERM)
        p.wait(); log.close(); time.sleep(3)
def hits(q,**x):
    t0=time.time(); T=api('suche',dict(frage=q,klug=False,**x))['teile']; n=sum(len(t['treffer']) for t in T); print(f'  {len(q)} characters: {n} passages in {time.time()-t0:.1f} s',flush=True); assert n,q; return T
for s in run('demo',['--demo','--yes','--no-browser'],25):
    assert s['auswahl'] and s['lokal']=='app' and s['nachladen']; t0=time.time(); T=hits('Baqara 183'); assert time.time()-t0<15,'first verse search is slow'; assert any('2:183' in str(t.get('vers')) for t in T),'verse 2:183 missing'; hits('أدب المتعلم مع معلمه')
    for e in s['epochen']: hits('ما فضل الصيام',epochen=[e],koran=False)
    for g in s['gruppen']: hits('ما فضل الصيام',gruppen=[g['id']],koran=False)
    # the button "choose other books", then back without a change
    old=len(open('demo.log',encoding='utf-8').read()); assert api('nachladen',{})=={'ok':True}; t0=time.time(); back=False
    while True:
        assert time.time()-t0<240,'not back after the page for choosing books'; time.sleep(1); x=open('demo.log',encoding='utf-8',errors='replace').read()[old:]
        if not back and (m:=re.search(r'http://127\.0\.0\.1:\d+/\S+/',x)): assert json.load(u.urlopen(m.group(0)+'data'))['back']; post(m.group(0)+'ok',{'back':True}); back=True
        if back:
            try: assert api('start',{})['auswahl']; break
            except OSError: pass
    print(f'  other books and back: {time.time()-t0:.0f} s',flush=True)
B={lib:json.load(open(os.path.join(os.path.dirname(START[1]),'scripts',f),encoding='utf-8')) for lib,f in (('shamela','books.json'),('openiti','books_openiti.json'))}
sys.path.insert(0,os.path.join(os.path.dirname(START[1]),'scripts')); import package
C={lib:[b['book_id'] for b in package.books(lib)[:3]] for lib in ('shamela','openiti')}
for s in run('choice',['--choose','--no-browser'],25,C):
    assert s['buecher']==6 and not s['auswahl'],s['buecher']; assert [(x['lib'],x['art'],x['n']) for x in s['teile']]==[('shamela','own',3),('openiti','own',3)] and sum(x[3] for x in s['facetten'])==6; hits('ما حكم هذه المسألة')
print('ALL CHECKS PASSED')
