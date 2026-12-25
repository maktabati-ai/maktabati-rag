"""Prueft jedes Buch aus كتب السنة: sind die Hadithe klar und fortlaufend nummeriert?  -> hadith_buecher.json"""
import sys, os, json, glob, re, bisect, collections, statistics as st
sys.path.insert(0, os.path.expanduser('~/rag/v2')); import text
from concurrent.futures import ProcessPoolExecutor
HK = re.compile(r'^\s*[\[(«*]*\s*(?:حديث\s*(?:رقم)?\s*)?([\d٠-٩]{1,5})\s*[\])»]?\s*(?:/\s*[\d٠-٩]+\s*)?(?:م\s*)?[-–—.:]?\s*(?=[^\d٠-٩\s])')
def kette(N):
    """laengste streng steigende Folge (Positionen)"""
    e, ix, vor = [], [], [None] * len(N)
    for i, x in enumerate(N):
        k = bisect.bisect_left(e, x)
        if k == len(e): e.append(x); ix.append(i)
        else: e[k] = x; ix[k] = i
        vor[i] = ix[k - 1] if k else None
    o = []; i = ix[-1] if ix else None
    while i is not None: o.append(i); i = vor[i]
    return o[::-1]
DOPPEL = re.compile(r'^\s*[\d٠-٩]{1,5}\s*(?:م\s*)?[-–—]\s*\(\s*([\d٠-٩]{1,5})\s*\)|^\s*\(\s*([\d٠-٩]{1,5})\s*\)\s*[-–—]\s')      # Sahih Muslim: 7 - (1616)
SEITE = re.compile(r'^\s*[\d٠-٩]{1,5}\s*[-–—]\s')
KAPITEL = re.compile(r'^(?:باب|كتاب|فصل|ابواب|أبواب|مقدمة|الباب|الكتاب|الفصل)\b')
def nummern(S):
    """Moegliche Hadith-Anfaenge: [(Index in S, Nummer)] ohne Ueberschriften und nackte Zahlen"""
    P = []; dp = 0
    for i, s in enumerate(S):
        if s.art == 'titel' or not s.neu and not SEITE.match(s.text): continue      # Hadith oben auf der Seite gilt auch nach Seite ohne Satzzeichen
        h = HK.match(s.text)
        if not h: continue
        rest = text.suchtext(s.text[h.end():]).strip(' -–—.:()[]«»')
        if len(rest.split()) < 3 or KAPITEL.match(rest): continue
        d = DOPPEL.match(s.text); dp += bool(d)
        P.append((i, text.zahl(h.group(1)), text.zahl(d.group(1) or d.group(2)) if d else None))
    if P and dp >= .5 * len(P): return [(i, m) for i, n, m in P if m], 'doppelt'
    return [(i, n) for i, n, m in P if n], 'einfach'
def anfaenge(S):
    P, art = nummern(S)
    if len(P) < 10: return [], P, art
    N = [p[1] for p in P]
    if art == 'doppelt':                       # gleiche Nummer mehrfach = weitere Ueberlieferungswege desselben Hadith
        K = [i for i in range(len(N)) if any(0 <= abs(N[j] - N[i]) <= 5 for j in range(max(0, i - 3), min(len(N), i + 4)) if j != i)]
        return [P[i] for i in K], P, art
    K = kette(N)
    if len(K) < .8 * len(N):                   # Zaehlung beginnt je Kapitel oder Band neu: zusammenhaengende Laeufe
        L = [i for i in range(len(N)) if (i and 0 < N[i] - N[i - 1] <= 5) or (i + 1 < len(N) and 0 < N[i + 1] - N[i] <= 5)]
        if len(L) > len(K): K = L; art = 'neu beginnend'
    return [P[i] for i in K], P, art
_KLAR = None
def markiere(meta, S):
    """Setzt s.h an jedem Hadithanfang, aber nur in Buechern, die als klar nummeriert geprueft sind."""
    global _KLAR
    if _KLAR is None: _KLAR = {r['id'] for r in json.load(open(os.path.expanduser('~/rag/v2/hadith_buecher.json'))) if r.get('klasse') == 'klar'}
    if meta['book_id'] in _KLAR:
        for i, n in anfaenge(S)[0]: S[i].h = n; S[i].neu = True
    return S
def f(d):
    n = d.split('/')[-1]
    try: m, S, F = text.lies_shamela(d)
    except Exception as e: return dict(buch=n, fehler=repr(e)[:100])
    return pruefe(n, int(n.split('__')[0]), m, S)
def pruefe(n, bid, m, S):
    W = [len(s.text.split()) for s in S]; ges = sum(W); c = [0]
    for w in W: c.append(c[-1] + w)
    A, P, art = anfaenge(S); r = dict(buch=n, id=bid, titel=m['title'], worte=ges, nummern=len(P))
    if len(A) < 10: return dict(r, klasse='keine Nummern')
    ix = [a[0] for a in A] + [len(S)]; L = []
    for a, b in zip(ix, ix[1:]):               # Hadith endet spaetestens an der naechsten Ueberschrift
        e = next((j for j in range(a + 1, b) if S[j].art == 'titel'), b); L.append(c[e] - c[a])
    N = [a[1] for a in A]; r.update(art=art, hadithe=len(A), von=min(N), bis=max(N), rein=round(len(A) / len(P), 3), abdeckung=round(sum(L) / max(1, ges), 3), worte_median=int(st.median(L)), worte_p95=sorted(L)[int(.95 * (len(L) - 1))], laengster=max(L), riesen=round(sum(x for x in L if x > 1200) / max(1, ges), 3), sprung=round(sum(not 0 <= b - a <= 5 for a, b in zip(N, N[1:])) / len(N), 3))
    gut = len(A) >= 20 and r['rein'] >= .8 and r['abdeckung'] >= .6 and 6 <= r['worte_median'] <= 400 and r['riesen'] <= .15 and r['sprung'] <= (.05 if art == 'einfach' else .2)
    fast = r['rein'] >= .6 and r['abdeckung'] >= .4 and r['riesen'] <= .35
    return dict(r, klasse='klar' if gut else 'Grenzfall' if fast else 'unklar')
if __name__ == '__main__':
    D = sorted(glob.glob(os.path.expanduser('~/rag/shamela_quelle/06*/*')), key=lambda d: -os.path.getsize(d + '/pages.jsonl'))
    with ProcessPoolExecutor(28) as p: R = list(p.map(f, D))
    json.dump(R, open(os.path.expanduser('~/rag/v2/hadith_buecher.json'), 'w'), ensure_ascii=False, indent=0)
    c = collections.Counter(r.get('klasse', 'Fehler') for r in R); w = collections.Counter()
    for r in R: w[r.get('klasse', 'Fehler')] += r.get('worte', 0)
    print(len(R), 'Buecher', dict(c)); print('Anteil am Text', {k: f'{100*v/sum(w.values()):.0f}%' for k, v in w.items()}, 'Hadithe in klaren Buechern', sum(r['hadithe'] for r in R if r.get('klasse') == 'klar'))
    G = [r for r in R if r.get('klasse') == 'klar']; print('klar: Worte je Hadith Median', int(st.median(r['worte_median'] for r in G)))
    for k in ('klar', 'Grenzfall', 'unklar'):
        print('\n', k)
        for r in [r for r in R if r.get('klasse') == k][:14 if k != 'klar' else 5]: print('  ', r['buch'][:46], {x: r[x] for x in ('art', 'hadithe', 'bis', 'rein', 'abdeckung', 'worte_median', 'laengster', 'riesen', 'sprung')})
    print([r for r in R if 'fehler' in r][:3])
    print('klar nach Art', collections.Counter(r['art'] for r in G))
    for r in R:
        if re.search('صحيح-(البخاري|مسلم)-|^\\d+__سنن-|موطأ|مسند-أحمد|رياض-الصالحين|بلوغ-المرام|المستدرك|صحيح-ابن', r['buch']): print('  *', r.get('klasse'), r['buch'][:44], r.get('art'), r.get('hadithe'), 'rein', r.get('rein'), 'abd', r.get('abdeckung'), 'riesen', r.get('riesen'), 'sprung', r.get('sprung'))
