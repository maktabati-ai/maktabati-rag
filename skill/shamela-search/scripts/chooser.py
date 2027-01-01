"""A page in the browser to choose the books before the download. Only Python itself is needed. Reachable only from this computer."""
import json,os,secrets,threading,webbrowser
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from gruppen import VON,NAMEN; from words import say,bold,fit
HERE=os.path.dirname(os.path.abspath(__file__))
SIZE={'shamela':[42,54],'openiti':[29,37]}      # GB for a complete library with its ready-made index: download, space on the disk
def choose(free,chosen=None,browser=True,back=False,model=False,program=8.2,demo=False,have=()):
    """Returns {'demo':True} or for each library 'all', a list of book ids or None. chosen: the same form, ticked at the beginning (None: nothing)."""
    import package; B={lib:package.books(lib) for lib in SIZE}; ids={lib:{b['book_id'] for b in B[lib]} for lib in B}; chosen=chosen or {}
    data=json.dumps({'back':back,'model':model,'prog':program,'have':list(have),'demo':demo,'free':round(free,1),'cats':NAMEN,'libs':{lib:{'chosen':chosen.get(lib),'all':SIZE[lib],'files':[[f['start'],f['start']+f['zeilen'],f['bytes']] for f in package.files(lib)],
        'books':[[b['book_id'],b['title'],b['author'] or '',b['death_year'],b['category_id'],VON.get(b['category_id'],'general'),b['start'],b['ende'],((b.get('title_lat') or '')+' '+(b.get('author_lat') or '')).strip(),b.get('category_source')=='modell'] for b in L]} for lib,L in B.items()}},ensure_ascii=False,separators=(',',':')).encode()
    page=open(os.path.join(HERE,'chooser.html'),'rb').read(); key=secrets.token_urlsafe(12); result={}
    class H(BaseHTTPRequestHandler):
        def log_message(s,*_): pass
        def out(s,b,kind='application/json',code=200):
            s.send_response(code); s.send_header('Content-Type',kind+'; charset=utf-8'); s.send_header('Content-Length',str(len(b))); s.send_header('Cache-Control','no-store'); s.send_header('Referrer-Policy','no-referrer'); s.end_headers(); s.wfile.write(b)
        def ok(s): return s.headers.get('Host') in (f'127.0.0.1:{srv.server_port}',f'localhost:{srv.server_port}') and s.path.startswith('/'+key+'/')
        def do_GET(s):
            if not s.ok(): return s.out(b'{}',code=404)
            s.out(data) if s.path.endswith('/data') else s.out(page,'text/html')
        def do_POST(s):
            n=int(s.headers.get('Content-Length') or 0)
            if not s.ok() or n>1000000: return s.out(b'{}',code=404)
            try:
                d=json.loads(s.rfile.read(n)); r={'demo':True}
                if d.get('back') and back: r={'back':True}
                elif not d.get('demo'):
                    r={lib:sorted({int(x) for x in d.get(lib) or []}&ids[lib]) or None for lib in ids}; r={lib:'all' if x and len(x)==len(ids[lib]) else x for lib,x in r.items()}
                    if not any(r.values()): raise ValueError
            except Exception: return s.out(b'{}',code=400)
            result.update(r); s.out(b'{"ok":true}'); threading.Thread(target=srv.shutdown,daemon=True).start()
    srv=ThreadingHTTPServer(('127.0.0.1',0),H); srv.daemon_threads=True; url=f'http://127.0.0.1:{srv.server_port}/{key}/'
    print(f"\n  {fit(say('Choose your books in the browser. If no page opens, open this address yourself:'))}\n\n    {bold(url)}\n\n  {fit(say('Nothing is downloaded before you press the button there. Stop with Ctrl+C.'))}",flush=True)
    if browser: threading.Thread(target=webbrowser.open,args=(url,),daemon=True).start()
    try: srv.serve_forever()
    finally: srv.server_close()
    return result
