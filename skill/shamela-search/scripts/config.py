"""Where things are. Everything can be changed with environment variables."""
import os
HERE=os.path.dirname(os.path.abspath(__file__)); DATA=os.path.abspath(os.path.expanduser(os.environ.get('SHAMELA_DATA','~/shamela-data')))
INDEX=os.path.join(DATA,'index'); MODEL='nvidia/Nemotron-3-Embed-1B-BF16'
idx=lambda n:os.path.join(INDEX,n)
FILES,FLAT1,FLAT2,HNSW,KEYWORDS=idx('files.json'),idx('vectors_1024.npy'),idx('vectors_2048.npy'),idx('hnsw_1024.usearch'),idx('keywords.db')
def text_file(n): return os.path.join(DATA,'text',n+'.parquet')
OWN=os.path.join(DATA,'books.json'); BOOKS=OWN if os.path.exists(OWN) else os.path.join(HERE,'books.json')      # the small selection brings its own list of books
def names(limit=None):
    if os.path.exists(OWN): return ['quran']+sorted(f[:-8] for f in os.listdir(os.path.join(DATA,'text')) if f.startswith('part-') and f.endswith('.parquet'))
    return ['quran']+[f'part-{i:05d}' for i in range(486 if limit is None else limit)]
HUB=os.environ.get('HF_HUB_CACHE') or os.path.join(os.path.expanduser(os.environ.get('HF_HOME','~/.cache/huggingface')),'hub')
def model_path():
    """Local copy of the embedding model, or None. If several versions are cached, the one that has weights."""
    if os.environ.get('EMBED_MODEL'): return os.environ['EMBED_MODEL']
    p=os.path.join(HUB,'models--'+MODEL.replace('/','--'),'snapshots'); L=[os.path.join(p,d) for d in (os.listdir(p) if os.path.isdir(p) else [])]; L=[d for d in L if any(f.endswith('.safetensors') for f in os.listdir(d))]
    return max(L,key=lambda d:len(os.listdir(d))) if L else None
