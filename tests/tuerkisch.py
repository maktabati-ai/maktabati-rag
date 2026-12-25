"""Hilft es, tuerkische Fragen vor der Suche ins Arabische zu uebersetzen? Der Uebersetzer sieht nur die tuerkische Frage."""
import json, os, re, sys, glob, urllib.request
from concurrent.futures import ThreadPoolExecutor
O = os.path.expanduser('~/rag/v2/tuerkisch.json'); Q = json.load(open(os.path.expanduser('~/rag/vergleich/fragen5.json'))); R = json.load(open(O)) if os.path.exists(O) else {}
def f(a):
    i, l = a; k = f'{l}{i}'
    if k in R: return
    P = f'Translate this question into Arabic as used in classical Islamic books, without vowel marks. Answer only with the Arabic question.\n\n{Q[i][l]}'
    for _ in range(3):
        try:
            b = json.dumps({'model': 'glimmer', 'max_tokens': 2000, 'temperature': 0.2, 'messages': [{'role': 'user', 'content': P}]}).encode()
            with urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8099/v1/chat/completions', b, {'Content-Type': 'application/json'}), timeout=300) as h: s = json.load(h)['choices'][0]['message']['content'].strip()
            if re.search('[\u0621-\u064A]{3}', s): R[k] = s; return
        except Exception: pass
with ThreadPoolExecutor(12) as p: list(p.map(f, [(i, 'tr') for i in range(len(Q))]))
json.dump(R, open(O, 'w'), ensure_ascii=False); print('uebersetzt', len(R), 'von', len(Q))
