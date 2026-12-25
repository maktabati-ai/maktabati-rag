"""Wie laengen_beleg.py, aber ohne Ueberlegen (Port 8098), speichert laufend. Prueft zusaetzlich 40 schon vorhandene Stellen auf Uebereinstimmung."""
import re, os, json, sys, time, threading
from concurrent.futures import as_completed
src = open(os.path.expanduser('~/rag/v2/laengen_beleg.py')).read().split("Z = os.path")[0].replace(':8099/', ':8098/').replace("'max_tokens': 2500", "'max_tokens': 400, 'chat_template_kwargs': {'enable_thinking': False}"); exec(src)
L = os.path.expanduser('~/rag/v2/laengen/'); alt = json.load(open(L + 'belege.json')); da = {x['zeile']: x for x in alt}; N = []; t0 = time.time()
g = lambda s: (lambda w: {tuple(w[i:i + 3]) for i in range(len(w) - 2)})(stichwort(s).split())
A = [('p', da[q['zeile']]) for q in Q if q['zeile'] in da][:40] + [('n', q) for q in Q if q['zeile'] not in da]; ov = []; fehl = 0
with ThreadPoolExecutor(12) as p:
    F = {p.submit(f, q): (a, q) for a, q in A}
    for i, r in enumerate(as_completed(F), 1):
        a, q = F[r]; x = r.result()
        if a == 'p': ov.append(0 if not x else len(g(x['beleg']) & g(q['beleg'])) / min(len(g(x['beleg'])), len(g(q['beleg']))))
        elif x: N.append(x); json.dump(alt + N, open(L + 'belege_schnell.json', 'w'), ensure_ascii=False)
        else: fehl += 1
        print(i, 'von', len(A), 'neu', len(N), 'ohne Ergebnis', fehl, f'{time.time() - t0:.0f}s', flush=True)
print('Vergleich mit 40 vorhandenen: gleiche Stelle (mind. halb ueberlappend)', sum(o >= .5 for o in ov), 'von', len(ov)); open(L + 'schnell_fertig', 'w').write('x')
