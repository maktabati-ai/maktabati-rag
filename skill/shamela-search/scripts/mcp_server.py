"""Connection for language models (MCP over stdin/stdout, no extra packages). server.py must be running. Tools: search, find books, list occurrences, read context, check quotations."""
import sys,json,os,difflib,urllib.request,urllib.error
URL=os.environ.get('SHAMELA_URL','http://127.0.0.1:8600'); G=['quran','hadith','fiqh','aqida','adab','history','language','general']; SCH={'hanafi':14,'maliki':15,'shafii':16,'hanbali':17}; EP=[('h0001_0300',300),('h0301_0600',600),('h0601_0900',900),('h0901_1300',1300)]
REGELN=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','SKILL.md'),encoding='utf-8').read().split('<!-- rules -->')[1].split('<!-- /rules -->')[0].strip()      # the rules stand in the skill itself, there is no second file
TOOLS=[{'name':'search_shamela','description':'Search 8,587 Arabic Islamic books and the Quran (Shamela), and 9,507 works of OpenITI if that second library is installed. Returns original passages with book, author, year of death and volume/page. Call it once per sub-question, with a short precise ARABIC query. Repeat with other wording if the passages do not answer the question. Without subject the whole library is searched, which is the safe default.','inputSchema':{'type':'object','properties':{'query':{'type':'string','description':'Arabic search phrase'},'library':{'type':'string','enum':['shamela','openiti'],'description':'Optional, only if a second library is installed. Leave it out to search everything'},'subjects':{'type':'array','items':{'type':'string','enum':G},'description':'Optional. Only if you are sure: quran (tafsir), hadith, fiqh (law, fatwas, usul), aqida, adab, history, language, general'},'schools':{'type':'array','items':{'type':'string','enum':list(SCH)},'description':'Optional law schools'},'author_died_until':{'type':'integer','enum':[300,600,900,1300],'description':'Optional. Only authors who died up to this Hijri year'},'book_ids':{'type':'array','items':{'type':'integer'},'description':'Optional. Search only in these books, ids from find_books. Use this when the user asks what a certain scholar or book says.'},'collection':{'type':'string','description':'Optional. Only if the user names a collection of books they made on the page /collections; search only in it. Words like "my library" mean the whole library, not a collection: then leave this out. If the name is unknown, the answer lists the existing names.'},'quran_only':{'type':'boolean','description':'Optional. true = search ONLY in the text of the Quran (no books, no tafsir), for example to compare verses with each other. Not together with subjects, schools, author_died_until, book_ids or collection.'},'limit':{'type':'integer','minimum':1,'maximum':20}},'required':['query']}},
 {'name':'find_books','description':'Find books by author and/or title (Arabic words, e.g. author "الغزالي", title "المستصفى"). Returns book_id, title, author, year of death and category. Different scholars can share a name: compare the year of death.','inputSchema':{'type':'object','properties':{'author':{'type':'string'},'title':{'type':'string'}}}},
 {'name':'list_occurrences','description':'List EVERY passage in the given books that literally contains one of the expressions, in book order with a short extract. Use it when the user wants everything a scholar or book says about a topic. Give all usual wordings and spellings (singular, plural, synonyms, e.g. المصلحة المرسلة, المصالح المرسلة, الاستصلاح). Attached prefixes and endings are found automatically. Passages that treat the topic in other words are not found this way, so combine it with search_shamela.','inputSchema':{'type':'object','properties':{'expressions':{'type':'array','items':{'type':'string'}},'book_ids':{'type':'array','items':{'type':'integer'}},'offset':{'type':'integer','description':'Continue a long list'}},'required':['expressions','book_ids']}},
 {'name':'tafsir','description':'Look up one Quran verse in a fixed list of tafsirs (al-Tabari, al-Baghawi, al-Razi, al-Qurtubi, Ibn Kathir unless changed). Returns the verse and the best passages of each work, including the result of the author where he states one. Always use it for questions about the meaning of a verse or of a word in the Quran, in addition to search_shamela.','inputSchema':{'type':'object','properties':{'library':{'type':'string','enum':['shamela','openiti'],'description':'Optional, only if a second library is installed'},'surah':{'type':'integer'},'ayah':{'type':'integer'},'question':{'type':'string','description':'The question in Arabic'}},'required':['surah','ayah']}},
 {'name':'hadith_chain','description':'For a hadith passage marked "chain available": the chain of narrators (from the companion to the author) and the same hadith in other books. Only a few editions have this (Bukhari, Muslim, Abu Dawud, Tirmidhi, Nasai, Muwatta, Tayalisi, Ibn al-Jarud). Assigned automatically, not a grading. An empty result does not mean that there is no parallel.','inputSchema':{'type':'object','properties':{'passage_id':{'type':'integer'}},'required':['passage_id']}},
 {'name':'narrator','description':'What hadith critics said about a narrator, with source and page. Give narrator_id from hadith_chain, or an Arabic name to look for. Report only what the critics say, by name, never your own judgement.','inputSchema':{'type':'object','properties':{'narrator_id':{'type':'integer'},'name':{'type':'string','description':'Arabic name'}}}},
 {'name':'read_context','description':'Read a passage in full with the passages before and after it. Use it before you rely on a passage that starts or ends in the middle of an argument.','inputSchema':{'type':'object','properties':{'passage_id':{'type':'integer'}},'required':['passage_id']}},
 {'name':'check_quotes','description':'Check that Arabic quotations stand literally in the passage. Always call it with ALL quotations before you write the final answer. Remove or correct every quotation that is not confirmed.','inputSchema':{'type':'object','properties':{'quotes':{'type':'array','items':{'type':'object','properties':{'passage_id':{'type':'integer'},'quote':{'type':'string'}},'required':['passage_id','quote']}}},'required':['quotes']}}]
NOTE='''
[Note from the search program, not from the books. Before you answer:]
- Translate closely. If a word has several meanings, take the one the passage itself gives, and never offer two that contradict each other.
- Name for every statement the passage it stands in, not another book by the same author. What is only reported ("it is said", "some say", a narration) stays a report.
- Give every differing view found in these passages, also the short ones.
- Mark what comes from your own knowledge or from the internet as such, with its source. It is not from the library.
- Copy names of people, books and places as they stand there. Years of death marked AH are Hijri years.
- Old place names: search the works of geography too, also for the present name. You may say where the place is today from your own knowledge or a web search, marked as such. If you are not sure, say so and draw no conclusion from it.
- Call check_quotes with every Arabic quotation before the final answer.
- End by telling the user to check the passages in the original.'''
for t in TOOLS:      # some programs do not pass the server instructions on to the model
    if t['name'] in ('search_shamela','tafsir'): t['description']+=' Answer only from the passages, name the source of every statement and every differing view, mark your own knowledge as such, confirm Arabic quotations with check_quotes, and end by telling the user to check the original.'
def post(w,d):
    with urllib.request.urlopen(urllib.request.Request(f'{URL}/api/{w}',json.dumps(d).encode(),{'Content-Type':'application/json'}),timeout=90) as r: return json.load(r)
def quelle(x): return f"القرآن، {x['citation']}" if x['kind']=='ayah' else f"{x['title']}، {x['author']}"+(f" (d. {x['death_year']} AH)" if x['death_year'] else f" ({x['era']})")+f"، {x['citation']}"
def suchen(a):
    if a.get('quran_only') and (x:=[k for k in ('subjects','schools','author_died_until','book_ids','collection') if a.get(k)]): return f"Nothing was searched: quran_only searches only the text of the Quran and cannot be used together with {', '.join(x)}. Leave out one or the other and repeat the call."
    d={'frage':a['query'],'anzahl':min(max(int(a.get('limit',8)),1),20),'bonus':'aus','selbst':True,'gruppen':[g for g in a.get('subjects') or [] if g in G],'rubriken':[SCH[s] for s in a.get('schools') or [] if s in SCH]}
    if a.get('book_ids'): d.update(buecher=[int(x) for x in a['book_ids']],koran=False)
    if a.get('library'): d['bibliothek']=a['library']
    if a.get('collection') and not a.get('book_ids'):
        L=post('collections',{}).get('sammlungen') or []; w=str(a['collection']).strip().lower(); m=[c for c in L if c['name'].lower()==w] or [c for c in L if w in c['name'].lower()]
        if len(m)!=1: return ('Several collections match' if m else 'No such collection')+'. Existing: '+('; '.join(f"{c['name']} ({c['anzahl']} books)" for c in L) or 'none')+'. Nothing was searched. If the user only meant their library in general, search again without collection.'
        d['sammlungen']=[m[0]['id']]; d['gruppen']=d['rubriken']=[]; d.pop('bibliothek',None)
    if a.get('author_died_until'): d['epochen']=[e for e,j in EP if j<=int(a['author_died_until'])]
    if a.get('quran_only'): d.update(rubriken=[9999],koran=True); d.pop('bibliothek',None)      # no book has subject 9999, so only the Quran remains
    T=[x for p in post('suche',d)['teile'] for x in p['treffer']]
    if not T: return 'No passages found. This does not prove that nothing exists. Try other wording.'
    return '\n\n'.join(map(stelle,T))+'\n'+NOTE
def buecher(a):
    r=post('buecher',a); return f"{r['anzahl']} books found"+(', first 60:' if r['anzahl']>60 else '')+''.join(f"\n[book_id {b['book_id']}] {b['title']}، {b['author']}"+(f" (d. {b['death_year']} AH)" if b['death_year'] else '')+f" | {b['category_ar']}" for b in r['buecher'])
FUSS='FOOTNOTE, often written by a modern editor and not by the author: never present it as the words of the author'
def marke(x): return f'{FUSS}\n' if x.get('kind')=='footnote' else ''
def stelle(x): return f"[passage_id {x['n']}] {quelle(x)}\n{marke(x)}type: {x['kind']}"+(f"; library: {x['bibliothek']}" if x.get('bibliothek') else '')+('; uncorrected text recognition, may contain errors' if x.get('ocr_raw') else '')+(f"; also in {len(x['auch'])} other places" if x.get('auch') else '')+('; chain available' if x.get('kette') else '')+f"\n{x['text']}"+(''.join(('\nmain text of the same page: ' if x['kind']=='footnote' else '\nfootnote of the same page (often by the editor, not the author): ')+f[:600] for f in x['fussnoten'][:2]))
def tafsir(a):
    r=post('tafsir',{'surah':a['surah'],'ayah':a['ayah'],'frage':a.get('question'),'bibliothek':a.get('library')}); return f"No such verse: {a['surah']}:{a['ayah']}" if 'vers' not in r else f"Quran {r['vers']} ({r['sure']}): {r['wortlaut']}\n\n"+('\n\n'.join(map(stelle,r['treffer']))+'\n'+NOTE if r['treffer'] else 'No tafsir passage is assigned to this verse in the installed books. This does not mean that there is none: use search_shamela with words of the verse, and do not explain the verse from memory.')
def kette(a):
    r=post('isnad',{'n':a['passage_id']})
    if not r['ketten']: return 'No chain in the data for this passage.'
    T=['Chain, assigned automatically from metadata, please check against the passage. This is not a grading.']+['\n'.join(f"{i}. {p['name'] or '?'} [narrator_id {p['id']}]"+(f"; Ibn Hajar: {p['rang']}" if p['rang'] else '')+(f"; d. {p['tod']}" if p['tod'] else '')+f"; {p['urteile']} statements" for i,p in enumerate(k,1)) for k in r['ketten']]
    return '\n\n'.join(T+[f"The same hadith in {len(r['gleiche'])} other places:\n"+'\n'.join(f"[passage_id {g['n']}] {quelle(g)}"+(f", no. {g['hadith_no']}" if g['hadith_no'] is not None else '') for g in r['gleiche'][:40])])
def person(a):
    r=post('person',{'id':a.get('narrator_id'),'name':a.get('name')})
    if 'gefunden' in r: return f"{r['anzahl']} narrators match. Several people can share a name.\n"+'\n'.join(f"[narrator_id {x['id']}] {x['lang']} ({x['urteile']} statements)" for x in r['gefunden'])
    if not r: return 'Not found.'
    t=f"{r['lang']}\n"+'\n'.join(f'{x}: {y}' for x,y in r['angaben'])+'\n\n'; z=[f"{u['von']}: {u['text']} [{u['quelle']}]" for u in r['urteile']]; n=0; out=[]
    for x in z:
        if n+len(x)>14000: out.append(f'... {len(z)-len(out)} more statements not shown'); break
        out.append(x); n+=len(x)
    return t+'\n'.join(out)
def vorkommen(a):
    r=post('vorkommen',{'ausdruecke':a['expressions'],'buecher':a['book_ids'],'ab':a.get('offset') or 0}); n=r['ab']+len(r['stellen']); return f"{r['anzahl']} passages contain one of the expressions"+(f'; shown up to {n}, continue with offset {n}' if n<r['anzahl'] else '')+'\nExtracts are simplified text, do not quote from them. Read the passage first.'+''.join(f"\n\n[passage_id {x['n']}] {quelle(x)} | {x['kind']}\n{marke(x)}... {x['auszug']} ..." for x in r['stellen'])
def umgebung(a): return '\n\n'.join(f"[passage_id {x['n']}] {x['citation']}\n{marke(x)}{x['text']}" for x in post('umgebung',{'n':int(a['passage_id'])})['stellen'])
def pruefen(a):
    return '\n'.join(f"{'CONFIRMED' if x['woertlich'] else 'ALMOST - use exactly the wording after the colon, with its first letter, if the meaning fits' if x.get('dort') else 'NOT IN THIS PASSAGE - do not use as a quotation'} [passage_id {x['n']}]: {(x.get('dort') or x['zitat'])[:120]}"+(f' ({FUSS})' if x.get('fussnote') else '') for x in post('zitate',{'zitate':[{'n':q['passage_id'],'zitat':q['quote']} for q in a['quotes'][:30]]})['zitate'])
TF={'search_shamela':suchen,'find_books':buecher,'tafsir':tafsir,'hadith_chain':kette,'narrator':person,'list_occurrences':vorkommen,'read_context':umgebung,'check_quotes':pruefen}
ANDERS={'books':'book_ids','book_id':'book_ids','authors':'author','subject':'subjects','school':'schools','expression':'expressions','id':'passage_id','sura':'surah','verse':'ayah'}
def falsch(name,a):
    """A wrong parameter used to be ignored silently: the model then believed it had searched only in certain books. Say what is wrong instead."""
    S=next(t for t in TOOLS if t['name']==name)['inputSchema']; P=S['properties']; F=[]
    for k,v in a.items():
        if v is None or v=='': continue
        if k not in P:
            g=ANDERS[k] if ANDERS.get(k) in P else next(iter(difflib.get_close_matches(k,list(P),1)),None); F.append(f'unknown parameter "{k}"'+(f' (did you mean "{g}"?)' if g else '')); continue
        d=P[k]
        if d.get('type')=='array':
            if not isinstance(v,list): F.append(f'"{k}" must be a list, for example '+('[1473, 1618]' if d['items'].get('type')=='integer' else '["..."]')); continue
            d,v=d['items'],v
        else: v=[v]
        if d.get('type')=='string' and d.get('enum') and any(x not in d['enum'] for x in v): F.append(f'wrong value in "{k}", allowed: '+', '.join(d['enum']))
        if d.get('type')=='boolean' and any(not isinstance(x,bool) for x in v): F.append(f'"{k}" must be true or false')
        if d.get('type')=='integer' and any(not str(x).strip().isdigit() for x in v): F.append(f'"{k}" needs whole numbers')
    F+=[f'"{k}" is missing' for k in S.get('required',[]) if a.get(k) in (None,'',[])]
    return F and f"Nothing was done: {'; '.join(F)}. Allowed parameters of {name}: {', '.join(P)}. Correct the call and repeat it."
STOP='Tell the user and stop. Do not try to start or repair anything yourself, and do not answer from memory instead.'
def antwort(m):
    w,p=m.get('method'),m.get('params') or {}
    if w=='initialize':
        try: k=json.load(urllib.request.urlopen(urllib.request.Request(URL+'/api/start',b'{}',{'Content-Type':'application/json'}),timeout=3))
        except Exception: k={}
        t={'classical':'authors who died up to 1300 AH','early':'authors who died up to 600 AH','hadith':'hadith collections, hadith commentaries and tafsir','own':'a choice made by the user'}.get(k.get('paket')); teil=f"\n\nIMPORTANT: only part of the library is installed here ({t}; {k['buecher']} books and the Quran). If something is not found, say that it may stand in works that are not installed." if t else ''
        return {'protocolVersion':p.get('protocolVersion','2025-06-18'),'capabilities':{'tools':{},'prompts':{}},'serverInfo':{'name':'maktabati-shamela','version':'2.1.4'},'instructions':REGELN+teil}
    if w=='ping': return {}
    if w=='tools/list': return {'tools':TOOLS}
    if w=='prompts/list': return {'prompts':[{'name':'answer_from_sources','description':'Rules for answering from Shamela with references'}]}
    if w=='prompts/get': return {'messages':[{'role':'user','content':{'type':'text','text':REGELN}}]}
    if w=='tools/call':
        name,a=p.get('name'),p.get('arguments') or {}; fehler=lambda t:{'isError':True,'content':[{'type':'text','text':t}]}
        if name not in TF: return fehler(f"No such tool: {name}. Tools: {', '.join(TF)}.")
        if f:=falsch(name,a): return fehler(f)
        try: return {'content':[{'type':'text','text':TF[name](a)}]}
        except urllib.error.HTTPError as e: return fehler(f'The search program at {URL} reported an error ({e.code}). {STOP}')
        except (OSError,TimeoutError) as e: return fehler(f'The search program at {URL} does not answer ({type(e).__name__}). {STOP}')
        except Exception as e: return fehler(f'Search failed ({type(e).__name__}), probably a wrong value in the parameters. Check them; if it fails again, tell the user and do not answer from memory.')
    raise LookupError(w)
if __name__=='__main__':
    for x in (sys.stdin,sys.stdout): x.reconfigure(encoding='utf-8')
    for z in sys.stdin:
        if not z.strip(): continue
        try: m=json.loads(z)
        except ValueError: continue
        if 'id' not in m: continue
        r={'jsonrpc':'2.0','id':m['id']}
        try: r['result']=antwort(m)
        except LookupError: r['error']={'code':-32601,'message':'Method not found'}
        sys.stdout.write(json.dumps(r,ensure_ascii=False)+'\n'); sys.stdout.flush()
