#!/bin/bash
# startet die Probe immer wieder und schiesst sie hart ab (SIGKILL an alle Prozesse des Dienstes)
cd ~/rag/v2; rm -rf probelauf_a; bash lauf.sh ~/rag/v2/probelauf_a 60; Z=~/rag/v2/probelauf_b; rm -rf $Z
for w in 4 5 6 22 31 27; do
  systemd-run --user --unit=rag-probe-b --collect bash ~/rag/v2/lauf.sh $Z 60 2>/dev/null; sleep $w
  systemctl --user kill -s SIGKILL rag-probe-b; sleep 1.5
  echo "$(date +%T) abgeschossen nach ${w}s: Text $(ls $Z/text/*.json 2>/dev/null | wc -l) von 20, Vektoren $(ls $Z/vek/*.json 2>/dev/null | wc -l) von 20, halbe Dateien $(ls $Z/text/*.tmp $Z/vek/*.tmp 2>/dev/null | wc -l)"
done
systemd-run --user --unit=rag-probe-b --collect bash ~/rag/v2/lauf.sh $Z 60 2>/dev/null
until [ -f $Z/fertig.json ] || ! systemctl --user is-active -q rag-probe-b; do sleep 1; done; cat $Z/pruefen.log
~/rag/venv/bin/python - <<'P'
import glob,os,json,numpy as np,pyarrow.parquet as pq
a,b=(os.path.expanduser(f'~/rag/v2/probelauf_{x}/') for x in 'ab'); n=0; s=1; g=0
fa,fb=(sorted(os.path.relpath(p,x) for p in glob.glob(x+'*/*') if p.endswith(('.parquet','.npy'))) for x in (a,b)); print('gleiche Dateiliste',fa==fb,len(fa))
for f in fa:
    if f.endswith('.parquet'): assert pq.read_table(a+f).equals(pq.read_table(b+f)),f
    else: A,B=np.load(a+f).astype('f4'),np.load(b+f).astype('f4'); n+=len(A); s=min(s,(A*B).sum(1).min()); g+=(A==B).all(1).sum()
print('Texte gleich; Vektoren verglichen',n,'bitgleich',g,'kleinste Aehnlichkeit',s)
P
