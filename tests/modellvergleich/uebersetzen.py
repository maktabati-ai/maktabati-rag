"""Uebersetzt die Testfragen aus dem Deutschen/Arabischen ins Englische, Tuerkische und Persische."""
import json, os, re, urllib.request, random
from concurrent.futures import ThreadPoolExecutor
O = os.path.expanduser('~/rag/vergleich/'); Q = json.load(open(O + 'fragen.json'))
P = """Uebersetze diese Frage ins Englische, Tuerkische und Persische, natuerlich formuliert, wie ein Muttersprachler sie in eine Suche eingeben wuerde. Islamische Fachbegriffe in der dort ueblichen Form.
Deutsch: {de}
Arabisch: {ar}
Antworte nur mit JSON: {{"en": "...", "tr": "...", "fa": "..."}}"""
def f(q):
    for _ in range(3):
        try:
            b = json.dumps({'model': 'glimmer', 'max_tokens': 2500, 'temperature': 0.3, 'messages': [{'role': 'user', 'content': P.format(**q)}]}).encode()
            r = urllib.request.Request('http://127.0.0.1:8099/v1/chat/completions', b, {'Content-Type': 'application/json'})
            with urllib.request.urlopen(r, timeout=300) as h: s = json.load(h)['choices'][0]['message']['content']
            j = json.loads(re.search(r'\{.*\}', s, re.S).group())
            if all(isinstance(j.get(l), str) and j[l].strip() for l in ('en', 'tr', 'fa')): return {**q, **{l: j[l].strip() for l in ('en', 'tr', 'fa')}}
        except Exception as e: err = e
    return None
with ThreadPoolExecutor(12) as p: R = [x for x in p.map(f, Q) if x]
json.dump(R, open(O + 'fragen5.json', 'w'), ensure_ascii=False, indent=1); print('uebersetzt', len(R), 'von', len(Q))
for x in random.sample(R, 3): print(x['en'], '|', x['tr'], '|', x['fa'])
