import sys,os,glob,csv,zipfile,collections
sys.path.insert(0,os.path.expanduser('~/rag/v2'))
from text import *
from concurrent.futures import ProcessPoolExecutor
H=os.path.expanduser('~/rag/'); T="دولت علیه نك اوائل ظهورندن برو جاری اولان عادات قدیمه اوزره پادشاه حضرتلری طرفندن بو خصوص ایچون بر فرمان اصدار اولنوب ولایتلره كوندرلدی و هر كس بونك احكامنه رعایت ایتمك اوزره تنبیه ایدلدی دیو قید اولندی"
def f(j):
    a,v=j
    if a=='s': m,S,F=lies_shamela(glob.glob(H+f'shamela_quelle/[0-9]*/{v}__*')[0]); A=abschnitte(m,S,'text')
    else:
        z=zipfile.ZipFile(H+'openiti_quelle/OpenITI-pri-data_v9.zip'); m=next(r for r in csv.DictReader(open(H+'openiti_quelle/OpenITI_metadata_2025-1-9_pri.tsv',encoding='utf-8'),delimiter='\t') if r['version_uri'].startswith(v)); m,S,F=lies_openiti(lies_zip(z,m,zip_namen(z)),m); A=abschnitte(m,S,'text')
    e=[x['text'][:110] for x in A if x['passage_language']!=m['language']]
    return v,m['language'],m['languages_source'],dict(collections.Counter(x['passage_language'] for x in A)),e[len(e)//2:len(e)//2+1]
if __name__=='__main__':
    print('Osmanisch-Probe ->',sprache(suchtext(T),'ar'))
    with ProcessPoolExecutor(8) as p:
        for x in p.map(f,[('s','6100'),('s','7913'),('s','6766'),('o','0691SacdiShirazi.Bustan'),('o','0440AbuRayhanBiruni.Saydana.Kraken'),('o','0587MuwaffaqDinIbnMutran.BustanAtibba.AOCP'),('o','1346HakimMicrajDin'),('o','0950CaliAkbarKhitai.KhitayNameh')]): print(x)
