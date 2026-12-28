"""Records the film for After Effects: runs the film's own shot functions frame by frame, but writes down WHAT is placed WHERE instead of painting it.
python -X utf8 ae/rekam.py [shots...]  -> _cache/ae/<shot>.pkl"""
import os,sys; [os.environ.setdefault(k,'1') for k in('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS')]
AKAR=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(AKAR); sys.path.insert(0,AKAR)
import math,pickle,hashlib,functools,numpy as np
import adegan as F,ruang,set_gua,panggung,tokoh,gerak,efek,bayang,alat,tangis,pegangan,adegan1,adegan2,adegan3,rupa,rig2,assets as A_
from math import sin,cos,pi,atan2,tanh
MOD=[ruang,set_gua,panggung,tokoh,gerak,efek,bayang,alat,tangis,pegangan,adegan1,adegan2,adegan3,F]; KEL_=AKAR+'/_cache/ae'; os.makedirs(KEL_+'/tex',exist_ok=True)
def ganti(n,f):
    for m in MOD:
        if hasattr(m,n): setattr(m,n,f)
R=[]; K=[None]; CT={}
def catat(jenis,d,key=None):
    k=(K[0],) if key is None else key; b=(jenis,k); j=CT.get(b,0); CT[b]=j+1; R.append((jenis,(*k,j),d))
# ---- pictures get a name: (family, number)
TEX={}; SIMPAN={}
def nama_tex(g):
    i=id(g)
    if i not in TEX:
        a=g.tex[:g.h*g.w].reshape(g.h,g.w,7); h=hashlib.md5(np.round(a).astype(np.int16).tobytes()).hexdigest()[:10]; TEX[i]=(('x_'+h,0),g); simpan(('x_'+h,0),a)
    return TEX[i][0]
def daftar(g,nm):
    if id(g) not in TEX: TEX[id(g)]=(nm,g); simpan(nm,g.tex[:g.h*g.w].reshape(g.h,g.w,7))
    return g
def simpan(nm,a):
    p=f'{KEL_}/tex/{nm[0]}@{nm[1]:03d}.npy'
    if not os.path.exists(p): t=p+f'.{os.getpid()}.npy'; np.save(t,a.astype(np.float32)); os.replace(t,p) if not os.path.exists(p) else os.remove(t)
_urutan=panggung.urutan; WN={}
@functools.lru_cache(None)
def urutan(n,emi=0.,warna=(1,1,1),dir_='Particles'):
    q=_urutan(n,emi,warna,dir_); w='ungu' if warna=='ungu' else hashlib.md5(repr(tuple(np.round(warna,2))).encode()).hexdigest()[:4]; [daftar(g,(f'{n}_{w}_{int(emi*100)}',i)) for i,g in enumerate(q)]; return q
ganti('urutan',urutan)
def bungkus_tex(mod,n,fam):
    o=getattr(mod,n); f=functools.lru_cache(None)(lambda i: daftar(o(i),(fam,i if isinstance(i,int) else 0))); ganti(n,f)
nE=len(efek.glob.glob(efek.SEQ+'Particles/ElectricStraight_*.png')); _sm=efek._sinar_merah; _pt=adegan3._petir
@functools.lru_cache(None)
def _sm_(i):
    g=_sm(i); a=g.tex[:g.h*g.w].reshape(g.h,g.w,7); a=np.tile(a,(1,3,1)); return daftar(efek.Gambar(np.zeros((*a.shape[:2],3),np.float32),a[...,3],a[...,4:]/np.maximum(a[...,3:4],1e-3)),('listrik-merah',i))
ganti('_sinar_merah',lambda i: _sm_(i%nE)); _pt2=functools.lru_cache(None)(lambda i: daftar(_pt(i),('petir-ungu',i))); ganti('_petir',lambda i: _pt2(i%nE))
@functools.lru_cache(None)
def _hitam(fr):
    c,a,e=efek._mon(fr); return daftar(efek.Gambar(np.zeros_like(c),a),('monster-hitam',fr))
ganti('_lentur_hitam',lambda fr,ph_: _hitam(fr))
for n_,m_,fam in(('_inti',efek,'sinar-inti'),('_bara',adegan2,'bara'),('_lentera',adegan3,'lentera'),('lubang',adegan1,'lubang-tembok')): o_=getattr(m_,n_); ganti(n_,functools.lru_cache(None)(lambda o_=o_,fam=fam: daftar(o_(),(fam,0))))
_mr=alat._mata_rantai; ganti('_mata_rantai',functools.lru_cache(None)(lambda i: daftar(_mr(i),('rantai-baut',0) if isinstance(i,slice) else ('rantai',i%4)))) if False else None
# ---- primitives
v3=ruang.v3
def quad(D,Z,cam,g,O,U,V,ud,op=1.,bias=0.,ulang=(1,1),N=None,two=True,amb=1.,dorong=None,tulis=True,cermin=False):
    if op<=.004: op=0.
    catat('quad',dict(g=nama_tex(g),O=np.array(O,float),U=np.array(U,float),V=np.array(V,float),op=float(op),amb=float(amb),w=g.w,h=g.h))
def papan(D,Z,cam,ud,g,P,s=1.,op=1.,roll=0.,flip=1,kaki=False,dorong=None,tulis=False,bias=0.,amb=1.):
    if op<=.004 or g is None: return
    catat('papan',dict(g=nama_tex(g),P=np.array(P,float),s=float(s),op=float(op),roll=float(roll),flip=1 if flip>0 else -1,kaki=bool(kaki),w=g.w,h=g.h))
ganti('quad',quad); ganti('papan',papan)
def pendar(P,r,col,k):
    f=lambda D,Z,cam,ud: catat('glow',dict(P=np.array(P,float),r=float(r),col=tuple(col),k=float(k)),('glow',tuple(int(c) for c in col),round(r) if False else 0)); return (tuple(P),f)
ganti('pendar',pendar); ganti('cahaya_bulat',lambda *a,**k: None)
ganti('aura',lambda P,r,k,col=(96,44,190): ((P[0]+.1,P[1],P[2]+14),lambda D,Z,cam,ud: catat('glow',dict(P=np.array(P,float)+cam.R[2]*12,r=float(r),col=col,k=float(k)),('aura',))))
_debu=efek.debu
def debu(t,t0,P,lama=.55,s=1.,op=.85,n='Debu',warna=(1.9,1.8,2.0),flip=1,kaki=True,naik=0.,emi=0.):
    q,g=_debu(t,t0,P,lama,s,op,n,warna,flip,kaki,naik,emi); f=lambda D,Z,cam,ud: g(D,Z,cam,ud); f.kunci=('debu',n,round(t0,4),1 if flip>0 else -1,round(float(s),3)); return q,f
ganti('debu',debu)
def asap_ungu(t,P,n=10,seed=1,r=(26,18,8),s=1.4,lama=1.1,op=.85,k=1.,naik=14.,pekat=False):
    urutan('DarkAsap',.25,(.62,.50,.80))
    def f(D,Z,cam,ud): catat('asap',dict(P=np.array(P,float),n=n,seed=seed,r=tuple(r),s=s,lama=lama,op=float(op*k),naik=naik,g=nama_tex(urutan('DarkAsap',.25,(.62,.50,.80))[0]),nf=len(urutan('DarkAsap',.25,(.62,.50,.80)))),('asap',seed))
    return [(tuple(P),f)]
ganti('asap_ungu',asap_ungu)
def puing_call(o,D,Z,cam,ud,t,dorong=None,op=1.):
    for i in range(o.n):
        q=t-o.t0[i]
        if q<0: continue
        P=o.P[i]+o.v[i]*(1-math.exp(-.55*q))/.55; P[1]=o.P[i][1]+o.v[i][1]*q+.5*o.g*q*q; a=o.w[i]*q; g=efek.keping(*o.G[i])
        if o.l is not None:
            y0=o.l-g.h*.30*o.s; A,B_,C=.5*o.g,o.v[i][1],o.P[i][1]-y0; d=B_*B_-4*A*C; th=(-B_+math.sqrt(d))/(2*A) if d>0 else 9.
            if q>th: vb=(B_+o.g*th)*.28; e=q-th; T=2*vb/o.g; f=lambda q_: (1-math.exp(-.55*q_))/.55; ex=min(e,T)*.5+max(0,1-math.exp(-7*max(0,e-T)))*.05; P=o.P[i]+o.v[i]*f(th)+o.v[i]*ex*.6; P[1]=y0-(vb*e-.5*o.g*e*e if e<T else 0); a=o.w[i]*(th+min(e,T)*.6)
        if cam.R[2]@(P-cam.C)<3 or P[1]>420: continue
        ids,k=o.G[i][1],o.G[i][2]; r=np.random.default_rng(o.G[i][0]); blk=int(ids[int(r.integers(len(ids)))]); catat('papan',dict(g=('puing',(blk,g.w,g.h)),P=P,s=float(o.s),op=float(op),roll=float(a),flip=1,kaki=False,w=g.w,h=g.h),('puing',o.G[0][0],i))
efek.Puing.__call__=puing_call
def keping_papan(*a): return efek.keping(*a)
# ---- the beasts
def gambar_monster(o,op=1.,amb=1.,dorong=None): return (tuple(o.P),lambda D,Z,cam,ud: catat('monster',dict(P=o.P.copy(),fr=o.fr,roll=o.roll,sq=o.sq,s=o.s,flip=o.flip,op=float(op),amb=amb,am=o.k[1],tr=o.k[2]),('monster',)))
efek.Monster.gambar=gambar_monster
def gambar_hantu(o,amb=1.):
    def f(D,Z,cam,ud):
        if o.op<=.02: return
        (x1,y1),(x2,y2)=bayang.MT[o.fr]; catat('hantu',dict(P=o.P.copy(),fr=o.fr,k=float(max(0,min(1,o.k))),s=o.s,roll=o.roll,flip=o.flip,op=float(o.op),sq=o.sq,ax=(x1+x2)/2,ay=(y1+y2)/2,dx=(x2-x1)/2),('hantu',))
    return (tuple(o.P),f)
bayang.Hantu.gambar=gambar_hantu
def punggung(t,P,s=2.,roll=0.,op=1.,fr=9):
    g=daftar(bayang._punggung(fr),('hantu-punggung',fr)); return (tuple(P),lambda D,Z,cam,ud: catat('papan',dict(g=nama_tex(g),P=np.array(P,float)+(cam.R[1]*cos(roll)-cam.R[0]*sin(roll))*s*(g.h/2-30),s=s,op=op,roll=roll,flip=1,kaki=False,w=g.w,h=g.h),('punggung',)))
ganti('punggung',punggung)
def sinar_beam(t,A,H_,k=1.,leb=1.):
    A,H_=np.array(A,float),np.array(H_,float)
    def f(D,Z,cam,ud):
        if k<=0: return
        i=int(t*24); [catat('sinar',dict(A=A,H=H_,k=min(1.,k),w=28*leb*ww,g=q),('sinar',m)) for m,(ww,q) in enumerate(((1.,('sinar-inti',0)),(1.35,('listrik-merah',i%nE)),(1.9,('listrik-merah',(i+3)%nE))))]; efek._inti(); _sm_(i%nE); _sm_((i+3)%nE)
    return (tuple(H_*.5+A*.5),f)
ganti('sinar_beam',sinar_beam)
ganti('lapisan',lambda D,n,t,k,col,flip=False,rot=0.,z=1.,x=0.,y=0.: catat('lapisan',dict(n=n,t=t,k=k,col=col),('lapisan',n)))
ganti('tunggul',lambda t,a,geser=(0,0,0),op=1.: ((290,20,60),lambda D,Z,cam,ud: catat('tunggul',dict(a=float(a),geser=np.array(geser,float)),('tunggul',))))
def bayang_tokoh(nm,ka,p,t,L,k=.6,y0=0.,angin=0.,lembut=5.): return lambda D,Z,cam,ud: catat('siluet',dict(nm=nm,L=np.array(L,float),k=float(k),y0=y0),('siluet',nm))
ganti('bayang_tokoh',bayang_tokoh)
# ---- people: the pose as the numbers of every joint
def kartu(ka): r,d=ka.r0,ka.d0; f=atan2(-r[2],r[0]); n=v3(sin(f),0,cos(f)); return dict(P=ka.P.copy(),yaw=f,pitch=atan2(d@n,d[1]),roll=atan2(float(ka.u@d),float(ka.u@r)),k=float(ka.k),flip=float(ka.flip),y0=ka.y0)
def _lengan(p,sd,T,siku):
    S,H_,L=tokoh.raih_titik(p,sd,T); d=H_-S; l0=math.hypot(*d); d=d/(l0+1e-9); n=np.array((-d[1],d[0])); UA,FA=4.6,3.8; k=max(1.,l0/(UA+FA)); ua,fa=UA*k,FA*k; q0=(ua*ua-fa*fa+l0*l0)/(2*l0+1e-9); h=math.sqrt(max(0.,ua*ua-q0*q0)); E=S+d*q0+n*h*(1 if siku>=0 else -1); o=[]
    for a,b,L0 in((S,E,4.6),(E,H_,3.8)): o+=[atan2(-(b-a)[0],(b-a)[1]),max(.9,math.hypot(*(b-a))/L0)]
    return o[0],o[1],math.hypot(*(E-S))/o[1],o[2]-o[0],o[3]/o[1]
def mulut_id(D,say,e):
    im='mouth:'+e if say is None and e!='normal' else 'say:'+(say or 'diam')
    if D.get(im) is None: return None
    return im,tuple(np.round(rig2.mouthmove(D,say,e),3).ravel()[[0,2,4,5]])
def pose_ke_sendi(nm,ka,p,t,angin=0.,naik=0.):
    g=lambda k,d=0.: p.get(k,d); sw=g('rambut'); hair=.42*tanh(2.4*(sw+.04*sin(2*pi*t/1.9)-angin*(1+.30*sin(9.1*t)+.16*sin(14.7*t)))); D=tokoh.D_(nm); e=p.get('expr','normal'); c=g('blink'); kl=p.get('kelopak'); o={}
    o.update(sq=g('sq'),pinggul=-g('rise'),badan=g('lean'),kx=g('headx'),ky=g('heady'),kepala=g('head'),bahu=-g('shrug'),rambut=hair*1.2,flop=g('flop')-1.6*naik,far=1.-.16*g('depth'),look=g('look')+0.,looky=g('looky')+D.get('dy:'+e,0),pupil=g('pupil'))
    G={sd:(tokoh.kartu_dari(ka,T) if len(T)==3 else T) for sd,T in(p.get('pegang') or {}).items()}
    for sd in 'LR':
        o['kaki'+sd]=g('leg'+sd); o['angkat'+sd]=-g('lift'+sd); o['sepatu'+sd]=g('foot'+sd)-g('leg'+sd)
        if sd in G: o['atas'+sd],o['atasS'+sd],o['sikuY'+sd],o['bawah'+sd],o['bawahS'+sd]=_lengan(p,sd,G[sd],p.get('siku'+sd,-1. if sd=='R' else 1.))
        else: o['atas'+sd],o['atasS'+sd],o['sikuY'+sd],o['bawah'+sd],o['bawahS'+sd]=g('arm'+sd),1.,4.5,g('elb'+sd),1.
    if kl is None and e=='normal': kl=((2-3*g('open'))/5,0.)
    im=None
    if kl is not None and e!='kedip-mata':
        kl=(*kl,*kl) if len(kl)==2 else kl; q=[]
        for k_,s_ in((kl[0],kl[1]),(kl[2],kl[3])): q+=[max(0.,min(1.,k_+(1-k_)*min(1.,c))),s_*(1-.55*min(1.,c))]
        o['alis']=None if nm=='Mia' else 'brow:'+e; o['bulu']=1.; y=None
    else:
        q=[max(0.,(6.3*c)/5.05) if c>.01 else 0.,0.]*2; im='lid:'+e if D.get('lid:'+e) is not None and e!='normal' else None; o['alis']='brow:'+e; o['bulu']=0.; y=None if im else min(7.5,3+5*c)
    o['kelopakL'],o['putarL'],o['kelopakR'],o['putarR']=q; o['kelopak_gbr']=im; o['alisY']=-g('brow') if o['bulu']==0. or nm=='Raey' else 0.
    if D.get(o['alis'] or '-') is None: o['alis']=None
    o['pipi']='blush:'+e if D.get('blush:'+e) is not None else None; o['mulut']=mulut_id(D,p.get('say'),e); o['luka']=float(bool(p.get('luka',nm=='Raey' and t>tokoh.TLUKA))); o['noda']=int(p.get('noda',nm=='Mia' and (t>tokoh.TNODA)*(1+(t>tokoh.TNODA+1.5)+(t>tokoh.TNODA+5.)))); o['bulu2']=None if y is None or nm!='Mia' else int(round(y*2)); o['darah']=max(1,int(p['darah']*12)) if p.get('darah') else 0
    if nm=='Raey':                                                                                # the scarf: joint after joint
        w=min(1.,angin*2.7+p.get('syal',0.)); h=tokoh.turun(ka)-g('lean'); lt=p.get('lantai'); hh=2.6*max(0.,abs(g('head'))-.18); o['syalY']=hh
        for q_,((a,n,wd),ax,ay,fr,ph0) in enumerate(zip(D['ekor'],(9.5,11.),(17.6,17.2),(2.3,1.9),(0.,1.7))):
            gg=.62+.38*max(w,naik); th=h+.10*q_*(1-w)+(1.62-.42*q_-h)*w; th=th+(pi*.93-.25*q_-th)*naik; A=.09+.30*w+.25*naik; L=n/5; pr=0.; N=tokoh.torso(p)@rig2.T_(ax,ay)
            for i in range(5):
                an=th+A*sin(2*pi*fr*(1 if w>.3 else .32)*t-i*1.05+ph0)*(i+1)/5*1.5+(h-th)*.05*i*(1-naik)
                if lt is not None: an=pr+tokoh._rebah(ka,N,L*gg,an-pr,lt); N=N@rig2.R_((0,0),an-pr)@rig2.T_(0,L*gg)
                o[f'syal{q_}{i}']=an-pr; pr=an
            o[f'syalP{q_}']=gg
    else: o['lentera']=tokoh.lentera(ka,p,t,angin)[0]; o['lenteraAda']=0. if p.get('tanpa_lentera') else 1.
    return o
def orang(nm,ka,p,t,angin=0.,naik=0.,gain=1.,tint=(1,1,1),op=1.):
    def f(D,Z,cam,ud):
        catat('orang',dict(nm=nm,ka=kartu(ka),p=pose_ke_sendi(nm,ka,p,t,angin,naik),op=op,terang=terang(cam,ka,ud)),('orang',nm))
        if nm=='Mia' and not p.get('tanpa_lentera'): catat('glow',dict(P=tokoh.lentera(ka,p,t,angin)[1],r=7.,col=(255,176,70),k=.42),('lentera',)); catat('glow',dict(P=tokoh.lentera(ka,p,t,angin)[1],r=2.4,col=(255,236,180),k=.5),('lentera-inti',))
    return (tuple(ka.P-v3(0,16,0)),f)
def terang(cam,ka,ud):
    """how bright the film paints somebody (mean over head and body), and how bright plain lamps would"""
    P=np.array([ka.dunia(x,y) for x in(9,16,23) for y in(5,16,27)]); u,v=ka.u/ka.k,ka.v/ka.k; N0=cam.C-ka.P; N0=N0/np.linalg.norm(N0); N0[1]-=.18; N=np.array([N0+u*(x-16)*ka.flip/11*.85+v*(y-13)/16*.30 for x in(9,16,23) for y in(5,16,27)]); N/=np.linalg.norm(N,axis=1,keepdims=True); o=np.empty((9,3),np.float32); tokoh._titik2(ud.LA,P,N,ud.amb,o); m=o.max(1,keepdims=True); L=tokoh.LANTAI; m2=L+(1.20-L)*(1-np.exp(-m*1.05)); h=o/(m+1e-6)*.52+.48; return (h*m2*np.array([.6,.2,.2]*3)[:,None]/3).sum(0)   # the face counts most
ganti('orang',orang)
def lengan_saja(ka,p,t,T,sd='R'):
    def f(D,Z,cam,ud): catat('lengan',dict(nm='Raey',sd=sd,ka=kartu(ka),p=pose_ke_sendi('Raey',ka,{**p,'pegang':{sd:T}},t),terang=terang(cam,ka,ud)),('lengan',))
    return (tuple(np.array(T)-0.),f)
ganti('lengan_saja',lengan_saja)
def air(c,t,t0,nm,ka,p,kiri=True,lama=1.15,besar=1.,jejak=1.1,lepas=None):
    q=t-t0
    if not 0<=q<.38+lama+jejak: return None
    A,M=tangis.alur(nm,ka,p,kiri); ss=gerak.ss; u=min(1.,max(0.,(q-.38)/lama)); f=.30*ss(u/.34)+.12*max(0.,min(1.,(u-.34)/.26))+.58*max(0.,(u-.60)/.40)**1.7; n=len(A)-1; ip=lambda s: np.array([np.interp(s*n,np.arange(n+1),A[:,i]) for i in(0,1)]); lpt=.38+lama; fd=1-ss((q-lpt)/jejak) if q>lpt else 1.; a_,b_=ip(max(0.,f-.04)),ip(min(1.,f+.04)); d=b_-a_
    def g(D,Z,cam,ud):
        catat('air',dict(nm=nm,A=A,f=float(f),pos=ip(f),arah=atan2(d[1],d[0]),r=.66*besar*(.25+.75*ss(q/.38)),fd=float(fd),ada=1. if u<1 else 0.,besar=besar),('air',nm,round(t0,3)))
    o=[((0,0,0),g)]
    if q>=lpt and q-lpt<.75:
        k2,p2=lepas or (ka,p); A2,M2=tangis.alur(nm,k2,p2,kiri); h=q-lpt; P=k2.dunia(*(M2@np.array((*A2[-1],1.)))[:2])+v3(0,.5*330*h*h,0); o.append(((0,0,0),lambda D,Z,cam,ud: catat('papan',dict(g=('air-jatuh',0),P=P,s=.62*besar,op=1.,roll=0.,flip=1,kaki=False,w=8,h=8),('airjatuh',nm,round(t0,3)))))
    return o
ganti('air',air)
def kunci_umum(f):
    if hasattr(f,'kunci'): return f.kunci
    c=f.__code__; d=f.__defaults__ or (); nm=c.co_varnames[c.co_argcount-len(d):c.co_argcount]; return (os.path.basename(c.co_filename),c.co_firstlineno,hashlib.md5(repr((c.co_names,[x for x in c.co_consts if not hasattr(x,'co_code')])).encode()).hexdigest()[:6],*[v for n,v in zip(nm,d) if n in('i','sz','sd','dx','a_','j') and isinstance(v,(int,float))])
class Ud: pass
def rekam(s):
    a,b=next((a,b) for n,a,b in F.CUT if n==s); n0,n1=math.ceil(a*60-1e-4),math.ceil(b*60-1e-4); O=dict(nama=s,n0=n0,n1=n1,cam=[],fr=[],lampu=[],luar=[])
    for n in range(n0,n1):
        t=n/60; q=F.FN[s](t); c0=q['cam'](t); c=alat.goyang(q['cam'],t,q.get('ayun',0.)); hid=q.get('sembunyi',()); u=dict(sembunyi=hid,rendah=q.get('rendah',.10),redup=q.get('redup',1.)); u.update({k:q[k] for k in('amb','kabut','bulan','tebal','obor') if k in q}); ud=panggung.udara(t,q.get('lampu',[])+q.get('lampu_m',[]),**u); ud.mon=ud; ud.diam=None
        O['cam'].append((*c0.C,c0.yaw,c0.pitch,c0.roll,c0.F,c.yaw-c0.yaw,c.pitch-c0.pitch,c.roll-c0.roll,c.F/c0.F)); R.clear(); CT.clear()
        for P,f in q['lain']: K[0]=kunci_umum(f); f(None,None,c,ud)
        for f in q.get('siluet',()): f(None,None,c,ud)
        for f in q.get('post',()): f(None,None,c)
        O['fr'].append(list(R)); O['lampu'].append([(tuple(map(float,l[:3])),tuple(map(float,l[3])),float(l[4])) for l in q.get('lampu',[])+q.get('lampu_m',[])])
        O['luar'].append(dict(bayang=[tuple(map(float,x)) for x in q.get('bayang',())],fokus=tuple(map(float,q['fokus'])) if q.get('fokus') else None,redup=q.get('redup',1.),obor=q.get('obor',1.),amb=q.get('amb',(.24,.29,.47)),kabut=q.get('kabut',(9,19,36)),bulan=q.get('bulan',(44,100,136)),rendah=q.get('rendah',.10),putih=q.get('putih',0.),gelap=q.get('gelap',0.),sinar_k=q.get('sinar_k',1.),mb=q.get('mb',0.),ayun=q.get('ayun',0.))); O['sembunyi']=tuple(hid) if n==n0 else tuple(sorted(set(O['sembunyi'])|set(hid)))
        if n==n0: O['sembunyi0']=tuple(hid)
        O['sembunyi1']=tuple(hid)
    pickle.dump(O,open(f'{KEL_}/{s}.pkl','wb')); return s,n1-n0,len({(j,k) for f in O['fr'] for j,k,_ in f})
if __name__=='__main__':
    from multiprocessing import Pool; import time; w=time.time(); S=sys.argv[1:] or [n for n,_,_ in F.CUT]
    if len(S)==1: print(rekam(S[0]),round(time.time()-w,1))
    else:
        with Pool(5) as p:
            for r in p.imap_unordered(rekam,sorted(S,key=lambda s:-next(b-a for n,a,b in F.CUT if n==s))): print(r,round(time.time()-w,1),flush=True)
