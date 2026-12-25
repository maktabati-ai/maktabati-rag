"""Welche Seitenreihenfolge stimmt? Vergleicht Dateireihenfolge mit Sortierung nach shamela_page_id."""
import json,glob,os,collections
from concurrent.futures import ProcessPoolExecutor
def rueck(s): return sum(1 for x,y in zip(s,s[1:]) if x[1]==y[1] and x[2] is not None and y[2] is not None and y[2]<x[2]) , sum(1 for x,y in zip(s,s[1:]) if x[1]!=y[1])
def f(p):
    s=[]
    for l in open(p,encoding='utf-8'):
        r=json.loads(l)
        try: n=int(r['page_num'])
        except Exception: n=None
        s.append((r['shamela_page_id'],r['part'],n,r['sequence_num'],r['page_id']))
    t=sorted(s,key=lambda x:x[0]); return p.split('/')[-2],p.split('/')[-3][:22],s!=t,rueck(s),rueck(t),len(s),len({x[0] for x in s})==len(s),t==sorted(s,key=lambda x:x[4]),len({x[1] for x in s}),sum(a[0]!=b[0] for a,b in zip(s,t))
if __name__=='__main__':
    D=glob.glob(os.path.expanduser('~/rag/shamela_quelle/[0-9]*/*/pages.jsonl'))
    with ProcessPoolExecutor(26) as p: X=list(p.map(f,D,chunksize=20))
    A=[x for x in X if x[2]]; S=lambda Y,i,j: sum(x[i][j] for x in Y)
    print(len(X),'Buecher, Dateireihenfolge anders als shamela_page_id:',len(A),'| Seiten an anderer Stelle',sum(x[9] for x in A),'von',sum(x[5] for x in X))
    print('shamela_page_id eindeutig',sum(x[6] for x in X),'| page_id ergibt gleiche Reihenfolge',sum(x[7] for x in X))
    print('betroffene Buecher: Ruecksprung Seitenzahl Datei',S(A,3,0),'-> sortiert',S(A,4,0),'| Bandwechsel Datei',S(A,3,1),'-> sortiert',S(A,4,1),'| Baende',sum(x[8] for x in A))
    B=[x for x in X if not x[2]]; print('uebrige Buecher: Ruecksprung',S(B,3,0),'Bandwechsel',S(B,3,1))
    print('sortiert schlechter bei',[(x[0][:40],x[3],x[4]) for x in A if x[4][0]+x[4][1]>x[3][0]+x[3][1]][:10]); print(collections.Counter(x[1] for x in A).most_common(8)); print([(x[0][:40],x[3],x[4],x[5]) for x in sorted(A,key=lambda x:-x[9])[:8]])
    json.dump([x[0] for x in A],open(os.path.expanduser('~/rag/v2/reihenfolge.json'),'w'),ensure_ascii=False)
