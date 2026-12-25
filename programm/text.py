"""maktabati v2: gemeinsames Modul fuer Text, Abschnitte und IDs.
Alle weiteren Schritte (Vektoren, Stichwortindex, Export) lesen nur die hier erzeugte Abschnittsliste."""
import hashlib, html, json, os, re, uuid, zipfile
from pathlib import Path

VERSION = 'v2'
UEBER = 50                                             # Token Ueberlappung, nur bei Schnitten mitten im Satz
ZIEL, MAXI, MINI, KOPF_MAX = 320, 400, 60, 60          # Token (XLM-R); Kopf + Text bleibt unter 512
MODELL_TOK = 'intfloat/multilingual-e5-base'

# ── Normalisierung ────────────────────────────────────────────────────────────
_DIA = re.compile('[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06DC\u06DF-\u06E4\u06E7\u06E8\u06EA-\u06ED\u0640\u200B-\u200F\u202A-\u202E\uFEFF\u00AD]')
_EHR = re.compile('[\uFDFA\uFDFB\uFDF0-\uFDF9\uFDFD\uFD40-\uFD4F]')       # Segensformeln als Einzelzeichen
_ZIF = str.maketrans('٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹', '01234567890123456789')
_WS = re.compile(r'\s+')

def suchtext(t):
    """Fuer das Suchmodell: ohne Vokalzeichen, Tatweel, Fussnotenziffern und Schmuck."""
    t = re.sub(r'\(¬[\d٠-٩]+\)|¬[\d٠-٩]+', ' ', t)
    t = _EHR.sub(' ', _DIA.sub('', t)).translate(_ZIF)
    t = re.sub(r'[\u2022*_=~^|]+|\.{3,}|…', ' ', t)
    return _WS.sub(' ', t).strip()

def stichwort(t):
    """Fuer BM25, identisch auf Index und Frage anzuwenden."""
    t = re.sub('[أإآٱ]', 'ا', suchtext(t)).replace('ة', 'ه').replace('ى', 'ي')
    return _WS.sub(' ', t).strip()

def make_id(*teile):
    return str(uuid.UUID(hashlib.sha256('#'.join(map(str, (VERSION,) + teile)).encode()).hexdigest()[:32]))

def zahl(v):
    try: return int(v)
    except (TypeError, ValueError): return None

def jahr(v):
    """99999 und 0 bedeuten unbekannt/zeitgenoessisch: leer lassen statt falsch filtern."""
    v = zahl(float(v)) if v not in (None, '') else None
    return v if v and 0 < v <= 1500 else None

# ── Sprache am Text erkennen (Arabisch, Persisch, Osmanisch) ──────────────────
_SN = str.maketrans({'ي': 'ی', 'ى': 'ی', 'ك': 'ک', 'ۀ': 'ه', 'ة': 'ه', 'أ': 'ا', 'إ': 'ا', 'آ': 'ا'})
_SW = {'fa': set('است را که از با این بود کرد شد می چون برای خود شده کند باشد گفت اند نیست هر چه'.split()),
       'ota': set('ایله اولان اولوب ایدوب بر بو ایچون ایدر اولور قدر دیو اولدی ایتدی ایدی کبی صکره اولندی ایتمک اولمق دخی اوزره کندی ویروب بیله'.split()),
       'ar': set('فی من علی الی ان التی الذی هذا عن قال ما لا کان ذلک او ثم وقد بن الله'.split())}
def sprache(such, sonst, mind=25):
    """Sprache eines Textstuecks; ohne klaren Befund gilt die Sprache des Buchs."""
    w = re.findall(r'\w+', such.translate(_SN))
    if len(w) < mind: return sonst
    a, f, o = (100 * sum(x in _SW[l] for x in w) / len(w) for l in ('ar', 'fa', 'ota'))
    if o > 8 and o > f and o > a: return 'ota'
    if f > 6 and f > 1.3 * a: return 'fa'
    if a > 6 and a > 2 * max(f, o): return 'ar'
    return sonst
_ISO = {'ara': 'ar', 'per': 'fa'}

# ── Dokument = Folge von Stuecken ─────────────────────────────────────────────
class Stueck:
    """Ein Absatz(teil) auf genau einer Seite."""
    __slots__ = ('text', 'seite', 'kapitel', 'neu', 'art', 'h')      # h = Hadithnummer, wenn hier ein Hadith beginnt
    def __init__(s, text, seite, kapitel, neu=True, art='text', h=None):
        s.text, s.seite, s.kapitel, s.neu, s.art, s.h = text, seite, kapitel, neu, art, h

_SATZENDE = re.compile(r'[.؟?!:؛»\])}”"]\s*(\(¬?[\d٠-٩]+\)\s*)*$')

# ── Shamela ───────────────────────────────────────────────────────────────────
_TIT = re.compile(r'<span([^>]*data-type=["\']?title[^>]*)>(.*?)</span>', re.S | re.I)
_TID = re.compile(r'id=["\']?toc-(\d+)')
_TAG = re.compile(r'<[^>]+>')
_IMG = re.compile(r'<img[^>]*>', re.I)

def putz(t):
    t = re.sub(r'</t[dh]>', ' | ', t or '', flags=re.I)
    return html.unescape(_TAG.sub('', _IMG.sub('', t)))

def kapitel_shamela(d):
    p = d / 'toc.jsonl'; T = {}
    if p.exists():
        for l in open(p, encoding='utf-8'):
            if l.strip():
                x = json.loads(l); T[x['title_id']] = x
    def pfad(i):
        o = []; n = 0
        while i in T and n < 12:
            o.append(_WS.sub(' ', putz(T[i]['title_text'])).strip()); i = T[i].get('parent_id'); n += 1
        return tuple(reversed(o))
    return {x['shamela_title_id']: pfad(i) for i, x in T.items()}

def teile_fussnoten(f):
    """Einzelne Fussnoten an den Ziffern am Anfang trennen."""
    f = putz(f).replace('\r', '\n')
    st = re.split(r'(?:(?<=\n)|^|(?<=[.\])»]))\s*(?=\(¬?[\d٠-٩]{1,3}\))', f)
    return [_WS.sub(' ', x).strip() for x in st if len(x.strip()) > 2]

def lies_shamela(d):
    d = Path(d); m = json.loads((d / 'book_metadata.json').read_text(encoding='utf-8'))
    kap = kapitel_shamela(d); akt = (); S = []; F = []; offen = False
    ti = {k: v for k, v in kap.items()}
    # Die Datei ist nach sequence_num sortiert, das verschachtelt bei 1664 Buechern verschiedene Teile. Richtig ist shamela_page_id.
    for s in sorted((json.loads(l) for l in open(d / 'pages.jsonl', encoding='utf-8') if l.strip()), key=lambda r: r['shamela_page_id']):
        band, nr = s.get('part'), zahl(s.get('page_num'))
        seite = (None if band is None else str(band), nr, zahl(s.get('page_id')))
        body = (s.get('body') or ''); pos = 0; stuecke = []
        for x in _TIT.finditer(body):
            stuecke.append(('t', body[pos:x.start()])); stuecke.append(('k', x)); pos = x.end()
        stuecke.append(('t', body[pos:]))
        for art, x in stuecke:
            if art == 'k':
                i = _TID.search(x.group(1)); i = zahl(i.group(1)) if i else None; tx = _WS.sub(' ', putz(x.group(2))).strip()
                if i in ti: akt = ti[i]
                elif tx: akt = akt[:-1] + (tx,)
                if tx: S.append(Stueck(tx, seite, akt, True, 'titel'))
                offen = False
                continue
            for a in putz(x).replace('\r', '\n').split('\n'):
                a = _WS.sub(' ', a).strip()
                if not a: continue
                S.append(Stueck(a, seite, akt, not offen)); offen = False
        # endet die Seite mitten im Satz, gehoert der naechste Absatz dazu
        offen = bool(S) and S[-1].art == 'text' and S[-1].seite == seite and not _SATZENDE.search(S[-1].text)
        for a in teile_fussnoten(s.get('footnotes') or ''):
            F.append(Stueck(a, seite, akt, True, 'fussnote'))
    kat = zahl(m.get('category_id'))
    meta = dict(corpus='shamela', book_key=f"shamela:{m['book_id']}", book_id=int(m['book_id']), file_name=None,
        title=str(m.get('title_ar') or ''), author=str(m.get('main_author_name_ar') or ''), death_year=jahr(m.get('main_author_death_hijri')),
        category_id=kat, category_ar=str(m.get('category_name_ar') or ''), madhhab={14: 'hanafi', 15: 'maliki', 16: 'shafii', 17: 'hanbali'}.get(kat),
        book_type=str(m.get('book_type_label') or ''), language='ar', languages_source='', ocr_raw=False)
    return meta, S, F

# ── OpenITI ───────────────────────────────────────────────────────────────────
_SEITE = re.compile(r'PageV([0-9A-Za-z]+?)P(\d+)([A-Za-z]?)')
_OMUELL = re.compile(r'\bms[A-Z]?\d+\b|@[A-Z]{2,}[A-Z0-9_@]*|\bPage(?:Beg|End)\S*|%~%|\^')
_OKOPF = re.compile(r'^### (\|+|\$+|=+)\s*(.*)$')

def lies_openiti(roh, m):
    k = roh.find('#META#Header#End#'); t = roh[k + 17:] if k >= 0 else roh
    t = re.sub(r'\r\n?', '\n', t); t = re.sub(r'\n~~', ' ', t)
    marken = [(x.start(), x) for x in _SEITE.finditer(t)]
    def seite(x):
        if int(x.group(2)) == 0: return (None, None, None)      # PageV00P000 = Platzhalter, keine echte Seite
        return (str(zahl(x.group(1)) if zahl(x.group(1)) is not None else x.group(1)), int(x.group(2)), None)
    teile = _SEITE.split(t)                       # Text, Band, Seite, Buchstabe, Text ...
    texte = teile[::4]; S = []; pfad = []; offen = False
    for i, st in enumerate(texte):
        # Die Marke steht am ENDE der Seite: Text gehoert zur Marke, die ihm folgt
        s = seite(marken[i][1]) if i < len(marken) else (None, None, None)
        for j, z in enumerate(st.split('\n')):
            if not z.strip(): continue
            h = _OKOPF.match(z)
            if h:
                n = len(h.group(1)) if h.group(1)[0] == '|' else len(pfad) + 1 if h.group(1)[0] == '=' else 9
                x = _WS.sub(' ', _OMUELL.sub(' ', h.group(2)).replace('CHECK', ' ').replace('AUTO', ' ')).strip(' #|[]')
                if n < 9:
                    pfad = pfad[:n - 1] + ([x] if x else [])
                if x: S.append(Stueck(x, s, tuple(pfad), True, 'titel' if n < 9 else 'text'))
                offen = False; continue
            roh_abs = z.startswith('# ') or z.startswith('#')
            x = re.sub(r'^#+\s*', '', z.strip())
            x = _WS.sub(' ', re.sub(r'\s*\|\s*', ' ', _OMUELL.sub(' ', x))).strip()
            if not x: continue
            fort = j == 0 and i > 0 or offen
            S.append(Stueck(x, s, tuple(pfad), not fort)); offen = False
        offen = bool(S) and S[-1].art == 'text' and not _SATZENDE.search(S[-1].text)
    codes = [_ISO.get(x, x) for x in (m['language'] or 'ara').split(',')]; spr = codes[0]
    probe = [x.text for x in S[::max(1, len(S) // 400)]]
    if spr == 'ar': spr = sprache(suchtext(' '.join(probe)), 'ar', 300)       # falsche Angaben in den Metadaten berichtigen
    a = [x.strip() for x in (m['author_ar'] or '').split('::') if x.strip()]; ti = [x.strip() for x in (m['title_ar'] or '').split('::') if x.strip()]
    meta = dict(corpus='openiti', book_key='openiti:' + m['version_uri'], book_id=None, file_name=m['version_uri'],
        title=ti[0] if ti else m['title_lat'], author=a[0] if a else m['author_lat'], death_year=jahr(m['date']), category_id=None,
        category_ar='', madhhab=None, book_type='', language=spr, languages_source=','.join(codes), ocr_raw=m['uncorrected_OCR'] == 'True')
    return meta, S, []

# ── Abschnitte bilden ─────────────────────────────────────────────────────────
_SATZ = re.compile(r'(?<=[.؟?!؛])\s+|(?<=:)\s+(?=[«"(\[{])|(?<=،)\s+(?=و?(?:قال|قلت|ثم|فإن|وإن))')
_TOK = None
def tok():
    global _TOK
    if _TOK is None:
        os.environ.setdefault('TOKENIZERS_PARALLELISM', 'false')
        from transformers import AutoTokenizer, logging as L
        L.set_verbosity_error(); _TOK = AutoTokenizer.from_pretrained(MODELL_TOK, use_fast=True)
    return _TOK
def laengen(T):
    return [len(x) for x in tok()(T, add_special_tokens=False)['input_ids']] if T else []

def zerteile(S):
    """Zu lange Stuecke an Satzgrenzen, notfalls an Wortgrenzen teilen. Es geht kein Zeichen verloren."""
    L = laengen([suchtext(s.text) for s in S]); o = []
    for s, n in zip(S, L):
        if n <= ZIEL: o.append((s, n)); continue
        st = [x for x in _SATZ.split(s.text) if x and x.strip()]; ln = laengen([suchtext(x) for x in st]); fein = []
        for x, k in zip(st, ln):
            if k <= ZIEL: fein.append((x, k)); continue
            w = x.split(); g = max(1, len(w) * (ZIEL - 40) // k)
            tl = [' '.join(w[i:i + g]) for i in range(0, len(w), g)]; fein += list(zip(tl, laengen([suchtext(y) for y in tl])))
        while any(k > MAXI and ' ' in x for x, k in fein):          # ungleich dichter Text (Zahlenreihen): weiter halbieren
            neu = []
            for x, k in fein:
                if k > MAXI and ' ' in x: w = x.split(); h = len(w) // 2; tl = [' '.join(w[:h]), ' '.join(w[h:])]; neu += list(zip(tl, laengen([suchtext(y) for y in tl])))
                else: neu.append((x, k))
            fein = neu
        for i, (x, k) in enumerate(fein): o.append((Stueck(x, s.seite, s.kapitel, s.neu and i == 0, s.art, s.h if i == 0 else None), k))
    return o

_NUMMER = re.compile(r'\(?[\d٠-٩]+\)?\s*[-–—.]')          # neue Nummer (z. B. naechster Hadith) = kein Satzrest
def schwanz(akt):
    """Die letzten rund UEBER Token als Stuecke, mit ihrer echten Seite."""
    o = []; frei = UEBER
    for s in reversed(akt):
        if s.art == 'titel' or frei < 5: break
        w = s.text.split(); k = laengen([suchtext(s.text)])[0]
        if k > frei: w = w[-max(1, len(w) * frei // k):]
        o.append((Stueck(' '.join(w), s.seite, s.kapitel, s.neu and k <= frei, s.art), min(k, frei))); frei -= k
        if frei <= 0: break
    o.reverse(); return [x[0] for x in o], sum(x[1] for x in o)

def gruppen(T):
    """Hadithbuecher: jeder Hadith eine Gruppe (endet am naechsten Hadith oder an der naechsten Ueberschrift).
    Kurze Ueberschriften davor kommen zum folgenden Hadith, laengerer Zwischentext wird eigener Abschnitt."""
    o, akt, nr = [], [], None
    for s, k in T:
        if s.h is not None:
            if nr is None and sum(x[1] for x in akt) <= MINI: vor = akt
            else:
                if akt: o.append((akt, nr))
                vor = []
            akt, nr = vor + [(s, k)], s.h
        elif s.art == 'titel' and nr is not None: o.append((akt, nr)); akt, nr = [(s, k)], None
        else: akt.append((s, k))
    if akt: o.append((akt, nr))
    return o

def abschnitte(meta, S, art):
    T = zerteile(S)
    G = gruppen(T) if any(s.h is not None for s in S) else [(T, None)]
    return _ausgeben(meta, art, [(a, n, ue, nr) for t, nr in G for a, n, ue in fuelle(t, art)])

def fuelle(T, art):
    """Fuellt Abschnitte bis ZIEL; neues Kapitel beginnt neu, sobald MINI erreicht ist.
    Endet ein Abschnitt mitten im Satz, beginnt der naechste mit dessen letzten rund UEBER Token."""
    akt, n, ue = [], 0, 0; fertig = []              # ue = Zahl der wiederholten Stuecke am Anfang
    def weit(a, b):
        """Fussnoten hoechstens ueber zwei benachbarte Seiten zusammenfassen, sonst stimmt die Fundstelle nicht."""
        return art == 'footnote' and abs((b.seite[2] or 0) - (a.seite[2] or 0)) > 1
    for s, k in T:
        if len(akt) > ue:
            v = akt[-1]; wechsel = s.art == 'titel' and v.art != 'titel' or s.kapitel != v.kapitel; fern = weit(akt[0], s)
            if fern or n + k > MAXI or (n >= ZIEL and s.neu) or (wechsel and n >= MINI):
                fertig.append((akt, n, ue))
                mitten = not (s.neu or wechsel or fern or _NUMMER.match(s.text) or 'titel' in (s.art, v.art) or _SATZENDE.search(v.text))
                akt, n = schwanz(akt) if mitten else ([], 0)
                if n + k > MAXI: akt, n = [], 0          # keine Ueberlappung, wenn der Abschnitt dadurch zu lang wuerde
                ue = len(akt)
        akt.append(s); n += k
    if len(akt) > ue:
        if n < MINI + UEBER and fertig and sum(laengen([suchtext(x.text) for x in akt[ue:]])) < MINI and fertig[-1][1] + n <= MAXI and fertig[-1][0][-1].kapitel == akt[-1].kapitel and not weit(fertig[-1][0][0], akt[-1]):
            a, b, c = fertig.pop(); fertig.append((a + akt[ue:], b + n, c))
        else: fertig.append((akt, n, ue))
    return fertig

def _ausgeben(meta, art, fertig):
    o = []
    for nr, (a, n, ue, hnr) in enumerate(fertig):
        text = a[0].text; wdh = 0
        for i, (v, s) in enumerate(zip(a, a[1:]), 1):
            text += '\n' if s.neu else ' '
            if i == ue: wdh = len(text)
            text += s.text
        such = suchtext(text)
        if not re.search(r'\w', such): continue
        haupt = max(dict.fromkeys(s.kapitel for s in a), key=lambda q: sum(len(s.text) for s in a if s.kapitel == q))
        v, b = a[0].seite, a[-1].seite; ganz = [s.seite for s in a if s.seite[1] is not None]
        if ganz: v, b = ganz[0], ganz[-1]
        o.append(dict(meta, id=make_id(meta['book_key'], art, nr), kind=art, seq=nr, chapter=' > '.join(haupt),
            vol=v[0], page_start=v[1], page_end=b[1], vol_end=b[0], page_id_start=v[2], page_id_end=b[2],
            citation=zitat(v, b), passage_language=sprache(such, meta['language']), hadith_no=hnr, text=text, overlap_chars=wdh, text_search=such, n_tokens=n, sha256=hashlib.sha256(text.encode()).hexdigest(),
            is_index=bool(re.search('فهرس|فهارس|المحتويات|ثبت المراجع|المصادر والمراجع', haupt[-1] if haupt else ''))))
    return o

def zitat(v, b):
    if v[1] is None: return ''
    s = f'{v[1]}' if v[:2] == b[:2] else f'{v[1]}-{b[1]}' if v[0] == b[0] else f'{v[1]} - {b[0]}/{b[1]}'
    return f'{v[0]}/{s}' if v[0] is not None else s

def kopf(r):
    """Kontextzeile fuer das Suchmodell: Buch und (letzte zwei) Kapitel, begrenzt."""
    k = r['chapter'].split(' > ')[-2:] if r['chapter'] else []
    w = suchtext(' - '.join([r['title']] + k)).split(); return ' '.join(w[:24])

def lies_zip(z, m, namen):
    return z.read(namen[m['version_uri']]).decode('utf-8', 'replace')
def zip_namen(z):
    o = {}
    for i in z.infolist():
        if i.is_dir() or i.filename.endswith('.yml'): continue
        b = i.filename.split('/')[-1]; o[re.sub(r'\.(completed|mARkdown|inProgress|txt)$', '', b)] = i.filename
    return o
