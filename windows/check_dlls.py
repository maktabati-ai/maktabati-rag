"""Stops the build if a runtime library of Visual C++ is needed somewhere but is not next to python.exe. Without it the search does not start on a fresh Windows.
    python3 check_dlls.py <python folder>"""
import os,re,struct,sys
def imports(f):
    b=open(f,'rb').read(); pe=struct.unpack_from('<I',b,60)[0]; n,size=struct.unpack_from('<H',b,pe+6)[0],struct.unpack_from('<H',b,pe+20)[0]; o=pe+24; d=o+(112 if struct.unpack_from('<H',b,o)[0]==0x20b else 96); S=[struct.unpack_from('<4I',b,o+size+40*i+8) for i in range(n)]
    at=lambda r:next((r-va+raw for v,va,rs,raw in S if va<=r<va+max(v,rs)),None)
    for entry,step,name in ((1,20,12),(13,32,4)):                # imports and delayed imports
        r=struct.unpack_from('<I',b,d+8*entry)[0]; p=at(r) if r else None
        while p and (x:=struct.unpack_from('<I',b,p+name)[0]): q=at(x); yield b[q:b.index(b'\0',q)].decode().lower(); p+=step
P=sys.argv[1]; top={x.lower() for x in os.listdir(P)}; missing={}
for r,_,F in os.walk(P):
    for f in F:
        if f.lower().endswith(('.dll','.pyd')):
            for i in imports(os.path.join(r,f)):
                if re.fullmatch(r'(msvcp|vcruntime|vcomp|concrt)\d+\w*\.dll',i) and i not in top and not (i=='vcomp140.dll' and 'sklearn' in r): missing.setdefault(i,f)      # scikit-learn loads its own copy of vcomp140
if missing: sys.exit('Missing next to python.exe: '+', '.join(f'{k} (needed by {v})' for k,v in missing.items()))
print('runtime libraries: complete')
