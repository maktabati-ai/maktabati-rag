"""Wie hadith_pruefung.py, aber fuer OpenITI-Texte mit Hadith-Etikett -> hadith_openiti.json"""
import sys, os, json, csv, re, zipfile, collections, statistics as st
sys.path.insert(0, os.path.expanduser('~/rag/v2')); import text; from hadith_pruefung import pruefe
from concurrent.futures import ProcessPoolExecutor
H = os.path.expanduser('~/rag/openiti_quelle/'); Z = N = None
JA = re.compile(r'(^|:: )_HADITH( ::|$)|متون الحديث|الأجزاء الحديثية|مخطوطات حديثية|أجزاء حديثية|مصادر الحديث|كتب الحديث النبوي|منتخبات')
def f(m):
    global Z, N
    if Z is None: Z = zipfile.ZipFile(H + 'OpenITI-pri-data_v9.zip'); N = text.zip_namen(Z)
    try: meta, S, _ = text.lies_openiti(text.lies_zip(Z, m, N), m); r = pruefe(m['version_uri'], m['version_uri'], meta, S)
    except Exception as e: return dict(buch=m['version_uri'], fehler=repr(e)[:120])
    return dict(r, ocr=m['uncorrected_OCR'] == 'True', bsp=[s.text[:80] for s in S if s.neu and s.art != 'titel'][40:44] if r['klasse'] != 'klar' else [], hbsp=None)
if __name__ == '__main__':
    csv.field_size_limit(10**9); M = [m for m in csv.DictReader(open(H + 'OpenITI_metadata_2025-1-9_pri.tsv', encoding='utf-8'), delimiter='\t') if JA.search(m['tags'] or '')]
    M.sort(key=lambda m: -int(m['char_length'] or 0))
    with ProcessPoolExecutor(26) as p: R = list(p.map(f, M))
    json.dump(R, open('hadith_openiti.json', 'w'), ensure_ascii=False, indent=0); c = collections.Counter(r.get('klasse', 'Fehler') for r in R); w = collections.Counter()
    for r in R: w[r.get('klasse', 'Fehler')] += r.get('worte', 0)
    print(len(R), 'Texte', dict(c), 'Anteil Text', {k: f'{100*v/sum(w.values()):.0f}%' for k, v in w.items()}, 'Hadithe klar', sum(r['hadithe'] for r in R if r.get('klasse') == 'klar'), 'Worte Mio', sum(w.values()) / 1e6)
    print('OCR dabei', collections.Counter((r.get('klasse'), r.get('ocr')) for r in R))
    for k in ('klar', 'Grenzfall', 'unklar', 'keine Nummern'):
        print('\n', k)
        for r in [r for r in R if r.get('klasse') == k][:12]: print('  ', r['buch'][:62], {x: r.get(x) for x in ('art', 'hadithe', 'nummern', 'bis', 'rein', 'abdeckung', 'worte_median', 'riesen', 'sprung', 'worte')}, r['bsp'][:2] if k != 'klar' else '')
    print([r for r in R if 'fehler' in r][:3])
    for r in R:
        if re.search('SahihBukhari|JamicSahih|\\.Sahih|\\.Sunan\\.|\\.Sunan-|\\.Musnad\\.|Muwatta', r['buch']): print(' *', r.get('klasse'), r['buch'][:60], r.get('hadithe'), r.get('rein'), r.get('abdeckung'), r.get('riesen'))
