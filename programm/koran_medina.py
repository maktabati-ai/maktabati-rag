"""Liest den Korantext aus der Word-Datei des Koenig-Fahd-Komplexes (hafs-3.0.zip) und vergleicht ihn Zeichen fuer Zeichen mit Shamela."""
import re, zipfile, html, json, os, hashlib, unicodedata, collections, difflib
D = os.path.expanduser('~/rag/koran_medina/'); SOLL = 'db6329e457b912e012160ec1eaa5cf15bd2116f47ea0f466a6c8951ea5f95c29'
def lies_medina():
    assert hashlib.sha256(open(D + 'hafs-3.0.zip', 'rb').read()).hexdigest() == SOLL, 'Paket wurde veraendert'
    z = zipfile.ZipFile(D + 'hafs-3.0.zip'); d = zipfile.ZipFile(z.open([n for n in z.namelist() if n.endswith('.docx')][0]))
    x = d.read('word/document.xml').decode('utf-8'); o = {}; namen = {}; s = 0; rest = ''
    for p in re.findall(r'<w:p[ >].*?</w:p>', x, re.S):
        t = html.unescape(''.join(' ' if a.startswith(('<w:br', '<w:tab')) else b for a, b in re.findall(r'(<w:br[^>]*/>|<w:tab/>|<w:t(?: [^>]*)?>([^<]*)</w:t>)', p)))
        if not t.strip(): continue
        if t.strip().startswith('سُورَةُ ') and '\u06dd' not in t: assert not rest.strip(), rest; s += 1; namen[s] = t.strip(); continue
        if '\u06dd' not in t and re.sub('[^\u0621-\u064a]', '', t) == 'بسمللهلرحمنلرحيم' and not rest.strip() and not any(k[0] == s for k in o): continue     # Basmala vor der Sure, dort keine eigene Ayah
        T = re.split('\u06dd([٠-٩]+)', rest + ' ' + t); rest = T[-1]
        for v, n in zip(T[0::2], T[1::2]): assert (s, int(n)) not in o; o[s, int(n)] = ' '.join(v.replace('\xa0', ' ').split())
    assert not rest.strip(), rest
    return o, namen
if __name__ == '__main__':
    M, N = lies_medina(); K = sorted(M); print('Ayat', len(M), 'Suren', len(N), 'lueckenlos', all(sorted(a for s, a in K if s == i) == list(range(1, 1 + sum(k[0] == i for k in K))) for i in N))
    R = sorted((json.loads(l) for l in open(os.path.expanduser('~/rag/shamela_quelle/_meta/quran_verses.jsonl')) if l.strip()), key=lambda r: int(r['id']))
    UM = str.maketrans({'\u0657': '\u08f0', '\u0656': '\u08f2', '\u065e': '\u08f1'})      # nur anderer Zeichencode fuer dieselben offenen Tanwin-Zeichen
    a_ = lambda t: ' '.join(unicodedata.normalize('NFC', t.translate(UM)).split()); b_ = lambda t: ' '.join(unicodedata.normalize('NFC', re.sub('[\u06de\u06e9]', '', t)).split())
    roh = sum(r['majma'].strip() == M[k] for k, r in zip(K, R)); X = [(k, a_(r['majma']), b_(M[k])) for k, r in zip(K, R)]; U = [x for x in X if x[1] != x[2]]; L = [x for x in U if x[1].replace(' ', '') != x[2].replace(' ', '')]
    print('voellig identisch', roh, '| gleich bis auf Zeichencode Tanwin und Randzeichen', 6236 - len(U), '| verschieden', len(U), 'davon nur Leerzeichen', len(U) - len(L))
    n = lambda t: '+'.join(unicodedata.name(c, hex(ord(c))).replace('ARABIC ', '') for c in t) or '(nichts)'; c = collections.Counter()
    for k, a, b in U:
        d = [(a[i:j], b[p:q], i) for o, i, j, p, q in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o != 'equal']
        for u, v, i in d: c[n(u) + ' -> ' + n(v)] += 1
        if len(U) <= 40: print('  ', k, [(n(u), n(v), a[max(0, i - 14):i + 10]) for u, v, i in d])
    print(c.most_common(25))
    json.dump([[k, a, b] for k, a, b in U], open(D + 'unterschiede.json', 'w'), ensure_ascii=False)
