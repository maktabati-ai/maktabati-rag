import csv, glob, json, os, re, collections, zipfile
from multiprocessing import Pool
H = os.path.expanduser('~/rag/'); ZP = H + 'openiti_quelle/OpenITI-pri-data_v9.zip'
N = str.maketrans({'ي': 'ی', 'ى': 'ی', 'ك': 'ک', 'ۀ': 'ه', 'ة': 'ه', 'أ': 'ا', 'إ': 'ا', 'آ': 'ا'}); D = re.compile('[\u064B-\u065F\u0670\u0640\u200c]')
W = {'fa': 'است را که از با این بود کرد شد می چون برای خود شده کند باشد گفت اند نیست هر چه'.split(),
     'ota': 'ایله اولان اولوب ایدوب بر بو ایچون ایدر اولور قدر دیو اولدی ایتدی ایدی کبی صکره اولندی ایتمک اولمق دخی اوزره کندی ویروب بیله'.split(),
     'ar': 'فی من علی الی ان التی الذی هذا عن قال ما لا کان ذلک او ثم وقد بن الله'.split()}
W = {k: set(v) for k, v in W.items()}
def stat(t):
    w = re.findall(r'\w+', D.sub('', t).translate(N)); n = len(w) or 1; c = collections.Counter(w)
    return n, *(round(100 * sum(c[x] for x in W[l]) / n, 2) for l in ('ar', 'fa', 'ota')), round(100 * len(re.findall('[پچگژ]', t)) / max(len(t), 1), 2)
def probe(t):
    k = len(t); return t if k < 90000 else ''.join(t[int(k * f):int(k * f) + 15000] for f in (.05, .2, .35, .5, .65, .8))
def sh(d):
    m = json.load(open(d + '/book_metadata.json')); L = open(d + '/pages.jsonl').read().split('\n'); s = L[::max(1, len(L) // 60)]
    return ('shamela', str(m['book_id']), m.get('title_ar') or '', str(m.get('language') or ''), *stat(re.sub('<[^>]+>', ' ', ' '.join(json.loads(l).get('body') or '' for l in s if l))))
def oi(L):
    z = zipfile.ZipFile(ZP); o = []
    for v, n, s, t in L:
        x = z.read(n).decode('utf-8', 'replace'); x = re.sub(r'PageV\w+|~~|ms\d+', ' ', x[x.find('#Header#End#') + 12:]); o.append(('openiti', v, t, s, *stat(probe(x))))
    return o
if __name__ == '__main__':
    R = list(csv.DictReader(open(H + 'openiti_quelle/OpenITI_metadata_2025-1-9_pri.tsv', encoding='utf-8'), delimiter='\t')); print('OpenITI-Metadaten:', collections.Counter(r['language'] for r in R).most_common())
    Z = {}
    for i in zipfile.ZipFile(ZP).infolist():
        if not i.is_dir() and not i.filename.endswith('.yml'): Z[re.sub(r'\.(completed|mARkdown|inProgress|txt)$', '', i.filename.split('/')[-1])] = i.filename
    J = [(r['version_uri'], Z[r['version_uri']], r['language'], r['title_lat'] or r['title_ar']) for r in R if r['version_uri'] in Z]; print('ohne Textdatei', len(R) - len(J))
    with Pool(20) as p: A = p.map(sh, [os.path.dirname(x) for x in glob.glob(H + 'shamela_quelle/[0-9]*/*/pages.jsonl')], 20) + [x for y in p.imap_unordered(oi, [J[i::300] for i in range(300)]) for x in y]
    json.dump(A, open(H + 'v2/sprache.json', 'w'), ensure_ascii=False)
    def urteil(x):
        _, _, _, _, n, a, f, o, pz = x
        if n < 100: return 'zu kurz'
        return 'ota' if o > 3 and o > f and o > a else 'fa' if f > 5 and f > a else 'ar' if a > 4 and a > 2 * max(f, o) else 'unklar'
    print(collections.Counter((x[0], x[3], urteil(x)) for x in A).most_common(60))
    for g, s in (('shamela', 'fa'), ('shamela', 'ota'), ('shamela', 'unklar'), ('openiti', 'ota'), ('openiti', 'unklar')):
        L = [x for x in A if x[0] == g and urteil(x) == s]; print('\n', g, s, len(L)); [print('  ', x[1][:60], '|', x[2][:45], '|', x[3:]) for x in L[:14]]
    L = [x for x in A if x[0] == 'openiti' and x[3] == 'ara' and urteil(x) in ('fa', 'ota') or x[0] == 'openiti' and x[3] == 'per' and urteil(x) == 'ar']; print('\nWiderspruch zu Metadaten', len(L)); [print('  ', x[1][:60], '|', x[2][:40], x[3:]) for x in L[:25]]
