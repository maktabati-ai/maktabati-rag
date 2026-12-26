"""Only for the web page: a language model (OpenAI-compatible interface, e.g. llama.cpp) turns the question into Arabic search queries. It does NOT answer it."""
import json,os,threading,urllib.request
from gruppen import G
URL=os.environ.get('LLM_URL','http://127.0.0.1:8090/v1'); MODELL=os.environ.get('LLM_MODEL','local')
ANWEISUNG="""You prepare searches in a library of 8,587 classical and modern Arabic Islamic books. You do NOT answer the question, give no ruling and quote nothing from memory.
Return JSON:
- "meaning": one short sentence in the language of the question saying what is being asked.
- "arabic": the question translated into precise classical Arabic, faithful to the question, same level of detail. If it is already Arabic, repeat it.
- "queries": 2 to 3 short Arabic search queries in the wording such books use. Keep them neutral: name the matter, never an outcome (write "حكم أكل الصائم ناسيا", not "أكل الصائم ناسيا لا يفطر"). Do not add facts, names or verdicts that the question does not contain.
- "parts": if the question asks several things at once, or raises an objection against something, split it into 2 to 4 independent sub-questions (who, which arguments, how the objection is answered, ...). Otherwise empty. A simple question is not split. Each part has:
  "question": the sub-question in the language of the user, understandable on its own;
  "arabic": the same sub-question as a short, precise Arabic search phrase using the technical terms of the books (for "who supports X": "القائلون بحجية ..."). Choose common, correct Arabic words; if the user alludes to a well-known verse or hadith, include its Arabic key words so that it can be found (for "everything is explained in His Book": "تبيانا لكل شيء"). If an objection rests on a verse, one part asks how the exegetes explain that verse;
  "groups": 1 to 2 subject groups for this part.
- "groups": the 1 to 3 subject groups where the answer most likely stands, most likely first:
  quran (tafsir, Quran sciences, recitation), hadith (hadith collections, commentaries, hadith sciences), fiqh (law, all schools, fatwas, usul al-fiqh), aqida (creed, sects), adab (piety, manners, dhikr), history (biographies, sira, history, places), language (Arabic grammar, lexicons, literature, poetry), general (collected works, indexes, other).
- "schools": law schools explicitly named in the question, from hanafi, maliki, shafii, hanbali; otherwise empty.
- "authors": only if the question asks what a certain scholar himself said or wrote: his usual Arabic name as on a book cover, long enough to be unambiguous ("أبو حامد الغزالي", "ابن تيمية"). Otherwise empty. Not for the founders of the schools when the school is meant, not for the Prophet or the companions.
- "verses": only if the question is about the meaning, wording or explanation of a Quran verse or of a word in the Quran (including names of suras used as a word): surah number, ayah number and 1 to 6 consecutive Arabic words of that verse in normal spelling, containing the word asked about. At most 2 verses. Otherwise empty. The program checks them against the Quran text.
- "broad": true if the question is so general that it covers several separate topics (for example "how do I fast?"), else false.
- "topics": if broad, 3 to 6 narrower questions in the language of the question that the user could mean; otherwise empty."""
t=lambda **k:dict(type='string',**k); l=lambda i,a,b:{'type':'array','items':i,'minItems':a,'maxItems':b}
SCHEMA={'type':'object','properties':{'meaning':t(),'arabic':t(),'queries':l(t(),2,3),'parts':l({'type':'object','properties':{'question':t(),'arabic':t(),'groups':l(t(enum=list(G)),1,2)},'required':['question','arabic','groups'],'additionalProperties':False},0,4),'groups':l(t(enum=list(G)),1,3),'schools':l(t(enum=['hanafi','maliki','shafii','hanbali']),0,4),'authors':l(t(),0,2),'verses':l({'type':'object','properties':{'surah':{'type':'integer'},'ayah':{'type':'integer'},'words':t()},'required':['surah','ayah','words'],'additionalProperties':False},0,2),'broad':{'type':'boolean'},'topics':l(t(),0,6)},'required':['meaning','arabic','queries','parts','groups','schools','authors','verses','broad','topics'],'additionalProperties':False}
def da():
    """Is a language model running? Without one the page searches directly."""
    if URL.lower() in ('','none'): return False
    try:
        with urllib.request.urlopen(urllib.request.Request(URL+'/models',headers={'Authorization':'Bearer '+os.environ['LLM_KEY']} if os.environ.get('LLM_KEY') else {}),timeout=1.5): return True
    except Exception: return False
KNOWN=[None,threading.Lock()]
def da_schnell():
    """The last known answer at once, a new check runs in the background: on Windows an unused address answers only after 1.5 seconds, and the page would stay empty so long."""
    def neu():
        if KNOWN[1].acquire(blocking=False):
            try: KNOWN[0]=da()
            finally: KNOWN[1].release()
    if KNOWN[0]: KNOWN[0]=da()                             # a running model answers in no time
    elif KNOWN[0] is None: neu()
    else: threading.Thread(target=neu,daemon=True).start()
    return bool(KNOWN[0])
def verstehe(frage,frist=60):
    d={'model':MODELL,'temperature':0,'max_tokens':3000,'messages':[{'role':'system','content':ANWEISUNG},{'role':'user','content':frage}],'response_format':{'type':'json_schema','json_schema':{'name':'search','strict':True,'schema':SCHEMA}}}; k={'Content-Type':'application/json'}
    if os.environ.get('LLM_KEY'): k['Authorization']='Bearer '+os.environ['LLM_KEY']
    with urllib.request.urlopen(urllib.request.Request(URL+'/chat/completions',json.dumps(d).encode(),k),timeout=frist) as r: a=json.load(r)['choices'][0]['message']['content']
    a=json.loads(a); a['groups']=[g for g in dict.fromkeys(a['groups']) if g in G]; a['topics']=a['topics'] if a['broad'] else []; a['parts']=[p for p in a['parts'] if p['arabic'].strip()] if len(a['parts'])>1 and not a['broad'] else []; return a
