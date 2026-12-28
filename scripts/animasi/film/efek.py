"""The beholder (Ray's own DungeonHD sequence), its beam, broken blocks, dust. Everything is a function of time"""
from gerak import *
ENT=SEQ+'Entity/'
@functools.lru_cache(None)
def _mon(n):
    """frame n (1..33) at 4 texels per pixel, with what glows on it"""
    a=np.array(Image.open(ENT+f'DungeonHD_{n:03d}.png').convert('RGBA')).astype(np.float32); r,g,b=a[...,0],a[...,1],a[...,2]; e=np.clip((r-95)/110,0,1)*np.clip((r-b*.92)/50,0,1)+np.clip((r-215)/30,0,1)*np.clip((b-150)/80,0,1); return a[...,:3],a[...,3]/255,np.clip(e,0,1)
_yy,_xx=np.mgrid[0:512,0:512].astype(np.float32); _dx,_dy=_xx-256,_yy-280; _r=np.hypot(_dx,_dy); _w=np.clip((_r-138)/110,0,1); _w=_w*_w*(3-2*_w); _th=np.arctan2(_dy,_dx)
@functools.lru_cache(6)
def _lentur(n,k):
    """the eye stalks swing after the body, like a puppet pin: k = (sway phase, strength, trail) on a coarse grid"""
    c,a,e=_mon(n); ph,am,tr=k; w=_w*(am*np.sin(ph+_th*3.)*.13+tr*np.sin(_th)*.16); q=np.cos(w),np.sin(w); X=256+_dx*q[0]+_dy*q[1]; Y=280-_dx*q[1]+_dy*q[0]; pm=np.dstack([c*a[...,None],a*255]); pm=cv2.remap(pm,X,Y,cv2.INTER_LINEAR); e=cv2.remap(e*a,X,Y,cv2.INTER_LINEAR); al=pm[...,3]/255; c=pm[...,:3]/np.maximum(al,.004)[...,None]; e=(e/np.maximum(al,.004))[...,None]; return Gambar(c*(1-e*.85),al,c*e*1.25)
MATA_X,MATA_Y=14.,6.
class Monster:
    """P: middle of the body. roll: tilt, sq: squash (+ wide), fr: frame, trail: stalks pulled back by speed"""
    def __init__(o,t,P,fr=None,roll=0.,sq=0.,trail=0.,am=1.,s=1.,flip=1): o.t,o.P,o.roll,o.sq,o.s,o.flip=t,np.array(P,float),roll,sq,s,flip; o.fr=fr if fr is not None else 1+int(t*9)%9; o.k=(round(t*5.2,2),am,trail)
    def basis(o,cam):
        c,n=cos(o.roll),sin(o.roll); r,d=cam.R[0],v3(0,1,0)*.75+cam.R[1]*.25; return (r*c+d*n)*o.s*(1+o.sq),(-r*n+d*c)*o.s*(1-o.sq)
    def titik(o,cam,x,y): u,v=o.basis(cam); return o.P+u*x*o.flip+v*y
    def mata(o,cam): return o.titik(cam,MATA_X,MATA_Y)-cam.R[2]*3
    def gambar(o,op=1.,amb=1.,dorong=NOL):
        def f(D,Z,cam,ud):
            q=Z.copy() if getattr(ud,'diam',None) is not None else None; g=_lentur(o.fr,o.k); u,v=o.basis(cam); U,V=u*128*o.flip,v*128; quad(D,Z,cam,g,o.P-U/2-V/2,U,V,getattr(ud,'mon',ud),op=op,amb=amb,dorong=dorong,tulis=True)
            if q is not None: ud.diam[Z!=q]=1
        return (tuple(o.P),f)
# ---- pieces of real blocks ------------------------------------------------------------------------------------------------------------------------------------------
@functools.lru_cache(None)
def keping(seed,ids=(DIRT,GLA,COB),k=(7,18)):
    r=np.random.default_rng(seed); i=int(ids[int(r.integers(len(ids)))]); t=B.ubin(i,255 if i not in(KOLOM,JEM) else 66 if i==KOLOM else 24).copy(); w,h=int(r.integers(*k)),int(r.integers(*k)); x,y=int(r.integers(0,33-w)),int(r.integers(0,33-h)); a=t[y:y+h,x:x+w].copy(); yy,xx=np.mgrid[:h,:w]; m=np.ones((h,w),bool)
    for cx,cy in((0,0),(w,0),(0,h),(w,h)): q=r.uniform(.10,.42)*(w+h)/2; m&=abs(xx+.5-cx)+abs(yy+.5-cy)>q
    a[~m,3]=0; return gam(a,1.15)
class Puing:
    """n pieces thrown from around P. g pulls them down; lantai: they bounce once and lie still (None: they fall for ever)"""
    def __init__(o,seed,t0,n,P,arah=(0,-1,0),v=(40,190),lebar=.8,g=330.,sebar=(8,8,8),ids=(DIRT,GLA,COB),k=(7,18),lantai=0.,lama=0.,s=1.):
        r=np.random.default_rng(seed); a=np.array(arah,float); a/=np.linalg.norm(a)+1e-9; d=r.normal(0,1,(n,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); d=a+d*lebar; d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9
        o.v=d*(v[0]+(v[1]-v[0])*r.random((n,1))**1.4); o.P=np.array(P,float)+r.uniform(-1,1,(n,3))*np.array(sebar); o.t0=t0+lama*r.random(n); o.ax=r.normal(0,1,(n,3)); o.ax/=np.linalg.norm(o.ax,axis=1,keepdims=True); o.w=r.normal(0,6.5,n); o.g=g; o.G=[(seed*131+i*7,tuple(ids),tuple(k)) for i in range(n)]; o.l=lantai; o.s=s; o.n=n
    def __call__(o,D,Z,cam,ud,t,dorong=NOL,op=1.):
        L=[]
        for i in range(o.n):
            q=t-o.t0[i]
            if q<0: continue
            P=o.P[i]+o.v[i]*(1-math.exp(-.55*q))/.55; P[1]=o.P[i][1]+o.v[i][1]*q+.5*o.g*q*q; a=o.w[i]*q; g=keping(*o.G[i])
            if o.l is not None:
                y0=o.l-g.h*.30*o.s; A,B_,C=.5*o.g,o.v[i][1],o.P[i][1]-y0; d=B_*B_-4*A*C; th=(-B_+math.sqrt(d))/(2*A) if d>0 else 9.
                if q>th:                                                                    # one small hop, then it stays
                    vb=(B_+o.g*th)*.28; e=q-th; T=2*vb/o.g; f=lambda q_: (1-math.exp(-.55*q_))/.55; ex=min(e,T)*.5+max(0,1-math.exp(-7*max(0,e-T)))*.05; P=o.P[i]+o.v[i]*f(th)+o.v[i]*ex*.6; P[1]=y0-(vb*e-.5*o.g*e*e if e<T else 0); a=o.w[i]*(th+min(e,T)*.6)
            L.append((-(cam.R[2]@(P-cam.C)),i,P,a,g))
        for z,i,P,a,g in sorted(L,key=lambda q:q[0]):
            if z>-3: continue
            ax=o.ax[i]; c,n=cos(a),sin(a); mi=.55*sin(a*.7+i); r_,d_=cam.R[0]*cos(mi)+cam.R[2]*sin(mi),cam.R[1]; u,v=(r_*c+d_*n)*g.w*o.s,(-r_*n+d_*c)*g.h*o.s; quad(D,Z,cam,g,P-u/2-v/2,u,v,ud,op=op,dorong=dorong,bias=.5)
def debu(t,t0,P,lama=.55,s=1.,op=.85,n='Debu',warna=(1.9,1.8,2.0),flip=1,kaki=True,naik=0.,emi=0.):
    """one of Ray's puffs, played once"""
    u=(t-t0)/lama
    def f(D,Z,cam,ud):
        g=main(n,u,emi,warna) if 0<=u<1 else None
        if g is not None: papan(D,Z,cam,ud,g,np.array(P,float)-v3(0,naik*u-(g.h*.12*s if kaki else 0),0),s,op*(1-max(0,u-.6)*1.5),0,flip,kaki)
    return (tuple(np.array(P,float)-v3(0,2,0)),f)
def jejak_lari(t,xf,LK,z,k=1.,arah=1):
    """dust behind every foot that comes down: LK = times"""
    o=[]
    for i,a in enumerate(LK):
        if 0<=t-a<.36:
            u=(t-a)/.36; P=(xf(a)-(7+9*u)*arah,-3.5-3*u,z+(2 if i%2 else -2)); o.append((P,lambda D,Z,cam,ud,P=P,u=u,i=i: papan(D,Z,cam,ud,urutan('Debu',0.,(1.8,1.75,1.95))[1+min(2,int(u*3.4))],P,1.,.55*k*(1-u),0,-1 if i%2 else 1)))
    return o
# ---- the beam: Ray's lightning strip in red around a stepped white core -----------------------------------------------------------------------------------------------------
@functools.lru_cache(None)
def _sinar_merah(i):
    F=sorted(glob.glob(SEQ+'Particles/ElectricStraight_*.png')); a=np.array(Image.open(F[i%len(F)]).convert('RGBA')).astype(np.float32)[1::3,1::3]; ys=np.where(a[...,3].max(1)>0)[0]; c=(32 if not len(ys) else int(round((a[...,3].sum(1)*np.arange(len(a))).sum()/a[...,3].sum()))); a=np.pad(a,((24,24),(0,0),(0,0)))[c+24-14:c+24+14]; r=np.stack([np.maximum(a[...,2],a[...,0]),a[...,0]*.85+a[...,1]*.10,a[...,0]*.9+a[...,2]*.18],-1); return Gambar(r*0,a[...,3]/255,r*1.6)
@functools.lru_cache(None)
def _inti():
    y=abs(np.arange(28)-13.5); c=np.zeros((28,8,3),np.float32); a=np.zeros((28,8),np.float32)
    for r,col,al in((11,(120,8,26),.35),(8,(210,22,48),.75),(5.5,(255,84,92),1.),(3.5,(255,214,210),1.)): m=y<r; c[m]=col; a[m]=al
    return Gambar(c*0,a,c*1.5)
def sinar_beam(t,A_,H_,k=1.,leb=1.):
    A_,H_=np.array(A_,float),np.array(H_,float)
    def f(D,Z,cam,ud):
        if k<=0: return
        d=H_-A_; L=np.linalg.norm(d); n=np.cross(d,(A_+H_)/2-cam.C); n/=np.linalg.norm(n)+1e-9; w=28*leb
        quad(D,Z,cam,_inti(),A_-n*w/2,d,n*w,ud,op=min(1,k),ulang=(max(1.01,L/8),1),tulis=False,bias=2.); i=int(t*24)
        for q,ww in((i,1.35),(i+3,1.9)): quad(D,Z,cam,_sinar_merah(q),A_-n*w*ww/2,d,n*w*ww,ud,op=min(1,k),ulang=(max(1.01,L/64),1),tulis=False,bias=3.)
    return (tuple(H_*.5+A_*.5),f)
def pendar(P,r,col,k):
    """soft light in the air, r in world units"""
    def f(D,Z,cam,ud):
        q=cam.p(P)
        if q and q[2]>4: cahaya_bulat(D,q[0],q[1],min(r*cam.F/q[2],cam.w*.45),col,k)
    return (tuple(P),f)
# ---- overlays that are already here from the film before ----------------------------------------------------------------------------------------------------------------------
_C={}; FPS={'bara_emas':50,'debu_bersih':50,'asap':30,'cincin':30,'ledak':30,'kabut':25,'debu_cahaya':50}
def lapisan(D,n,t,k,col,flip=False,rot=0.,z=1.,x=0.,y=0.):
    if k<=0: return
    if n not in _C: _C[n]=np.load(os.environ.get('GT_OVERLAY',HERE+'/../../../data/animasi/overlay')+'/'+n+'.npy',mmap_mode='r')
    c=_C[n]; a=np.asarray(c[int(max(0,t)*FPS[n])%len(c)]); H_,W_=D.shape[:2]; h,w=a.shape; s=max(W_/w,H_/h)*z; f=-s if flip else s; M=np.array([[f*cos(rot),-s*sin(rot),0],[f*sin(rot),s*cos(rot),0]]); M[:,2]=np.array((W_/2+x*W_/1920,H_/2+y*W_/1920))-M[:,:2]@np.array((w/2,h/2)); _tamb(D,cv2.warpAffine(a,M,(W_,H_),flags=cv2.INTER_LINEAR),k/255,*map(float,col))
@njit(**J)
def _tamb(D,v,k,r,g,b):
    for y in range(D.shape[0]):
        for x in range(D.shape[1]):
            q=v[y,x]*k
            if q>0: D[y,x,0]+=r*q*max(0.,1-D[y,x,0]/330); D[y,x,1]+=g*q*max(0.,1-D[y,x,1]/330); D[y,x,2]+=b*q*max(0.,1-D[y,x,2]/330)
