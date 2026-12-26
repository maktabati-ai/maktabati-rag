"""One command for everything: installs what is missing, downloads the library, prepares it and opens the search page.

    python3 start.py            asks once, then installs and starts. Run it again at any time: finished steps are skipped
    python3 start.py --demo     small demo with 59 well-known works and the Quran (0.5 GB of data instead of 42 GB, plus program packages and the embedding model)
    python3 start.py --openiti  adds the second library OpenITI (9,507 works, about 37 GB more). Once is enough, later starts find it
    python3 start.py --no-fast  leaves out the fast index (saves 14.6 GB, with OpenITI another 9.7 GB; searching the whole library takes longer)
    python3 start.py --yes      does not ask

Everything goes into one folder (default: shamela-data in your home folder, change it with the variable SHAMELA_DATA).
To remove everything, delete that folder. The embedding model is stored there too."""
import argparse,json,os,shutil,subprocess,sys,threading,time,urllib.request,webbrowser
HERE=os.path.dirname(os.path.abspath(__file__)); SC=os.path.join(HERE,'scripts'); DATASET='Maktabati/shamela-v2'; DEMO='Maktabati/shamela-demo'; DATASET2='Maktabati/openiti-v2'; MODEL='nvidia/Nemotron-3-Embed-1B-BF16'
p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('--demo','--trial',dest='trial',action='store_true'); p.add_argument('--openiti',action='store_true'); p.add_argument('--no-fast',action='store_true'); p.add_argument('--yes',action='store_true'); p.add_argument('--no-browser',action='store_true'); p.add_argument('--inside',action='store_true',help=argparse.SUPPRESS); a=p.parse_args()
if a.trial and a.openiti: sys.exit('--demo and --openiti do not go together.')
BASE=os.path.abspath(os.path.expanduser(os.environ.get('SHAMELA_DATA','~/shamela-data')))
if not a.inside:
    if sys.version_info<(3,10): sys.exit('Python 3.10 or newer is needed. Get it from https://www.python.org/downloads/')
    DATA=os.path.join(BASE,'trial') if a.trial else BASE; env=dict(os.environ,SHAMELA_DATA=DATA,HF_HUB_CACHE=os.environ.get('HF_HUB_CACHE') or os.path.join(BASE,'model')); env.pop('PYTHONPATH',None)
    V=os.path.join(BASE,'python'); PY=os.environ.get('SHAMELA_PYTHON') or os.path.join(V,*(('Scripts','python.exe') if os.name=='nt' else ('bin','python'))); mark=os.path.join(V,'installed.ok'); done=os.path.join(DATA,'downloaded.ok')
    need=(0 if os.path.exists(done) else 1 if a.trial else 28 if a.no_fast else 42)+(0 if os.path.exists(os.path.join(DATA,'index','vectors_1024.npy')) or a.trial else 12)+(0 if os.path.exists(mark) or os.environ.get('SHAMELA_PYTHON') else 6)+(0 if os.path.exists(done) else 2.2)
    D2=os.path.join(BASE,'openiti'); need+=((0 if os.path.exists(os.path.join(D2,'downloaded.ok')) else 20 if a.no_fast else 29)+(0 if os.path.exists(os.path.join(D2,'index','vectors_1024.npy')) else 8)) if a.openiti else 0
    d=BASE
    while not os.path.exists(d): d=os.path.dirname(d)
    free=shutil.disk_usage(d).free/1e9
    if need>=1:
        print(f'\nMaktabati · Shamela search\n\nFolder:       {BASE}\nSpace needed: about {need:.0f} GB   (free: {free:.0f} GB)\nDownloads:    program packages, the embedding model {MODEL} (required), the library'+(' and OpenITI' if a.openiti else '')+'\n')
        if free<need: sys.exit('Not enough free space. Choose another folder with SHAMELA_DATA, or try --no-fast or --demo.')
        if not a.yes and input('Download and install now? [y/N] ').strip().lower() not in ('y','yes','j','ja','evet','e'): sys.exit('Nothing was changed.')
    os.makedirs(BASE,exist_ok=True)
    if not os.environ.get('SHAMELA_PYTHON') and not os.path.exists(mark):
        print('\n1/4  Installing program packages ...',flush=True)
        try: subprocess.run([sys.executable,'-m','venv',V],check=True)
        except subprocess.CalledProcessError: sys.exit('Python could not create its own environment. On Debian or Ubuntu run: sudo apt install python3-venv')
        pip=[PY,'-m','pip','install','--quiet','--disable-pip-version-check']
        if sys.platform=='linux' and not shutil.which('nvidia-smi'): subprocess.run(pip+['torch','--index-url','https://download.pytorch.org/whl/cpu'],check=True)     # without an NVIDIA card this saves several GB
        subprocess.run(pip+['-r',os.path.join(HERE,'requirements.txt')],check=True); open(mark,'w').close()
    r=[PY,os.path.abspath(__file__),'--inside']+[f'--{x.replace("_","-")}' for x in ('trial','openiti','no_fast','no_browser') if getattr(a,x)]
    if os.name=='posix': sys.stdout.flush(); os.execve(PY,r,env)      # same process, so that stopping it stops everything
    try: sys.exit(subprocess.run(r,env=env).returncode)
    except KeyboardInterrupt: sys.exit('\nStopped.')
sys.path.insert(0,SC); import config as C
DATA=C.DATA; done=os.path.join(DATA,'downloaded.ok')
if not os.path.exists(done):
    from huggingface_hub import snapshot_download
    print('\n2/4  Downloading the embedding model and the library. This can take hours. If it stops, just start again, it continues.',flush=True)
    snapshot_download(MODEL)
    snapshot_download(DEMO if a.trial else DATASET,repo_type='dataset',local_dir=DATA,allow_patterns=['text/*','vectors_1024_int8/*','index/*','extra/*','books.json'],ignore_patterns=['index/hnsw*'] if a.no_fast else None); open(done,'w').close()
if not (os.path.exists(C.FLAT1) and os.path.exists(C.KEYWORDS)):
    print('\n3/4  Preparing the search files ...',flush=True)
    if subprocess.run([sys.executable,os.path.join(SC,'prepare.py')]).returncode: sys.exit('Preparation failed. The message above says why.')
D2=os.path.join(DATA,'openiti'); done2=os.path.join(D2,'downloaded.ok'); env=dict(os.environ)
if a.openiti and not os.path.exists(done2):
    from huggingface_hub import snapshot_download
    print('\n     Downloading the second library, OpenITI ...',flush=True); snapshot_download(DATASET2,repo_type='dataset',local_dir=D2,allow_patterns=['text/*','vectors_1024_int8/*','index/*','extra/*','books.json'],ignore_patterns=['index/hnsw*'] if a.no_fast else None); open(done2,'w').close()
if not a.trial and os.path.exists(done2):
    if not all(os.path.exists(os.path.join(D2,'index',x)) for x in ('vectors_1024.npy','keywords.db')):
        print('\n     Preparing OpenITI ...',flush=True)
        if subprocess.run([sys.executable,os.path.join(SC,'prepare.py')],env=dict(os.environ,SHAMELA_DATA=D2)).returncode: sys.exit('Preparation failed. The message above says why.')
    env['SECOND_DATA']=D2
port=os.environ.get('PORT','8600'); url=f'http://127.0.0.1:{port}'
def running():
    try: return json.load(urllib.request.urlopen(urllib.request.Request(url+'/api/start',b'{}',{'Content-Type':'application/json'}),timeout=3))
    except Exception: return None
r=running()
if r and a.openiti and not r.get('bibliotheken'): sys.exit(f'The search program is already running without OpenITI ({url}). Stop it, then start again.')
if r: print(f'\nAlready running: {url}'); a.no_browser or webbrowser.open(url); sys.exit()
import signal
def stop(*_): raise KeyboardInterrupt
for x in ('SIGINT','SIGTERM','SIGHUP','SIGBREAK'):      # closing the window also ends the search program
    if hasattr(signal,x): signal.signal(getattr(signal,x),stop)
print('\n4/4  Starting the search program (up to a minute) ...',flush=True); s=subprocess.Popen([sys.executable,os.path.join(SC,'server.py')],env=env)
try:
    while s.poll() is None and not running(): time.sleep(1)
    if s.poll() is None:
        print(f'\nThe library is open:  {url}\nKeep this window open. Stop with Ctrl+C.\n\nTo connect an AI assistant, enter this in its MCP settings:\n'+json.dumps({'mcpServers':{'shamela':{'command':sys.executable,'args':[os.path.join(SC,'mcp_server.py')]}}},indent=2),flush=True); a.no_browser or webbrowser.open(url)
    sys.exit(s.wait())
except KeyboardInterrupt: pass
finally:
    if s.poll() is None: s.terminate(); s.wait()
    try: print('\nStopped.')
    except OSError: pass
