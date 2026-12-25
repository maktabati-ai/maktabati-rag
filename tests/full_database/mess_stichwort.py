"""Stichwortsuche (BM25, ODER). Woerter, die in mehr als GR der Eintraege stehen, werden weggelassen (mindestens die 3 seltensten bleiben). Aufruf: mess_stichwort.py GR [Stichprobe]"""
import sys,json,re,sqlite3,time,numpy as np; sys.path.insert(0,'.'); from text import stichwort
from concurrent.futures import ProcessPoolExecutor
DB='file:paket/index/shamela_stichwort.db?mode=ro&immutable=1'; c=None; D=json.load(open('messung/worthaeufigkeit.json')); GR=float(sys.argv[1]); NUR=int(sys.argv[2]) if len(sys.argv)>2 else 0
def worte(x):
    w=[y for y in dict.fromkeys(re.findall(r'\w+',stichwort(x))) if D.get(y,0)>0]; s=[y for y in w if D[y]<=GR*11773526]; return s if len(s)>=3 else sorted(w,key=D.get)[:3]
def f(x):
    global c
    if c is None: c=sqlite3.connect(DB,uri=True); c.execute('pragma mmap_size=60000000000')
    t=time.time(); r=[z[0] for z in c.execute('select rowid from t where t match ? order by rank limit 200',('x : ('+' OR '.join(f'"{y}"' for y in worte(x))+')',))]; return r+[-1]*(200-len(r)),time.time()-t
if __name__=='__main__':
    T=json.load(open('messung/fragen.json')); t=time.time()
    with ProcessPoolExecutor(20) as e:
        for k in ('A|ar','B|ar','C|ar','A|tr>ar'):
            X=T[k][::max(1,len(T[k])//NUR)][:NUR] if NUR else T[k]; R=list(e.map(f,X,chunksize=1)); z=np.array([r[1] for r in R]); n=k.replace('|','_').replace('>','_'); print(k,len(R),f'Sekunden je Frage: Mittel {z.mean():.2f} Median {np.median(z):.2f} max {z.max():.1f}',flush=True)
            np.savez(f'messung/probe_{GR}_{n}.npz' if NUR else f'messung/voll_{GR}_{n}.npz',I=np.array([r[0] for r in R]))
            if NUR and k=='C|ar': break
    print('fertig',int(time.time()-t),'s')
