"""Search from the command line, for assistants that can run commands but have no MCP connection. server.py must be running.
python shamela.py search "ARABIC QUERY" [--subjects fiqh quran] [--schools maliki] [--until 600] [--books 123 456] [--library openiti] [--collection NAME] [--quran-only] [--limit 8]
python shamela.py books --author الغزالي --title المستصفى
python shamela.py occurrences "المصلحة المرسلة" "الاستصلاح" --books 1866 1734 [--offset 60]
python shamela.py tafsir 77 1 [--question "ARABIC QUESTION"] [--library openiti]
python shamela.py chain PASSAGE_ID
python shamela.py narrator --id NARRATOR_ID   or   --name ARABIC_NAME
python shamela.py context PASSAGE_ID
python shamela.py check quotes.json        [{"passage_id": 1, "quote": "..."}]   ("-" reads from standard input)"""
import argparse,json,sys
from mcp_server import suchen,buecher,tafsir,kette,person,vorkommen,umgebung,pruefen,G,SCH
for x in (sys.stdin,sys.stdout): x.reconfigure(encoding='utf-8')
p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); s=p.add_subparsers(dest='c',required=True)
a=s.add_parser('search'); a.add_argument('query'); a.add_argument('--subjects',nargs='*',choices=G); a.add_argument('--schools',nargs='*',choices=list(SCH)); a.add_argument('--until',type=int,choices=[300,600,900,1300],dest='author_died_until'); a.add_argument('--books',nargs='*',type=int,dest='book_ids'); a.add_argument('--library',choices=['shamela','openiti']); a.add_argument('--collection'); a.add_argument('--quran-only',action='store_true'); a.add_argument('--limit',type=int,default=8)
a=s.add_parser('books'); a.add_argument('--author'); a.add_argument('--title'); a=s.add_parser('occurrences'); a.add_argument('expressions',nargs='+'); a.add_argument('--books',nargs='+',type=int,required=True,dest='book_ids'); a.add_argument('--offset',type=int,default=0); a=s.add_parser('tafsir'); a.add_argument('surah',type=int); a.add_argument('ayah',type=int); a.add_argument('--question'); a.add_argument('--library',choices=['shamela','openiti']); a=s.add_parser('chain'); a.add_argument('passage_id',type=int); a=s.add_parser('narrator'); a.add_argument('--id',type=int,dest='narrator_id'); a.add_argument('--name'); a=s.add_parser('context'); a.add_argument('passage_id',type=int); a=s.add_parser('check'); a.add_argument('file'); v=vars(p.parse_args())
try:
    if v['c']=='check': v['quotes']=json.load(sys.stdin if v['file']=='-' else open(v['file'],encoding='utf-8'))
    print({'search':suchen,'books':buecher,'tafsir':tafsir,'chain':kette,'narrator':person,'occurrences':vorkommen,'context':umgebung,'check':pruefen}[v['c']](v))
except OSError as e: sys.exit(f'No connection to the search program ({e}). Start scripts/server.py first. Do not answer from memory instead.')
