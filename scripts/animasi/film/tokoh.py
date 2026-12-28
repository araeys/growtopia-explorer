"""Raey and Mia: built from real items on the approved rig, standing in the set as cards."""
import sys
from panggung import *
sys.path.insert(0,HERE+'/../rig')
import rig2,chars,json,assets as A_
from rig2 import SIDE,T_,R_,plant,stride,NECK,WAIST,SHOULDER,ELB,HIP,ANK,turn
import rupa
from rupa import ORANG
def tempel(dst,a,m,shade,shrink):
    """rig2.paste for a picture in perspective, on a layer with its own alpha (premultiplied)"""
    h,w=a.shape[:2]; c=m@np.array([[0,w,0,w],[0,0,h,h],[1,1,1,1.]])
    if (c[2]<=1e-6).any(): return
    c=c[:2]/c[2]; x0,y0=np.floor(c.min(1)).astype(int)-1; x1,y1=np.ceil(c.max(1)).astype(int)+1; x0,y0,x1,y1=max(0,x0),max(0,y0),min(dst.shape[1],x1),min(dst.shape[0],y1)
    if x1<=x0 or y1<=y0: return
    s=(c[0].max()-c[0].min()+c[1].max()-c[1].min())/(w+h); k=2 if s<1.6 and (x1-x0)*(y1-y0)<1200000 else 1; l=cv2.warpPerspective(a,np.diag([k,k,1.])@T_(-x0,-y0)@m,((x1-x0)*k,(y1-y0)*k),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    if k>1: l=cv2.resize(l,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
    r=dst[y0:y1,x0:x1]; r*=1-l[...,3:]/255; r[...,:3]+=l[...,:3]*shade; r[...,3]+=l[...,3]
rig2.paste=tempel; _root=rig2.root_
rig2.root_=lambda p,cx,gy,S,flip=1: p['M'] if 'M' in p else _root(p,cx,gy,S,flip)
_mm=rig2.mouthmove; WAJAH=dict(smirk='malu-senyum',teriak='teriak',jahat='jahat',kaget='kaget',nyengir='nyengir')
rig2.mouthmove=lambda D,say,e: _mm(D,None,WAJAH[say]) if say in WAJAH else _mm(D,say,e)
@functools.lru_cache(None)
def D_(nm,hd=False):
    """the parts. hd: twice as many pixels per game pixel, for very close shots (same drawing, crisper edges)"""
    D=dict(chars.mine(nm,*ORANG[nm]));
    for k,v in WAJAH.items(): D['say:'+k]=D.get('mouth:'+v,D['say:a'])
    if nm=='Mia':                                                    # the loose bits of her trousers stay off the hips, or they hang in the air when a leg goes up
        g,n,ox,oy=D['badan']; g=g.copy(); n=int(n); g[int((27-oy)*n):]=0; g[int((25-oy)*n):,:int((7-ox)*n)]=0; g[int((25-oy)*n):,int((25-ox)*n):]=0; D['badan']=(g,n,ox,oy)
    for k in ('kaki-kiri','kaki-kanan'): g,*r=D[k]; g=g.copy(); n=int(r[0]); g[n:2*n]=g[2*n:3*n]; D[k]=(g,*r)   # both: trousers up to the top of the leg
    g,s,ox,oy=D['badan']; y=np.where((g[...,3]>250).sum(1)>g.shape[1]*.2)[0][0]; n=int(s*2.5); u=max(0,n-y); g=np.concatenate([np.zeros((u,*g.shape[1:]),g.dtype),g]); y+=u; q=g[y+int(s)//2].copy(); v=g[y-n:y]; k=v[...,3]<128; v[k]=np.broadcast_to(q,v.shape)[k]; D['badan']=(g,s,ox,oy-u/s)   # the top of the shirt goes on 2.5 px under the head, so neither the cave nor a knee shows between head and shirt
    rupa.pakai(D,nm)
    if not hd: return D
    o={}
    for k,v in D.items():
        if isinstance(v,tuple) and len(v)==4 and hasattr(v[0],'shape'): o[k]=(v[0].repeat(2,0).repeat(2,1),v[1]*2,v[2],v[3])
        elif k=='ekor': o[k]=[(q[0].repeat(2,0).repeat(2,1),*q[1:]) for q in v]
        elif k.startswith('pupil:'): o[k]=tuple(q.repeat(2,0).repeat(2,1) for q in v)
        else: o[k]=v
    return o
class Kartu:
    """where the card is: P = the point under the feet (or the middle when pusat), k: size, roll: turned in the picture, flip: -1 faces left, yaw/pitch: the card itself turned away from the camera"""
    def __init__(o,cam,P,k=1.,roll=0.,flip=1.,yaw=0.,pitch=0.,pusat=False):
        o.P=np.array(P,float); t=cam.C-o.P; f=math.atan2(-t[0],-t[2])+yaw; r=v3(cos(f),0,-sin(f)); u=v3(0,1,0); n=np.cross(r,u)
        if pitch: u,n=u*cos(pitch)-n*sin(pitch),n*cos(pitch)+u*sin(pitch)
        o.r0,o.d0,o.n0=r,u,n                                                                      # the sheet itself, before it is rolled: right, down, away
        c,s=cos(roll),sin(roll); o.u,o.v=(r*c+u*s)*k,(-r*s+u*c)*k; o.k=k; o.flip=flip; o.y0=16. if pusat else 32.
    def dunia(o,x,y): return o.P+o.u*(x-16)*o.flip+o.v*(y-o.y0)
    def M(o,cam):
        u,v,P=o.u,o.v,o.P; H_=np.stack([cam.R@(u*o.flip),cam.R@v,cam.R@(P-u*16*o.flip-v*o.y0-cam.C)],1); K_=np.array([[cam.F,0,cam.w/2],[0,cam.F,cam.h/2],[0,0,1.]]); return K_@H_
def jongkok(q=0.): return T_(16,32)@np.diag([1+.8*q,1-q,1.])@T_(-16,-32)
_L={}
def lapis(w,h):
    if (w,h) not in _L: _L[w,h]=np.zeros((h,w,4),np.float32)
    f=_L[w,h]; f[:]=0; return f
@njit(**J)
def _sinar(f,G,x0,y0,s,y1,x1):
    for y in range(y0,y1):
        for x in range(x0,x1):
            if f[y,x,3]<=0: continue
            u=(x-x0)/s; v=(y-y0)/s; i=min(int(u),G.shape[1]-2); j=min(int(v),G.shape[0]-2); p=min(u-i,1.); q=min(v-j,1.)
            for m in range(3): f[y,x,m]*=(G[j,i,m]*(1-p)+G[j,i+1,m]*p)*(1-q)+(G[j+1,i,m]*(1-p)+G[j+1,i+1,m]*p)*q
from ruang import _lampu
@njit(**J)
def _titik(L,P,N,amb,o):
    q=np.empty(3,np.float32)
    for i in range(P.shape[0]): _lampu(L,P[i,0],P[i,1],P[i,2],N[0],N[1],N[2],amb,q,False); o[i]=q
@njit(**J)
def _titik2(L,P,N,amb,o):
    """like _lampu, but the side that looks away from a lamp really goes dark: that gives a flat card a body"""
    for i in range(P.shape[0]):
        r,g,b=amb[0],amb[1],amb[2]; up=.82-.18*N[i,1]; r*=up; g*=up; b*=up
        for j in range(L.shape[0]):
            dx=L[j,0]-P[i,0]; dy=L[j,1]-P[i,1]; dz=L[j,2]-P[i,2]; d2=dx*dx+dy*dy+dz*dz; R=L[j,6]; q=1-d2/(R*R)
            if q<=0: continue
            d=math.sqrt(d2)+1e-3; c=(dx*N[i,0]+dy*N[i,1]+dz*N[i,2])/d; c=max(0.,(c+.28)/1.28); k=q*q*(.10+.90*c)/(1+d2/(R*R*.09)); r+=L[j,3]*k; g+=L[j,4]*k; b+=L[j,5]*k
        o[i,0]=r; o[i,1]=g; o[i,2]=b
LANTAI=.34
def sinari(f,cam,ka,ud,lantai=None,gain=1.,tint=(1,1,1)):
    """the light of the neighbourhood on somebody. The body counts as a soft cylinder, so the side towards a lamp is bright and the other side falls off. No edges, no rim"""
    lantai=LANTAI if lantai is None else lantai; ys=np.where(f[::8,:,3].any(1))[0]; xs=np.where(f[:,::8,3].any(0))[0]
    if not len(ys) or not len(xs): return None
    x0,x1,y0,y1=max(0,xs[0]*8-8),min(f.shape[1],xs[-1]*8+16),max(0,ys[0]*8-8),min(f.shape[0],ys[-1]*8+16); n=12; s=max(1.,max(x1-x0,y1-y0)/n); gw,gh=int((x1-x0)/s)+2,int((y1-y0)/s)+2
    P=np.empty((gh*gw,3)); N=np.empty((gh*gw,3)); Mi=np.linalg.inv(ka.M(cam)); k=0; u,v=ka.u/ka.k,ka.v/ka.k; N0=cam.C-ka.P; N0=N0/np.linalg.norm(N0); N0[1]-=.18
    for j in range(gh):
        for i in range(gw):
            q=Mi@np.array((x0+i*s,y0+j*s,1.)); q=q[:2]/q[2] if abs(q[2])>1e-9 else (16,16); X,Y=max(-10,min(42,q[0])),max(-16,min(40,q[1])); P[k]=ka.dunia(X,Y); N[k]=N0+u*max(-1,min(1,(X-16)*ka.flip/11))*.85+v*max(-1,min(1,(Y-13)/16))*.30; k+=1
    N/=np.linalg.norm(N,axis=1,keepdims=True); L=ud.dekat(P.min(0),P.max(0)); o=np.empty((len(P),3),np.float32); _titik2(L,P,N,ud.amb,o); m=o.max(1,keepdims=True); m2=lantai+(1.20-lantai)*(1-np.exp(-m*1.05)); hue=o/(m+1e-6); hue=hue*.52+.48; _sinar(f,(hue*m2*gain*np.float32(tint)).reshape(gh,gw,3).astype(np.float32),x0,y0,s,y1,x1); return x0,x1,y0,y1
def turun(ka):
    """which way is down, on the card itself"""
    if not hasattr(ka,'u'): return getattr(ka,'bawah',0.)
    return math.atan2(-ka.u[1]*ka.flip,ka.v[1])
def torso(p): return T_(0,-p.get('rise',0.))@R_(WAIST,p.get('lean',0.))
def _hd(q): return (q[0].repeat(2,0).repeat(2,1),q[1]*2,*q[2:])
def _rebah(ka,N,L,an,lt):
    """the angle a piece of scarf (length L, hanging on N at angle an) needs so that its end lies on the floor (world y = lt) and does not go through it; it lies down to the right"""
    def ujung(x): q=N@R_((0,0),x)@np.array((0,L,1.)); return ka.dunia(q[0],q[1])
    if ujung(an)[1]<=lt: return an
    sg=1. if (ujung(an+.05)-ujung(an))@ka.r0>0 else -1.; b=next((k*.1 for k in range(1,24) if ujung(an+sg*k*.1)[1]<=lt),None)
    if b is None: return an+sg*1.4
    a=b-.1
    for _ in range(8): m=(a+b)/2; a,b=(a,m) if ujung(an+sg*m)[1]<=lt else (m,b)
    return an+sg*b
def syal(f,R0,D,p,t,ka,angin,naik):
    """the two tails of his scarf: five pieces each, every piece follows the one before it a little later"""
    w=min(1.,angin*2.7+p.get('syal',0.)); h=turun(ka)-p.get('lean',0.); tor=R0@torso(p)
    for q,((a,n,wd),ax,ay,fr,ph0) in enumerate(zip(D['ekor'],(9.5,11.),(17.6,17.2),(2.3,1.9),(0.,1.7))):
        g=.62+.38*max(w,naik); th=h+.10*q*(1-w)+(1.62-.42*q-h)*w; th=th+(math.pi*.93-.25*q-th)*naik; A=.09+.30*w+.25*naik; m=5; L=n/m; M=tor@T_(ax,ay); s=a.shape[0]/n; pr=0.; lt=p.get('lantai'); N=torso(p)@T_(ax,ay)
        for i in range(m):
            an=th+A*sin(2*pi*fr*(1 if w>.3 else .32)*t-i*1.05+ph0)*(i+1)/m*1.5+(h-th)*.05*i*(1-naik)
            if lt is not None: an=pr+_rebah(ka,N,L*g,an-pr,lt); N=N@R_((0,0),an-pr)@T_(0,L*g)
            M=M@R_((0,0),an-pr); pr=an; r=a[int(i*L*s):int(min(n,(i+1)*L+.8)*s)]; tempel(f,r,M@T_(-wd/2,0)@np.diag([1/s,g/s,1.]),1.-.03*i,False); M=M@T_(0,L*g)
GANTUNG=(23.2,22.6)
def lentera(ka,p,t,angin=0.):
    """angle of her lantern and where its flame is in the world"""
    h=turun(ka)-p.get('lean',0.); a=h+p.get('ayun',(.06+1.0*angin)*sin(2*pi*(1.9 if angin>.2 else .7)*t+.6)); x,y=turn((0,6.5),a); q=torso(p)@np.array((GANTUNG[0]+x,GANTUNG[1]+y,1.)); return a,(ka.dunia(q[0],q[1]) if hasattr(ka,'dunia') else None)
def kartu_dari(ka,Q): d=np.asarray(Q,float)-ka.P; k2=ka.k**2; return float(d@ka.u)/k2*ka.flip+16,float(d@ka.v)/k2+ka.y0
PJG=9.6                                                                                            # the longest an arm may get (its own length is 8.4): arms never stretch like rubber
def raih_titik(p,sd,T):
    """where the hand really gets when it reaches for T (card px), in the torso's own px"""
    Mi=np.linalg.inv(torso(p)@T_(0,-p.get('shrug',0.))); S=np.array(SHOULDER[sd],float); H=(Mi@np.array((*T,1.)))[:2]; d=H-S; L=math.hypot(*d); return S,S+d*min(1.,PJG/(L+1e-9)),L
def lengan(f,R0,D,p,sd,T,shade=1.,siku=0.,atas=True):
    """arm sd from its shoulder towards T (card px). A target nearer than the arm is long bends the elbow; siku: to which side"""
    M0=R0@torso(p)@T_(0,-p.get('shrug',0.)); S,H,L=raih_titik(p,sd,T); d=H-S; l0=math.hypot(*d); d/=l0+1e-9; n=np.array((-d[1],d[0])); UA,FA=4.6,3.8; k=max(1.,l0/(UA+FA)); ua,fa=UA*k,FA*k; q0=(ua*ua-fa*fa+l0*l0)/(2*l0+1e-9); h=math.sqrt(max(0.,ua*ua-q0*q0)); E=S+d*q0+n*h*(1 if siku>=0 else -1)
    for bg,a,b,y0,y1 in(('atas',S,E,18.,22.6),('bawah',E,H,22.6,26.4)):
        if bg=='atas' and not atas: continue
        q=D[f'tangan-{SIDE[sd]}-{bg}']; an=math.atan2(-(b-a)[0],(b-a)[1]); l=math.hypot(*(b-a)); g=max(.9,l/(y1-y0)); tempel(f,q[0],M0@T_(*a)@R_((0,0),an)@np.diag([1.,g,1.])@T_(-ELB[sd][0],-y0)@T_(q[2],q[3])@np.diag([1/q[1],1/q[1],1.]),shade,False)
TLUKA,TNODA=13.,31.71                                                                              # his scratches from the fall; the moment his blood lands on her cheek
def gambar(f,cam,nm,ka,p,t,hd=False,angin=0.,naik=0.):
    """draws somebody on layer f. p: pose in the rig's own words, plus darah (0..1 blood on the arm), syal, ayun. angin: hair blown back. naik: hair pulled up (0..1)"""
    R0=ka.M(cam); root=R0@jongkok(p.get('sq',0.)); sw=p.get('rambut',0.); hair=lambda d: .42*math.tanh(2.4*(sw*(1+1.4*d)+.04*sin(2*pi*(t-d)/1.9)-angin*(1+.30*sin(9.1*(t-d))+.16*sin(14.7*(t-d)))))
    q={**p,'M':root,'flop':p.get('flop',0.)-1.6*naik}; D=dict(D_(nm,hd)); e=p.get('expr','normal'); c=p.get('blink',0.); kl=p.get('kelopak'); bulu=None
    if kl is None and e=='normal': kl=((2-3*p.get('open',0.))/5,0.)
    if kl is not None and e!='kedip-mata':                                                         # two lids, one for every eye, that can turn: sad, sharp, tired
        kl=(*kl,*kl) if len(kl)==2 else kl; f_=lambda k,s: (int(round(100*max(0.,min(1.,k+(1-k)*min(1.,c))))),int(round(100*s*(1-.55*min(1.,c))/2))*2); L_,M_,bulu=rupa.kelopak(nm,*f_(kl[0],kl[1]),*f_(kl[2],kl[3])); D['lid:'+e]=L_; D['mata']=rupa.potong_mata(D['mata'],M_); q.update(blink=0.,open=1.); y=None
        if 'lid' in D: D.pop('lid')
    else: y=None if D.get('lid:'+e) is not None and e!='normal' else min(7.5,3+5*c)          # lashes only where the eye is open the plain way
    o=rupa.tempelan(nm,None if y is None else int(round(y*2)),bool(p.get('luka',nm=='Raey' and t>TLUKA)),int(p.get('noda',nm=='Mia' and (t>TNODA)*(1+(t>TNODA+1.5)+(t>TNODA+5.)))))
    if o: D['kacamata']=_hd(o) if hd else o
    if p.get('darah'): D['tangan-kanan-atas'],D['tangan-kanan-bawah']=rupa.lengan_luka(nm,max(1,int(p['darah']*12)),hd)
    hh=2.6*max(0.,abs(p.get('head',0.))-.18)                                                      # a head that is bent far must not sink into the scarf: the scarf gives way
    if hh>0 and nm=='Raey': g_,s_,x_,y_=D['aksesoris']; D['aksesoris']=(g_,s_,x_,y_+hh)
    if 'ekor' in D: syal(f,root,D,p,t,ka,angin,naik)
    G=[(sd,kartu_dari(ka,T) if len(T)==3 else T) for sd,T in(p.get('pegang') or {}).items()]; A=D
    if G: D={k:v for k,v in D.items() if not any(k.startswith('tangan-'+SIDE[sd]) for sd,_ in G)}
    for sd,T in G:
        if sd=='R' or p.get('Lbawah'): lengan(f,root,A,p,sd,T,.86 if sd=='R' else .97,p.get('siku'+sd,-1. if sd=='R' else 1.))                               # the far arm stays the back layer
    if bulu is not None: D['brow:'+e]=bulu; D.pop('poni',None); q['brow']=0.
    rig2.draw(f,D,q,0,0,8. if not hd else 20.,1,hair=hair)
    for sd,T in G:
        if sd=='L' and not p.get('Lbawah'): lengan(f,root,A,p,'L',T,1.,p.get('sikuL',1.))
    if nm=='Mia' and not p.get('tanpa_lentera'): a,_=lentera(ka,p,t,angin); l=_hd(rupa.LENTERA) if hd else rupa.LENTERA; tempel(f,l[0],root@torso(p)@T_(*GANTUNG)@R_((0,0),a)@T_(l[2],l[3])@np.diag([1/l[1],1/l[1],1.]),1.,False)
def bayang_tokoh(nm,ka,p,t,L,k=.6,y0=0.,angin=0.,lembut=5.):
    """the shadow somebody throws on the floor from lamp L (x,y,z), in the shape of the pose"""
    L=np.array(L,float)
    def f(D,Z,cam,ud):
        h,w=D.shape[:2]; h2,w2=h//2,w//2; c=cam.ukuran(w2,h2); W3=np.stack([ka.u*ka.flip,ka.v,ka.P-ka.u*16*ka.flip-ka.v*ka.y0],1); E=np.array([0,0,1.]); wy=W3[1]-L[1]*E; num=L[:,None]*wy[None]+(W3-L[:,None]*E[None])*(y0-L[1]); K_=np.array([[c.F,0,w2/2],[0,c.F,h2/2],[0,0,1.]]); M=K_@c.R@(num-c.C[:,None]*wy[None])
        if (M@np.array((16,20,1.)))[2]<0: M=-M
        class Q: pass
        q=Q(); q.M=lambda cam_: M; q.bawah=turun(ka); q.dunia=ka.dunia; q.r0=ka.r0; l=lapis(w2,h2); p2={**p,'pegang':{sd:(kartu_dari(ka,T) if len(T)==3 else T) for sd,T in p['pegang'].items()}} if p.get('pegang') else p; gambar(l,c,nm,q,p2,t,False,angin); a=l[...,3]/255
        ys=np.where(a[::4].any(1))[0]
        if not len(ys): return
        a=cv2.GaussianBlur(a,(0,0),lembut*w/1920); a=cv2.resize(a,(w,h),interpolation=cv2.INTER_LINEAR); _bayang(D,Z,a,cam.R,cam.C,cam.F,float(y0),float(k))
    return f
@njit(**J)
def _bayang(D,Z,a,R,C,F,y0,k):
    H,W=D.shape[0],D.shape[1]
    for y in range(H):
        dy=y+.5-H/2
        for x in range(W):
            if a[y,x]<.01: continue
            dx=x+.5-W/2; ry=R[0,1]*dx+R[1,1]*dy+R[2,1]*F
            if ry<=1e-4: continue
            z=(y0-C[1])/ry*F
            if abs(z-Z[y,x])>4.+z*.03: continue
            q=1-a[y,x]*k; D[y,x,0]*=q; D[y,x,1]*=q; D[y,x,2]*=min(1.,q*1.06)
def kedip(t,*T):
    b=0.
    for a in T: u=(t-a)*60; b=max(b,min(1,(u+1)/4) if u<4 else 1. if u<6 else max(0.,1-(u-5)/5)) if u>=0 else b
    return b
def orang(nm,ka,p,t,angin=0.,naik=0.,gain=1.,tint=(1,1,1),op=1.):
    """somebody as a thing to hand to bingkai"""
    def f(D,Z,cam,ud):
        z=float(cam.R[2]@(ka.P-cam.C))
        if z<4: return
        l=lapis(cam.w,cam.h); gambar(l,cam,nm,ka,p,t,cam.F/z*ka.k>14.4*cam.w/1920 and cam.w>1000,angin,naik); b=sinari(l,cam,ka,ud,gain=gain,tint=tint)
        if b:
            x0,x1,y0,y1=b; r=l[y0:y1,x0:x1]; q=Z[y0:y1,x0:x1]; a=r[...,3:]/255*op*(q>z-6)[...,None]; d=D[y0:y1,x0:x1]; d*=1-a; d+=r[...,:3]*op*(q>z-6)[...,None]; q[(a[...,0]>.5)]=z
            if getattr(ud,'diam',None) is not None: ud.diam[y0:y1,x0:x1][a[...,0]>.35]=1
            if nm=='Mia' and not p.get('tanpa_lentera'):
                q=cam.p(lentera(ka,p,t,angin)[1])
                if q and q[2]>4 and Z[min(cam.h-1,max(0,int(q[1]))),min(cam.w-1,max(0,int(q[0])))]>q[2]-8: s=cam.F/q[2]; cahaya_bulat(D,q[0],q[1],min(s*7,cam.w*.3),(255,176,70),.42*op); cahaya_bulat(D,q[0],q[1],min(s*2.4,cam.w*.2),(255,236,180),.5*op)
    return (tuple(ka.P-v3(0,16,0)),f)
