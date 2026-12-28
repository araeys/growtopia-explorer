"""HOLD ON, part 2 (12.78 - 56.6): the fall, Mia on the chain, the hand, the blood, the Shadow. Every camera move peaks on a word; every cut goes to a really different place"""
from pegangan import *
from adegan1 import kunci,bay,ZR,pR,pM,_gigit
def halus(f,l=.05):
    """a camera target that comes after f a little late and soft"""
    return lambda t: tuple(sum(np.array(f(t+i*l)) for i in range(-3,4))/7)
# ==== S8: he comes down, tumbles, screams, gets up, looks for her: one take ===================================================================================================================================
TS=12.945; TB2=15.965; TP=19.02; XS=378.; TD8=13.90                                                   # hits the ledge; a stone finds his head; he runs; where and when he stops rolling
PUKUL+=[(TS,1.35,1),(TS+.27,.5,-1)]
def alas(r,yb=31.5): return max((x-16)*sin(r)+(y-16)*cos(r) for x in(8.,26.) for y in(1.,yb))
def sudut8(t):
    """how he is turned: one and a half times round after the hit, then he rocks on his back, sits up, stands"""
    if t<TS: return K(t,(12.78,.80),(TS,1.32,'l'))
    u=min(1,(t-TS)/(TD8-TS)); r=1.32+9.93*(1-(1-u)**2.05); g=K(t,(TD8-.1,0.),(TD8+.15,1.),(14.6,.8),(15.25,0.)); r+=g*.17*sin(2*pi*1.55*(t-TD8)+.4); return r+K(t,(15.22,0.),(15.86,1.16),(16.42,1.20),(16.95,1.44),(17.30,1.316))-K(t,(TB2,0.),(TB2+.09,.16,'o'),(TB2+.40,0.))
_AL=np.load('_cache/alas8.npy') if __import__('os').path.exists('_cache/alas8.npy') else None              # how far his lowest drawn pixel (hair, elbow, boot) is under his middle: ukur_alas.py measures it, so nothing of him sinks into the floor
def alas8(t,r): a=alas(r); return a if _AL is None else a+(float(np.interp(t,_AL[0],_AL[1]))-a)*K(t,(TS-.10,0.),(TS,1.,'l'),(16.95,1.),(17.30,0.))
def posR8(t):
    q=t-TS; r=sudut8(t); u=max(0.,min(1.,q/(TD8-TS))); x=K(t,(12.78,296.),(TS,314.,'l')) if q<0 else 314.+(XS-314.)*(1-(1-u)**1.75); h=K(t,(12.78,24.),(TS,0.,'i')) if q<0 else sum(a*4*w*(1-w) for a,t0,l in((10.,0.,.27),(4.5,.27,.20),(1.6,.47,.14)) for w in[(q-t0)/l] if 0<=w<1); return v3(x,-alas8(t,r)-h,ZR+3),r
def rS8(t):
    q=t-TS; gu=K(t,(12.86,0.),(TS+.08,1.),(TD8-.18,1.),(TD8+.02,0.)); sk=K(t,(TD8-.12,0.),(TD8+.03,1.),(14.42,1.),(14.95,.30),(15.25,0.)); du=K(t,(15.20,0.),(15.86,1.)); di=K(t,(16.44,0.),(17.25,1.)); br=sin(t*2*pi/1.05)*K(t,(14.3,0.),(14.7,1.)); hit=math.exp(-max(0,t-TB2)*8)*(t>=TB2); gl=K(t,(17.02,0.),(17.08,1.),(17.36,1.),(17.46,0.)); kk=sin(2*pi*2.9*(t-TD8)); g=K(t,(17.48,0.),(17.58,1.,'o')); ms=math.exp(-((t-18.2)/.12)**2); tr=.05*sin(t*43)*sk
    a=dict(legL=-.95*gu-(.75-.75*kk)*sk-.55*(1-gu)*(1-sk),legR=-.70*gu-(.75+.75*kk)*sk-.35*(1-gu)*(1-sk),liftL=1.6*gu+1.*sk,liftR=1.2*gu+1.*sk,footL=.3,footR=.1,rise=0.)
    b=dict(rise=-7.+.4*br); plant(b,'L',6.4,0,-.42); plant(b,'R',6.,0,-.55); c=dict(rise=-7.+K(t,(16.44,0.),(16.95,2.4),(17.30,6.6),(17.46,6.2))+.7*g+K(t,(18.50,0.),(18.60,-1.6))); plant(c,'L',6.4-8.6*di,0,-.42*(1-di)); plant(c,'R',6.-3.7*di,0,-.55*(1-di))
    P={k:(a[k]*(1-du)+b[k]*du)*(1-(di>0))+c[k]*(di>0) for k in a}
    P.update(armL=K(t,(12.78,1.35),(TS,2.2),(13.15,.5,'o'),(13.7,-.3),(TD8,-.95),(14.4,-.95),(15.0,-.5),(15.6,.7),(16.4,.6),(17.2,.12))+.30*g*(t<TP)+tr,armR=K(t,(12.78,-1.86),(TS,-2.3),(13.15,-.9,'o'),(13.7,-.6),(TD8,-1.35),(14.4,-1.35),(15.0,-.9),(15.6,-.35),(16.4,-.4),(17.2,-.18))-.30*g+tr,elbL=K(t,(12.9,.2),(13.2,-.8),(TD8,-1.5),(14.6,-1.4),(15.3,-.6),(16.4,.2),(17.2,-.25))-.5*g,elbR=K(t,(12.9,-.1),(13.2,-1.),(TD8,-.55),(14.6,-.6),(15.6,-.3),(17.2,-.25))-.5*g,
        sq=.16*math.exp(-max(0,q)*9)*cos(max(0,q)*24)*(q>=0)+.012*br,lean=-.10*sk+.09*di-.10*g+K(t,(18.50,0.),(18.60,-.10)),head=K(t,(12.78,-.25),(TS,-.30),(TS+.05,.25,'o'),(TS+.30,.35),(13.7,.25),(TD8+.02,-.30,'o'),(14.32,-.22),(14.7,.10),(15.2,.05),(15.6,.16),(16.4,.12),(17.0,.05),(17.3,0.))+.07*kk*sk+.17*hit+.02*br+.12*gl*sin(2*pi*3.1*(t-17.02))-.08*g+K(t,(17.70,0.),(17.80,-.06),(18.03,-.06),(18.14,.07),(18.34,.07),(18.44,-.05))-.05*ms,heady=.8*hit+.9*math.exp(-max(0,q)*9)*(q>=0),rambut=K(t,(12.78,-.2),(TS+.06,.55,'o'),(13.3,-.45),(13.7,.35),(14.0,-.1),(14.4,0.))+.12*hit+.10*gl*sin(2*pi*3.1*(t-17.02)-1.)+.14*g*math.exp(-max(0,t-17.5)*5)*cos((t-17.5)*16),shrug=.5*sk+.12*br+.7*g,darah=.12,**({'lantai':-1.} if TS<t<TP else {}))
    P.update(muka(t,UR,((0,'kaget'),(TS,'teriak'),(13.60,'normal'),(13.79,'teriak'),(14.40,'normal'),(17.52,'kaget'),(18.02,'normal'),(18.46,'kaget'),(18.62,'teriak')),((0,'C'),(14.05,'ATAS'),(14.86,'C'),(15.30,'BAWAH'),(15.62,'C'),(16.24,'ATAS'),(16.60,'C'),(16.80,'BAWAH'),(17.32,'C'),(17.74,'KIRI'),(18.05,'C'),(18.34,'KIRI'),(18.62,'C')),((12.905,13.32),(13.46,13.68),(13.80,14.03),(14.36,14.80),15.18,15.60,(TB2-.01,16.22),16.62,(17.02,17.30),17.70,18.03,18.42),pupil=-.30*((17.5<t<18.02)|(t>18.46)),open=.45,
        kl=((0,'lebar'),(TS,'sakit'),(14.42,'lemes'),(15.05,'capek'),(TB2,'sakit'),(16.24,'sinis'),(16.46,'capek'),(17.08,'biasa'),(17.50,'lebar'),(17.96,'takut'),(18.46,'lebar'),(18.62,'sedih'))))
    if P['say'] is None and P['expr']=='teriak': P['say']='i'
    if P['say'] in('diam',None) and TS<=t<13.8: P['say']='i'                                             # teeth, until the scream comes
    return P
def xR9(t): return XS-K(t,(TP,0.),(19.44,1.,'i'))*62.
def pusat8(t): return tuple(posR8(t)[0]) if t<TP else (xR9(t),-16.,ZR+3)
def wajah8(yaw,dx=0.,dy=0.):
    def f(t): P,r=posR8(min(t,TP)); x,y=3.*cos(r)+9.*sin(r),3.*sin(r)-9.*cos(r); x0=xR9(t)-xR9(TP) if t>TP else 0.; return tuple(P+v3(cos(yaw),0,-sin(yaw))*(x+dx)+v3(x0,y+dy,0))
    return halus(f,.045)
def pecahan8(t): return ((316,-4,-14),lambda D,Z,cam,ud: [Puing(71,TS,30,(308,-2,-4),(-.10,-1,-.30),(50,170),.60,360.,(12,2,18),(DIRT,COB,MOSS),(3,9))(D,Z,cam,ud,t)])
cS8=KB((12.78,halus(pusat8,.03),10.,-.92,.03,-.05,1050.,(.02,.06)),(TS,halus(pusat8,.03),11.5,-.90,.03,-.03,1050.,(.0,.10),'l'),(13.66,halus(pusat8,.03),14.,-.62,-.02,.02,1150.,(-.02,.10)),(13.76,halus(pusat8,.03),14.2,-.60,-.02,.02,1150.,(-.02,.10)),(14.16,wajah8(-.5,3.,0.),26.,-.50,-.06,.12,1300.,(-.02,.0),'j'),(14.42,wajah8(-.5,3.,0.),26.5,-.50,-.06,.12,1300.,(-.02,.0)),(15.35,halus(pusat8,.05),16.,-.38,-.05,.0,1300.,(-.02,.06)),(16.45,halus(pusat8,.05),17.,-.36,-.05,.0,1300.,(-.02,.06)),(17.32,wajah8(-.3,0.,4.),18.5,-.30,-.02,.0,1350.,(-.02,.02)),(17.44,wajah8(-.3,0.,4.),18.7,-.30,-.02,.0,1350.,(-.02,.02)),(17.86,wajah8(-.3),29.,-.24,.0,-.02,1400.,(-.02,.02),'j'),(18.52,wajah8(-.3),30.,-.22,.0,-.02,1400.,(-.02,.02)),(18.92,wajah8(-.3),42.,-.18,.02,.05,1500.,(-.02,.03),'j'),(19.02,wajah8(-.3),42.,-.18,.02,.05,1500.,(-.02,.03)),(19.40,wajah8(-.3,-8.),15.,-.45,-.06,-.03,1100.,(.06,.05),'s'))
def S8(t):
    w=henti(t,TS,.05,.24); c=cS8(t); P,r=posR8(w); p=rS8(w); p.update({k:v for k,v in rS8(t).items() if k in('expr','say','blink','look','looky','kelopak')}); fl=math.exp(-max(0,t-TS)*9)*(t>=TS); L=[]; bk=1.
    if t<TP: ka=Kartu(c,P,roll=r,pusat=True)
    else:                                                                                          # he turns round and is gone
        q=(t-TP)/.235; p={**lari(q*.5+.1,lean=.12),**{k:p[k] for k in('expr','say','blink','look','looky','kelopak','open','pupil')},'darah':.12}; p.update(armR=-1.6-.4*sin(q*pi),elbR=-.2); y_=ss((t-TP)/.13); q0=rS8(TP); p.update({k:q0.get(k,0.)*(1-y_)+p.get(k,0.)*y_ for k in('armL','armR','elbL','elbR','legL','legR','liftL','liftR','lean','head','rise','heady')}); f_=K(t,(TP,.6),(TP+.05,-.6,'l')); f_=math.copysign(max(.45,abs(f_)),f_) if t<TP+.05 else -1.; P=v3(xR9(t),0,ZR+3); ka=Kartu(c,P,flip=f_); bk=0.; r=0.
        L+=[debu(t,TP+.10+.13*i,(xR9(TP+.10+.13*i)+6,0,ZR),.40,.75,.7,flip=-1 if i%2 else 1) for i in range(3)]
    if t<14.6: m=Monster(t,(-6,-60+2*sin(t*3),4),fr=1+int(t*9)%9,roll=.05*sin(t*2)); e=m.mata(c); L.append(m.gambar()); lm=[(e[0]+16,e[1],e[2]-16,(1.8,.95,.5),190.),(80,40,0,(2.6*math.exp(-(t-12.78)*1.6),.8*math.exp(-(t-12.78)*1.6),.4*math.exp(-(t-12.78)*1.6)),300.)]
    else: lm=[]
    L+=[orang('Raey',ka,p,t,.34*(t>TP),.35*max(0,1-(t-12.78)/.2)),pecahan8(w)]
    for i in range(9):                                                                             # dust from every edge of him that strikes the floor
        a=TS+.01+.085*i; X=posR8(a)[0][0]; L.append(debu(w,a,(X-(5+2*i),0,ZR-6 if i%3==0 else ZR+13+3*(i%3)),.55,1.0-.05*i,.85-.05*i,'Debu',(1.7,1.6,1.8),1 if i%2 else -1,True,8.))
    for i,(dx,s) in enumerate(((-6,2.0),(12,1.6),(-22,1.5))): L.append(debu(w,TS+.012*i,(318+dx,-6,ZR-8+6*i),.46,s,.95,'Breaks',(.95,.90,1.),1 if i%2 else -1,False))
    for i,(a,dx) in enumerate(((TS+.27,20.),(TS+.47,34.))): L.append(debu(w,a,(314+dx,-4,ZR-7),.34,1.1-.2*i,.8,'Breaks',(.95,.90,1.),1 if i%2 else -1,False)); L.append(((330,-4,-14),lambda D,Z,cam,ud,i=i,a=a,dx=dx: Puing(75+i,a,9,(314+dx,-2,-4),(.4,-1,-.3),(40,120),.6,360.,(8,2,12),(DIRT,COB),(2,6))(D,Z,cam,ud,w)))
    if 15.<t<17.6:
        kp=ka.dunia(*(torso(p)@T_(p.get('headx',0),p.get('heady',0))@R_(NECK,p['head'])@np.array((15,-2,1.)))[:2]); L.append(((XS,-60,-14),lambda D,Z,cam,ud: [Puing(72,15.25,9,(XS+4,-118,-6),(0,1,0),(0,20),.3,420.,(34,6,16),(DIRT,COB),(3,7),0.,.45)(D,Z,cam,ud,t),papan(D,Z,cam,ud,keping(900,(DIRT,COB),(6,8)),K(t,(15.58,(kp[0]+2,-118,kp[2]-2)),(TB2,(kp[0],kp[1]-2,kp[2]-2),'i'),(16.10,(kp[0]+7,kp[1]-10,kp[2]-5),'o'),(16.40,(kp[0]+17,-2,kp[2]-9),'i')),1.,1. if t>15.58 else 0.,t*6 if t<16.40 else 1.,1)]))
        if t>TB2: L.append(debu(t,TB2,(kp[0],kp[1]-2,kp[2]-3),.30,.55,.8,'Debu',(1.8,1.7,1.8),1,False))
    x=P[0]; T=ka.dunia(16,14); return dict(cam=cS8,lain=L,bayang=[(x,P[2],13+5*abs(sin(r)),5,.70)],siluet=[bayang_tokoh('Raey',ka,p,t,(x-40,-92,46),.55,-.3)] if t<TP or f_==-1. else [],lampu=[(x+34,-52,-58,(1.35,1.08,.88),140.),(x-50,-46,-30,(.25,.7,1.),150.),(x-36,-62,40,(1.5,.85,.5),150.),(316,-14,-34,(3.*fl,2.3*fl,1.7*fl),110.)],lampu_m=lm,sembunyi=HID,fokus=fok(c,T,26,480,.6,10),mb=.5,ayun=.3,akum=True,gesit=26*K(t,(12.8,1.),(TS+.3,1.),(TD8-.1,.25),(TD8,0.)))
# ==== S10: "Down here!" ========================================================================================================================================================================================
def swC(t): return .20*sin((t-19.3)*2.9)*math.exp(-(t-19.3)*.22)+K(t,(23.3,0.),(23.80,.42),(24.40,-1.0,'s'),(24.9,-.8))     # the chain swings; at the end she throws herself towards him
def sC(t): return -5.+K(t,(19.4,21.),(21.30,21.5),(21.42,23.5,'o'),(22.34,23.8),(22.46,26.,'o'),(23.6,26.),(24.1,22.),(24.4,21.))       # how far down the chain her hand is
TLP=24.40                                                                                         # she lets go of the chain and jumps
def mia_rantai(c,t,**k):
    u=max(0.,min(1.,(t-TLP)/(TG-TLP))); T0=min(t,TLP); sw=swC(T0); H=titik_rantai(sw,sC(T0))+v3(0,0,-3)
    if u>0: G_=Hh(TG)+v3(-.6,.9,0); H=H+(G_-H)*u+v3(0,-9.*u*(1-u),0)
    ro=(sw*.8-.10)*(1-u)+swM(TG)*u; kb=P_dari(c,H,(30.,9.2),ro,1,False); n=sin(t*5.2)*K(t,(19.4,1.),(21.2,.5),(23.4,1.))
    q=dict(armL=K(t,(19.4,1.4),(19.58,2.55,'b'),(20.4,2.1),(20.6,2.6,'b'),(21.0,1.2),(21.4,.5),(23.4,.6),(24.3,2.2),(24.68,2.6))+.10*sin(t*9)*K(t,(19.5,0.),(19.7,1.),(20.9,1.),(21.2,0.)),elbL=.2,legL=.35*n+.4*sw+.6*u,legR=-.35*n+.4*sw-.5*u,liftL=-.4,liftR=-.6,footL=.5,footR=.35,lean=-.04,head=-.25,rambut=.4*sw-.4*u,shrug=1.,pegang=dict(R=tuple(H-v3(.4,-.5,0)))); q.update(k); return kb,q,H
def karat(t,*T):
    """rust and dust where her hand scrapes along the chain"""
    return [debu(t,a+.02*i,tuple(titik_rantai(swC(a),sC(a)-1.5*i)+v3(2,0,-5)),.36,.42,.8,'Debu',(2.0,1.35,.9),1 if i%2 else -1,False,-8.) for a in T for i in range(3)]
cS10=KC((19.40,(196,-52,-104),(264,-20,-8),-.03,1080.),(19.98,(186,8,-104),(236,10,-14),.01,1110.),(21.30,(192,20,-92),(232,16,-14),.02,1180.))
def berdiri(t,x=262.,**k):
    r=dict(rise=-4.4+.3*napas(t),lean=.30+K(t,(19.4,.12),(19.6,0.)),head=.06,armL=-.9,elbL=-.6,armR=-1.05,elbR=-.4); plant(r,'L',-2.,0,0); plant(r,'R',2.4,0,0); r.update(k); return r
def S10(t):
    c=cS10(t); kb,q,H=mia_rantai(c,t); q.update(muka(t,UM,((0,'kaget'),(19.96,'teriak'),(20.80,'kaget')),((0,'ATAS'),(20.86,'BAWAH'),(21.12,'ATAS')),(19.5,20.82,21.10),pupil=-.25,open=.6,kl=((0,'takut'),))); r=berdiri(t); r.update(muka(t,UR,((0,'kaget'),(20.3,'normal'),(20.75,'kaget')),((0,'BAWAH'),),(20.28,),pupil=-.25,open=.6,darah=.12,kl=((0,'lebar'),(20.3,'takut')))); kr=Kartu(c,(262,-2,ZR-3),flip=-1); fl=lentera(kb,q,t,.05)[1]
    L=[orang('Mia',kb,q,t,.05),orang('Raey',kr,r,t,.03),rantai(t,swC(t),.03),kerikil(t,19.5,10,91,(248,4,-14))]
    return dict(cam=cS10,lain=L,bayang=[bay(262,ZR-3,y=-2)],siluet=[bayang_tokoh('Raey',kr,r,t,(300,-84,30),.5,-2.)],lampu=[(kb.P[0]-24,kb.P[1]-50,-72,(1.25,1.08,.98),140.),(232,-50,-60,(1.1,.95,.85),110.),(fl[0],fl[1]-2,fl[2]-15,(2.3,1.12,.36),88.),(214,50,40,(.1,.5,.9),170.)],sembunyi=HID,fokus=(130,480,.45,9),mb=.5,rendah=.34,akum=True)
def _m11(t): c=Kam.lihat((204,31,-70),(217,34,-14)); kb,q,H=mia_rantai(c,t); return tuple(muka_dunia(kb,q,18.,9.))
cS11=KB((21.30,halus(_m11),24.,.22,-.03,.06,1450.,(.0,.02)),(22.24,halus(_m11),26.,.20,-.03,.04,1450.,(.0,.02)),(22.64,halus(_m11),37.,.14,-.02,-.07,1600.,(.0,.02),'j'),(23.20,halus(_m11),38.,.14,-.02,-.06,1600.,(.0,.02)))
def S11(t):
    c=cS11(t); kb,q,H=mia_rantai(c,t); j=math.exp(-max(0,t-21.32)*7)*(t>=21.32)+math.exp(-max(0,t-22.36)*7)*(t>=22.36); q.update(muka(t,UM,((0,'normal'),(21.32,'kaget'),(21.64,'normal'),(22.36,'teriak'),(23.1,'kaget')),((0,'ATAS'),(21.62,'C'),(21.90,'ATAS'),(22.36,'KANAN'),(22.72,'ATAS')),((21.34,21.60),21.88,(22.36,22.50),23.08),pupil=-.25*(t>22.3),open=.5,kl=((0,'sakit'),(21.9,'nangis'),(22.36,'sakit'),(23.1,'takut')))); q['head']+=-.10*j; q['heady']=1.0*j; q['armL']=.5+.6*j; fl=lentera(kb,q,t)[1]
    if q['say'] is None and 21.32<t<21.6: q['say']='i'
    L=[orang('Mia',kb,q,t),rantai(t,swC(t),.03),*karat(t,21.32,22.36)]
    return dict(cam=cS11,lain=L,lampu=[(kb.P[0]-26,kb.P[1]-46,-76,(1.15,.98,.90),130.),(fl[0],fl[1]-4,fl[2]-15,(2.6,1.25,.4),88.),(250,20,20,(.15,.8,1.2),130.)],sembunyi=HID,fokus=fok(c,kb.P,26,360,.75,12),mb=.45,rendah=.34,akum=True)
# ==== S12: he throws himself down =============================================================================================================================================================================
TD=23.52; PUKUL.append((TD,.45,-1))
cS12=KC((23.20,(196,50,-108),(243,-4,-18),-.05,1150.),(24.1,(198,48,-98),(242,2,-20),.0,1200.),(24.55,(204,42,-88),(240,8,-22),.03,1240.))
def raey_nyemplung(c,t):
    """from standing to flat on his belly, then one more lunge over the edge"""
    r=K(t,(23.2,0.),(TD,-1.32,'i'),(TD+.12,-1.52,'o'),(TD+.3,-1.47)); P=np.array(K(t,(23.2,(264.,-20.,-17.)),(TD,(262.,-10.,-28.),'i'),(24.14,(255.,-9.5,-32.)),(24.52,tuple(Pr(24.6)),'o')),float); P[1]-=3.*sin(pi*max(0,min(1,(t-TD)/.16))); ka=Kartu(c,P,roll=r,flip=-1,pusat=True); u=K(t,(23.2,0.),(TD,1.)); lj=K(t,(24.14,0.),(24.50,1.,'o')); j=math.exp(-max(0,t-TD)*8)*(t>=TD); kk=K(t,(23.6,0.),(23.8,1.),(24.4,.6))
    p=dict(lean=-.25*u+condong(24.5)*lj,head=(-.65*u-.8*condong(24.5)*lj)+.18*j,legL=.35*(1-u)+.10+.35*sin(t*13)*kk,legR=-.12-.35*sin(t*13)*kk,footL=.9,footR=.7,armL=-.35,elbL=-.9,heady=1.*j,sq=.10*j,darah=.10,armR=-1.6,elbR=-.2)
    if t>23.4: o_=tangan_bebas(ka,p)-bahu(ka,p); w_=ss((t-23.4)/.20); g_=K(t,(24.14,0.),(24.3,1.),(24.5,1.)); p['pegang']=dict(R=tuple(bahu(ka,p)+o_*(1-w_)+w_*np.array(K(t,(23.4,(-5.,2.,-1.)),(23.8,(-8.,4.,-1.)),(24.14,(-5.5,4.5,-1.)),(24.50,(-5.,8.,-1.),'o')))+v3(0,.5*sin(t*15)*g_,0)))
    p.update(muka(t,UR,((0,'kaget'),(TD-.02,'normal'),(23.80,'teriak')),((0,'BAWAH'),),((TD-.02,TD+.22),24.12),pupil=-.2,open=.5,kl=((0,'takut'),(TD,'sakit'),(23.80,'marah')))); return ka,p,None
def S12(t):
    c=cS12(t); ka,p,H=raey_nyemplung(c,t); kb,q,Hm=mia_rantai(c,t); q.update(muka(t,UM,((0,'kaget'),(24.13,'teriak')),((0,'ATAS'),(23.62,'BAWAH'),(23.84,'ATAS')),(23.30,23.60,24.10),pupil=-.25,open=.6,kl=((0,'takut'),))); fl=lentera(kb,q,t)[1]
    L=[orang('Raey',ka,p,t,0.),orang('Mia',kb,q,t),rantai(t,swC(t),.03),kerikil(t,TD,14,95,(250,1,-22),(2,7),(20,90),.1),*[debu(t,TD+.02*i,(256+7*i,-2,-32+3*i),.45,.7,.8,flip=1 if i%2 else -1) for i in range(4)]]
    return dict(cam=cS12,lain=L,bayang=[(ka.P[0]+6,ka.P[2],13,5,.6,-2.)],lampu=lampu_gantung(1.05)+[(fl[0],fl[1]-2,fl[2]-15,(2.3,1.12,.36),88.)],sembunyi=HID,fokus=(150,520,.45,9),mb=.55,rendah=.3,akum=True)
# ==== S13: the hand, "Got you! ... I got you": hands -> his face -> both of them, one take ============================================================================================================================
def lanjut(q,q0,u):
    """the pose goes on from q0: no arm or leg jumps in one frame"""
    u=ss(max(0.,min(1.,u)))
    if u<1:
        for k in('armL','elbL','legL','legR','liftL','liftR','footL','footR','lean','head','heady','rambut','shrug','sq'): q[k]=q0.get(k,0.)*(1-u)+q.get(k,0.)*u
def dasar(c,t,L,ka,lf,cam,fokus_,k=1.,b=1.,**q): d=dict(cam=cam,lain=[x for x in L if x],bayang=bayangan_tidur(ka.P),lampu=lampu_gantung(k,b)+[lf],sembunyi=HID,fokus=fokus_,mb=.45,rendah=.3,ayun=.35,akum=True); d.update(q); return d
_h0=lambda t: tuple(np.array(ikut('H')(max(t,TG+.3)))+v3(0,1,0))
cS13=KB((24.55,_h0,29.,.14,-.04,.07,1600.,(.0,.0)),(24.98,_h0,30.5,.10,-.04,.04,1600.,(.0,.0)),(25.44,ikut('R',0,0,-1.),30.,-.02,.06,-.05,1450.,(-.03,.03),'j'),(25.74,ikut('R',0,0,-1.),30.5,-.02,.06,-.05,1450.,(-.03,.03)),(26.50,ikut('RM',0,0,1.),18.5,-.10,.02,.0,1450.,(.02,.03)),(27.62,ikut('RM',0,0,1.),20.5,-.08,.02,.01,1450.,(.02,.03)),(28.14,ikut('M',0,0,-2.,3.),29.,.10,.08,.07,1450.,(.0,.0),'j'),(29.26,ikut('M',0,0,-2.,3.),31.,.12,.08,.06,1450.,(.0,.0)),(29.66,ikut('R',0,0,-1.),36.,-.04,.10,-.12,1450.,(-.03,.03),'j'),(29.75,ikut('R',0,0,-1.),36.,-.04,.10,-.12,1450.,(-.03,.03)))
def S13(t):
    c=cS13(t); w=henti(t,TG,.07,.34); L=[]; n=K(t,(26.74,0.),(26.95,1.,'o'),(27.34,1.),(27.58,0.))
    if t<TG:
        kb,q,Hm=mia_rantai(c,t); q.update(muka(t,UM,((0,'teriak'),),((0,'ATAS'),),(),pupil=-.25,open=.6)); ka,p,H=raey_nyemplung(c,t); L=[orang('Raey',ka,p,t),orang('Mia',kb,q,t),(tuple(np.array(p['pegang']['R'])-c.R[2]*9),lengan_saja(ka,p,t,p['pegang']['R'])[1]),rantai(t,swC(t),.05)]; fl=lentera(kb,q,t)[1]; lf=(fl[0],fl[1]-2,fl[2]-15,(2.3,1.12,.36),88.)
    else:
        r=muka(t,UR,((0,'teriak'),(25.60,'normal')),((0,'BAWAH'),(26.38,'C'),(26.62,'BAWAH')),((24.70,24.92),25.62,26.40,(26.79,27.38)),pupil=-.2*(t<25.05),open=.4,kl=((0,'marah'),(25.62,'lembut'),(26.74,'sakit'),(27.42,'biasa')),lean=-.12*n+.05*K(t,(24.98,0.),(25.1,1.),(25.6,0.)),head=.10*n-.08*K(t,(24.98,0.),(25.1,1.),(25.6,0.)))
        if n>.3: r['say']=r['say'] or 'i'
        L,ka,p,kb,q,lf=gantung(c,w,r,muka(t,UM,((0,'kaget'),(25.9,'puppy-eyes'),(26.80,'normal')),((0,'ATAS'),(26.32,'BAWAH'),(26.66,'ATAS')),((24.70,24.92),25.88,27.1),pupil=-.25*(t<25.9),open=.6,kl=((0,'lebar'),(25.6,'takut'),(26.2,'sedih')))); lanjut(q,mia_rantai(c,TG-1e-3)[1],(w-TG)/.34); lanjut(p,raey_nyemplung(c,TG-1e-3)[1],(w-TG)/.34); L.append(kerikil(t,26.86,7,98))
    f=math.exp(-max(0,t-TG)*10)*(t>=TG); G_=Hh(TG)
    if t>=TG: L+=[debu(t,TG+.01*i,tuple(G_+v3(2-3*i,1,-6)),.30,.45+.12*i,.8,'Debu',(1.7,1.6,1.5),1 if i%2 else -1,False,4.) for i in range(3)]+[kerikil(t,TG,12,97,(251,2,-20),(1,2.6),(20,80),.1)]
    return dasar(c,t,L,ka,lf,cS13,fok(c,Hh(max(t,TG)),26,340,.7,12),bayang=bayangan_tidur(ka.P),lampu=lampu_gantung()+[lf,(G_[0]-6,G_[1]-4,-60,(4.*f,3.4*f,2.6*f),70.)])
# ==== S15: "other hand. Gimme your other HAND!": the same take goes down to her free hand, then jumps up to his face ====================================================================================================================================
def S15(t):
    c=cS13(t); u=K(t,(27.72,0.),(28.05,1.,'o')); g=K(t,(29.36,0.),(29.48,1.,'o'),(29.75,.7)); y=math.exp(-((t-28.80)/.14)**2); r=muka(t,UR,((0,'normal'),(29.40,'teriak')),((0,'BAWAH'),(28.52,'KANAN'),(28.72,'BAWAH')),(27.66,28.50,29.10),open=.3,kl=((0,'capek'),(27.95,'tajem'),(28.66,'biasa'),(29.36,'marah')),lean=.08*u+.06*g+.04*y,head=-.06*u-.12*g-.06*y)
    L,ka,p,kb,q,lf=gantung(c,t,r,muka(t,UM,((0,'normal'),),((0,'ATAS'),(28.10,'KIRI'),(28.62,'ATAS')),(28.08,28.60,29.3),open=.4,kl=((0,'sedih'),(28.1,'takut')))); return dasar(c,t,L,ka,lf,cS13,fok(c,Hh(t),26,340,.7,12))
# ==== S16: "I can't, I can't REACH! ... wait ... your arm.", from above right: under her there is nothing ========================================================================================================
YS,PS=-.70,-.50
cS16=KB((29.75,ikut('RM',YS,PS),14.5,YS,PS,.06,1050.,(.03,.02)),(30.90,ikut('RM',YS,PS,-2.,1.),16.,YS,PS,.03,1050.,(.02,.02)),(31.26,ikut('M',YS,PS,-2.),24.,YS+.05,PS,-.05,1100.,(.0,.0),'j'),(31.60,ikut('M',YS,PS,-1.),24.5,YS+.05,PS,-.03,1100.,(.0,.0)),(32.05,ikut('M',YS,PS,1.,.5),37.,YS+.12,PS+.04,.10,1300.,(-.02,.03),'j'),(33.10,ikut('M',YS,PS,1.,.5),38.,YS+.12,PS+.04,.10,1300.,(-.02,.03)),(33.80,ikut('M',YS,PS,5.,-1.5),33.,YS+.10,PS+.02,.06,1300.,(.0,.03)),(34.20,ikut('M',YS,PS,5.,-1.5),33.5,YS+.10,PS+.02,.06,1300.,(.0,.03)))
T_J=TNODA
def S16(t):
    c=cS16(t); u=K(t,(29.78,0.),(30.14,1.),(30.40,.45),(30.62,.4),(30.80,.15),(31.12,1.14),(31.36,1.05),(31.58,.12,'i'),(31.74,.0)); j=math.exp(-max(0,t-T_J)*9)*(t>=T_J); tr=.05*sin(t*39)*K(t,(31.08,0.),(31.14,1.),(31.34,1.),(31.42,0.))
    m=muka(t,UM,((0,'normal'),(30.0,'teriak'),(30.42,'normal'),(31.0,'teriak'),(31.54,'normal'),(31.98,'kaget'),(32.52,'normal')),((0,'ATAS'),(30.46,'BAWAH'),(30.72,'ATAS'),(31.98,'C'),(32.52,'BAWAH'),(32.86,'KANAN'),(33.10,'ATAS')),(29.80,30.44,(31.34,31.56),(T_J-.02,31.96),32.50,32.84,33.50,34.0),pupil=-.2*(t<31.6)-.25*(31.98<t<32.5),open=.5,armL=.45+1.72*u+tr,elbL=.3-.25*u+tr,shrug=1.*max(0,u),head=.05*u-.05*j,kl=((0,'takut'),(30.96,'sakit'),(31.52,'sedih'),(31.98,'lebar'),(32.52,'takut'),(33.2,'sedih')))
    r=muka(t,UR,((0,'normal'),(31.0,'kaget'),(31.6,'normal')),((0,'BAWAH'),),(30.5,(31.38,31.7),33.),open=.2,kl=((0,'tajem'),(31.36,'sakit'),(31.9,'biasa')),lean=-.05*K(t,(31.36,0.),(31.44,1.,'o'),(31.9,0.)))
    L,ka,p,kb,q,lf=gantung(c,t,r,m); L+=[kerikil(t,31.40,6,99),*ciprat(c,t,31.40,T_J)]; return dasar(c,t,L,ka,lf,cS16,fok(c,kb.P,26,360,.6,11),1.05,1.)
# ==== S18 (same take): "Raey, you're bleeding." down to the hands, then up along his arm to his face: "Yeah, I NOTICED!" =================================================================================================================
cS18=KB((34.20,ikut('M',YS,PS,5.,-1.5),33.5,YS+.10,PS+.02,.06,1300.,(.0,.03)),(34.66,ikut('H',0,0,1.,-2.),46.,.12,-.02,.05,1700.,(.0,.0),'j'),(35.12,ikut('H',0,0,1.5,-3.),48.,.10,-.02,.03,1700.,(.0,.0)),(36.14,ikut('R',0,0,1.),29.,-.04,.05,-.02,1500.,(-.02,.02),'s'),(36.96,ikut('R',0,0,1.),30.5,-.04,.05,-.02,1500.,(-.02,.02)),(37.36,ikut('R',0,0,0.),43.,-.02,.06,-.09,1650.,(-.03,.03),'j'),(38.45,ikut('R',0,0,0.),45.,-.02,.06,-.07,1650.,(-.03,.03)))
def S18(t):
    c=cS18(t); s=math.exp(-((t-37.2)/.18)**2); n=K(t,(37.74,0.),(37.9,1.,'o'),(38.4,.8)); r=muka(t,UR,((0,'normal'),(37.05,'teriak'),(37.72,'normal')),((0,'BAWAH'),(35.80,'KANAN'),(36.16,'BAWAH'),(36.44,'KIRI'),(36.72,'BAWAH'),(37.06,'C')),(35.4,36.14,36.70,(37.74,38.38)),open=.2,kl=((0,'biasa'),(36.10,'sinis'),(37.02,'marah'),(37.72,'sakit')),head=-.12*s+.16*n,lean=.05*n-.03*s)
    if n>.3 and r['say'] in(None,'diam'): r['say']='i'
    L,ka,p,kb,q,lf=gantung(c,t,r,muka(t,UM,((0,'kaget'),(35.02,'puppy-eyes')),((0,'ATAS'),(35.72,'KANAN'),(35.90,'ATAS')),(35.0,35.70,37.5),open=.4,kl=((0,'takut'),(35.0,'nangis')))); L+=[tetes_tangan(c,t,a) for a in(34.62,35.34)]; w=K(t,(34.2,0.),(34.6,1.)); return dasar(c,t,L,ka,lf,cS18,fok(c,np.array(ikut('H')(t))*(1-K(t,(35.2,0.),(36.1,1.)))+np.array(ikut('R')(t))*K(t,(35.2,0.),(36.1,1.)),24,320,.60+.15*w,11+2*w),1.05+.07*w)
# ==== S20: he slips; "just hold ON!"; the lights go out; eyes: one take ============================================================================================================================================
def suara_gelap(t):
    """how loud the Shadow is now: his eyes follow it"""
    b=.35
    for n,w,a,e in KATA:
        if n in('08','12') and not w.startswith('['): b=max(b,min(1,(t-a+.03)/.05,(e+.10-t)/.14))
    return max(.55,b)
def mati(t): return K(t,(40.72,1.),(40.80,.60,'l'),(41.02,.64),(41.10,.40,'l'),(41.34,.43),(41.42,.26,'l'))                     # one light after the other goes out
def gelap_(k=.30): return dict(redup=k,amb=(.15,.14,.33),kabut=(11,8,26),bulan=(52,40,104))
def lampu_ungu(e,k): return (e[0]-10,e[1]+6,e[2]-20,(1.9*k,.62*k,2.9*k),180.)
@functools.lru_cache(None)
def _bara(): a=np.zeros((3,3,4),np.uint8); a[1]=a[:,1]=(206,120,255,255); a[1,1]=(248,226,255,255); return gam(a,.2,False,(1,1,1),1.4)
def hantu_dekat(t,P,s=1.,**k): v=suara_gelap(t); return Hantu(t,np.array(P,float)+v3(1.2*sin(t*.9),1.8*sin(t*1.5),0),k=v,s=s,**k),v
_w0=lambda t: (238.,4.,-26.)
cS20=KB((38.45,_w0,5.4,.30,-.16,.05,1000.,(-.01,.02)),(39.30,_w0,6.0,.28,-.14,.03,1000.,(-.01,.02)),(39.82,ikut('R',0,0,-1.),29.,.0,.05,-.05,1300.,(-.03,.03),'j'),(40.66,ikut('R',0,0,-1.),30.,.0,.05,-.04,1300.,(-.03,.03)),(41.72,ikut('R',0,0,0.),17.,-.05,.06,.0,1250.,(-.20,.06)),(43.40,ikut('R',0,0,0.),18.5,-.06,.06,.02,1250.,(-.21,.06)))
def S20(t):
    c=cS20(t); m=mati(t); j=math.exp(-max(0,t-SLIP)*4)*(t>=SLIP); o=K(t,(41.72,0.),(41.80,1.,'l'),(41.88,.2,'l'),(41.98,1.,'l')); b=K(t,(41.9,0.),(43.2,1.)); tw=abs(sin(2*pi*3.4*(t-41.9)))*(41.92<t<43.04)
    r=muka(t,UR,((0,'kaget'),(38.92,'normal'),(39.62,'teriak'),(40.24,'normal'),(41.0,'kaget'),(42.2,'normal')),((0,'BAWAH'),(40.82,'C'),(41.14,'ATAS'),(41.60,'C'),(42.02,'KIRI')),(38.90,39.16,40.28,40.80,41.12,(41.44,41.62),42.6),head=.10*j-.10*math.exp(-((t-39.8)/.2)**2)-.06*K(t,(41.95,0.),(42.1,1.)),pupil=-.2*(t<38.9)-.25*(t>41.9),open=.45,kl=((0,'lebar'),(38.92,'sakit'),(39.3,'marah'),(40.26,'capek'),(40.80,'lebar'),(41.2,'takut'),(42.2,'tajem')))
    L,ka,p,kb,q,lf=gantung(c,t,r,muka(t,UM,((0,'kaget'),),((0,'ATAS'),(41.0,'C'),(41.4,'KANAN')),(38.8,39.9,41.3),pupil=-.2,open=.6,kl=((0,'takut'),))); L+=[kerikil(t,SLIP,22,101,(248,3,-22),(3,9),(20,110),.12),*[debu(t,SLIP+.03*i,(247+6*i,-1,-32),.5,.8,.85,flip=1 if i%2 else -1) for i in range(4)]]
    PH=di_layar(cS20(42.6),.24,-.17,150.); h=Hantu(t,PH+v3(-3*b,-2*tw+1.5*sin(t*1.7),0),k=(.55+.45*tw)*o,s=.95,op=.95*b if t>41.72 else 0.); e=h.mata(c)[0]
    if t>41.6: L.append(h.gambar())
    if o>.05: L+=[pendar(x,9,UNGU,.5*o*(1-b)) for x in h.mata(c)]+[(tuple(x-c.R[2]*3),lambda D,Z,cam,ud,x=x: papan(D,Z,cam,ud,_bara(),x-cam.R[2]*3,.95,o*(1-b*.9),0,1)) for x in h.mata(c)]
    L+=asap_ungu(t,PH+v3(0,30,0)+c.R[2]*16,int(14*b),21,(30,14,6),1.5,1.2,.8)+[aura(PH+v3(0,14,0),62,.42*b)] if b>.02 else []; g=gelap_(m); u=1-m; d=c.F/math.exp(0.) if False else float(c.R[2]@(ka.P-c.C)); fz=K(t,(41.70,0.),(42.1,1.)); return dasar(c,t,L,ka,(lf[0],lf[1],lf[2],tuple(v*(1-.25*u) for v in lf[3]),lf[4]),cS20,(d+28+90*fz,d+420,.6-.25*fz,10),1.08*(.45+.55*m),m,**{**g,'amb':tuple(a*(1-u)+b_*u for a,b_ in zip((.24,.29,.47),g['amb'])),'kabut':tuple(a*(1-u)+b_*u for a,b_ in zip((9,19,36),g['kabut'])),'bulan':tuple(a*(1-u)+b_*u for a,b_ in zip((44,100,136),g['bulan']))},sinar_k=m,obor=m*m,lampu_m=[lampu_ungu(e,.55*o)],jarak=d)
# ==== S22: "Look at you." over his shoulder, from high above ======================================================================================================================================================
YB,PB=.62,-.62
cS22=KB((43.40,ikut('RM',YB,PB,3.,2.),8.6,YB,PB,-.10,1000.,(-.11,.10)),(44.92,ikut('RM',YB,PB,3.,2.),10.6,YB-.05,PB+.04,-.04,1000.,(-.10,.10)))
def S22(t):
    c=cS22(t); v=suara_gelap(t); L,ka,p,kb,q,lf=gantung(c,t,muka(t,UR,((0,'kaget'),(44.2,'normal')),((0,'KIRI'),(43.9,'C'),(44.24,'KIRI')),(43.88,44.22),pupil=-.2,open=.5,kl=((0,'takut'),(44.2,'tajem'))),muka(t,UM,((0,'kaget'),),((0,'ATAS'),),(44.28,),pupil=-.2,open=.6,kl=((0,'takut'),))); u=(t-43.4)/1.52; P=di_layar(c,.25+.015*sin(t*1.1)-.03*u,.10+.012*sin(t*1.7)-.04*u,52.); L+=[aura(P+c.R[2]*4-c.R[1]*2,24,.85),punggung(t,P,.62,.10+.03*sin(t*1.3))]+[(tuple(x),f) for x,f in asap_ungu(t,P+c.R[1]*18+c.R[2]*6,9,28,(16,6,3),.6,1.4,.5,pekat=True)]
    d=float(c.R[2]@(ka.P-c.C)); return dasar(c,t,L,ka,lf,cS22,(d+40,d+420,.45,8),.95,.45,**gelap_(.40),sinar_k=.35,obor=.1,lampu_m=[(ka.P[0]+26,ka.P[1]-60,ka.P[2]+16,(1.7*v,.55*v,2.6*v),170.)],ayun=.5,jarak=d)
cS22b=KB((44.92,ikut('H',.45,0,1.5,-1.),44.,.45,.04,-.14,1700.,(.0,.0)),(46.15,ikut('H',.45,0,1.5,-1.),52.,.40,.04,-.10,1750.,(.0,.0)))
def S22b(t):
    c=cS22b(t); L,ka,p,kb,q,lf=gantung(c,t,muka(t,UR,((0,'normal'),),((0,'BAWAH'),),((44.9,45.3),)),muka(t,UM,((0,'kaget'),),((0,'ATAS'),),(45.5,),open=.5,kl=((0,'takut'),))); v=suara_gelap(t); L+=[tetes_tangan(c,t,a) for a in(45.12,45.78)]; return dasar(c,t,L,ka,lf,cS22b,fok(c,ikut('H')(t),22,300,.8,14),.80,.3,**gelap_(),sinar_k=.25,obor=.1,lampu_m=[(262,-30,-50,(1.5*v,.5*v,2.3*v),120.)])
# ==== S23: "Open your hand, boy ... and it stops hurting": he whispers into his ear ================================================================================================================================
def cS23(t):
    """dolly zoom: he stays the same size, the cave behind them opens up"""
    d=K(t,(46.15,150.),(46.9,146.),(49.0,60.),(50.0,56.)); T=np.array(ikut('R',.36,0,2.,2.)(t)); u=v3(-.36,.07,-.93); u=u/np.linalg.norm(u); return Kam.lihat(T+u*d,T+v3(0,0,0),K(t,(46.15,.03),(50.,-.05)),d*24.5)
def S23(t):
    c=cS23(t); x=K(t,(46.15,0.),(47.0,1.)); g=K(t,(47.9,0.),(49.2,1.)); r=muka(t,UR,((0,'normal'),(46.30,'kaget'),(47.0,'normal')),((0,'C'),(46.34,'KIRI'),(47.02,'C'),(47.42,'KIRI'),(48.12,'BAWAH'),(49.3,'KIRI'),(49.72,'BAWAH')),(46.32,47.0,48.08,(48.70,49.20),49.70),pupil=-.2*(t<47),open=.4,kl=((0,'takut'),(46.9,'sedih'),(48.0,'lemes'),(49.24,'nangis')),head=.05*x+.10*g,lean=.03*g)
    L,ka,p,kb,q,lf=gantung(c,t,r,muka(t,UM,((0,'puppy-eyes'),),((0,'ATAS'),),(48.,),kl=((0,'nangis'),))); PH=np.array(K(t,(46.15,(284.,-50.,-10.)),(47.2,(268.5,-35.,-24.)))); h,v=hantu_dekat(t,PH,K(t,(46.15,.80),(47.2,.62)),roll=-.20*x); L+=[h.gambar(),aura(PH+v3(4,10,0),46,.45)]+asap_ungu(t,PH+v3(6,22,4)+c.R[2]*12,14,23,(22,12,5),1.1,1.2,.75); e=h.mata(c)[0]; d=float(c.R[2]@(ka.P-c.C)); return dasar(c,t,L,ka,lf,cS23,(d+30,d+300,.8,13),.74,.3,**gelap_(.26),sinar_k=.25,obor=.1,lampu_m=[(e[0]-4,e[1]+2,e[2]-26,(1.9*(.4+.6*v),.62*(.4+.6*v),2.9*(.4+.6*v)),120.)],ayun=.5)
# ==== S24: "Hah ... you know what? ... You talk ... way too MUCH.": one take his face, back to show who he is talking to, and in on MUCH ====================================================================================================
cS24=KB((50.00,ikut('R',0,0,1.5,1.),40.,.05,.02,.40,1500.,(.0,.0)),(52.30,ikut('R',0,0,1.5,.5),43.,.03,.02,.43,1500.,(.0,.0)),(52.72,ikut('R',0,0,0.),47.,.0,.03,.36,1550.,(-.01,.0),'j'),(53.62,ikut('R',0,0,0.),46.,.0,.03,.36,1550.,(-.01,.0)),(54.50,ikut('R',0,0,-5.,1.),15.5,.20,.10,.08,1150.,(.02,.05),'s'),(55.42,ikut('R',0,0,-5.,1.),16.5,.20,.10,.07,1150.,(.02,.05)),(55.84,ikut('R',0,0,0.),50.,.0,.03,.38,1550.,(-.01,.0),'j'),(56.60,ikut('R',0,0,0.),52.,.0,.03,.38,1550.,(-.01,.0)))
def S24(t):
    c=cS24(t); h=K(t,(50.0,1.),(51.9,.9),(52.38,0.,'b')); br=sin(2*pi*1.15*(t-50.1)); kt=sum(math.exp(-((t-a)/.09)**2) for a in(53.58,53.74)); s=math.exp(-((t-55.66)/.30)**2)
    r=muka(t,UR,((0,'normal'),(56.32,'kedip-mata')),((0,'BAWAH'),(52.38,'C'),(53.34,'KIRI'),(54.06,'C'),(54.6,'KIRI'),(55.12,'C')),((50.0,50.7),51.1,(51.5,52.0),52.34,53.32,54.04,55.10,56.24),head=.26*h+.035*br*h-.08*K(t,(52.4,0.),(52.8,1.))-.05*s+.05*kt,lean=.07*h+.02*br*h,shrug=.5*kt,open=.15,kl=((0,'lemes'),(52.34,'capek'),(53.30,'sinis'),(55.40,'marah'),(56.05,'sinis')))
    if r['say'] in(None,'diam') and r['expr']=='normal' and t>53.3: r['say']='smirk'
    L,ka,p,kb,q,lf=gantung(c,t,r,muka(t,UM,((0,'puppy-eyes'),(53.0,'normal')),((0,'ATAS'),),(51.2,52.7,54.5),kl=((0,'nangis'),(53.4,'sedih')))); u=K(t,(55.2,0.),(56.3,1.)); PH=di_layar(cS24(54.9),-.24,-.13,104.)+c.R[2]*14*u; g,v=hantu_dekat(t,PH,.98,flip=1,roll=.12+.06*u); L+=[g.gambar(),aura(PH+v3(0,14,0),56,.45)]+asap_ungu(t,PH+c.R[1]*42+c.R[2]*30,14,24,(28,9,5),1.3,1.2,.7); e=g.mata(c)[0]; return dasar(c,t,L,ka,lf,cS24,fok(c,ka.P,30,300,.75,12),.98,.4,**gelap_(),sinar_k=.3,obor=.1,lampu_m=[(e[0]+8,e[1]+8,e[2]-22,(1.1,.36,1.7),170.),(222,20,-70,(.8,.5,.3),100.)],ayun=.35)
CUT=[('S8',12.78),('S10',19.40),('S11',21.30),('S12',23.20),('S13',24.55),('S15',27.60),('S16',29.75),('S18',34.20),('S20',38.45),('S22',43.40),('S22b',44.92),('S23',46.15),('S24',50.0)]
