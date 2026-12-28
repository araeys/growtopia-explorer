"""Block Growtopia asli dari repo, disusun pake aturan sambungan World Planner (autotile.js). Cuma baca."""
import json,re,functools,numpy as np
from PIL import Image
import os
P=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../../public').replace(os.sep,'/')+'/'
DB={x['id']:x for x in json.load(open(P+'items_db.json',encoding='utf8'))}
NAMA={x['name']:x['id'] for x in DB.values()}
js=open(P+'autotile.js',encoding='utf8').read()
def _t(n): return [tuple(map(int,m)) for m in re.findall(r'\[(\d+), (\d+), (\d+), \d+\]',re.search(r'const '+n+r' = \[(.*?)\];',js,re.S).group(1))]
ST={n:_t(n) for n in('ST2','ST5','ST14')}; ED={2,8,16,64}
def _skor(m,r):
    s=0
    for b in(1,2,4,8,16,32,64,128):
        w=10 if b in ED else 1
        if r&b: s+=w if m&b else -2*w
        elif m&b: s-=w
    return s
@functools.lru_cache(None)
def ofs(st,m):
    if st in(2,5):
        b=max((r for r in ST['ST%d'%st] if r[0]),key=lambda r:_skor(m,r[0])); return (b[1],b[2]) if _skor(m,b[0])>0 else (4,1)
    if st in(3,14): return (1,0) if m&8 and m&16 else (0,0) if m&16 else (2,0) if m&8 else (3,0)
    if st==7: return (1,0) if m&2 and m&64 else (0,0) if m&2 else (2,0) if m&64 else (3,0)
    if st in(4,9): return (3,0) if m&64 else (1,0) if m&2 else (0,0) if m&8 else (2,0) if m&16 else (3,0)
    return (0,0)
@functools.lru_cache(None)
def lembar(n): return np.array(Image.open(P+'tilesheets/'+n).convert('RGBA'))
def ubin(i,m=0):
    x=DB[i]; a,b=ofs(x['spread_type'],m); S=lembar(x['texture']); X,Y=(x['tx']+a)*32,(x['ty']+b)*32
    t=S[Y:Y+32,X:X+32]
    if t.shape[:2]!=(32,32): t=np.zeros((32,32,4),np.uint8)
    return t
def topeng(G,x,y,pinggir=False):
    h,w=G.shape; v=G[y,x]; m=0
    for b,(dx,dy) in zip((1,2,4,8,16,32,64,128),((-1,-1),(0,-1),(1,-1),(-1,0),(1,0),(-1,1),(0,1),(1,1))):
        X,Y=x+dx,y+dy
        if 0<=X<w and 0<=Y<h: m|=b*(G[Y,X]==v)
        elif pinggir: m|=b
    return m
def susun(G,pinggir=False):
    """grid id item (0 kosong) -> gambar RGBA 32 px per block"""
    h,w=G.shape; O=np.zeros((h*32,w*32,4),np.uint8)
    for y in range(h):
        for x in range(w):
            if G[y,x]: O[y*32:y*32+32,x*32:x*32+32]=ubin(int(G[y,x]),topeng(G,x,y,pinggir))
    return O
def tumpuk(*L):
    O=L[0].astype(np.float32).copy()
    for A in L[1:]:
        a=A[...,3:]/255.; O[...,:3]=O[...,:3]*(1-a)+A[...,:3]*a; O[...,3:]=np.maximum(O[...,3:],A[...,3:])
    return O.astype(np.uint8)
