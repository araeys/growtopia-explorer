"""How Raey and Mia look: new outfits (real item ids), and accessories of our own (scarf, goggles, plaster, arm wraps, lashes, hair clip, lantern).
The FACES are Ray's 12 (plus kaget and puppy-eyes, which he asked for) and his talking mouths, nothing else: he does not want new expressions.
Everything is pixels on the character's own grid; lashes use half pixels, like the lashes on Ray's Evelyn. A part = (premultiplied pixels, px per game pixel, x, y)."""
import sys,functools,numpy as np
sys.path.insert(0,__file__.replace('\\','/').rsplit('/',1)[0]+'/../rig')
import chars,assets as A
from cast import C
import parts
C.update(Hangat='#ffdcbf',Cerah='#ffe9d2'); chars.IRIS.update(Raey='cokelat',Mia='biru')
parts.sleeve.__globals__['GUESS'].update({15742:('long','#d99a1e','#33302c'),15310:('short','#2a2733','#b08a3c')})
ORANG=dict(Raey=('Hangat',[16354,15310,15592,15328]),Mia=('Cerah',[15628,15742,14044,16250]))
def warna(h,a=255): return (int(h[1:3],16),int(h[3:5],16),int(h[5:7],16),a)
def gbr(rows,pal,x,y,k=1):
    """text -> part. k: pixels per game pixel (1 or 2)"""
    h,w=len(rows),max(map(len,rows)); a=np.zeros((h,w,4),np.float32)
    for j,r in enumerate(rows):
        for i,c in enumerate(r):
            if c not in ' .': a[j,i]=pal[c] if isinstance(pal[c],tuple) else warna(pal[c])
    a[...,:3]*=a[...,3:]/255; n=8//k; return a.repeat(n,0).repeat(n,1),8,x,y
class Kanvas:
    """a small drawing board over the head, half a game pixel fine"""
    X,Y,W_,H_=-4,-10,42,34
    def __init__(o): o.a=np.zeros((o.H_*2,o.W_*2,4),np.float32); o.isi=False
    def k(o,x,y,w,h,col,al=1.):
        c=np.float32(warna(col) if isinstance(col,str) else col); j,i=round((y-o.Y)*2),round((x-o.X)*2); r=o.a[max(0,j):j+round(h*2),max(0,i):i+round(w*2)]; q=al*c[3]/255; r*=1-q; r[...,:3]+=c[:3]*q; r[...,3]+=255*q; o.isi=True
    def part(o): return o.a.repeat(4,0).repeat(4,1),8,o.X,o.Y
def cat(p,L,masuk=True):
    """paint boxes (x,y,w,h,colour) on a copy of a part, only where it already has pixels"""
    a,s,ox,oy=p; a=a.copy(); n=int(s)
    for x,y,w,h,c in L:
        r=a[max(0,round((y-oy)*n)):max(0,round((y+h-oy)*n)),max(0,round((x-ox)*n)):max(0,round((x+w-ox)*n))]; m=r[...,3]>250 if masuk else np.ones(r.shape[:2],bool); r[m]=np.float32(warna(c))
    return a,s,ox,oy
# ---- colours -------------------------------------------------------------------------------------------------------------------------------------------------------------------
GARIS={'Mia':'#4b2741'}
SY=dict(a='#f0545a',b='#cf2733',c='#9e1626',d='#6b0d1c')                                              # the scarf, light to dark
# ---- things they wear -----------------------------------------------------------------------------------------------------------------------------------------------------------------
def pakai(D,nm):
    """our own accessories on the rig's parts"""
    if nm=='Raey':
        h=D['rambut']; a,s,ox,oy=h; a=a.copy(); n=int(s)                                                   # hair never hides half an eye: that is what made him look cross-eyed
        for x,y,w,hh in((12,4,7,4),(20,4,8,4)): a[int((y-oy)*n):int((y+hh-oy)*n),int((x-ox)*n):int((x+w-ox)*n)]=0
        D['rambut']=(a,s,ox,oy)
        D['aksesoris']=gbr(['...bbbbaaabbbbb....','.bbbaaabbbbaaaabb..','bbaabbbccbbbbbaabb.','cbbbcccbbbcccbbbbc.','.dcccbbbbbbbccccd..','...ddccccccccdd....'],SY,7,14.5)
        D['topi']=gbr(['....kk.........kk.....','kkkkggkkkkkkkkkggkkkkk','kkkgyygggkkkgggyygkkkk','..gyWoooogkgoWooooog..','..gyooooogkgooooooog..','..ggooooggkggoooorgg..','...gggggg...ggggggg...'],dict(k='#2b2430',g='#8b6a35',y='#e0b45c',o='#e8862a',W='#ffe6a6',r='#a8481c'),4.5,-4)
        pb,pg='#e9e2d6','#b9ab9c'                                                                        # wraps round both forearms, dark half gloves
        for sd,x in(('kiri',7),('kanan',22)):
            D[f'tangan-{sd}-bawah']=cat(D[f'tangan-{sd}-bawah'],[(x-1,22,5,1,pb),(x-1,23,5,1,pg),(x-3,24,8,1,'#2d2a36'),(x-3,25,8,1,'#23202b')]+[(x+1,22,1,1,pg),(x+1,23,1,1,pb)]); D[f'tangan-{sd}-atas']=cat(D[f'tangan-{sd}-atas'],[(x-1,22,5,1,pb)])
        D['ekor']=[ekor((SY['b'],SY['c'],SY['a']),23,5,1),ekor((SY['c'],SY['d'],SY['b']),19,4,2)]
        D['kepala']=cat(D['kepala'],[(12,9.5,4,2,'#e8b98c'),(13.5,9.5,1,2,'#fff1dc')])                       # plaster on the cheek
    else:
        D['topi']=gbr(['.y...y.','yYyyyYy','.yYWYy.','..yYy..','.yy.yy.'],dict(y='#ffc531',Y='#ffe27a',W='#fffbe6'),8,-3)           # star clip
        D['aksesoris']=gbr(['..kkkkkkkkk...','.....kck.....','.....cWc.....','......c......'],dict(k='#2c2431',c='#38d3e8',W='#e2fdff'),10.5,14.5)  # choker with a small crystal
    return D
def ekor(col,n,w,seed):
    """one tail of the scarf as a strip hanging down: n long, w wide, ragged end"""
    r=np.random.default_rng(seed); a=np.zeros((n,w+1,4),np.float32); b,c,t=map(warna,col)
    for y in range(n):
        q=w if y<n*.55 else max(2,w-int((y-n*.55)/(n*.45)*2.3))
        for x in range(q): a[y,x+(1 if y>n*.7 else 0)]=t if x==0 else c if x==q-1 or (y%7==5 and x<q-1) else b
    a[-1,1::2]=0; a[-2,2::3]=0
    return a.repeat(8,0).repeat(8,1),n,w
LENTERA=gbr(['..kkk..','.k...k.','.gkkkg.','gggGggg','kywwyok','kywwWyk','koWwwyk','kyowwok','gggGggg','.gkkkg.'],dict(k='#2a2028',g='#8a6428',G='#e3b258',w='#fff3c4',W='#ffffff',y='#ffc748',o='#f7932a'),-3.5,0)
# ---- on top of Ray's own faces: only things worn or scratched, never a brow, an eye or a mouth ------------------------------------------------------------------------------------------------
MATA_=((12.,18.,14.8),(20.,27.,23.6))                                                              # the two holes for the eyes in the head (x from, to, middle); y 3 .. 8
@functools.lru_cache(600)
def kelopak(nm,kl,ks,kr,rs):
    """Ray's lid cut in two, a piece for every eye, each turned round its own middle. kl, kr: how far shut (0..100), ks, rs: how far turned (hundredths of a radian; + = outer end down = sad, - = inner end down = sharp).
    -> (lid part, how much of the eye white is left, lash part)"""
    import cv2
    n=16; X,Y=8.,-2.; W_,H_=20,12; L=np.zeros((H_*n,W_*n,4),np.float32); M=np.zeros((H_*n,W_*n),np.uint8); U=np.zeros((H_*n,W_*n,4),np.float32); D=chars_D(nm); q=D['kelopak'][0]; c=q[q.shape[0]//2,q.shape[1]//2,:3]; c=np.float32((*c,255)); P=lambda Q: np.round((np.float32(Q)-(X,Y))*n*16).astype(np.int32)
    for (x0,x1,xm),k,s,sd in((MATA_[0],kl,ks,-1),(MATA_[1],kr,rs,1)):
        m=np.tan(s/100)*sd; y=3+5.05*k/100+abs(m)*3.6*(k/100)**5; e0,e1=(9.5,19.) if sd<0 else (19.,27.); f=lambda x,d=0.: (x,y+m*(x-xm)+d)
        cv2.fillConvexPoly(L,P([(e0,Y),(e1,Y),f(e1),f(e0)]),c.tolist(),cv2.LINE_AA,4); cv2.fillConvexPoly(M,P([(e0,Y),(e1+1,Y),f(e1+1,-.35),f(e0,-.35)]),255,cv2.LINE_8,4)
        if nm=='Mia':                                                                               # only the lashes at the outer corner, no line along the lid
            h=np.float32(warna(GARIS['Mia'])).tolist(); a,b=(x0-.2,x1-.4) if sd<0 else (x0+.6,x1+.2); o=a if sd<0 else b
            for dx,dy,w in((0.,-1.1,.8),(.75,-1.55,.55)): u=o+sd*dx; cv2.fillConvexPoly(U,P([f(u-w/2,dy),f(u+w/2,dy),f(u+w/2,-.1 if dx==0 else dy+.55),f(u-w/2,-.1 if dx==0 else dy+.55)]),h,cv2.LINE_AA,4)
    L[...,:3]*=(L[...,3:]>0); return (L,n,X,Y),M,((U,n,X,Y) if nm=='Mia' else None)
def chars_D(nm):
    from tokoh import D_
    return D_(nm)
def potong_mata(mata,M):
    """no eye white behind the lid, or a light line shows at the edge of the head"""
    a,s,ox,oy=mata; a=a.copy(); n=16; h,w=a.shape[:2]; yy=np.clip((((np.arange(h)+.5)/s+oy+2.)*n).astype(int),0,M.shape[0]-1); xx=np.clip((((np.arange(w)+.5)/s+ox-8.)*n).astype(int),0,M.shape[1]-1); a[M[yy][:,xx]>0]=0; return a,s,ox,oy
@functools.lru_cache(400)
def tempelan(nm,lid,luka,darah=0):
    """lid: lower edge of the lid (half px), the lashes sit on it (None: no lashes here); luka: the scratches after the fall; darah 0..3: the blood on Mia's cheek, part of her face from the moment it lands"""
    K=Kanvas()
    if nm=='Mia' and lid is not None:
        g=GARIS['Mia']; y=lid*.5
        for x0,x1,s in((12,17.5,-1),(21.5,27,1)): e_=x0-.5 if s<0 else x1-.5; K.k(e_,y-1,1,1,g); K.k(e_-.5 if s<0 else e_+1,y-1.5,.5,1,g); K.k(x0+1 if s<0 else x1-1.5,y-1,.5,.5,g)
    if luka: K.k(22,9.5,3,.5,'#b3323c'); K.k(23,10.5,2.5,.5,'#b3323c'); K.k(13,12.5,2,.5,'#9b6f5a',.8)
    if darah and nm=='Mia':
        r,d,t='#b81828','#8a1020','#e0505e'; K.k(22,9,2,1,r); K.k(22.5,8.5,1,.5,r); K.k(22,9,.5,.5,t); K.k(24.5,9.5,.5,.5,r); K.k(21,10,.5,.5,r)
        if darah>1: K.k(22,10,1,1,r); K.k(22.5,10,.5,1,d)
        if darah>2: K.k(22,11,1,1,r); K.k(22.5,11,.5,1,d); K.k(22,12,.5,.5,d)
    return K.part() if K.isi else None
@functools.lru_cache(64)
def lengan_luka(nm,q,hd,sd='kanan'):
    """the arm that holds on, q = 0..12: blood finds its way down to the fingers. The far arm is drawn from x 21 on, the near one from x 6"""
    from tokoh import D_
    D=D_(nm); r,d,t='#c8202c','#8d1220','#ee5560'; n=q/12*8; o=15 if sd=='kanan' else 0; g=lambda L: [(x+o,y,w,h,c) for x,y,w,h,c in L]
    a=cat(D[f'tangan-{sd}-atas'],g([(6,19,2,1,d),(7,20,2,1,r),(6,20,1,1,d),(7,21,1,2,r),(6,22,2,1,r)]) if q>0 else [])
    L=[(6,22,2,1,r),(8,22,1,1,d)]+[(x,y,1,1,c) for i,(x,y,c) in enumerate(((7,23,r),(6,23,d),(7,24,r),(8,24,r),(7,25,t),(6,25,r),(8,25,d),(7,26,r),(6,26,d),(8,26,r),(7,27,r))) if i<n*1.4]
    b=cat(D[f'tangan-{sd}-bawah'],g(L) if q>0 else []); f=lambda p: (p[0].repeat(2,0).repeat(2,1),p[1]*2,*p[2:]) if hd else p; return f(a),f(b)
