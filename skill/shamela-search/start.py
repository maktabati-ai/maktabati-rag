"""One command for everything: installs what is missing, downloads the library, prepares it and opens the search page.

    python3 start.py            opens a page to choose the books, then installs and starts. Run it again at any time: finished steps are skipped
    python3 start.py --demo     small demo with 59 well-known works and the Quran (0.5 GB of data instead of 42 GB, plus program packages and the embedding model)
    python3 start.py --choose   opens the page for choosing books again (whole library, periods, subjects, single books)
    python3 start.py --package classical    a ready-made part of Shamela without the page: classical = authors who died up to 1300 AH,
                                early = up to 600 AH, hadith = hadith collections, commentaries and tafsir, all = everything
    python3 start.py --openiti  adds the second library OpenITI (9,507 works, about 37 GB more). Once is enough, later starts find it.
                                Together with --package only the same part of OpenITI
    python3 start.py --no-fast  leaves out the fast index (saves 14.6 GB, with OpenITI another 9.7 GB; searching the whole library takes longer)
    python3 start.py --yes      does not ask

Everything goes into one folder (default: shamela-data in your home folder, change it with the variable SHAMELA_DATA).
To remove everything, delete that folder. The embedding model is stored there too."""
import argparse,glob,json,os,re,shutil,subprocess,sys,threading,time,urllib.request,webbrowser
HERE=os.path.dirname(os.path.abspath(__file__)); SC=os.path.join(HERE,'scripts'); DATASET='Maktabati/shamela-v2'; DEMO='Maktabati/shamela-demo'; DATASET2='Maktabati/openiti-v2'; MODEL='nvidia/Nemotron-3-Embed-1B-BF16'
p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('--demo','--trial',dest='trial',action='store_true'); p.add_argument('--package'); p.add_argument('--choose',action='store_true'); p.add_argument('--openiti',action='store_true'); p.add_argument('--no-fast',action='store_true'); p.add_argument('--yes',action='store_true'); p.add_argument('--no-browser',action='store_true'); p.add_argument('--inside',action='store_true',help=argparse.SUPPRESS); a=p.parse_args()
sys.path.insert(0,SC); from words import say,num,head,fit,green,gold,grey,bold
READY=('classical','early','hadith','all')
if a.trial and (a.openiti or a.package or a.choose): sys.exit('--demo does not go together with --package, --choose or --openiti.')
if a.package and a.package not in READY: sys.exit('--package needs classical, early, hadith or all. To choose single books use --choose.')
if os.name!='posix' and not a.inside and not os.environ.get('MAKTABATI_LOOP'):      # Windows: one outer process that starts again when "choose other books" was clicked
    import signal; e=dict(os.environ,MAKTABATI_LOOP='1'); r=[sys.executable,os.path.abspath(__file__)]+sys.argv[1:]; signal.signal(signal.SIGINT,signal.SIG_IGN)
    while (code:=subprocess.run(r,env=e).returncode)==75: e['MAKTABATI_BACK']='file'; r=r[:2]+['--choose']+['--no-browser']*a.no_browser+['--no-fast']*a.no_fast
    sys.exit(code)
if not a.inside and not os.environ.get('MAKTABATI_BACK'): head()
APP=bool(os.environ.get('SHAMELA_PYTHON')); step=lambda n,t:print(f"\n  {green(f'[{n-APP}/{4-APP}]')}  {fit(t,9)}",flush=True)      # the Windows program already contains step 1
BASE=os.path.abspath(os.path.expanduser(os.environ.get('SHAMELA_DATA','~/shamela-data')))
def folder(lib,name):
    if name=='all': return BASE if lib=='shamela' else os.path.join(BASE,'openiti')
    return os.path.join(BASE,name if lib=='shamela' else 'openiti-'+name)
has=lambda d,*x:os.path.exists(os.path.join(d,*x))
if not a.inside:
    if sys.version_info<(3,10): sys.exit('Python 3.10 or newer is needed. Get it from https://www.python.org/downloads/')
    d=BASE
    while not os.path.exists(d): d=os.path.dirname(d)
    free=shutil.disk_usage(d).free/1e9; import package
    V=os.path.join(BASE,'python'); PY=os.environ.get('SHAMELA_PYTHON') or os.path.join(V,*(('Scripts','python.exe') if os.name=='nt' else ('bin','python'))); mark=os.path.join(V,'installed.ok')
    saved=os.path.join(BASE,'choice.json'); last=json.load(open(saved)) if os.path.exists(saved) else {'shamela':'all','openiti':'all' if has(folder('openiti','all'),'downloaded.ok') else None} if has(BASE,'downloaded.ok') else None      # what was chosen last time: for each library all, a ready-made part, a choice of the user or nothing
    def cost(lib,name):                                        # GB still needed for one library
        d=folder(lib,name); got=has(d,'downloaded.ok'); flat=has(d,'index','vectors_1024.npy')
        if name=='all': return (0 if got else {'shamela':28,'openiti':20}[lib] if a.no_fast else {'shamela':42,'openiti':29}[lib])+(0 if flat else {'shamela':12,'openiti':8}[lib])
        return 0 if got and flat else package.gb(package.choose(lib,name,d))
    hub=os.environ.get('HF_HUB_CACHE') or os.path.join(BASE,'model'); model=bool(glob.glob(os.path.join(hub,'models--'+MODEL.replace('/','--'),'snapshots','*','*.safetensors')))
    back=os.environ.get('MAKTABATI_BACK'); backfile=os.path.join(BASE,'back.json')
    if back=='file': back=open(backfile).read()
    program=lambda:(0 if os.path.exists(mark) or os.environ.get('SHAMELA_PYTHON') else 6)+(0 if model else 2.2)
    clicked=False
    if a.trial: plan={'demo':True}
    elif a.package: plan={'shamela':a.package,'openiti':a.package if a.openiti else None}
    elif last and not a.choose: plan=dict(last)
    elif not a.choose and (a.yes or a.no_fast or a.no_browser or a.openiti): plan={'shamela':'all','openiti':None}
    else:
        import chooser; own=lambda lib,n:n if n in (None,'all') else [b['book_id'] for b in package.choose(lib,n,folder(lib,n))]
        old={lib:last.get(lib) for lib in ('shamela','openiti')} if last and not last.get('demo') else {}
        there=sum({'shamela':54,'openiti':37}[lib] if n=='all' else package.gb(package.choose(lib,n,folder(lib,n))) for lib,n in old.items() if n and has(folder(lib,n),'downloaded.ok'))      # already on the disk
        try: k=chooser.choose(free+there,{lib:own(lib,n) for lib,n in old.items() if n!='quran'} or None,back=bool(back),model=model,program=program(),demo=bool((json.loads(back) if back else last or {}).get('demo')),have=[x for x,ok in [('demo',has(BASE,'trial','downloaded.ok'))]+[(lib,n and has(folder(lib,n),'downloaded.ok')) for lib,n in old.items()] if ok])
        except KeyboardInterrupt: k={}
        if not k: sys.exit('\n'+say('Nothing was changed.'))
        clicked=True; plan=json.loads(back) if k.get('back') else {'demo':True} if k.get('demo') else {}
        for lib in () if plan else ('shamela','openiti'):
            w=k.get(lib); name=w
            if isinstance(w,list):
                name=next((n for n in ('classical','early','hadith') if sorted(b['book_id'] for b in package.choose(lib,n))==w),None)
                if not name: import hashlib; name='own-'+hashlib.sha256(json.dumps(w).encode()).hexdigest()[:8]; os.makedirs(folder(lib,name),exist_ok=True); json.dump(w,open(os.path.join(folder(lib,name),'selection.json'),'w'))
            plan[lib]=name
        if not plan.get('demo') and not plan['shamela']: plan['shamela']='quran'                 # only OpenITI: the search still takes the Quran from Shamela
    if a.openiti and not a.package: plan={'shamela':plan.get('shamela') or 'all','openiti':'all'}
    demo=plan.get('demo'); parts=[] if demo else [(lib,plan[lib]) for lib in ('shamela','openiti') if plan.get(lib)]; DATA=os.path.join(BASE,'trial') if demo else folder(*parts[0])
    env=dict(os.environ,SHAMELA_DATA=DATA,HF_HUB_CACHE=os.environ.get('HF_HUB_CACHE') or os.path.join(BASE,'model')); [env.setdefault(*x) for x in (('TQDM_ASCII',' █'),('HF_HUB_DISABLE_SYMLINKS_WARNING','1'),('HF_HUB_VERBOSITY','error'),('TRANSFORMERS_VERBOSITY','error'))]; env['MAKTABATI_BASE']=BASE; env.pop('MAKTABATI_BACK',None); env.pop('PYTHONPATH',None); env.pop('SECOND_DATA',None)
    env['SHAMELA_PLAN']=json.dumps({'demo':bool(demo),'parts':[[lib,n,folder(lib,n),folder(lib,last[lib]) if last and last.get(lib) not in (None,'all',n) else None] for lib,n in parts]})
    need=(0 if has(DATA,'downloaded.ok') else 1) if demo else sum(cost(*x) for x in parts)
    if need>=.1 or not model: need+=program()
    if need>=1:
        what=[] if os.environ.get('SHAMELA_PYTHON') or os.path.exists(mark) else [say('program packages')]
        if not model: what.append(say('the embedding model {m} (required)',m=MODEL))
        what+=[say('the demo library')] if demo else [{'shamela':'Shamela','openiti':'OpenITI'}[lib]+('' if n=='all' else f" ({say('only the Quran')})" if n=='quran' else f" ({say('{n} books',n=num(len(package.choose(lib,n,folder(lib,n)))))})") for lib,n in parts]
        print(f"\n  {bold(say('Folder'))}: {BASE}\n  {say('Space needed: about {n} GB (free: {f} GB)',n=f'{need:.0f}',f=f'{free:.0f}')}\n  {bold(say('Downloads'))}:"+''.join(f'\n    · {x}' for x in what),flush=True)
        if free<need: sys.exit(say('Not enough free space. Choose another folder with SHAMELA_DATA, or fewer books with --choose.'))
        if not a.yes and not clicked and input('\n  '+say('Download and install now? [y/N] ')).strip().lower() not in ('y','yes','j','ja','evet','e'): sys.exit(say('Nothing was changed.'))
    os.makedirs(BASE,exist_ok=True)
    if not a.trial and not (clicked and k.get('back')): json.dump(plan,open(saved,'w'))
    if not os.environ.get('SHAMELA_PYTHON') and not os.path.exists(mark):
        step(1,say('Installing program packages. This takes about 5 to 10 minutes ...'))
        try: subprocess.run([sys.executable,'-m','venv',V],check=True)
        except subprocess.CalledProcessError: sys.exit('Python could not create its own environment. On Debian or Ubuntu run: sudo apt install python3-venv')
        pip=[PY,'-m','pip','install','--disable-pip-version-check']
        if sys.platform=='linux' and not shutil.which('nvidia-smi'): subprocess.run(pip+['torch','--index-url','https://download.pytorch.org/whl/cpu'],check=True)     # without an NVIDIA card this saves several GB
        subprocess.run(pip+['-r',os.path.join(HERE,'requirements.txt')],check=True); open(mark,'w').close()
    r=[PY,os.path.abspath(__file__),'--inside']+[f'--{x.replace("_","-")}' for x in ('no_fast','no_browser') if getattr(a,x)]+(['--choose'] if a.choose or a.package or a.openiti else [])
    if os.name=='posix': sys.stdout.flush(); os.execve(PY,r,env)      # same process, so that stopping it stops everything
    import signal; signal.signal(signal.SIGINT,signal.SIG_IGN); code=subprocess.run(r,env=env).returncode      # Ctrl+C is handled by the inner process
    if code==75: json.dump(plan,open(backfile,'w'))
    sys.exit(code)
plan=json.loads(os.environ['SHAMELA_PLAN']); parts=plan['parts'] or [['shamela','demo',os.environ['SHAMELA_DATA'],None]]; env=dict(os.environ)
sys.excepthook=lambda t,v,b:print('\n'+say('Stopped.')) if t is KeyboardInterrupt else sys.__excepthook__(t,v,b)
port=os.environ.get('PORT','8600'); url=f'http://127.0.0.1:{port}'
def running():
    try: return json.load(urllib.request.urlopen(urllib.request.Request(url+'/api/start',b'{}',{'Content-Type':'application/json'}),timeout=3))
    except Exception: return None
if running():
    if a.choose: sys.exit(say('The search program is still running with the earlier books ({u}). Stop it there with Ctrl+C, then start again. Your choice is saved.',u=url))
    print('\n  '+green(say('Already running:')),bold(url)); a.no_browser or webbrowser.open(url); sys.exit()
if any(not has(d,'downloaded.ok') for _,_,d,_ in parts):
    def snapshot_download(*a,**k):                             # in a process of its own, so that its progress bars end before the next message
        if r:=subprocess.run([sys.executable,'-c','import json,sys\nfrom huggingface_hub import snapshot_download as s\na,k=json.loads(sys.argv[1])\ntry: s(*a,**k)\nexcept KeyboardInterrupt: sys.exit(130)',json.dumps([a,k])]).returncode: print('\n'+say('Stopped.')); sys.exit(r)
    step(2,say('Downloading what is still missing. Large libraries can take hours. If it stops, just start again, it continues.')); snapshot_download(MODEL)
for lib,name,d,earlier in parts:
    if not has(d,'downloaded.ok'):
        print(f"\n     {'OpenITI' if lib=='openiti' else 'Shamela'} ...",flush=True)
        if name in ('all','demo'): snapshot_download(DEMO if name=='demo' else DATASET if lib=='shamela' else DATASET2,repo_type='dataset',local_dir=d,allow_patterns=['text/*','vectors_1024_int8/*','index/*','extra/*','books.json'],ignore_patterns=['index/hnsw*'] if a.no_fast else None)
        else: import package; package.build(lib,name,d,earlier)
        open(os.path.join(d,'downloaded.ok'),'w').close()
for lib,name,d,_ in parts:
    if not (has(d,'index','vectors_1024.npy') and has(d,'index','keywords.db')):
        step(3,say('Preparing the search files ...'))
        if subprocess.run([sys.executable,os.path.join(SC,'prepare.py')],env=dict(os.environ,SHAMELA_DATA=d)).returncode: sys.exit(say('Preparation failed. The message above says why.'))
    if lib=='openiti': env['SECOND_DATA']=d
import signal; again=False
def unused():
    """Names folders of earlier choices, so that nobody keeps gigabytes without knowing."""
    B=os.environ['MAKTABATI_BASE']; now={os.path.abspath(x[2]) for x in parts}; L=[d for d in sorted(glob.glob(os.path.join(B,'*'))) if has(d,'downloaded.ok') and os.path.abspath(d) not in now and re.fullmatch('trial|(openiti-)?(own-\\w+|classical|early|hadith|quran)',os.path.basename(d))]
    if L: print('\n'+say('Not in use at the moment. You can delete these folders if you no longer need them:')+''.join(f"\n  {d}  ({num(sum(os.path.getsize(os.path.join(p,f)) for p,_,F in os.walk(d) for f in F)/1e9,1)} GB)" for d in L))
def stop(*_): raise KeyboardInterrupt
for x in ('SIGINT','SIGTERM','SIGHUP','SIGBREAK'):      # closing the window also ends the search program
    if hasattr(signal,x): signal.signal(getattr(signal,x),stop)
step(4,say('Starting the search program. The first start can take one or two minutes ...')); s=subprocess.Popen([sys.executable,os.path.join(SC,'server.py')],env=dict(env,MAKTABATI_START='1'))
try:
    while s.poll() is None and not running(): time.sleep(1)
    if s.poll() is None:
        unused(); print(f"\n  {grey('─'*58)}\n  {green(say('The library is open:'))}  {bold(url)}\n  {say('Keep this window open. Stop with Ctrl+C.')}\n\n  {grey(fit(say('You can also search with your own AI: click “Connect my AI” on the page.')))}",flush=True); a.no_browser or webbrowser.open(url)
    code=s.wait(); again=code==75
    if code==75 and os.name=='posix':                         # "choose other books" was clicked on the search page
        e=dict(os.environ,SHAMELA_DATA=os.environ['MAKTABATI_BASE'],MAKTABATI_BACK=json.dumps({'demo':True} if plan['demo'] else {lib:next((n for l,n,*_ in parts if l==lib),None) for lib in ('shamela','openiti')})); [e.pop(x,None) for x in ('SHAMELA_PLAN','SECOND_DATA')]
        r=[sys.executable,os.path.abspath(__file__),'--choose']+['--no-browser']*a.no_browser+['--no-fast']*a.no_fast
        sys.stdout.flush(); os.execve(sys.executable,r,e)
    sys.exit(code)
except KeyboardInterrupt: pass
finally:
    if s.poll() is None: s.terminate(); s.wait()
    if not again:
        try: print('\n'+say('Stopped.'))
        except OSError: pass
