"""Zu jeder Stelle: eigenstaendige Frage (arabisch, deutsch) und woertliche Belegstelle. Danach tuerkische Fragen ins Arabische."""
import json, os, re, sys, time, urllib.request, itertools
sys.path.insert(0, os.path.expanduser('~/rag/v2')); from text import stichwort, putz
from concurrent.futures import ThreadPoolExecutor, as_completed
O = os.path.expanduser('~/rag/v2/'); P = [8098, 8099]; T0 = time.time()
def frage(p, inhalt, mt):
    b = json.dumps({'model': 'glimmer', 'max_tokens': mt, 'temperature': 0.3, 'chat_template_kwargs': {'enable_thinking': False}, 'messages': [{'role': 'user', 'content': inhalt}]}).encode()
    with urllib.request.urlopen(urllib.request.Request(f'http://127.0.0.1:{p}/v1/chat/completions', b, {'Content-Type': 'application/json'}), timeout=200) as h: return json.load(h)['choices'][0]['message']['content'].strip()
A = '''Text aus einem arabischen Buch:
---
{t}
---
Waehle eine inhaltliche Aussage aus diesem Text und stelle dazu EINE Frage, wie sie ein Leser stellen wuerde, der den Text nicht kennt. Die Frage muss fuer sich allein verstaendlich sein (Namen und Thema nennen, nicht "im Text", nicht "hier") und den Wortlaut moeglichst nicht uebernehmen.
Antworte genau in drei Zeilen:
AR: <Frage auf Arabisch, ohne Vokalzeichen>
DE: <dieselbe Frage auf Deutsch>
BELEG: <kuerzeste Stelle aus dem Text, 8 bis 50 Woerter, WOERTLICH und zusammenhaengend kopiert, die die Frage beantwortet>'''
g = lambda s: [tuple(w[i:i + 3]) for w in [stichwort(putz(s)).split()] for i in range(len(w) - 2)]
def eins(a):
    i, x = a
    for v in range(2):
        try:
            m = re.search(r'AR:\s*(.+?)\s*\n+\s*DE:\s*(.+?)\s*\n+\s*BELEG:\s*(.+)', frage(P[(i + v) % 2], A.format(t=x['text']), 500), re.S)
            if not m: continue
            ar, de, be = (y.strip() for y in m.groups()); S = g(be); Z = set(g(x['text']))
            if 6 <= len(S) <= 70 and sum(y in Z for y in S) >= .85 * len(S) and re.search('[\u0621-\u064a]{3}', ar): return dict(nr=x['nr'], book_id=x['book_id'], ar=ar, de=de, beleg=be)
        except Exception: pass
X = json.load(open(O + 'laengen/fair_stellen.json')); R = []
with ThreadPoolExecutor(24) as p:
    for i, r in enumerate(as_completed([p.submit(eins, a) for a in enumerate(X)]), 1):
        if r.result(): R.append(r.result())
        if i % 25 == 0: print(i, 'von', len(X), 'brauchbar', len(R), f'{time.time() - T0:.0f}s', flush=True)
json.dump(R, open(O + 'laengen/fair_fragen.json', 'w'), ensure_ascii=False); print('FRAGEN FERTIG', len(R), flush=True)
Q = json.load(open(os.path.expanduser('~/rag/vergleich/fragen5.json')))
def tr(i):
    for v in range(2):
        try:
            s = frage(P[(i + v) % 2], 'Translate this question into Arabic as used in classical Islamic books, without vowel marks. Answer only with the Arabic question.\n\n' + Q[i]['tr'], 300)
            if re.search('[\u0621-\u064a]{3}', s): return f'tr{i}', s
        except Exception: pass
with ThreadPoolExecutor(24) as p: T = dict(x for x in p.map(tr, range(len(Q))) if x)
json.dump(T, open(O + 'tuerkisch.json', 'w'), ensure_ascii=False); print('TUERKISCH FERTIG', len(T), f'{time.time() - T0:.0f}s', flush=True)
