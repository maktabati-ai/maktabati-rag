"""Finds verse references in a question without a language model: 2:183, 2:183-185, "surah baqara ayah 183:185", "Bakara suresi 183. ayet", "الآيات 183-185 من سورة البقرة".
Only references that exist in the Quran are returned. If nothing is certain, the list is empty and the normal search is used."""
import re,unicodedata
from textnorm import stichwort
MOST=5      # verses shown for one question
NAMES="""1 fatiha fatihah|2 baqara baqarah bakara|3 imran imraan|4 nisa nisaa|5 maida maidah|6 anam|7 araf|8 anfal enfal|9 tawba taubah tevbe|10 yunus|11 hud|12 yusuf|13 rad raad|14 ibrahim|15 hijr hicr|16 nahl|17 isra|18 kahf kehf|19 maryam mariam meryem|20 taha|21 anbiya enbiya|22 hajj hacc hac|23 muminun|24 nur noor|25 furqan|26 shuara|27 naml|28 qasas|29 ankabut|30 rum room|31 luqman|32 sajda sajdah secde|33 ahzab|34 saba sebe|35 fatir|36 yasin yaseen|37 saffat|38 sad saad|39 zumar|40 ghafir gafir|41 fussilat|42 shura|43 zukhruf|44 dukhan|45 jathiya jathiyah casiye|46 ahqaf|47 muhammad mohammed|48 fath fetih|49 hujurat|50 qaf|51 dhariyat zariyat|52 tur|53 najm necm|54 qamar|55 rahman|56 waqia waqiah|57 hadid hadeed|58 mujadila mujadala mujadilah|59 hashr|60 mumtahana mumtahina|61 saff|62 jumua jumuah juma cuma|63 munafiqun munafiqoon|64 taghabun|65 talaq|66 tahrim|67 mulk|68 qalam|69 haqqa|70 maarij mearic|71 nuh nooh|72 jinn cin|73 muzzammil|74 muddaththir muddathir muddessir|75 qiyama qiyamah kiyamet|76 insan|77 mursalat murselat|78 naba nebe|79 naziat|80 abasa abese|81 takwir|82 infitar|83 mutaffifin|84 inshiqaq|85 buruj|86 tariq|87 ala|88 ghashiya ghashiyah gasiye|89 fajr|90 balad beled|91 shams|92 layl lail leyl|93 duha|94 sharh inshirah|95 tin teen|96 alaq|97 qadr kadir|98 bayyina bayyinah|99 zalzala zalzalah zilzal|100 adiyat|101 qaria qariah|102 takathur tekasur|103 asr|104 humaza humazah|105 fil feel|106 quraysh quraish kureys|107 maun|108 kawthar kauthar kevser|109 kafirun kafiroon|110 nasr|111 masad masadd tebbet lahab|112 ikhlas|113 falaq|114 nas naas"""
MORE={'براءة':9,'المؤمن':40,'تبارك':67,'الدهر':76,'عم':78,'الم نشرح':94,'اقرا':96,'تبت':111}
def latin(w):
    w=w.lower()
    for a,b in (('ı','i'),('ş','sh'),('š','sh'),('ç','j'),('ğ','g'),('ǧ','j'),('ḫ','kh'),('ḵ','kh'),('ṯ','th'),('ḏ','dh'),('ġ','gh')): w=w.replace(a,b)
    w=re.sub(r'[^a-z]','',unicodedata.normalize('NFKD',w))
    for a,b in (('dsch','j'),('sch','sh'),('kh','h'),('ch','h'),('gh','g'),('dh','d'),('th','t'),('q','k'),('c','j'),('v','w'),('ee','i'),('oo','u'),('ou','u'),('au','aw'),('ai','ay'),('ei','ay'),('e','a'),('o','u')): w=w.replace(a,b)
    w=re.sub(r'(.)\1+',r'\1',w); return w[:-1] if len(w)>3 and w[-1]=='h' and w[-2] in 'aiu' else w
arab=lambda w:bool(re.search('[\u0600-\u06ff]',w))
def ar(w): w=re.sub(r'\W','',stichwort(w)); return w[2:] if w.startswith('ال') and len(w)>4 else w
key=lambda w:ar(w) if arab(w) else latin(w)
K=lambda t:{key(w) for w in t.split()}
LAT={}
for z in NAMES.split('|'):
    n,*w=z.split()
    for x in w: assert LAT.setdefault(latin(x),int(n))==int(n),x
SURA=K('surah sura sure suresi suresinin suresindeki sureh soura سورة سوره'); AYA=K('ayah aya ayat ayaat ayas ayahs ayet ayeti ayetler ayetleri ayetlerini ayetlerinin ayetini ayetinin verse verses vers verse verses versen vs آية الآية آيات الآيات الايتين الآيتان')
TO=K('to bis until till through ile ila إلى حتى'); AND=K('and und ve و'); FILL=K('of from in the der des dem den aus von no nr number nummer chapter al el an as at ad ar az ash من في رقم')
LEAD=K('explain explanation explained tell me us please what does do is are mean means meaning tafsir tafseer tefsir tefsiri quran koran kuran quranic noble holy about show give can you i want erkläre erklär erkläre mir uns bitte was bedeutet bedeuten bedeutung heißt sagt steht über zu die das koranvers açıkla açıklar mısın anlamı nedir ne demek bana lütfen hakkında تفسير فسر اشرح شرح معنى ما هو هي لي القرآن الكريم قوله تعالى')|SURA|AYA|TO|AND|FILL
SAFE={2,3,5,6,7,8,17,18,21,23,25,26,28,29,32,33,36,37,39,40,41,43,44,45,46,48,49,51,55,56,57,58,59,60,63,64,66,69,70,73,74,75,77,79,81,82,83,84,85,88,98,99,100,101,102,104,107,108,109,113}      # names that are rarely used for anything else next to a number
class Verses:
    def __init__(s,V):
        s.V=V; s.last={}; s.ara={ar(k):n for k,n in MORE.items() if ' ' not in k}
        for (a,b),x in V.items(): s.last[a]=max(b,s.last.get(a,0)); s.ara[ar(x[2].split()[-1])]=a
    def find(s,text):
        """-> (list of (surah, first, last), True if the question asks nothing besides the reference)"""
        t=text.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹','01234567890123456789')); T=re.findall(r"\d+|[^\W\d_]+(?:[\u064b-\u0670'’‘ʿʾ`´]+[^\W\d_]+)*|[:/.,،\-–—]",t); N=len(T)
        W=[key(x) if x[0].isalpha() else x for x in T]; num=lambda i:0<=i<N and T[i].isdigit() and len(T[i])<4; used=set(); R=[]
        def add(a,x,y,i,j):
            y=min(y,s.last.get(a,0)) if y>=x else x
            if (a,x) in s.V and not used&set(range(i,j)): R.append((i,(a,x,y))); used.update(range(i,j)); return True
        def span(i,j=None):      # numbers from i on: (first, last, separator, next position)
            if not num(i): return None
            x=int(T[i]); k=i+1
            while k<N and (T[k]=='.' or W[k] in AYA): k+=1
            if k<N and (T[k] in ':/-–—' or W[k] in TO or W[k] in AND):
                m=k+1
                while m<N and W[m] in AYA|FILL: m+=1
                if num(m) and (W[k] not in AND or int(T[m])==x+1): return x,int(T[m]),T[k],m+1
            return x,x,'',i+1
        # names of suras
        for i in range(N):
            if not T[i][0].isalpha(): continue
            e=i+1; a=(s.ara if arab(T[i]) else LAT).get(W[i])
            if a is None and not arab(T[i]) and i+1<N:      # Ya-Sin, Ta Ha
                m=i+2 if T[i+1] in '-–' and i+2<N else i+1; a={'yasin':36,'taha':20}.get(W[i]+W[m]); e=m+1
            if a is None: continue
            b=i
            while b>0 and (T[b-1] in "-–" or W[b-1] in FILL|{'i','ali','a','ال','ءال','اال'}): b-=1
            kw=(b>0 and W[b-1] in SURA) or (e<N and W[e] in SURA) or W[i-1:i]==['ال'] and i>1 and W[i-2] in SURA
            if a in (38,50) and arab(T[i]) and not kw: continue
            j=e; aya=False
            while j<N and (T[j] in ':.,،-–—(' or W[j] in AYA|SURA|FILL): aya|=W[j] in AYA; j+=1
            z=span(j); direct=False
            if z:
                x,y,sep,n=z
                if n<N and W[n] in AYA or (n+1<N and T[n]=='.' and W[n+1] in AYA) or any(w in AYA for w in W[j:n]): aya=True
                rest=[w for q,w in enumerate(W) if (q<b or q>=n) and T[q][0].isalpha() and w not in LEAD]
                if kw or aya or a in SAFE or not rest:
                    if sep in (':','/') and x==a and (a,y) in s.V:      # al-Baqara 2:183-185
                        u=span(n-1); direct=add(a,u[0],u[1],b-kw if b else b,u[3])
                    elif sep in (':','/') and y<x: pass
                    else: direct=add(a,x,y,b,n)
            if direct: continue
            j=b-1      # verses 183-185 of surah al-Baqara
            while j>=0 and (W[j] in SURA|FILL or T[j] in '.,،'): j-=1
            for m in range(max(0,j-3),j+1):
                q=m-1
                while q>=0 and (T[q]=='.' or W[q] in FILL): q-=1
                z=span(m)
                if z and z[3]>=j+1-sum(w in AYA for w in W[m:j+1]) and ((q>=0 and W[q] in AYA) or any(w in AYA for w in W[m:j+1])) and add(a,z[0],z[1],max(q,0),e): break
        # surah 2 ayah 183-185
        for i in range(N):
            if W[i] not in SURA: continue
            j=i+1
            while j<N and (T[j] in '.:' or W[j] in FILL): j+=1
            for g in (j,i-2 if i>1 and T[i-1]=='.' else i-1):
                if not num(g): continue
                m=max(g,i)+1; ok=False
                while m<N and (T[m] in '.,،:-–' or W[m] in AYA|FILL): ok|=W[m] in AYA; m+=1
                z=span(m)
                if z and (ok or any(w in AYA for w in W[m:z[3]+2])) and add(int(T[g]),z[0],z[1],min(g,i),z[3]): break
        # 2:183, 2:183-185, 2:183-2:185
        for i in range(N-2):
            if num(i) and T[i+1]==':' and num(i+2) and not (i>1 and T[i-1]==':' and num(i-2)):
                x,y,sep,n=span(i+2)
                if sep==':' : n=i+3; y=x
                elif n<N and T[n]==':' and y==int(T[i]) and num(n+1): y=int(T[n+1]); n+=2
                add(int(T[i]),x,y,i,n)
        alone=not [w for q,w in enumerate(W) if q not in used and T[q][0].isalpha() and w not in LEAD]
        return [r for _,r in sorted(R)][:2],alone
    def keys(s,text):
        """-> (verses to show, at most MOST; number of verses asked for; True if nothing else is asked)"""
        R,alone=s.find(text); A=list(dict.fromkeys((a,v) for a,x,y in R for v in range(x,y+1))); return A[:MOST],len(A),alone
