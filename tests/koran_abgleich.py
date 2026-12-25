import xml.etree.ElementTree as E, json, os, re, collections, difflib
D=os.path.expanduser('~/rag/koran_tanzil/')
def lies(t): return {(int(s.get('index')),int(a.get('index'))):a.get('text') for s in E.parse(D+f'quran-{t}.xml').getroot().iter('sura') for a in s.iter('aya')}
U,S,C=lies('uthmani'),lies('simple'),lies('simple-clean'); K=sorted(U)
print('Ayat',len(U),len(S),len(C),'Suren',len({k[0] for k in U}),'gleiche Schluessel',set(U)==set(S)==set(C))
R=sorted((json.loads(l) for l in open(os.path.expanduser('~/rag/shamela_quelle/_meta/quran_verses.jsonl')) if l.strip()),key=lambda r:int(r['id']))
r_=lambda t: re.sub('[^\u0621-\u063A\u0641-\u064A]','',re.sub('[\u0671آأإ]','ا',t))   # nur Grundbuchstaben, ohne Leerzeichen
def vgl(n,a,b):
    d=[(k,x,y) for k,x,y in zip(K,a,b) if r_(x)!=r_(y)]; print('\n',n,'gleiche Buchstaben:',6236-len(d),'verschieden:',len(d))
    c=collections.Counter()
    for k,x,y in d:
        for o,i,j,p,q in difflib.SequenceMatcher(None,r_(x),r_(y),autojunk=False).get_opcodes():
            if o!='equal': c[(r_(x)[i:j],r_(y)[p:q])]+=1
    print(' Arten (Shamela -> Tanzil):',c.most_common(14)); [print('  ',k,'|',x[:75],'|',y[:75]) for k,x,y in d[:4]]
vgl('Mushaf-Schreibweise',[r['majma'] for r in R],[U[k] for k in K]); vgl('Einfache Schreibweise',[r['body'] for r in R],[S[k] for k in K])
