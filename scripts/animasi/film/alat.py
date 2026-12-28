"""tools for the shots: the voice as mouths, the heavy slow sway, hit-stop, camera keys, lamps, the chain, the two hands"""
import json
from bayang import *
# ---- the voice: suara/kata.json = every word with its time in the voice file -> Ray's five talking shapes (a e i u m) and his shouting mouth, about nine a second --------------------------------------
BIBIR={k:v.split() for k,v in dict(go='e u',dont='e u e',hah='a e',look='e u e',back='m a e',i='a i',looked='e u e',why='u a i',**{'is':'i','in':'i'},it='i e',faster='e a e',than='e a',us='a e',jump='i a m',now='e a u',hnngh='i e i',aagh='a T a',uhh='a u m',ow='a u',okay='u e i',mia='m i a',down='e a u',here='i e',ngh='i',im='a m',slipping='i e m i',raey='e i a',got='e a',you='i u',nnngh='i e i',other='a e',hand='a e',gimme='i m i',your='i u e',cant='e a e',reach='i e i',wait='u e i',arm='a e m',youre='i u e',bleeding='m i e i',yeah='i e a',noticed='e u i e',just='a i e',hold='u e u',on='a e',know='e u',what='u a e',talk='e a u',way='u e i',too='e u',much='m a i',hey='e i',at='a e',me='m i',tried='e a i',no='e u',dare='e a e',say='i e i',goodbye='u e m a i',to='u',**{'not':'e a e'},please='m i e i',come='a m',rraaaaaagh='a T',aaaah='a T',oof='u m',idiot='i e a e',absolute='a m e u',welcome='u e a m',hug='a u',the='e').items()}
TUKAR=dict(a='e',e='i',i='e',u='e',T='a',m='m')
def baris(no,mulai=(),keras=(),lewat=()):
    """one line -> mouths. keras: words that are shouted; mulai: extra (from, to, shapes) for breaths, sobs and laughs"""
    W_=[(a,b,re.sub('[^a-z]','',w.lower()),w) for n,w,a,b in KATA if n==f'{no:02d}' and not w.startswith('[') and not w.endswith(']')]; o=[]; W_=[(a,b,w,r) for a,b,w,r in W_ if w in BIBIR]
    for a,b,w,r in W_:
        if r in lewat or round(a,2) in lewat: continue
        q=list(BIBIR[w]); n=max(1,round((b-a)/.122))
        if w in keras or round(a,2) in keras: q=['T' if x=='a' else x for x in q]; q=q if 'T' in q else [*q[:1],'T',*q[1:]]
        while len(q)<n:                                                                          # a long word keeps moving: the open shape and its neighbour take turns
            k=max((i for i,x in enumerate(q) if x!='m'),key=lambda i: 'ieuaT'.index(q[i])+(.1*i if q[i] in 'aT' else 0),default=0); q=q[:k+1]+[TUKAR[q[k]],q[k]]+q[k+1:]
            if len(q)>60: break
        while len(q)>max(1,n+1): q.pop(min(range(len(q)),key=lambda i: 'ieumaT'.index(q[i])))
        o.append((a,b,q))
    return sorted(o+[(a,b,m.split()) for a,b,m in mulai])
def mulut(*B):
    B=sorted(sum(B,[])); o=[(0.,None)]
    for i,(a,b,q) in enumerate(B):
        o+=[(a-1/60+(b-a)*k/len(q),{'T':'teriak','-':'diam'}.get(x,x)) for k,x in enumerate(q)]
        if i+1==len(B) or B[i+1][0]-b>.07: o.append((b,'diam'))
    return o
import re
KATA=json.load(open(HERE+'/suara/kata.json',encoding='utf8'))
UR=mulut(baris(1,[(1.70,1.90,'a -'),(4.28,4.55,'a e -')],('back',3.38)),baris(3,[(13.02,13.56,'T a T a T'),(17.53,17.90,'a e')],('jump','now','aagh',18.64)),baris(5,(),(25.05,29.43)),baris(7,[(37.76,38.45,'i e a e i')],('noticed',39.67)),
  baris(9,[(50.12,50.92,'a - e - a -'),(53.56,53.80,'e a i')]),baris(11,[(66.80,67.06,'e -'),(67.20,67.64,'e i - e')],(65.46,66.58)),baris(13,(),(75.60,76.64)),baris(15,[(80.21,80.69,'a - e -')]),baris(17,[(89.97,90.50,'e a i e a')],(92.26,)))
UM=mulut(baris(2,[(6.33,6.45,'a e')],('back',7.93,'faster',9.21)),baris(4,[(20.97,21.33,'i e i')],('here',22.37,24.15)),baris(6,[(31.74,32.10,'a e'),(29.68,29.83,'e -')],(31.02,)),baris(10,[(61.52,62.08,'e i - i e')]),baris(14,[(79.27,79.91,'a m a - e m'),(80.47,81.24,'a - e - a')],('oof',)),baris(16,[(86.31,87.38,'e a i e a - e a'),(87.40,87.50,'e')],('idiot',)))
def omong(t,U,e='normal'):
    """the mouth now: between words the face keeps its own mouth, except faces whose mouth stands open"""
    s=kata(t,*U); return ('diam' if e in('teriak','kaget','hmm') else None) if s in(None,'diam') else s
# ---- power: the picture stands still for a moment when something hits, and the camera sways slowly and heavily afterwards. Never a jitter ------------------------------------------------------------------
def henti(t,T,h=.065,k=.36):
    """hit-stop: time stands (almost) still for h seconds after T and has caught up again at T+k"""
    if t<=T or t>=T+k: return t
    q=t-T; return T+q*.12 if q<h else T+h*.12+(k-h*.12)*((q-h)/(k-h))
PUKUL=[]                                                                                         # (time, strength, side): filled by the shots
def goyang(cam,t,jalan=0.):
    c=cam(t); p=y=r=z=0.
    for T,k,s in PUKUL:
        d=t-T
        if 0<=d<2.6: e=k*(1-math.exp(-16*d))*math.exp(-2.5*d); p+=.024*e*sin(2*pi*1.45*d+.35); y+=.014*s*e*sin(2*pi*1.12*d+.5); r+=.020*s*e*sin(2*pi*1.25*d+.2); z+=.055*k*math.exp(-3.2*d)*(1-math.exp(-26*d))
    if jalan: p+=jalan*.0042*sin(2*pi*1.05*t); y+=jalan*.0034*sin(2*pi*.63*t+1.); r+=jalan*.0046*sin(2*pi*.82*t+2.)
    return Kam(c.C,c.yaw+y,c.pitch+p,c.roll+r,c.F*(1+z),c.w,c.h)
# ---- camera keys -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def KC(*Q):
    """(time, eye, target, roll, F[, ease]) ... -> a camera for every moment"""
    def f(t): v=K(t,*[(q[0],(*q[1],*q[2],q[3],q[4]),*q[5:]) for q in Q]); return Kam.lihat(v[:3],v[3:6],v[6],v[7])
    return f
def jreng(u):
    """smooth but fast: leaves softly, is at its fastest after a quarter of the way, then a long landing"""
    u=ss(u); return 1-(1-u)**2.6
E_['j']=jreng
def bidik(T,S,yaw=0.,pitch=0.,roll=0.,F=1500.,sx=0.,sy=0.):
    """a camera that has T at sx,sy of the picture (0,0 = middle), S screen pixels per game pixel there"""
    k=Kam((0,0,0),yaw,pitch,roll,F); return Kam(np.array(T,float)-k.R[2]*F/S-(k.R[0]*sx*1920+k.R[1]*sy*1080)/S,yaw,pitch,roll,F)
def KB(*Q,maju=0.):
    """(time, target (a point or a function of the time), S, yaw, pitch, roll, F, (sx, sy)[, ease]) ... -> a camera for every moment. maju: how much it creeps in all the time (part per second)"""
    def f(t):
        v=K(t,*[(q[0],(*(q[1](t) if callable(q[1]) else q[1]),math.log(q[2]),q[3],q[4],q[5],math.log(q[6]),*q[7]),*q[8:]) for q in Q]); return bidik(v[:3],math.exp(v[3]+maju*(t-Q[0][0])),v[4],v[5],v[6],math.exp(v[7]),v[8],v[9])
    return f
# ---- the lids: a mood for this moment ----------------------------------------------------------------------------------------------------------------------------------------------------------
KEL=dict(biasa=(.27,0.),lebar=(.04,0.),sedih=(.24,.13),nangis=(.38,.17),takut=(.12,.12),tajem=(.30,-.13),marah=(.36,-.18),capek=(.42,.06),sakit=(.48,-.12),lembut=(.34,.05),heran=(.04,0.,.32,-.05),sinis=(.42,-.05,.24,-.11),lemes=(.50,.11))                 # never more than 10 degrees
def rasa(t,*Q):
    """(time, mood) ...: the lids turn from one to the next in 7 frames"""
    f=lambda n: (lambda v: v if len(v)==4 else (*v,*v))(KEL[n] if isinstance(n,str) else n); o=f(Q[0][1])
    for a,n in Q[1:]:
        if t>a: u=ss((t-a)/.12); o=tuple(p+(q-p)*u for p,q in zip(o,f(n)))
    return o
def muka(t,U,W_,P,B=(),e0='normal',kl=None,**k):
    """a face for this moment. W_: (time, one of Ray's faces) ...; P: (time, pupil) ...; B: blinks (a time, or (from, to) = eyes shut)"""
    e=kata(t,*(W_ or ((0,e0),))) or e0; b=kedip(t,*[x for x in B if not isinstance(x,tuple)])
    for x in B:
        if isinstance(x,tuple): b=max(b,min(1,max(0,(t-x[0])*60+1)/3,max(0,1-(t-x[1])*60/5)))
    d=dict(expr=e,say=omong(t,U,e),blink=b,**mata(t,*P))
    if kl: d['kelopak']=rasa(t,*kl)
    d.update(k); return d
def napas(t,f=.55,k=1.): return k*sin(2*pi*f*t)
def _raih(p,sd,tx,ty,k):
    """hand sd goes to tx,ty (torso px)"""
    UA,FA=4.5,3.5; x,y=SHOULDER[sd]; y-=p.get('shrug',0); dx,dy=tx-x,ty-y; D_l=max(1.3,min(UA+FA-.03,math.hypot(dx,dy))); al=math.atan2(-dx,dy); q=1 if sd=='L' else -1; b=math.acos(max(-1,min(1,(UA*UA+D_l*D_l-FA*FA)/(2*UA*D_l)))); g=math.acos(max(-1,min(1,(UA*UA+FA*FA-D_l*D_l)/(2*UA*FA)))); a,e=al+q*b,-q*(pi-g); p.setdefault('arm'+sd,0.); p.setdefault('elb'+sd,0.); p['arm'+sd]+=math.remainder(a-p['arm'+sd],2*pi)*k; p['elb'+sd]+=(e-p['elb'+sd])*k
# ---- the chain, bolted to the end of the steel beam -------------------------------------------------------------------------------------------------------------------------------------------------------
RX,RY,RZ=221.,6.5,-13.4                                                                                  # the bolt: on the face of the beam
@functools.lru_cache(None)
def _mata_rantai(i): return gam(B.susun(np.full((3,1),RANTAI))[i],1.4) if isinstance(i,slice) else gam(B.susun(np.full((4,1),RANTAI))[20+i*8:28+i*8],1.4)
def rantai(t,sw=0.,buntut=.05,n=12,Q0=None):
    """sw: how far it swings (rad) from the bolt; every piece follows the one above it a little later"""
    def f(D,Z,cam,ud):
        B0=v3(RX,RY,RZ) if Q0 is None else np.array(Q0,float); Q=B0+v3(0,4,0)
        for i in range(n): a=sw*(.55+.9*i/n)+buntut*(i/n)**2*sin(t*3.4-i*.45); u=v3(cos(a),sin(a),0); d=v3(-sin(a),cos(a),0); quad(D,Z,cam,_mata_rantai(i),Q-u*16,u*32,d*8.15,ud); Q=Q+d*8
        quad(D,Z,cam,_mata_rantai(slice(10,23)),B0-v3(16,6.5,.4),(32,0,0),(0,13,0),ud)
    return ((RX,RY+n*4,RZ),f)
def titik_rantai(sw,s): return v3(RX,RY,RZ)+v3(-sin(sw*.8),cos(sw*.8),0)*s
# ---- two hands that hold each other ----------------------------------------------------------------------------------------------------------------------------------------------------------------------
def rebahan(cam): return -cam.pitch*ss((abs(cam.pitch)-.20)/.18)                                 # seen steeply from above or below, a card leans back so that it still faces the lens
def P_dari(cam,H,xy,roll,flip,pusat,k=1.):
    """the card whose point xy lies on H"""
    P=np.array(H,float); q=rebahan(cam)
    for _ in range(3): ka=Kartu(cam,P,k,roll,flip,pusat=pusat,pitch=q); P=np.array(H,float)-ka.u*(xy[0]-16)*flip-ka.v*(xy[1]-ka.y0)
    return Kartu(cam,P,k,roll,flip,pusat=pusat,pitch=q)
def di_kartu(ka,x,y,z=0.): return ka.r0*x+ka.d0*y+ka.n0*z                                       # so far to the right, down and away, in the sheet the character stands in
def tangan_bebas(ka,p,sd='R'):
    """where a hand is when it holds nothing"""
    a=p.get('arm'+sd,0.); e=a+p.get('elb'+sd,0.); h=np.array(SHOULDER[sd],float)+4.6*np.array((-sin(a),cos(a)))+3.8*np.array((-sin(e),cos(e))); return ka.dunia(*(torso(p)@T_(0,-p.get('shrug',0.))@np.array((*h,1.)))[:2])
def lengan_saja(ka,p,t,T,sd='R'):
    """only his forearm once more, drawn over her hand: that is how a hand closes round somebody's wrist"""
    def f(D,Z,cam,ud):
        z=float(cam.R[2]@(np.array(T)-cam.C))
        if z<4: return
        hd=cam.F/z>14.4*cam.w/1920 and cam.w>1000; l=lapis(cam.w,cam.h); A=dict(D_('Raey',hd))
        if p.get('darah') and sd=='R': A['tangan-kanan-atas'],A['tangan-kanan-bawah']=rupa.lengan_luka('Raey',max(1,int(p['darah']*12)),hd)
        lengan(l,ka.M(cam)@jongkok(p.get('sq',0.)),A,p,sd,kartu_dari(ka,T),.95,p.get('siku'+sd,-1. if sd=='R' else 1.),False); b=sinari(l,cam,ka,ud)
        if b: x0,x1,y0,y1=b; r=l[y0:y1,x0:x1]; d=D[y0:y1,x0:x1]; d*=1-r[...,3:]/255; d+=r[...,:3]
    return (tuple(np.array(T)-0.),f)

def di_layar(c,x,y,d):
    """the world point at x,y of the picture (-.5 left/top .. +.5 right/bottom), d away from the lens"""
    return c.C+(c.R[0]*x*c.w/c.F+c.R[1]*y*c.h/c.F+c.R[2])*d
def aura(P,r,k,col=(96,44,190)):
    """violet haze behind the Shadow, so that a dark shape reads against a dark cave"""
    P=np.array(P,float); return ((P[0]+.1,P[1],P[2]+14),lambda D,Z,cam,ud: pendar(P+cam.R[2]*12,r,col,k)[1](D,Z,cam,ud))
