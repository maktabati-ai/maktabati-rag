"""Koran: eine Ayah = ein Eintrag. Wird nie geschnitten, nie zusammengelegt, nie ueberlappt.
text = amtlicher Wortlaut des Koenig-Fahd-Komplexes Medina (hafs-3.0.zip, qurancomplex.gov.sa/fonts/hafs), unveraendert.
Shamela stimmt damit ueberein; wird bei jedem Lauf geprueft. Suchtext aus Shamelas einfacher Schreibweise."""
import json, os, re, hashlib, sys, unicodedata
sys.path.insert(0, os.path.expanduser('~/rag/v2'))
from text import make_id, suchtext
from koran_medina import lies_medina
UM = str.maketrans({'\u0657': '\u08f0', '\u0656': '\u08f2', '\u065e': '\u08f1', '\u06ea': '\u065c'})      # Shamela: alte Zeichencodes fuer dieselben Zeichen
ROH = lambda t: ' '.join(unicodedata.normalize('NFC', re.sub('[\u06de\u06e9]', '', t.translate(UM))).split())
NAMEN = 'الفاتحة البقرة آل_عمران النساء المائدة الأنعام الأعراف الأنفال التوبة يونس هود يوسف الرعد إبراهيم الحجر النحل الإسراء الكهف مريم طه الأنبياء الحج المؤمنون النور الفرقان الشعراء النمل القصص العنكبوت الروم لقمان السجدة الأحزاب سبأ فاطر يس الصافات ص الزمر غافر فصلت الشورى الزخرف الدخان الجاثية الأحقاف محمد الفتح الحجرات ق الذاريات الطور النجم القمر الرحمن الواقعة الحديد المجادلة الحشر الممتحنة الصف الجمعة المنافقون التغابن الطلاق التحريم الملك القلم الحاقة المعارج نوح الجن المزمل المدثر القيامة الإنسان المرسلات النبأ النازعات عبس التكوير الانفطار المطففين الانشقاق البروج الطارق الأعلى الغاشية الفجر البلد الشمس الليل الضحى الشرح التين العلق القدر البينة الزلزلة العاديات القارعة التكاثر العصر الهمزة الفيل قريش الماعون الكوثر الكافرون النصر المسد الإخلاص الفلق الناس'.split()
ZAHL = [7,286,200,176,120,165,206,75,129,109,123,111,43,52,99,128,111,110,98,135,112,78,118,64,77,227,93,88,69,60,34,30,73,54,45,83,182,88,75,85,54,53,89,59,37,35,38,29,18,45,60,49,62,55,78,96,29,22,24,13,14,11,11,18,12,12,30,52,52,44,28,28,20,56,40,31,50,40,46,42,29,19,36,25,22,17,19,26,30,20,15,21,11,8,8,19,5,8,8,11,11,8,3,9,5,4,7,3,6,3,5,4,5,6]
def such_koran(body, majma):
    """Einfache Schreibweise; angehaengtes Rufwort loesen (yaayyuha -> ya ayyuha), wie es in den Buechern steht."""
    a, b = body.split(), majma.split()
    if len(a) == len(b): a = [('يا ' + x[3:]) if y.startswith('ي\u064E\u0670') and x.startswith('ي\u064Eا') and len(x) > 4 else x for x, y in zip(a, b)]
    return suchtext(' '.join(a))
def lies_koran(p=os.path.expanduser('~/rag/shamela_quelle/_meta/quran_verses.jsonl')):
    R = sorted((json.loads(l) for l in open(p, encoding='utf-8') if l.strip()), key=lambda r: int(r['id'])); assert len(R) == sum(ZAHL) == 6236 and len(NAMEN) == 114
    assert [int(r['id']) for r in R] == list(range(1, 6237)); o = []; i = 0; M, _ = lies_medina(); assert len(M) == 6236
    for s, (n, z) in enumerate(zip(NAMEN, ZAHL), 1):
        n = n.replace('_', ' ')
        for a in range(1, z + 1):
            r = R[i]; i += 1; t = M[s, a]; assert ROH(t) == ROH(r['majma']) or (s, a) == (52, 37), (s, a)      # 52:37: kleines Sin bei Medina unten, bei Shamela oben
            o.append(dict(id=make_id('quran', s, a), corpus='quran', kind='ayah', book_key='quran', title='القرآن الكريم', author='', surah=s, ayah=a, surah_name=n, citation=f'{s}:{a}', global_id=i,
                language='ar', passage_language='ar', riwaya='Hafs', source='King Fahd Glorious Quran Printing Complex, KFGQPC Hafs V30', text=t, text_simple=r['body'], text_search=such_koran(r['body'], r['majma']), sha256=hashlib.sha256(t.encode()).hexdigest(),
                context_prev=M.get((s, a - 1), ''), context_next=M.get((s, a + 1), '')))
    return o
def kopf_koran(r): return suchtext(f"القرآن الكريم سورة {r['surah_name']}")
