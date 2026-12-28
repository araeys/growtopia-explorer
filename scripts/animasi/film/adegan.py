"""HOLD ON, the whole voice-over (99.73 s). This file: the list of shots and how one frame is drawn. The shots: adegan1.py (0-12.78), adegan2.py (-56.6), adegan3.py (-99.73)"""
from adegan1 import *; import adegan1
from adegan2 import *; import adegan2
from adegan3 import *; import adegan3
AKHIR=99.73
CUT=adegan1.CUT+adegan2.CUT+adegan3.CUT
CUT=[(n,a,(CUT[i+1][1] if i+1<len(CUT) else AKHIR)) for i,(n,a) in enumerate(CUT)]
FN={n:globals()[n] for n,_,_ in CUT}; A0={n:a for n,a,_ in CUT}
def shot(t): return next((n for n,a,b in CUT if a<=t+1e-6<b),CUT[-1][0])
def laju(q,t,a0,b0):
    """how fast the picture moves (px of 1920 per frame) where the people are"""
    cam=q['cam']; x,y=max(a0,t-.5/60),min(b0-1e-4,t+.5/60)
    if y-x<1e-3: return 0.
    c0,c1=cam(x),cam(y); d=q.get('jarak') or q['fokus'][0]; m=0.
    for u,v in((-.33,-.3),(.33,-.3),(-.33,.3),(.33,.3)):
        P=di_layar(c1,u,v,d); p=c0.p(P); m=max(m,math.hypot(p[0]-960-u*1920,p[1]-540-v*1080)*(1/60)/(y-x)) if p else 200.
    return m
def lukis(t,s,w,h,cepat,mb=True):
    q=FN[s](t); hid=q.get('sembunyi',()); u=dict(sembunyi=hid,rendah=q.get('rendah',.10),redup=q.get('redup',1.)); u.update({k:q[k] for k in('amb','kabut','bulan','tebal','obor') if k in q}); ud=udara(t,q.get('lampu',[])+q.get('lampu_m',[]),**u); ud.mon=udara(t,q.get('lampu',[]),**u) if q.get('lampu_m') else ud
    gy=lambda x: goyang(q['cam'],x,q.get('ayun',0.)); c=gy(t); ud.diam=np.zeros((h,w),np.uint8); D,Z=bingkai(c,ud,q['lain'],q.get('bayang',()),t,w,h,hid,saring=q.get('saring'),sinar_k=q.get('sinar_k',1.),siluet=q.get('siluet',())); f=q.get('fokus')
    if f and not cepat: m=getattr(ud,'tajam',None); fokus(D,Z if m is None else np.where(m,0,Z),f[0],f[1],f[2],f[3]*w/1920)
    a0=A0[s]; dt=1/60
    if mb and q.get('mb') and not cepat: gerak(D,Z,gy(t-dt) if t-dt>=a0 else gy(a0),gy(t) if t-dt>=a0 else gy(a0+dt),q['mb'],ud.diam)
    for p in q.get('post',()): p(D,Z,c)
    return D,q
def frame(n,w=W,h=H,cepat=False):
    """frame n of the film at 60 fps. Fast moves (flag akum) are drawn several times inside the frame and averaged: real motion blur on everything, people too"""
    t=n/60; s=shot(t); a0=A0[s]; b0=next(b for m,a,b in CUT if m==s); N=1
    if not cepat:
        q=FN[s](t)
        if q.get('akum'):
            v=laju(q,t,a0,b0); sh=.5+.38*ss((v-24)/60); m=max(v,q.get('gesit',0.))*sh; N=1 if m<6 else int(min(16,max(3,math.ceil(m/6.5))))
    if N==1: D,q=lukis(t,s,w,h,cepat)
    else:
        S_=np.zeros((h,w,3),np.float32)
        for i in range(N): D,q=lukis(min(b0-1e-4,max(a0,t+((i+.5)/N-.5)*sh/60)),s,w,h,cepat,False); S_+=np.minimum(D,900)
        D=S_/N
    return akhir(D,n,q.get('bloom',.60),q.get('vig',1.),q.get('putih',0.),q.get('gelap',0.))
