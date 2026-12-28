"""how they move: time curves, the run, the monster"""
from tokoh import *
def ss(u): u=max(0.,min(1.,u)); return u*u*(3-2*u)
def keluar(u,p=3.): u=max(0.,min(1.,u)); return 1-(1-u)**p
def masuk(u,p=3.): return max(0.,min(1.,u))**p
def lentur(u,k=1.5): u=max(0.,min(1.,u)); return 1+(k+1)*(u-1)**3+k*(u-1)**2
E_=dict(s=ss,o=keluar,i=masuk,b=lentur,l=lambda u: max(0.,min(1.,u)))
def K(t,*Q):
    """(time, value[, ease to get there]) for numbers and tuples"""
    if t<=Q[0][0]: return Q[0][1]
    for a,b in zip(Q,Q[1:]):
        if t<b[0]:
            u=E_[b[2] if len(b)>2 else 's']((t-a[0])/(b[0]-a[0])); f=lambda p,q: p+(q-p)*u; return tuple(f(p,q) for p,q in zip(a[1],b[1])) if isinstance(a[1],tuple) else f(a[1],b[1])
    return Q[-1][1]
def pose(t,*Q):
    """(time, dict[, ease]): every word is carried on until it changes"""
    L={}
    for q in Q:
        for k,v in q[1].items(): L.setdefault(k,[]).append((q[0],v,q[2] if len(q)>2 else 's'))
    return {k:K(t,*v) for k,v in L.items()}
def kata(t,*Q):
    n=None
    for a,b in Q: n=b if t>=a-1e-6 else n
    return n
# both pupils ALWAYS move by the same amount and sit against an edge of the eye, like in Ray's frames: anything else looks cross-eyed
PUPIL=dict(C=(0,0),KANAN=(0,0),KIRI=(-4,0),TENGAH=(-2,0),BAWAH=(0,1),BAWAHKIRI=(-4,1),BAWAHTENGAH=(-2,1),ATAS=(0,-1),ATASKIRI=(-4,-1),ATASTENGAH=(-2,-1))
def mata(t,*Q):
    """(time, name): from that frame on, at once"""
    x,y=PUPIL[kata(t,*Q)]; return dict(look=x,looky=y)
G=dict(X=6.6,duty=.35,lift=3.7,fc=.14,fo=.85,fs=1.35)
def lari(ph,lean=0.,**k):
    """the run Ray approved, longer steps. ph: 1 = both feet once; the left foot comes down at whole numbers"""
    a=2*pi*(ph%1); p=dict(rise=.35-1.45*cos(2*a-2.39),depth=1); stride(p,'L',ph,**G); stride(p,'R',ph+.5,**G)
    p.update(lean=.19+lean+.03*cos(2*a-1.2),head=-.07-lean*.6-.035*cos(2*a-2.2),heady=.5*cos(2*a-3.2),headx=.4,armL=.95*cos(a-.1),armR=-.95*cos(a-.1),elbL=-1.35-.25*cos(a-.6),elbR=-1.35+.25*cos(a-.6),shrug=.3*cos(2*a-2.6),flop=.35*cos(2*a-3.6),brow=-.3,rambut=.09*sin(2*a-2.2)); p.update(k); return p
