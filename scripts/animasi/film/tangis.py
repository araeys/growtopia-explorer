"""Tears. Smooth ones: no pixels. They well up at the edge of the eye, run down the face where gravity pulls them (the head may hang on its side), leave a faint wet trail that is soon gone, and let go at the edge of the face"""
from gerak import *
@functools.lru_cache(None)
def _kepala(nm):
    a,s,ox,oy=D_(nm)['kepala']; return cv2.erode((a[...,3]>128).astype(np.uint8),np.ones((3,3),np.uint8)),s,ox,oy
def _di_kepala(nm,x,y): a,s,ox,oy=_kepala(nm); i,j=int((x-ox)*s),int((y-oy)*s); return 0<=j<a.shape[0] and 0<=i<a.shape[1] and a[j,i]>0
def _arah(ka,p):
    """down, in the head's own px, and the matrix head px -> card px"""
    M=torso(p)@T_(p.get('headx',0),p.get('heady',0))@R_(NECK,p.get('head',0.)); g=np.array((ka.u[1]*ka.flip,ka.v[1])); d=np.linalg.inv(M[:2,:2])@g; return d/(np.hypot(*d)+1e-9),M
def alur(nm,ka,p,kiri):
    """the way a tear takes: points in head px, from the edge of the eye to the edge of the face"""
    d,M=_arah(ka,p); x0,x1,xm=rupa.MATA_[0 if kiri else 1]; o=np.array((xm,5.6)); q=o.copy()
    while x0<=q[0]<=x1 and 3.<=q[1]<=7.9: q+=d*.1
    n=np.array((-d[1],d[0]))*(1 if (np.array((-d[1],d[0]))@np.array((xm-19.3,0.)))>=0 else -1); L=[q.copy()]; s=0.
    while s<13: s+=.25; r=q+d*s+n*.55*sin(min(1.,s/6.)*pi*.5); L.append(r)
    k=max([i for i,r in enumerate(L) if _di_kepala(nm,*r)] or [4]); return np.array(L[:k+1]),M
def _pita(cam,Q,W_,x0,y0,h,w):
    """a soft ribbon through screen points Q (n,2), W_ wide -> mask"""
    T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; N=np.stack([-T[:,1],T[:,0]],1)*np.asarray(W_)[:,None]/2; P=np.concatenate([Q+N,(Q-N)[::-1]])-(x0,y0); m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[np.round(P*16).astype(np.int32)],255,cv2.LINE_AA,4); return m.astype(np.float32)/255
def _tetes(D,Z,x,y,z,r,d,a=1.):
    """a round clear drop, its tail towards where it came from: dark edge above, light gathered below, one small highlight. The light is the light that is already there"""
    H,W_=D.shape[:2]; R=int(r*3.6)+3; x0,x1,y0,y1=max(0,int(x)-R),min(W_,int(x)+R+1),max(0,int(y)-R),min(H,int(y)+R+1)
    if x1<=x0 or y1<=y0 or r<.6: return
    X,Y=np.meshgrid(np.arange(x0,x1)+.5-x,np.arange(y0,y1)+.5-y); u=X*d[0]+Y*d[1]; v=-X*d[1]+Y*d[0]; tl=2.1*r; k=np.clip(-u/tl,0,1); w=np.where(u>0,np.sqrt(np.maximum(0,r*r-u*u)),r*(1-k)**1.25*(1+.55*k)); e=np.where(u>0,r-np.hypot(u,v),(w-np.abs(v))*.94); al=np.clip(e+.5,0,1)*(Z[y0:y1,x0:x1]>z-8)
    if al.max()<=0: return
    S=D[y0:y1,x0:x1]; b=S.reshape(-1,3).mean(0); t_=np.clip(e/(r*.9),0,1); lum=max(18.,float(b.mean())); s=u/r; col=b*.55*(.80+.55*t_)[...,None]+np.float32((.76,1.0,1.30))*lum*(.50+.80*np.clip(s*.6+.35,0,1)*t_)[...,None]
    g=np.exp(-(((X+.34*r)/(.20*r+.35))**2+((Y+.30*r)/(.26*r+.35))**2)); g2=np.exp(-(((u-.52*r)/(.22*r+.3))**2+(v/(.50*r+.3))**2)); col=col+np.float32((1.,1.02,1.06))*lum*(2.0*g+.75*g2)[...,None]; q=(al*a*(.62+.30*(1-t_)+.5*g))[...,None].clip(0,1); S*=1-q; S+=col*q
def air(c,t,t0,nm,ka,p,kiri=True,lama=1.15,besar=1.,jejak=1.1,lepas=None):
    """one tear. t0: it starts to well up; it runs from t0+.38, needs `lama` to the edge of the face, then falls. ka, p: his card and pose NOW, so it always sits on the skin. lepas: (card, pose) at the moment it lets go"""
    q=t-t0
    if not 0<=q<.38+lama+jejak: return None
    A,M=alur(nm,ka,p,kiri); u=min(1.,max(0.,(q-.38)/lama)); f=.30*ss(u/.34)+.12*max(0.,min(1.,(u-.34)/.26))+.58*max(0.,(u-.60)/.40)**1.7; n=len(A)-1; bk=lambda P: ka.dunia(*(M@np.array((*P,1.)))[:2]); ip=lambda s: np.array([np.interp(s*n,np.arange(n+1),A[:,i]) for i in(0,1)]); lpt=.38+lama
    def g(D,Z,cam,ud):
        E_x=bk(ip(f)); m=cam.p(E_x)
        if m is None or m[2]<4: return
        S=cam.F/m[2]*ka.k; H,W_=D.shape[:2]; za=m[2]; fd=1-ss((q-lpt)/jejak) if q>lpt else 1.
        if f>.02:                                                                                  # the wet line on the skin
            Q=np.array([cam.p(bk(ip(f*i/14)))[:2] for i in range(15)]); r=int(S)+4; x0,y0=np.maximum(0,np.floor(Q.min(0)-r)).astype(int); x1,y1=np.minimum((W_,H),np.ceil(Q.max(0)+r)).astype(int)
            if x1>x0 and y1>y0:
                k=np.linspace(0,1,15); w=S*.70*besar*(.12+.88*k); ma=_pita(cam,Q,w,x0,y0,y1-y0,x1-x0); hi=_pita(cam,Q-np.array((.16,.0))*S*besar,w*.28,x0,y0,y1-y0,x1-x0); z_=(Z[y0:y1,x0:x1]>za-8); R=D[y0:y1,x0:x1]; b=max(18.,float(R[ma>.5].mean()) if (ma>.5).any() else 60.); a=(cv2.GaussianBlur(ma,(0,0),max(.6,S*.05))*z_*.17*fd)[...,None]; R*=1-a; R+=np.float32((.92,1.08,1.28))*b*1.10*a; a=(cv2.GaussianBlur(hi,(0,0),max(.5,S*.035))*z_*.10*fd)[...,None]; R*=1-a; R+=np.float32((1.5,1.6,1.75))*b*a
        if u<1:                                                                                    # the drop itself, sitting on the skin
            a_,b_=cam.p(bk(ip(max(0.,f-.04)))),cam.p(bk(ip(min(1.,f+.04)))); d=np.array(b_[:2])-np.array(a_[:2]); d/=np.hypot(*d)+1e-9; _tetes(D,Z,m[0],m[1],za,S*.66*besar*(.25+.75*ss(q/.38)),d)
    o=[(tuple(ka.dunia(*(M@np.array((*A[0],1.)))[:2])-c.R[2]*24),g)]
    if q>=lpt:                                                                                      # let go
        k2,p2=lepas or (ka,p); A2,M2=alur(nm,k2,p2,kiri); P=k2.dunia(*(M2@np.array((*A2[-1],1.)))[:2]); h=q-lpt; P=P+v3(0,.5*330*h*h,0)
        if h<.75:
            def j(D,Z,cam,ud):
                m=cam.p(P)
                if m and m[2]>4: n_=cam.p(P+v3(0,1,0)); d=np.array(n_[:2])-np.array(m[:2]); d/=np.hypot(*d)+1e-9; _tetes(D,Z,m[0],m[1],m[2],cam.F/m[2]*.62*besar,d)
            o.append((tuple(P-c.R[2]*24),j))
    return o
