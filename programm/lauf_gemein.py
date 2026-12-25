"""Gemeinsames fuer den grossen Lauf. Regel: eine Datei zaehlt erst, wenn sie fertig geschrieben, auf der Platte und umbenannt ist."""
import os, json, hashlib, pyarrow as pa
V2 = os.path.expanduser('~/rag/v2/'); QUELLE = os.path.expanduser('~/rag/shamela_quelle/')
SCHEIBE = 10000                                   # Eintraege je Vektordatei, rund 90 Sekunden Rechnen
def sicher(pfad, schreiben):
    t = f'{pfad}.{os.getpid()}.tmp'
    with open(t, 'wb') as f: schreiben(f); f.flush(); os.fsync(f.fileno())
    os.replace(t, pfad); d = os.open(os.path.dirname(pfad), os.O_RDONLY); os.fsync(d); os.close(d)
def sicher_json(pfad, x): sicher(pfad, lambda f: f.write(json.dumps(x, ensure_ascii=False).encode()))
def summe(pfad):
    h = hashlib.sha256()
    with open(pfad, 'rb') as f:
        while b := f.read(1 << 22): h.update(b)
    return h.hexdigest()
def listensumme(L):
    h = hashlib.sha256()
    for x in L: h.update(x.encode()); h.update(b'\n')
    return h.hexdigest()
S, I, B = pa.string(), pa.int64(), pa.bool_()
SCHEMA = pa.schema([('id', S), ('corpus', S), ('kind', S), ('book_key', S), ('book_id', I), ('title', S), ('author', S), ('death_year', I), ('category_id', I), ('category_ar', S), ('madhhab', S), ('book_type', S),
    ('language', S), ('languages_source', S), ('passage_language', S), ('ocr_raw', B), ('seq', I), ('chapter', S), ('hadith_no', I), ('vol', S), ('page_start', I), ('page_end', I), ('vol_end', S), ('page_id_start', I), ('page_id_end', I),
    ('citation', S), ('is_index', B), ('n_tokens', I), ('overlap_chars', I), ('text', S), ('text_search', S), ('sha256', S)])
