"""HOLD ON, part 1: the run, the wall, the broken bridge, the leap (0 - 12.78 s). Every frame is a function of the film's time (60 fps)."""
from alat import *

# ---- the run: the feet come down where the steps are in the sound --------------------------------------------------------------------------------------------------------------------
LK=[.09,.32,.57,.85,1.09,1.32,1.56,1.82,2.09,2.39,2.66,2.92,3.21,3.46,3.70,3.95,4.21,4.49,4.77,5.04,5.33,5.58,5.82,6.09,6.41,6.72,6.98,7.32,7.6,7.86,8.13,8.44,8.7,9.01,9.27,9.54,9.80]; _i=np.arange(len(LK))*.5
def ph(t): return float(np.interp(t,LK,_i)) if t>=LK[0] else (t-LK[0])/.5
def phM(t): return ph(t-.11)+.12
LKM=[float(np.interp(n*.5,[phM(t) for t in np.arange(0,9.9,.01)],np.arange(0,9.9,.01))) for n in range(1,37)]
VL=100.
def xR(t): return -880+VL*t if t<9.52 else 72+K(t,(9.52,0.),(10.02,24.,'o'))
def xM(t): return xR(t)-32-2.5*sin(t*1.3) if t<9.6 else K(t,(9.6,xR(9.6)-32-2.5*sin(9.6*1.3)),(10.16,63.,'o'))
ZR,ZM=-7.,9.
def larim(t,**k):
    """Mia's run: the run Ray approved, a little smaller than Raey's, half a step later"""
    p=lari(phM(t)); p['armL']*=.88; p['armR']*=.88; p.update(k); return p
def fok1(c,T,dekat=30.,jauh=330.,k=.6,r=11.): d=float(c.R[2]@(np.array(T,float)-c.C)); return d+dekat,d+jauh,k,r
def kunci(x,k=1.,R=150.,z=-62): return (x+24,-56,z,(1.15*k,1.02*k,.92*k),R)
def bay(x,z,k=1.,y=0.): return (x,z,10,4.4,.78*k,y)
def bayangan_dinding(t,x,k,fr=1,s=1.15,z=78.):
    """the beast's shadow on the back wall"""
    def f(D,Z,cam,ud):
        g=_lentur_hitam(fr,round(t*5.2,2)); w=128*s; quad(D,Z,cam,g,(x-w/2,-70-w/2,z),(w,0,0),(0,w,0),ud,op=k,tulis=False,bias=1.)
    return ((x,-60,z),f)
@functools.lru_cache(4)
def _lentur_hitam(fr,ph_): g=efek_lentur(fr,(ph_,1.,.6)); q=Gambar.__new__(Gambar); q.h,q.w,q.lv=g.h,g.w,g.lv; q.tex=g.tex.copy(); q.tex[:,:3]=0; q.tex[:,4:]=0; return q
import efek; efek_lentur=efek._lentur
# ==== S1: boots =====================================================================================================================================================================================
def cS1(t): return Kam((-826+K(t,(0,-3.),(1.25,5.)),-4.6+K(t,(0,0.),(1.25,-.4)),-37),K(t,(0,-.40),(1.25,.38)),-.025,-.018+K(t,(0,0.),(1.25,.036)),1700)
def S1(t):
    c=cS1(t); a=Kartu(c,(xR(t),0,ZR)); b=Kartu(c,(xM(t),0,-3)); L=[orang('Raey',a,lari(ph(t),**mata(t,(0,'C'))),t,.35),orang('Mia',b,larim(t),t,.35)]          # no dust here: this close every dust pixel is a see-through box
    for i,a_ in enumerate(LK):                                                                    # grit kicked up by every boot
        if 0<=t-a_<.7: L.append(((xR(a_),-1,ZR-4),lambda D,Z,cam,ud,i=i,a_=a_: Puing(300+i,a_,5,(xR(a_)-4,-1,ZR-4),(-1,-1.1,-.3),(20,46),.5,330.,(3,0,3),(COB,DIRT),(1,2))(D,Z,cam,ud,t)))
    return dict(cam=cS1,lain=L,bayang=[bay(xR(t),ZR),bay(xM(t),-3)],lampu=[kunci(xR(t)-6,.9,140.,-46),(-900,-70,-20,(1.6,.62,1.5),K(t,(.2,20.),(1.25,190.)))],sembunyi=('dekat',),fokus=(70,260,.75,13),mb=.55,ayun=1.,akum=True)
# ==== S2: side by side with them =====================================================================================================================================================================
cS2=KB((1.25,lambda t:(xR(t)-13,-19.,0.),10.2,-.12,.08,.0,1500.,(.0,.0)),(2.66,lambda t:(xR(t)-13,-19.,0.),12.2,-.04,.07,.02,1500.,(.0,.0)),(3.30,lambda t:(xR(t)-13,-19.,0.),13.2,.0,.06,.03,1500.,(.0,.0)),(3.70,lambda t:(xR(t)-5,-21.,-3.),23.,.05,.03,-.06,1600.,(.0,.0),'j'),(4.30,lambda t:(xR(t)-6,-21.,-3.),22.,.06,.03,-.05,1600.,(.0,.0)))
def rS2(t):
    g=K(t,(1.72,0.),(1.90,1.,'o'),(4.05,1.),(4.28,.2)); d=max(math.exp(-((t-a-.07)/.075)**2) for a in(1.98,2.78,3.09,3.46)); p=lari(ph(t),lean=-.03*g); p.update(armR=p['armR']*(1-g)+g*(-1.38-.50*d),elbR=p['elbR']*(1-g)+g*(-.18-.10*(1-d)),head=p['head']-.05*g-.07*d*g,brow=-.3-.4*g,say=kata(t,*UR),open=.6*d*g,kelopak=rasa(t,(0,'tajem'),(3.30,'marah'),(4.0,'tajem')),blink=kedip(t,1.60,2.62,4.12)); p.update(mata(t,(0,'C'),(1.78,'KIRI'),(2.62,'C'),(2.70,'KIRI'),(3.40,'C'),(3.62,'KIRI'),(4.10,'C'))); return p
def mS2(t):
    p=larim(t); p.update(kelopak=rasa(t,(0,'capek'),(2.6,'takut')),expr='kaget' if t>2.6 else 'normal',pupil=-.3*K(t,(2.6,0.),(2.75,1.)),blink=kedip(t,1.48,2.58),**mata(t,(0,'C'),(2.10,'KIRI'),(2.58,'C'),(3.25,'KIRI'),(3.80,'C'))); return p
def S2(t):
    c=cS2(t); L=[orang('Raey',Kartu(c,(xR(t),0,ZR)),rS2(t),t,.34+.06*sin(t*7)),orang('Mia',Kartu(c,(xM(t),0,ZM)),mS2(t),t,.34+.06*sin(t*6.1+1)),*jejak_lari(t,xR,LK,ZM+5),*jejak_lari(t,xM,LKM,ZM+5)]; u=K(t,(2.7,0.),(3.5,1.))
    L.append(bayangan_dinding(t,xM(t)-K(t,(2.7,150.),(4.3,84.)),.62*u,1+int(t*9)%9))
    return dict(cam=cS2,lain=L,bayang=[bay(xR(t),ZR),bay(xM(t),ZM)],lampu=[kunci(xR(t)-10),(xM(t)-K(t,(2.6,170.),(4.3,120.)),-60,-10,(2.6*u,1.0*u,.35*u),190.)],sembunyi=('dekat',),fokus=fok1(c,(xR(t),-16,ZR),50,300,.5,10),mb=.5,ayun=1.,akum=True)
# ==== S3: from the front; it comes through the wall =====================================================================================================================================================
TB=5.94; XB=xM(TB)-104
cS3=KB((4.30,lambda t:(xR(t)-15,-19.,-2.),12.5,-1.20,.12,-.05,1100.,(.0,.02)),(5.60,lambda t:(xR(t)-15,-19.,-2.),15.,-1.20,.12,-.02,1100.,(.0,.02)),(5.93,lambda t:(xR(t)-15,-19.,-2.),15.4,-1.20,.12,-.02,1100.,(.0,.02)),(6.34,lambda t:(xR(t)-27,-33.,2.),8.4,-1.12,.11,.06,960.,(.0,.0),'j'),(6.60,lambda t:(xR(t)-27,-33.,2.),8.6,-1.12,.11,.05,960.,(.0,.0)))
ZR3,ZM3=15.,-19.
def monS3(t): return Monster(t,K(t,(TB,(XB-6,-74,92)),(TB+.24,(XB+34,-68,12),'o'),(6.6,(XB+84,-64,-6.),'i')),fr=10+min(4,int((t-TB)/.07)),roll=K(t,(TB,-.42),(TB+.28,.14,'o'),(6.6,.05)),sq=K(t,(TB,-.22),(TB+.16,.12,'o'),(TB+.36,0.)),trail=K(t,(TB,1.6),(TB+.3,-.5,'o'),(6.6,1.)),am=1.3)
@functools.lru_cache(None)
def lubang(): G=np.full((5,5),CAVE); G[0,0]=G[0,4]=G[4,0]=G[1,4]=0; return gam(B.susun(G),.8)
def pecah_dinding(t):
    L=[]; q=t-TB
    if q<0: return L
    L.append(((XB,-70,79),lambda D,Z,cam,ud: quad(D,Z,cam,lubang(),(XB-80,-150,79.2),(160,0,0),(0,160,0),ud,bias=2.)))
    for sd,n,a,v,k in((21,46,(.25,-.25,-1),(70,330),(8,20)),(22,34,(.7,-.5,-.6),(60,260),(5,12))): L.append(((XB+10,-60,30),lambda D,Z,cam,ud,sd=sd,n=n,a=a,v=v,k=k: Puing(sd,TB,n,(XB,-70,70),a,v,.62,360.,(52,54,6),(GLA,INF,DIRT,GLA),k)(D,Z,cam,ud,t)))
    r=np.random.default_rng(5)
    for i in range(18): a=TB+.012*i; L.append(debu(t,a,(XB+r.uniform(-74,84),r.uniform(-130,-4),r.uniform(46,76)),.70+.25*r.random(),1.5,.9,'Debu' if i%4 else 'Breaks',(.95,.92,1.1) if i%4 else (.34,.33,.40),1 if i%2 else -1,False,16.))
    return L
def S3(t):
    c=cS3(t); m=monS3(t); d=K(t,(TB,0.),(TB+.05,1.,'o')); g=K(t,(4.3,.3),(4.5,1.),(5.1,.4),(5.62,1.),(6.6,.5)); s=math.exp(-((t-6.17)/.12)**2)
    p=lari(ph(t)); p.update(armR=p['armR']*(1-.6*g)+.6*g*(-1.2),head=p['head']+.055*sin(2*pi*2.1*t)*K(t,(4.55,0.),(4.7,1.),(5.05,1.),(5.2,0.))-.07*s,brow=-.3-.5*g,say=kata(t,*UR),open=.35+.65*s,pupil=-.3*K(t,(TB,0.),(TB+.03,1.)),kelopak=rasa(t,(0,'capek'),(4.55,'heran'),(5.24,'takut'),(5.62,'marah'),(TB,'lebar'),(6.12,'marah')),blink=kedip(t,4.42,5.24),**mata(t,(0,'C'),(5.28,'KIRI'),(5.66,'C'),(6.05,'KIRI'),(6.36,'C')))
    q=larim(t); q.update(kelopak=rasa(t,(0,'takut'),(TB,'lebar'),(6.3,'takut')),expr='kaget',pupil=-.3,head=q['head']-.13*K(t,(5.98,0.),(6.2,1.)),say=kata(t,*UM) or ('u' if t<TB else 'a'),open=1.,**mata(t,(0,'C'),(4.9,'KIRI'),(5.3,'C'),(6.0,'KIRI')))
    kr,km=Kartu(c,(xR(t),0,ZR3)),Kartu(c,(xM(t)-4,0,ZM3)); sil=[]
    L=[orang('Raey',kr,p,t,.34),orang('Mia',km,q,t,.34),*jejak_lari(t,xR,LK,ZR3+4),*jejak_lari(t,xM,LKM,ZM3+4),*pecah_dinding(t)]; lm=[]
    if t>=TB: e=m.mata(c); L+=[m.gambar(),pendar(e,20,(255,150,50),.35*d)]; lm=[(e[0]+16,e[1],e[2]-14,(4.6*d,2.1*d,.6*d),250.),(XB,-70,60,(9.*math.exp(-(t-TB)*7),5.6*math.exp(-(t-TB)*7),3.*math.exp(-(t-TB)*7)),300.)]; o=(m.P[0]+10,-96,m.P[2]+10); sil=[bayang_tokoh('Raey',kr,p,t,o,.55*d,0.,.3),bayang_tokoh('Mia',km,q,t,o,.55*d,0.,.3)]
    return dict(cam=cS3,lain=L,bayang=[bay(xR(t),ZR3),bay(xM(t)-4,ZM3)]+([(m.P[0],m.P[2],44,18,.6)] if t>TB else []),lampu=[kunci(xR(t)+16,1.05,150.,-50)],lampu_m=lm,sembunyi=('depan','depan_atap'),fokus=fok1(c,(xR(t),-16,ZR3),40,400,.45-.27*K(t,(TB,0.),(TB+.3,1.)),9),mb=.5,siluet=sil,ayun=1.,akum=True)
# ==== S4: "why is it FASTER than us?!" ===================================================================================================================================================================
cS4=KB((6.60,lambda t:(xM(t)-3,-22.,5.),19.,-.55,-.03,.07,1050.,(.02,.02)),(8.44,lambda t:(xM(t)-3,-22.,5.),23.,-.58,-.03,.05,1050.,(.02,.02)),(8.86,lambda t:(xM(t)-36,-32.,4.),9.6,-.70,.05,-.06,1000.,(.0,.0),'j'),(9.75,lambda t:(xM(t)-32,-32.,4.),10.2,-.72,.05,-.03,1000.,(.0,.0)))
def monS4(t):
    b=masuk((t-9.30)/.45,2.); return Monster(t,(xM(t)-K(t,(6.6,150.),(8.45,112.),(9.05,86.),(9.75,60.,'i')),-58+3*sin(t*5.1)-5*b,3),fr=1+int(t*9)%9 if t<9.18 else 10+min(4,int((t-9.18)/.06)),roll=.06+.04*sin(t*5.1+1)+.10*b,sq=.03*sin(t*10.2)-.05*b,trail=.9,am=1.2)
def S4(t):
    c=cS4(t); m=monS4(t); e=m.mata(c); an=K(t,(9.18,0.),(9.4,1.)); f=K(t,(8.42,0.),(8.62,1.,'o')); s=math.exp(-((t-9.36)/.16)**2)+math.exp(-((t-8.68)/.12)**2)*.8
    p=larim(t); p.update(kelopak=rasa(t,(0,'lebar'),(7.10,'nangis'),(7.76,'takut'),(8.5,'lebar')),expr='normal' if 7.7<t<8.5 else 'kaget',say=kata(t,*UM),pupil=-.3 if t<7.05 else 0. if t<8.5 else -.35,head=p['head']-.10*K(t,(6.6,1.),(7.0,1.),(7.2,0.))-.05*s,brow=.5+.5*f,open=.6+.4*f,blink=kedip(t,7.08,7.74),heady=p['heady']-.4*s,**mata(t,(0,'KIRI'),(7.10,'C'),(7.80,'KIRI'),(8.12,'C'),(9.08,'KIRI'),(9.30,'C')))
    km=Kartu(c,(xM(t),0,ZM)); L=[m.gambar(),pendar(e,18,(255,170,70),.12+.30*an),orang('Mia',km,p,t,.34),*jejak_lari(t,xM,LKM,ZM+4)]
    return dict(cam=cS4,lain=L,bayang=[bay(xM(t),ZM),(m.P[0],m.P[2],46,18,.6)],lampu=[kunci(xM(t)+20,1.05,140.,-46)],lampu_m=[(e[0]+18,e[1],e[2]-14,(1.6+3.4*an,.95+1.3*an,.55),215.)],siluet=[bayang_tokoh('Mia',km,p,t,(e[0]-6,-100,e[2]+26),.30+.30*an,0.,.3)],ayun=1.,sembunyi=('depan','depan_atap','dekat','tebing_dekat'),fokus=fok1(c,(xM(t),-16,ZM),45,420,.5-.3*K(t,(8.5,0.),(8.8,1.)),10),mb=.45,akum=True,post=[lambda D,Z,cam: lapisan(D,'debu_bersih',t,.22,(1.,.8,.6))])
# ==== S5: the bridge is gone ================================================================================================================================================================================
TL=11.24
cS5=KB((9.75,(60.,-21.,0.),7.0,-.62,.08,.07,1080.,(.0,.0)),(9.93,(62.,-21.,0.),7.4,-.62,.08,.06,1080.,(.0,.0)),(10.28,(88.,-20.,-4.),17.,-.50,.04,-.04,1200.,(.0,.0),'j'),(10.56,(89.,-20.,-4.),17.5,-.50,.04,-.03,1200.,(.0,.0)),(10.84,(96.,-23.,-7.),31.,-.42,.03,.05,1300.,(.0,.0),'j'),(10.90,(96.,-23.,-7.),31.,-.42,.03,.05,1300.,(.0,.0)),(11.25,(96.,-30.,0.),5.2,-.106,.048,.03,1080.,(.0,.0),'s'))
def isi_daya(t): return K(t,(10.05,0.),(11.2,1.,'i'))
def monS5(t): return Monster(t,(K(t,(9.75,-34.),(10.2,-14.),(11.25,-20.)),-62+2.5*sin(t*4.2),4),fr=1+int(t*9)%9 if t<9.98 else 15+min(6,int((t-9.98)/.19)),roll=.03*sin(t*3)+K(t,(9.75,.16),(10.1,-.05),(10.9,-.05),(11.22,.05)),sq=-.05*isi_daya(t),trail=K(t,(9.75,1.),(10.1,-.6),(10.6,0.)),am=1.)
def rS5(t):
    if t<9.95: q=K(t,(9.75,1.),(9.95,0.)); p=lari(ph(min(t,9.80)),lean=-.40*(1-q)); b=1.
    else: p={}
    w=K(t,(9.95,1.),(10.16,1.),(10.42,0.)); y=2*pi*2.6*(t-9.9); cr=K(t,(10.84,0.),(11.10,1.),(11.17,1.),(11.24,-.5)); j=K(t,(9.95,0.),(10.04,1.,'o'),(10.5,.8),(10.62,0.)); n=K(t,(10.58,0.),(10.70,1.,'o'),(10.95,.5))
    P=dict(rise=-1.6*K(t,(9.75,0.),(9.95,1.),(10.4,0.))-5.0*cr,lean=K(t,(9.75,-.26),(9.98,.26,'o'),(10.22,-.10),(10.45,.02))+.20*cr,head=.05*w*sin(y)-.07*j-.08*n,armL=w*(1.5+1.1*sin(y))+(1-w)*(.15+.55*cr)+.0*j,armR=w*(-1.5+1.1*sin(y+.6))+(1-w)*(-.15-1.35*n*(1-cr)-1.2*max(0,-cr)+.5*cr),elbL=-.25-.3*cr,elbR=-.2,brow=-.4,rambut=K(t,(9.75,-.4),(10.0,.35,'o'),(10.3,-.05),(10.6,0.)),say=kata(t,*UR),open=.8*max(j,n),blink=kedip(t,10.48),depth=0,**mata(t,(0,'BAWAH'),(9.99,'KIRI'),(10.50,'C')))
    P['kelopak']=rasa(t,(0,'lebar'),(10.46,'marah')); P['armR']+=(1-w)*(-1.3*j); a=1.6*(1-cr*.4); plant(P,'L',-a-1.0*cr,0,0); plant(P,'R',a+1.2*cr,0,0); 
    if t<9.95: u=ss((t-9.75)/.2); return {**p,**{k:p.get(k,0.)*(1-u)+P[k]*u if isinstance(P[k],(int,float)) and k not in('look','looky') else P[k] for k in P}}
    return P
def mS5(t):
    sk=K(t,(9.75,1.),(10.1,0.)); cr=K(t,(10.92,0.),(11.14,1.),(11.20,1.),(11.27,-.5)); g=.10*sin(t*38)*K(t,(10.3,0.),(10.5,1.),(10.9,1.),(11.0,0.))*0
    P=dict(kelopak=rasa(t,(0,'lebar'),(10.3,'takut'),(11.1,'lebar')),expr='kaget',say='a' if t<10.2 else 'u' if t<10.62 else 'teriak' if t>11.12 else 'e',pupil=-.35,rise=-1.8*sk-4.6*cr,lean=-.24*sk+K(t,(10.1,0.),(10.28,.15),(10.44,.15),(10.6,-.05))+.18*cr,head=K(t,(10.1,0.),(10.28,.10),(10.44,.10),(10.6,-.05)),armL=K(t,(9.75,1.1),(10.15,.5),(10.6,.35),(11.1,1.0)),armR=K(t,(9.75,-1.2),(10.15,-.55),(10.6,-.45),(11.1,-.1),(11.27,-1.9)),elbL=-1.2*(1-sk),elbR=-1.5*(1-sk)*(1-cr),shrug=1.*(1-cr),open=1.,brow=1.,rambut=-.4*sk+K(t,(10.0,0.),(10.15,.3),(10.4,0.)),**mata(t,(0,'C'),(10.18,'BAWAH'),(10.50,'KIRI'),(10.86,'C'))); plant(P,'L',-1.8-3*sk,0,-.1*sk); plant(P,'R',1.8+2.5*sk,0,-.2*sk); return P
def S5(t):
    c=cS5(t); m=monS5(t); e=m.mata(c); k=isi_daya(t); kr,km,pr,pm=Kartu(c,(xR(t),-2,ZR)),Kartu(c,(xM(t),-2,ZM)),rS5(t),mS5(t); L=[m.gambar(),orang('Raey',kr,pr,t,.05),orang('Mia',km,pm,t,.05),pendar(e,16+22*k,(255,46,70),.75*k),pendar(e,6+6*k,(255,220,220),.55*k*k)]
    for i in range(5): L.append(debu(t,9.66+.06*i,(xR(9.66+.06*i)+7,1,ZR+4),.34,.55,.6,flip=1 if i%2 else -1)); L.append(debu(t,9.72+.06*i,(xM(9.72+.06*i)+7,1,ZM+4),.34,.55,.6,flip=-1 if i%2 else 1))
    L.append(((118,0,0),lambda D,Z,cam,ud: Puing(41,9.90,13,(114,-3,0),(1,-.35,-.1),(14,52),.35,300.,(5,1,20),(JEM,COB),(3,7),None,.30)(D,Z,cam,ud,t)))
    if t>10.1:
        g=urutan('GlowBreaks',1.3); L.append((tuple(e-c.R[2]*2),lambda D,Z,cam,ud: papan(D,Z,cam,ud,g[int(t*14)%4],e-cam.R[2]*4,1.,min(1,k*1.6),t*2.2)))
    return dict(cam=cS5,lain=L,bayang=[bay(xR(t),ZR,y=-2),bay(xM(t),ZM,y=-2),(m.P[0],m.P[2],46,18,.6)],lampu=[kunci(74,1.55*(1-.55*k),170.,-70),(150,-70,-60,(.25,.62,.9),190.)],lampu_m=[(e[0]+20,e[1]+4,e[2]-16,(1.2+6.2*k,.7-.15*k,.45+.35*k),220+110*k)],siluet=[bayang_tokoh(n,q,p,t,(e[0]-4,e[1]-26,e[2]+14),.30+.45*k,-2.) for n,q,p in(('Raey',kr,pr),('Mia',km,pm))],redup=1-.55*k,ayun=.6,sembunyi=('depan','depan_atap','dekat'),fokus=fok1(c,(80,-16,0),60,600,.4,9),mb=.45,akum=True)
# ==== S6 / S7: the leap =======================================================================================================================================================================================
TH=11.34; X0,X1=96.,316.
def wl(t): return K(t,(TL,0.),(12.06,.53,'l'),(12.52,.64,'l'),(12.93,1.,'l'))
def waktu(t): return t if t<12.06 else 12.06+K(t,(12.06,0.),(12.52,.13,'l'),(12.93,.42,'l'))            # the world slows down while he reaches
def pR(t): w=wl(t); return v3(X0+(X1-X0)*w,-2-54*4*w*(1-w)*(1-.12*w)+3*w,ZR+3*w)
def pM(t): w=max(0.,wl(t-.05)); return v3(63+(X1-63-46)*w,-2-44*4*w*(1-w)+34*w*w,ZM-5*w)
def cS6(t): return Kam.lihat((K(t,(11.25,118.),(12.06,204.,'l')),K(t,(11.25,-20.),(12.06,-46.)),K(t,(11.25,-206.),(12.06,-186.))),(K(t,(11.25,96.),(12.06,196.,'l')),K(t,(11.25,-30.),(12.06,-36.)),0),K(t,(11.25,.03),(12.06,-.04)),1080)
def monS6(t): u=masuk((t-TH)/.05); return Monster(t,(-6-9*u*math.exp(-max(0,t-TH)*3),-62,4),fr=20+int(t*12)%3 if t<11.98 else 17,roll=-.02+.07*u*math.exp(-max(0,t-TH)*4),trail=1.1*u,am=1.4)
def jatuh(t,w):
    """the bridge comes down: its own four tiles, from the broken end back to the cliff"""
    L=[]; a=_gigit(B.susun(np.full((1,4),JEM)),(0,1)); tp=_gigit(np.tile(B.ubin(COB,255),(2,4,1)),(0,1),7)
    for i in range(4):
        q=max(0.,w-TH-.02-.10*(3-i)); y=.5*300*q*q; an=(.9 if i%2 else -.6)*q*1.7+.3*q; C=v3(16+32*i+10*q,14+y,0); u=v3(cos(an),sin(an),0); d=v3(-sin(an),cos(an),0); f,g=_ubin_jem(i)
        def gb(D,Z,cam,ud,C=C,u=u,d=d,f=f,g=g):
            for z in(30,-32): quad(D,Z,cam,f,C-u*16-d*16+v3(0,0,z),u*32,d*32,ud)
            quad(D,Z,cam,g,C-u*16-d*16+v3(0,0,32),u*32,v3(0,0,-64),ud)
        L.append((tuple(C),gb))
    return L
from set_gua import _gigit
@functools.lru_cache(None)
def _ubin_jem(i): a=_gigit(B.susun(np.full((1,4),JEM)),(0,1)); t=_gigit(np.tile(B.ubin(COB,255),(2,4,1)),(0,1),7); return gam(a[:,i*32:i*32+32],1.05),gam(t[:,i*32:i*32+32],1.,warna=(1.,.92,.80))
def ledak(t,w):
    L=[]; r=np.random.default_rng(8)
    if w<TH: return L
    for i,(x,y,z,a) in enumerate(((54,2,-12,0.),(70,14,-34,.06),(40,14,-34,.11),(92,16,-30,.17),(66,30,-34,.24),(112,24,-30,.30))): L.append(debu(w,TH+a,(x,y,z),.50,1.35,1.,'Explode',(1,1,1),1 if i%2 else -1,False,6.,1.05))
    for i in range(16): L.append(debu(w,TH+.10+.035*i,(r.uniform(6,132),r.uniform(-6,60),r.uniform(-40,20)),.9,1.7,.8,'Debu',(1.5,1.3,1.45),1 if i%2 else -1,False,26.))
    for sd,n,P,ar,v,k in((51,40,(60,4,0),(.35,-1,-.2),(70,300),(6,16)),(52,34,(70,12,0),(.1,-1,-.3),(40,210),(5,13)),(53,26,(96,20,0),(0,.3,-.2),(20,120),(8,18))): L.append(((P[0],P[1],-20),lambda D,Z,cam,ud,sd=sd,n=n,P=P,ar=ar,v=v,k=k: Puing(sd,TH,n,P,ar,v,.6,300.,(26,8,24),(JEM,COB,JEM),k,None,.14)(D,Z,cam,ud,w)))
    return L
def udara_pose(t,raih_=0.):
    """in the air: arms and legs swim, then he only reaches"""
    y=(t-TL)*2*pi*1.5; r=raih_; return dict(armL=(1-r)*(1.7+.8*sin(y))+r*(1.35+.10*sin(t*9)),armR=(1-r)*(-2.0+.8*sin(y+.8))+r*(-1.86+.05*sin(t*11)),elbL=.25*(1-r)+.35*r,elbR=-.3*(1-r)-.02*r,legL=(1-r)*(.75*sin(y))+r*(.85+.12*sin(t*7)),legR=(1-r)*(-.75*sin(y))+r*(.30+.12*sin(t*7+1.2)),liftL=1.2,liftR=.8,footL=.6+.3*r,footR=.2+.5*r,lean=.10+.10*r,brow=-.4,open=.8)
def S6(t):
    c=cS6(t); w=henti(t,TH,.05,.30); m=monS6(t); e=m.mata(c); H_=v3(K(t,(TH,52.),(11.95,150.,'l')),K(t,(TH,0.),(11.95,66.,'i')),6); kb=K(t,(11.29,0.),(11.33,1.,'o'),(11.84,.9),(11.98,0.)); up=1-ss((t-11.3)/.6)
    p=udara_pose(t); p.update(kelopak=rasa(t,(0,'marah')),say='teriak' if t<11.6 else 'a',**mata(t,(0,'C'))); q=udara_pose(t+.21); q.update(kelopak=rasa(t,(0,'lebar'),(11.6,'takut')),expr='kaget',pupil=-.35,say='teriak' if t<11.8 else 'a',armL=1.9+.3*sin(t*11),armR=-1.9+.3*sin(t*11+1),**mata(t,(0,'C'),(11.55,'BAWAH')))
    L=[m.gambar(),orang('Raey',Kartu(c,pR(t),roll=.10+.12*wl(t)),p,t,.30,.4*up),orang('Mia',Kartu(c,pM(t),roll=.04+.25*wl(t)),q,t,.25,.4*up),pendar(e,34,(255,40,64),.75*kb),*ledak(t,w)]
    if t>=11.29: L.append(sinar_beam(t,e,e+(H_-e)*K(t,(11.29,.1),(11.34,1.,'l')),kb,1.+.12*sin(t*60)))
    if t>=TH: L+=jatuh(t,w); L.append(pendar(H_,40,(255,150,80),.8*math.exp(-(t-TH)*5)+.18*kb))
    fl=math.exp(-max(0,t-TH)*5)*(t>=TH); return dict(cam=cS6,lain=L,lampu=[(pR(t)[0]+20,pR(t)[1]-40,-70,(1.1,1.0,1.),150.),(150,-60,-90,(.25,.6,.85),260.)],lampu_m=[(e[0]+26,e[1]+8,e[2]-20,(4.8*max(kb,.9*(t<11.33))+.8,.6,.75),330.),(H_[0],H_[1]-20,-46,(2.2*kb+8.*fl,.5*kb+4.6*fl,.35*kb+2.*fl),280.)],redup=.6,sembunyi=('dekat','depan','depan_atap')+(('jembatan',) if t>=TH else ()),mb=.5,fokus=(420,900,.25,6),putih=.16*(TH<=t<TH+.034))
def cS7(t):
    P=pR(t); return Kam.lihat((P[0]+K(t,(12.06,47.),(12.92,37.)),P[1]+K(t,(12.06,-17.),(12.92,-10.)),P[2]-K(t,(12.06,44.),(12.92,34.))),(P[0]-K(t,(12.06,2.),(12.92,-3.)),P[1]-20.5,P[2]),K(t,(12.06,.06),(12.92,-.05)),K(t,(12.06,1080.),(12.92,1000.)))
def S7(t):
    c=cS7(t); w=waktu(t); s=K(t,(12.12,0.),(12.3,1.),(12.8,1.),(12.9,.6)); p=udara_pose(t,ss((t-12.0)/.22)); g=.02*sin(t*52)*s; p.update(kelopak=rasa(t,(0,'marah'),(12.5,'sakit')),say=kata(t,*UR) or 'e',head=-.10*s+g,brow=-.8,open=.35+.4*(1-s),blink=kedip(t,12.02),armR=p['armR']-.10*s+g,shrug=.5*s,**mata(t,(0,'C')))
    m=Monster(t,(-14,-60,4),fr=17,am=1.2); L=[m.gambar(),orang('Raey',Kartu(c,pR(t),roll=.26+.10*wl(t)),p,t,.42,.10)]+ledak(t,w)+jatuh(t,w); q=pM(t)
    r=np.random.default_rng(77)
    for i in range(8): x=pR(t)[0]-20-r.uniform(0,70); L.append(((x,q[1],20),lambda D,Z,cam,ud,i=i,x=x: papan(D,Z,cam,ud,urutan('Debu',0.,(1.5,1.3,1.45))[5+i%3],(x-6*(t-12.06),pR(12.4)[1]+r_y[i]-30*(w-12.06),20+4*i),2.0,.55,0,1 if i%2 else -1)))
    L.append(((pR(t)[0]-10,0,-10),lambda D,Z,cam,ud: Puing(61,11.55,46,(170,30,-6),(.25,-1,-.2),(110,330),.45,240.,(80,10,40),(JEM,COB),(5,13),None,.25)(D,Z,cam,ud,w)))
    return dict(cam=cS7,lain=L,lampu=[(pR(t)[0]+34,pR(t)[1]-44,-54,(1.15,1.05,1.),140.)],lampu_m=[(pR(t)[0]-34,pR(t)[1]+26,-10,(3.0,.85,.6),130.),(80,10,-20,(3.4,1.3,.6),240.)],sembunyi=('dekat','depan','depan_atap','jembatan'),fokus=(90,420,.70,12),mb=.5,akum=True,post=[lambda D,Z,cam: lapisan(D,'bara_emas',t*.6,.45,(1.,.45,.3))])
r_y=np.random.default_rng(3).uniform(-30,40,8)
CUT=[('S1',0.),('S2',1.25),('S3',4.30),('S4',6.60),('S5',9.75),('S6',11.25),('S7',12.06)]
PUKUL+=[(TB,1.3,1),(TH,1.7,-1)]
