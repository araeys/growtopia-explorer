"""everything that goes on while he holds her hand (24.68 - 76.7): where the hands are, how she swings, how both of them breathe. The shots only add a camera and faces"""
from alat import *
from tangis import air
import adegan1 as A1
TG=24.68; SLIP=38.47; TF=73.22                                                                       # the hand closes; she slips a little; the blast
PUKUL+=[(TG,1.0,1),(SLIP,.55,-1),(TF,1.9,1)]
def seret(t): return K(t,(24.6,0.),(24.80,3.2,'o'),(25.7,1.2),(38.44,1.2),(38.62,6.,'o'),(39.7,5.),(61.9,5.),(62.5,7.,'o'),(63.5,6.),(73.2,6.),(73.5,11.,'o'),(75.0,10.))          # how far he has been pulled over the edge
def Pr(t): s=seret(t); q=v3(245.5-K(t,(24.4,7.),(25.0,7.),(26.6,0.))-.62*s*(t>30),-9.5,-33.5); return putar(q,miring(t)) if t>TF else q
def condong(t): return K(t,(24.4,.45),(24.95,.42),(26.6,0.))+.012*seret(t)*(t>30)                    # how far his chest hangs down
def arah(t): return v3(*K(t,(24.4,(-5.,8.0)),(24.9,(-5.,8.0)),(26.6,(-6.,7.4)),(38.45,(-6.,7.4)),(38.62,(-5.,8.2),'o'),(62.,(-5.2,8.)),(73.2,(-5.2,8.)),(73.4,(-4.2,8.6),'o'),(76.6,(-4.2,8.6))),-1.)
def bahu(ka,p,sd='R'): return ka.dunia(*(torso(p)@T_(0,-p.get('shrug',0.))@np.array((*SHOULDER[sd],1.)))[:2])
@functools.lru_cache(4096)
def _H(t): c=Kam.lihat((205,4,-130),(238,2,-30)); ka,p,kb,q=duo(c,t); return tuple(np.array(p['pegang']['R']))
def Hh(t): return np.array(_H(round(t,3)))
PIV=v3(304,14,0)
def miring(t): return K(t,(TF,0.),(TF+.16,.13,'o'),(TF+.42,.09),(74.9,.12),(76.6,.17),(77.0,.22))                       # the blast: the stump hangs at an angle
def putar(P,a): q=np.array(P,float)-PIV; return PIV+v3(q[0]*cos(a)+q[1]*sin(a),-q[0]*sin(a)+q[1]*cos(a),q[2])
AYUN=[(24.70,.40),(29.98,.13),(30.95,.15),(38.47,.12),(62.2,.05),(73.22,.34)]
def swM(t): return -.35+sum(a*math.exp(-.62*(t-T))*sin(2*pi*.46*(t-T)) for T,a in AYUN if t>T)+.012*sin(t*1.7)
def darah(t): return K(t,(25.2,.12),(31.4,.55),(34.2,1.))                                              # it has reached his fingers when she sees it
GEMETAR=((44.9,49.9,1.),(50.,53.,.5),(73.4,76.6,1.2))
def getar(t): return sum(k*K(t,(a,0.),(a+.3,1.),(b-.3,1.),(b,0.)) for a,b,k in GEMETAR if a<=t<=b)*.28*sin(2*pi*6.1*t)*(.6+.4*sin(t*2.3))   # his arm gets tired: only the hand, never the camera
def duo(c,t,r={},m={},P=None,roll=-1.47,xy=(30.,9.2),sw=None):
    """-> card and pose of Raey, card and pose of Mia. Her hand hangs where his arm ends, so neither arm ever gets longer"""
    ka=Kartu(c,Pr(t) if P is None else P,roll=roll-(miring(t) if t>TF else 0.),flip=-1,pusat=True,pitch=rebahan(c)); n=napas(t,.62)
    p=dict(lean=-.25+.02*n+condong(t),head=-.65-.02*n-.8*condong(t),legL=.10,legR=-.12,footL=.9,footR=.7,armL=-.35+.03*n,elbL=-.9,darah=darah(t),rambut=.03*sin(t*1.3)); [p.__setitem__(k,p.get(k,0.)+v) if k in('lean','head') else p.__setitem__(k,v) for k,v in r.items()]
    a_=arah(t); H=bahu(ka,p)+di_kartu(ka,a_[0]+.5*getar(t),a_[1]+getar(t),a_[2]); d=di_kartu(ka,a_[0],a_[1]); d/=-np.linalg.norm(d); p['pegang']={'R':tuple(H+d*.6)}
    s=swM(t) if sw is None else sw; kb=P_dari(c,H,xy,s,1,False); q=dict(armL=.45+.05*n+.8*(s+.35),elbL=.3,legL=.22+.10*sin(t*1.9)+.5*(s+.35),legR=-.18+.10*sin(t*1.9+1.)+.5*(s+.35),footL=.5,footR=.35,liftL=-.3,liftR=-.4,head=-.25,open=.33,shrug=1.,rambut=.05*sin(t*1.5)+.3*(s+.35)); [q.__setitem__(k,q.get(k,0.)+v) if k in('lean','head') else q.__setitem__(k,v) for k,v in m.items()]
    q['pegang']=dict(R=tuple(H-d*.6)); return ka,p,kb,q
def muka_dunia(ka,p,x=19.,y=7.): return ka.dunia(*(torso(p)@T_(p.get('headx',0),p.get('heady',0))@R_(NECK,p.get('head',0.))@np.array((x,y,1.)))[:2])
@functools.lru_cache(20000)
def _ttk(t,yaw,pitch): c=bidik((238,0,-32),14.,yaw,pitch); ka,p,kb,q=duo(c,t); return tuple(muka_dunia(ka,p)),tuple(muka_dunia(kb,q)),tuple(np.array(p['pegang']['R'])),tuple(ka.r0),tuple(ka.d0)
def ikut(siapa,yaw=0.,pitch=0.,dx=0.,dy=0.,lembut=.07,diam=None):
    """a target for the camera: his face (R), hers (M), the hands (H) or the middle of both (RM). It follows a little late and soft, so a jerk stays visible"""
    def f(t):
        o=np.zeros(3)
        for i in range(-3,4):
            q=[np.array(v) for v in _ttk(round((diam or t)+i*lembut,2),round(yaw,2),round(pitch,2))]; o+={'R':q[0],'M':q[1],'H':q[2],'RM':(q[0]+q[1])/2}[siapa]+q[3]*dx+q[4]*dy
        return tuple(o/7)
    return f
def fok(c,T,dekat=24.,jauh=330.,k=.72,r=12.): d=float(c.R[2]@(np.array(T,float)-c.C)); return d+dekat,d+jauh,k,r
def tetes_tangan(c,t,t0,y1=200.,s=.95):
    """a drop of his blood: swells under the two fists, lets go, falls. It hangs on the hand until it falls"""
    q=t-t0
    if not -.30<=q<1.3: return None
    ka,p,kb,m=duo(c,min(t,t0)); P=np.array(p['pegang']['R'])+di_kartu(ka,-.6,1.7,-7.); y=P[1]+max(0.,q)**2*.5*330
    if y>P[1]+y1: return None
    g=ss((q+.30)/.26); return ((P[0],y,P[2]),lambda D,Z,cam,ud: papan(D,Z,cam,ud,_titis('#a8182a'),(P[0],y+1.2*g,P[2]),s*(.35+.65*g),1.,0,1,amb=.95))
def ciprat(c,t,t0,t1):
    """the wound opens when she lets herself fall back: drops fly off his forearm, one of them lands on her cheek at t1"""
    if not t0<=t<t1+.5: return []
    ka,p,_,_=duo(c,t0); _,_,kb,q=duo(c,t1); A_=(bahu(ka,p)*.45+np.array(p['pegang']['R'])*.55)-ka.n0*7; B_=muka_dunia(kb,q,22.8,9.4)-kb.n0*7; L=[]; T=t1-t0; g=340.
    for i,(ax,ay,az,te,sz) in enumerate(((0,0,0,0.,1.),(-5,-5,1,.03,.7),(3,-9,-2,.05,.55),(-9,3,2,.02,.5),(5,4,0,.08,.6))):
        u=t-t0-te
        if u<0 or (i==0 and t>=t1): continue
        V=(B_-A_+v3(ax,ay,az)*(i>0))/T; V[1]-=.5*g*T; P=A_+V*u; P[1]+=.5*g*u*u
        if P[1]<A_[1]+90: L.append((tuple(P),lambda D,Z,cam,ud,P=P,sz=sz: papan(D,Z,cam,ud,_titis('#b01c2c'),P,sz,1.,0,1,amb=.95)))
    return L
def gantung(c,t,r={},m={},angin=0.,**k):
    """the things to draw"""
    ka,p,kb,q=duo(c,t,r,m,**k); T=np.array(p['pegang']['R']); f=lengan_saja(ka,p,t,p['pegang']['R']); fl=lentera(kb,q,t,angin)[1]
    L=[orang('Raey',ka,p,t,angin),orang('Mia',kb,q,t,angin),(tuple(T-c.R[2]*9),f[1]),rantai(t,-.10*math.exp(-.4*max(0,t-24.6))*cos(2*pi*.5*(t-24.6))-.02+(.25*math.exp(-.7*(t-TF))*sin(3.1*(t-TF)) if t>TF else 0),.07,Q0=putar((RX,RY,RZ),miring(t)) if t>TF else None)]
    return L,ka,p,kb,q,(fl[0],fl[1]-2,fl[2]-15,(2.3,1.12,.36),88.)
def lampu_gantung(k=1.,b=1.): return [(196,-44,-96,(1.35*k,1.16*k,1.02*k),200.),(292,-60,-6,(.20*b,.95*b,1.05*b),150.),(214,40,30,(.10*b,.5*b,.9*b),170.)]
HID=('dekat','depan','depan_atap','jembatan')
def tetes(t,t0,A_,y1,warna='#a8182a',s=.9):
    """one drop: hangs for a moment, falls"""
    q=t-t0
    if not 0<=q<1.2: return None
    y=A_[1]+max(0,q-.12)**2*.5*330
    if y>y1: return None
    return ((A_[0],y,A_[2]),lambda D,Z,cam,ud: papan(D,Z,cam,ud,_titis(warna),(A_[0],y,A_[2]),s,1.,0,1,amb=.95))
@functools.lru_cache(None)
def _titis(w): c=rupa.warna(w)[:3]; a=np.zeros((3,1,4),np.uint8); a[:]=(*c,255); a[0]=tuple(min(255,int(v*1.35)) for v in c)+(255,); return gam(a,.55,False)
def kerikil(t,t0,n=8,seed=5,P=(250,2,-20),k=(2,6),v=(10,50),lama=.25): return ((P[0],P[1]+20,P[2]),lambda D,Z,cam,ud: Puing(seed,t0,n,P,(-.4,-.2,-.1),v,.6,300.,(8,2,14),(JEM,COB),k,None,lama)(D,Z,cam,ud,t))
def bayangan_tidur(P): return [(P[0]+8,P[2]+1,15,6,.72,-2.)]

def tunggul(t,a,geser=(0,0,0),op=1.):
    """the stump of the bridge with its beam, turned by a round the place where it joins the cliff (for when it breaks)"""
    def f(D,Z,cam,ud):
        r=lambda V: v3(V[0]*cos(a)+V[1]*sin(a),-V[0]*sin(a)+V[1]*cos(a),V[2]); g_=np.array(geser,float)
        Q=[(-(cam.R[2]@(O+U/2+V/2-cam.C)),g,O,U,V,k) for g,O,U,V,tag,k in bangun().Q if tag in('jembatan2','balok')]
        for _,g,O,U,V,k in sorted(Q,key=lambda q:q[0]):
            k=dict(k)
            if k.get('N') is not None: k['N']=tuple(r(k['N']))
            quad(D,Z,cam,g,r(O-PIV)+PIV+g_,r(U),r(V),ud,**k)
    return ((290,20,60),f)
