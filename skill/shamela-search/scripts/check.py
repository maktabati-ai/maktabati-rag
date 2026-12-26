"""Shows what is installed and what is missing. Changes nothing and downloads nothing."""
import importlib.util,os,shutil,sys,urllib.request,json
import config as C
ok=lambda b,t,h='':print(('[ok]      ' if b else '[missing] ')+t+('' if b else f'  ->  {h}'))
def files(o): p=os.path.join(C.DATA,o); return len([x for x in os.listdir(p) if x.endswith('.parquet')]) if os.path.isdir(p) else 0
d=C.DATA
while not os.path.exists(d): d=os.path.dirname(d)
print('data folder:',C.DATA,f'| free disk space: {shutil.disk_usage(d).free/1e9:.0f} GB'); ok(sys.version_info>=(3,10),f'Python {sys.version.split()[0]}','Python 3.10 or newer')
for m in ('numpy','pyarrow','usearch','torch','sentence_transformers'): ok(importlib.util.find_spec(m) is not None,'package '+m,'pip install -r requirements.txt')
ok(C.model_path() is not None,'embedding model '+C.MODEL,'see references/setup.md')
full=len(C.names())
for o,t in (('text','texts'),('vectors_1024_int8','small vectors')): ok(files(o)==full,f'{t}: {files(o)} of {full} files','see references/setup.md')
ok(os.path.exists(C.FLAT1) and os.path.exists(C.KEYWORDS),'prepared search files','python scripts/prepare.py')
print('optional: large vectors',f"{files('vectors_2048_int8')} of {full} files,",'fast index','present' if os.path.exists(C.HNSW) else 'not built')
if C.SECOND: P=C.Place(C.SECOND); print('second library:',P.DATA); ok(os.path.exists(P.FLAT1) and os.path.exists(P.KEYWORDS),'second library is prepared','SHAMELA_DATA=THAT_FOLDER python scripts/prepare.py')
u=os.environ.get('SHAMELA_URL','http://127.0.0.1:8600')
try: r=json.load(urllib.request.urlopen(urllib.request.Request(u+'/api/start',b'{}',{'Content-Type':'application/json'}),timeout=5)); ok(True,f"search program is running at {u} ({r['eintraege']:,} entries)")
except Exception: ok(False,'running search program','python scripts/server.py')
