"""Text normalisation. Questions must be treated exactly like the books, so do not change this file."""
import re
_DIA = re.compile('[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06DC\u06DF-\u06E4\u06E7\u06E8\u06EA-\u06ED\u0640\u200B-\u200F\u202A-\u202E\uFEFF\u00AD]')
_EHR = re.compile('[\uFDFA\uFDFB\uFDF0-\uFDF9\uFDFD\uFD40-\uFD4F]')       # single-character blessings
_ZIF = str.maketrans('٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹', '01234567890123456789')
_WS = re.compile(r'\s+')

def suchtext(t):
    """For the embedding model: no vowel marks, tatweel, footnote numbers or ornaments."""
    t = re.sub(r'\(¬[\d٠-٩]+\)|¬[\d٠-٩]+', ' ', t)
    t = _EHR.sub(' ', _DIA.sub('', t)).translate(_ZIF)
    t = re.sub(r'[\u2022*_=~^|]+|\.{3,}|…', ' ', t)
    return _WS.sub(' ', t).strip()

def stichwort(t):
    """For keyword search. Must be applied to the index and to the question in the same way."""
    t = re.sub('[أإآٱ]', 'ا', suchtext(t)).replace('ة', 'ه').replace('ى', 'ي')
    return _WS.sub(' ', t).strip()
