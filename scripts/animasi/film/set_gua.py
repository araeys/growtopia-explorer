"""The set, built the World Planner way: every picture here is a grid of real Growtopia block ids (blok.susun joins them like the game does). The grids are then stood up, laid down and set behind each other.
x: the way they run. y: up is negative, floor 0. z: away from the side camera. 1 unit = 1 game pixel, a block = 32."""
import functools,numpy as np
from ruang import *
import blok as B
from PIL import Image
AS=os.environ.get('GT_ASET',os.path.abspath(HERE+'/../../../data/animasi/aset')).replace('\\','/').rstrip('/')+'/'
DIRT,CAST,GLA,INF,INFB,VEIN,ORE,CAVE=14856,8264,7622,9380,9382,9384,9386,15024
MOSS,COB,KOLOM,PATUNG,RANTAI,TETES,DURI,JEM=12524,12522,14784,12788,8276,15634,11606,16368; BALOK=622
N=32; BX0,BY0,BZ=213.,2.,-12.                                                                      # the steel beam: where its free end is
def gam(a,terang=1.,emi=True,warna=(1,1,1),nyala=0.):
    """RGBA picture -> texture. Cyan veins shine by themselves"""
    a=np.asarray(a).astype(np.float32); c=a[...,:3]*np.float32(warna)*terang; r,g,b=a[...,0],a[...,1],a[...,2]; e=np.zeros_like(c)
    if emi: m=((b>150)&(b-r>90)&(g>75))[...,None]; e=a[...,:3]*m*1.05
    if nyala: e=np.maximum(e,a[...,:3]*nyala)
    return Gambar(c,a[...,3]/255,e)
def acak(s): return np.random.default_rng(s)
def pulau(h,w,seed,n,r=(1,3)):
    """irregular islands in a grid"""
    q=acak(seed); m=np.zeros((h,w),bool); yy,xx=np.mgrid[:h,:w]
    for _ in range(n): cy,cx=q.uniform(0,h),q.uniform(0,w); a,b=q.uniform(*r)*.75,q.uniform(*r)*1.3; m|=((yy+.5-cy)/a)**2+((xx+.5-cx)/b)**2<1
    return m
@functools.lru_cache(None)
def isi(i,w,h):
    """the middle of a block, laid out w x h (for tops and sides)"""
    return np.tile(B.ubin(i,255),(h,w,1))
@functools.lru_cache(None)
def item(i,w=1,h=1,balik=False): a=B.susun(np.full((h,w),i)); return gam(a[:,::-1] if balik else a)
@functools.lru_cache(None)
def item_nyala(i,k,w=1,h=1): return gam(B.susun(np.full((h,w),i)),.62 if k<.5 else 1.,nyala=k)
class Set:
    def __init__(o): o.Q=[]; o.L=[]; o.api=[]; o.G2=[]
    def q(o,g,O,U,V,tag='',**k): c=np.array(O,float); o.Q.append((g,c,np.array(U,float),np.array(V,float),tag,k))
    def tegak(o,g,x,y,z,tag='',s=1.,**k):
        """picture standing, facing the side camera; y = its bottom"""
        o.q(g,(x,y-g.h*s,z),(g.w*s,0,0),(0,g.h*s,0),tag,**k)
    def dinding(o,G,x,y,z,tag='',**k): o.G2.append((G,x,y,z)); o.tegak(gam(B.susun(G,True),**k),x,y,z,tag)
    def massa(o,G,x,y,z0,z1,tag='',**k):
        """a grid pushed back from z0 to z1: front picture, and tops / sides made of the same block. y = its bottom"""
        h,w=G.shape; o.G2.append((G,x,y,z0)); o.tegak(gam(B.susun(G),**k),x,y,z0,tag); d=int(round((z1-z0)/N)) or 1; Y=lambda j: y-(h-j)*N; dz=z1-z0
        for j in range(h):                                                                  # tops and undersides, joined along x
            for atas in(True,False):
                i=0
                while i<w:
                    v=G[j,i]; e=v and (j==0 or not G[j-1,i] if atas else j==h-1 or not G[j+1,i])
                    if not e: i+=1; continue
                    a=i
                    while i<w and G[j,i]==v and (j==0 or not G[j-1,i] if atas else j==h-1 or not G[j+1,i]): i+=1
                    t=_petak(int(v),i-a,dz,**k); yy=Y(j) if atas else Y(j+1); o.q(t,(x+a*N,yy,z1),((i-a)*N,0,0),(0,0,-dz),tag,N=(0,-1 if atas else 1,0),two=False)
        for i in range(w):
            for kiri in(True,False):
                j=0
                while j<h:
                    v=G[j,i]; f=lambda j: G[j,i]==v and v and (i==0 or not G[j,i-1] if kiri else i==w-1 or not G[j,i+1])
                    if not f(j): j+=1; continue
                    a=j
                    while j<h and f(j): j+=1
                    t=_petak(int(v),dz,j-a,True,**k); xx=x+i*N if kiri else x+(i+1)*N; o.q(t,(xx,Y(a),z1 if kiri else z0),(0,0,-dz if kiri else dz),(0,(j-a)*N,0),tag,N=(-1 if kiri else 1,0,0),two=False)
    def lampu(o,x,y,z,col,R,flik=0.,tag=''): o.L.append((x,y,z,col,R,flik,tag))
    def obor(o,x,y,z,k=1.,R=215.):
        """a wall torch with Ray's own fire on it"""
        o.tegak(item(11602),x-16,y,z); o.api.append((x-1,y-20,z-2)); o.lampu(x,y-34,z-26,(4.6*k,2.25*k,.70*k),R,1.)
    def kristal(o,i,x,y,z,k=1.,R=70.):
        o.tegak(item_nyala(i,.12),x-16,y,z); c={3580:(1.3,.45,1.7),3582:(1.5,.8,.2),3584:(.15,1.35,1.25),12352:(.5,.25,1.6)}[i]; o.lampu(x,y-20,z-30,tuple(k*v for v in c),R,0.)
@functools.lru_cache(None)
def _petak(v,w,dz,sisi=False,**k):
    """top (w blocks x dz units) or side (w units deep x dz blocks high)"""
    if sisi: a=isi(v,int(w)//N+1,dz)[:,:int(w)]
    else: a=isi(v,w,int(dz)//N+1)[:int(dz)]
    return gam(a,**k)
AWAL,UJUNG,JURANG,SEBERANG=-1216,0,128,304                                                 # corridor from .. to, where the bridge is broken off, where the far side begins
@functools.lru_cache(None)
def bangun():
    s=Set(); nb=(UJUNG-AWAL)//N; r=acak(4)
    # ---- the corridor: floor, seen from above it is a worn cobble path through the dungeon dirt
    G=np.full((6,nb),DIRT); m=np.zeros((6,nb),bool); m[2:4]=1; m[1]=r.random(nb)<.42; m[4]=r.random(nb)<.34; m[2]&=r.random(nb)<.93; G[m]=MOSS; f=gam(B.susun(G,True),.92); s.q(f,(AWAL,0,80),(nb*N,0,0),(0,0,-192),'lantai',N=(0,-1,0),two=False); s.G2.append((G,AWAL,0,'lantai'))
    # back wall with windows into the next cave
    h=8; G=np.full((h,nb),GLA); p=pulau(h,nb,11,26,(1,2.2)); G[p]=INF; p2=pulau(h,nb,23,15,(.9,1.7)); G[p2]=VEIN; p3=pulau(h,nb,31,8,(.6,1.)); G[p3]=ORE
    s.jendela=[]
    for i in range(4,nb-3,9): G[3:7,i:i+3]=0; G[2,i+1]=0; s.jendela.append(AWAL+(i+1.5)*N)
    s.dinding(G,AWAL,0,80,'dinding'); G[:]=np.where(G>0,G,0)
    for i in range(4,nb-3,9):                                                                # the depth of the window: its sides are 20 deep
        t=_petak(GLA,20,4,True); s.q(t,(AWAL+i*N,-160,100),(0,0,-20),(0,128,0),'dinding',N=(1,0,0),two=False); s.q(t,(AWAL+(i+3)*N,-160,80),(0,0,20),(0,128,0),'dinding',N=(-1,0,0),two=False); t=_petak(DIRT,3,20); s.q(t,(AWAL+i*N,-32,100),(96,0,0),(0,0,-20),'dinding',N=(0,-1,0),two=False)
    G=np.full((8,nb+6),CAVE); G[pulau(8,nb+6,5,18,(1,2))]=CAST; s.dinding(G,AWAL-96,0,190,'jauh')
    for k,x in enumerate(s.jendela): s.kristal((3584,3580,12352,3584)[k%4],x+(-20,16)[k%2],-32,150,1.5,120.); s.tegak(item(3942,2,1),x-10,-28,160)
    # ceiling, hanging rock in front of it
    G=np.full((6,nb),DIRT); G[pulau(6,nb,41,14,(1,2))]=CAST; s.q(gam(B.susun(G,True)),(AWAL,-224,80),(nb*N,0,0),(0,0,-192),'langit2',N=(0,1,0),two=False)
    for z,sd,lo in((48,6,1),(-70,9,1)):
        G=np.zeros((2,nb),int); G[0]=DIRT; q=acak(sd); i=0
        while i<nb: w=int(q.integers(2,5)); G[1,i:i+w]=DIRT if q.random()<.45 else 0; i+=w+int(q.integers(1,3))
        G[0,q.random(nb)<.16]=0; s.massa(G,AWAL,-224+64,z,z+30,'atap' if z>0 else 'depan_atap')
        for i in range(nb):
            if G[1,i] and q.random()<.6: s.tegak(item((TETES,TETES,DURI)[int(q.integers(0,3))]) if True else None,AWAL+i*N,-160+32,z+6,'atap' if z>0 else 'depan_atap')
    # columns with cyan veins, statues between them
    for k,x in enumerate(range(AWAL+48,UJUNG-40,144)):
        i=KOLOM if k%3!=1 else PATUNG; G=np.zeros((6,1),int); G[:]=i; s.tegak(gam(B.susun(G)),x,0,56,'kolom')
        s.massa(np.array([[DIRT]]),x,16-0,52,79,'kolom')
        if i==KOLOM: s.lampu(x+16,-90,34,(.10,.62,1.0),105.,0.)
    for x in s.jendela: s.obor(x-74,-74,76); s.obor(x+74,-74,76)
    # things on the floor along the wall
    q=acak(77)
    for k,x in enumerate(range(AWAL+110,UJUNG-60,72)):
        c=q.random(); z=float(q.uniform(56,70)); X=x+float(q.uniform(-14,14))
        if c<.22: s.massa(np.array([[DIRT,DIRT]]),X-32,0,z-8,79,'kecil'); s.tegak(item(14000,balik=bool(k%2)),X-16,-32,z)
        elif c<.42: s.kristal(3580 if k%2 else 3584,X,0,z,1.1)
        elif c<.56: s.tegak(item(4446),X-16,0,z)
        elif c<.70: s.tegak(item(3942,3,1),X-48,2,z)
        elif c<.82: s.massa(np.array([[0,DIRT,0],[DIRT,DIRT,DIRT]]),X-48,0,z,79,'kecil')
        elif c<.90: s.tegak(item(14736),X-16,0,z)
    for k,x in enumerate(range(AWAL+70,UJUNG-40,190)):                                         # chains from the ceiling
        G=np.zeros((int(q.integers(2,5)),1),int); G[:]=RANTAI; s.tegak(gam(B.susun(G)),x,-224+G.shape[0]*32,float(q.uniform(20,44)),'rantai')
    # near side: only what passes close to the lens
    for k,x in enumerate(range(AWAL+120,UJUNG-60,352)): G=np.full((7,1),KOLOM if k%2 else PATUNG); s.tegak(gam(B.susun(G),.75),x,0,-86,'depan'); s.massa(np.array([[DIRT]]),x,22,-92,-70,'depan',terang=.8)
    for k,x in enumerate(range(AWAL+330,UJUNG-60,290)): G=np.full((3+k%2,1),RANTAI); s.tegak(gam(B.susun(G),.8),x,-224+G.shape[0]*32,-74,'depan')
    G=np.full((8,nb),GLA); G[pulau(8,nb,61,24,(1,2.2))]=INF; G[pulau(8,nb,67,12,(.8,1.6))]=VEIN; s.dinding(G,AWAL,0,-112,'dekat')                             # the wall behind the side camera, only for shots inside
    for k,x in enumerate(range(AWAL+120,UJUNG-40,288)): s.lampu(x,-108,-92,(1.5,.78,.28),120.,1.,'dekat'); s.api.append((x-1,-94,-108,'dekat')); s.tegak(item(11602),x-16,-74,-109,'dekat')
    # ---- the way out: a cliff with a hole in it (seen from the bridge) and the big cave
    G=np.full((22,16),GLA); G[pulau(22,16,81,16,(1,2.4))]=INF; G[pulau(22,16,83,9,(.8,1.6))]=VEIN; G[pulau(22,16,87,5,(.6,1.))]=ORE; G[6:12,5:11]=0; G[5,6:10]=0
    s.q(gam(B.susun(G,True)),(UJUNG,-384,256),(0,0,-512),(0,704,0),'tebing',N=(1,0,0),two=False); s.G2.append((G,'tebing',0,0))
    for z in(-86,62): s.q(gam(B.susun(np.full((6,1),KOLOM))),(UJUNG+6,-192,z+28),(0,0,-32),(0,192,0),'tebing' if z>0 else 'tebing_dekat',N=(1,0,0),two=False); s.lampu(UJUNG+30,-90,z+12,(.10,.62,1.),110.,0.)
    # bridge: near stump and far stump, arches on both sides, cobble on top
    def jembatan(x,w,tag,rusak):
        G=np.full((1,w),JEM); a=B.susun(G); g=gam(_gigit(a,rusak),1.05); top=np.tile(B.ubin(JEM,24)[2:9],(1,w,1)); t=np.tile(B.ubin(COB,255),(2,w,1)); t=gam(_gigit(t,rusak,7),1.,warna=(1.,.92,.80))
        for z in(-32,30): s.tegak(g,x,30,z,tag)
        s.q(t,(x,-2,32),(w*N,0,0),(0,0,-64),tag,N=(0,-1,0),two=False)
    s.jembatan=jembatan; s.batu=[]
    jembatan(UJUNG,4,'jembatan',(0,1)); jembatan(SEBERANG-64,2,'jembatan2',(1,0))
    s.massa(np.full((9,1),COB),UJUNG+6,28+9*32,-14,14,'tiang',terang=.8)
    a=np.tile(B.ubin(BALOK,0)[:9],(1,2,1)); s.q(gam(a,.70,warna=(1.,.90,.82)),(BX0,BY0,BZ),(64,0,0),(0,9,0),'balok',N=(0,0,-1)); s.q(gam(a[:4],.95,warna=(1.,.92,.86)),(BX0,BY0,BZ+8),(64,0,0),(0,0,-8),'balok',N=(0,-1,0),two=False); s.q(gam(a[:4],.45),(BX0,BY0+9,BZ),(64,0,0),(0,0,8),'balok',N=(0,1,0),two=False); s.q(gam(a[:,:8],.6),(BX0,BY0,BZ+8),(0,0,-8),(0,9,0),'balok',N=(-1,0,0),two=False)          # the steel beam from inside the bridge: it sticks out of the broken end, the chain is bolted to it
    # far side: a rock shelf with its own ruin
    w=16; G=np.full((13,w),DIRT); q=acak(91)
    for i,d in enumerate((7,9,11,12)): G[d:,i]=0
    G[pulau(13,w,93,12,(1,2))]*=1; s.massa(G,SEBERANG,13*32,-96,96,'seberang'); t=np.full((6,w),DIRT); t[1:5,:]=np.where(acak(17).random((4,w))<.62,MOSS,DIRT); s.q(gam(B.susun(t,True),.95),(SEBERANG,-.3,96),(w*N,0,0),(0,0,-192),'seberang',N=(0,-1,0),two=False)
    G=np.full((7,w),GLA); G[pulau(7,w,95,9,(1,2))]=INF; G[pulau(7,w,97,6,(.8,1.5))]=VEIN; G[2:6,5:8]=0; s.dinding(G,SEBERANG+64,0,92,'seberang')
    s.tegak(gam(B.susun(np.full((6,1),KOLOM))),SEBERANG+92,0,70); s.lampu(SEBERANG+108,-80,48,(.10,.62,1.),110.,0.); s.tegak(gam(B.susun(np.full((5,1),PATUNG))),SEBERANG+330,0,66)
    s.obor(SEBERANG+176,-62,88,1.05,180.); s.obor(SEBERANG+34,-0,40,.0001,1.) if False else None; s.kristal(3580,SEBERANG+150,0,58,1.2); s.kristal(3584,SEBERANG+54,0,72,1.2); s.tegak(item(14000,balik=True),SEBERANG+206,0,60); s.tegak(item(4446),SEBERANG+260,0,40)
    # the cave itself: layers of rock far away, the moon sword in the middle of the drop
    G=np.full((26,56),GLA); G[pulau(26,56,101,40,(1.5,4))]=INF; G[pulau(26,56,103,18,(1,2.6))]=VEIN; s.dinding(G,-620,420,520,'gua')
    for z,x,sd,ww,top in((330,-160,111,20,True),(380,420,113,18,True),(290,-420,115,12,False),(340,470,117,13,False)):
        q=acak(sd); G=np.zeros((9,ww),int); prof=np.clip(np.round(4+2.4*np.sin(np.arange(ww)*.55+sd)+q.normal(0,1,ww)),1,8).astype(int)
        for i,d in enumerate(prof): G[:d,i]=CAST
        if not top: G=G[::-1]
        s.dinding(G,x,-150 if top else 420,z,'gua') if False else s.tegak(gam(B.susun(G)),x,-120 if top else 420,z,'gua'); s.G2.append((G,x,0,z))
    def lengkung(x,w,y,z,tiang,k=.9):                                                          # another bridge far away, on tall legs
        s.tegak(gam(B.susun(np.full((1,w),JEM)),k),x,y,z,'gua'); s.q(gam(np.tile(B.ubin(COB,255),(1,w,1)),k),(x,y-32,z+32),(w*N,0,0),(0,0,-32),'gua',N=(0,-1,0),two=False)
        for i in tiang: s.tegak(gam(B.susun(np.full((12,1),COB)),k*.9),x+i*N,y+11.5*N,z+3,'gua')
    lengkung(-150,30,70,400,(3,9,15,21,27)); lengkung(150,9,-96,455,(1,7),.8)
    for x,z,h,y in((60,350,9,400),(168,300,7,400),(430,330,10,400),(-40,280,6,400)): s.tegak(gam(B.susun(np.full((h,1),KOLOM)),.9),x,y-12*N+h*N-40,z,'gua'); s.lampu(x+16,y-12*N-20,z-30,(.08,.5,.85),130.,0.)
    s.tegak(item_nyala(14788,.8,1,7),SEBERANG-104,96,240,'gua',1.); s.lampu(SEBERANG-88,-20,215,(.12,.85,1.35),330.,0.)
    G=np.zeros((7,5),int); G[0,1:4]=DIRT; G[1:]=DIRT; s.massa(G,SEBERANG-168,64+7*32,236,300,'gua')
    for k,x in enumerate((-40,86,214,470)): G=np.full((6+k%3,1),RANTAI); s.tegak(gam(B.susun(G),.9),x,-190+G.shape[0]*32,(150,190,120,170)[k],'gua')
    return s
def _gigit(a,rusak,sd=3):
    """broken stone at one end of a picture: bites on the pixel grid"""
    a=a.copy(); h,w=a.shape[:2]; q=acak(sd); y=np.arange(h); n=np.repeat(q.integers(0,9,h//4+1),4)[:h]+np.repeat(q.integers(0,7,h//8+1),8)[:h]
    for j in range(h):
        if rusak[1]: a[j,w-n[j]-4:,3]=0
        if rusak[0]: a[j,:n[j]+4,3]=0
    return a

@functools.lru_cache(None)
def sinar(n='RaysBack',warna=(120,215,255),k=1.):
    """Ray's own light shafts, as pure light"""
    a=np.array(Image.open(AS+f'Backgrounds/bg_NWM_{n}.png').convert('RGBA').resize((512,512),Image.BOX)).astype(np.float32); v=a[...,3]/255*a[...,:3].mean(-1)/255; al=np.full(v.shape,.012,np.float32); return Gambar(np.zeros((*v.shape,3),np.float32),al,v[...,None]*np.float32(warna)*k/.012)
