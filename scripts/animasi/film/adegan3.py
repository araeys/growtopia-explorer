"""HOLD ON, part 3 (56.6 - 99.73): look at me, "don't you DARE", the blast, the pull (one curve from the edge to the ground), sitting, the hug"""
from adegan2 import *
import adegan2 as A2
from scipy.interpolate import PchipInterpolator,CubicSpline
def KS(*Q):
    """like KB, but the camera flows through its keys without stopping"""
    X=PchipInterpolator([q[0] for q in Q],np.array([(*q[1],math.log(q[2]),q[3],q[4],q[5],math.log(q[6]),*q[7]) for q in Q],float)); a,b=Q[0][0],Q[-1][0]
    def f(t): v=X(max(a,min(b,t))); return bidik(v[:3],math.exp(v[3]),v[4],v[5],v[6],math.exp(v[7]),v[8],v[9])
    return f
def tangis(c,t,nm,ka,p,*T,**k):
    """tears: (time, left eye?) ..."""
    return sum((air(c,t,a,nm,ka,p,kiri,**k) or [] for a,kiri in T),[])
# ==== S26 - S29: they talk ======================================================================================================================================================================================
def bay_hantu(t,c,x,y,d,s=.8,k=None,flip=1,b=1.,sd=31):
    """the Shadow somewhere in the back of the picture"""
    PH=di_layar(c,x,y,d); h,v=hantu_dekat(t,PH,s,flip=flip,op=b); h.k*=b if k is None else k*b; return [h.gambar(),aura(PH+v3(0,14,0),54*s,.40*b)]+asap_ungu(t,PH+v3(0,26,2)+c.R[2]*14,12,sd,(24*s,12,5),1.3*s,1.2,.7*b),h.mata(c)[0],v
# "Hey. Hey, look at me. ... You tried, okay?" Mia from above left; closer on "look at me", then both of them
cS26=KB((56.60,ikut('M',.42,-.30,1.),21.,.42,-.30,-.10,1300.,(.02,.03)),(58.32,ikut('M',.42,-.30,1.),24.,.42,-.30,-.07,1300.,(.02,.03)),(58.78,ikut('M',.42,-.30,1.),39.,.36,-.26,-.02,1500.,(.0,.03),'j'),(59.70,ikut('M',.42,-.30,1.),41.,.36,-.26,-.02,1500.,(.0,.03)),(60.50,ikut('RM',.42,-.30,1.),19.,.44,-.20,.04,1400.,(.0,.03),'s'),(62.02,ikut('RM',.42,-.30,1.),21.5,.44,-.18,.03,1400.,(.0,.03)))
def S26(t):
    c=cS26(t); m=muka(t,UM,((0,'puppy-eyes'),(57.40,'normal'),(59.18,'puppy-eyes'),(60.04,'normal'),(61.34,'puppy-eyes')),((0,'BAWAH'),(56.96,'ATAS'),(57.86,'C'),(58.16,'ATAS'),(59.26,'BAWAH'),(59.98,'ATAS'),(61.36,'BAWAH'),(61.90,'ATAS')),(56.94,57.84,58.38,(59.24,59.50),59.96,60.66,(61.40,61.66)),open=.45,kl=((0,'nangis'),(57.38,'sedih'),(58.42,'takut'),(59.2,'nangis'),(60.0,'lembut'),(61.3,'nangis')),head=.05*K(t,(57.3,0.),(57.6,1.),(58.4,.2),(58.8,1.))-.05*math.exp(-((t-59.34)/.10)**2)-.04*math.exp(-((t-61.6)/.12)**2),shrug=1.+.6*math.exp(-((t-59.34)/.10)**2)+.6*math.exp(-((t-61.6)/.12)**2))
    r=muka(t,UR,((0,'normal'),(60.7,'kaget'),(61.2,'normal')),((0,'KIRI'),(57.62,'BAWAH')),(57.6,58.9,60.68,61.7),pupil=-.2*(60.7<t<61.2),open=.3,kl=((0,'capek'),(57.6,'sedih'),(60.7,'takut'),(61.2,'sedih')))
    L,ka,p,kb,q,lf=gantung(c,t,r,m); G_,e,v=bay_hantu(t,cS26(61.0),.36,-.26,190.,1.05,.8,-1,K(t,(59.8,0.),(60.4,.9))); L+=G_+tangis(c,t,'Mia',kb,q,(58.55,True),(60.65,True))
    return dasar(c,t,L,ka,lf,cS26,fok(c,kb.P,26,360,.75,13),1.,.55,**gelap_(.40),sinar_k=.4,obor=.1,lampu_m=[lampu_ungu(e,.35)],ayun=.25)
# her fingers open: she wants to let go. "No." His hand closes again
TNO=63.04; PUKUL+=[(TNO+.03,.45,-1)]
cS27b=KB((62.02,ikut('H',-.34,.10,1.,0.),45.,-.34,.10,.10,1800.,(.0,.0)),(62.98,ikut('H',-.34,.10,1.,1.),49.,-.34,.10,.12,1800.,(.0,.0)),(63.28,ikut('H',-.34,.10,1.,0.),60.,-.28,.08,-.04,1900.,(.0,.0),'j'),(63.36,ikut('H',-.34,.10,1.,0.),60.5,-.28,.08,-.04,1900.,(.0,.0)))
def S27b(t):
    c=cS27b(t); u=K(t,(62.12,0.),(62.66,.9),(63.0,1.),(63.10,.12,'o'),(63.3,.0)); ka,p,kb,q=duo(c,t,muka(t,UR,((0,'kaget'),),((0,'BAWAH'),),()),muka(t,UM,((0,'puppy-eyes'),),((0,'ATAS'),),((62.0,62.9),),kl=((0,'nangis'),))); T=np.array(q['pegang']['R']); q['pegang']['R']=tuple(T+di_kartu(ka,-1.3*u,2.0*u)); f=lengan_saja(ka,p,t,p['pegang']['R']); fl=lentera(kb,q,t)[1]
    L=[orang('Raey',ka,p,t),orang('Mia',kb,q,t),(tuple(np.array(p['pegang']['R'])-c.R[2]*9),f[1]),rantai(t,-.02,.07),tetes_tangan(c,t,62.62)]; return dasar(c,t,L,ka,(fl[0],fl[1]-2,fl[2]-15,(2.3,1.12,.36),88.),cS27b,fok(c,p['pegang']['R'],22,300,.8,14),.95,.5,**gelap_(.36),sinar_k=.35,obor=.1)
# "Don't you DARE say goodbye to ME! ... Not you too": one take on his face; the camera jumps in on DARE
cS28=KB((63.36,ikut('R',0,0,-1.),19.5,.12,.10,.26,1400.,(-.01,.03)),(65.33,ikut('R',0,0,-1.),24.,.08,.09,.32,1450.,(-.01,.03)),(65.76,ikut('R',0,0,0.),44.,.0,.05,.50,1650.,(-.01,.01),'j'),(66.48,ikut('R',0,0,0.),45.,.0,.05,.49,1650.,(-.01,.01)),(66.86,ikut('R',0,0,0.),53.,-.02,.04,.42,1700.,(-.01,.0),'j'),(67.60,ikut('R',0,0,0.),51.,-.02,.04,.42,1700.,(-.01,.0)),(69.05,ikut('R',0,0,0.),44.,-.02,.05,.44,1650.,(-.01,.01)))
def S28(t):
    c=cS28(t); s=math.exp(-((t-65.60)/.20)**2)+.8*math.exp(-((t-66.66)/.18)**2); w=K(t,(66.84,0.),(67.2,1.)); sb=math.exp(-((t-67.32)/.09)**2)+math.exp(-((t-67.58)/.09)**2)
    r=muka(t,UR,((0,'kaget'),(63.40,'normal'),(65.44,'teriak'),(65.84,'normal'),(66.54,'teriak'),(66.80,'puppy-eyes'),(67.78,'normal'),(68.70,'puppy-eyes')),((0,'BAWAH'),(64.0,'C'),(64.12,'BAWAH'),(66.84,'C'),(67.80,'BAWAH')),(63.38,64.06,64.90,(66.80,67.02),(67.18,67.66),(68.74,68.96)),pupil=-.25*(t<63.4)-.25*(65.44<t<66.8),open=.45,kl=((0,'lebar'),(63.38,'takut'),(64.02,'tajem'),(65.40,'marah'),(66.76,'nangis')),head=-.10*s+.08*w-.05*sb+.05*sin(2*pi*2.*t)*K(t,(63.38,0.),(63.5,1.),(64.0,1.),(64.1,0.)),lean=.06*s+.02*sb)
    L,ka,p,kb,q,lf=gantung(c,t,r,muka(t,UM,((0,'kaget'),(66.9,'puppy-eyes')),((0,'ATAS'),),(64.,66.),kl=((0,'takut'),(66.9,'nangis')))); G_,e,v=bay_hantu(t,cS28(63.8),-.30,-.12,170.,.95,.7,1,1-K(t,(65.0,0.),(65.5,1.))); L+=G_+tangis(c,t,'Raey',ka,p,(66.70,True),(68.05,False),lama=.9)
    return dasar(c,t,L,ka,lf,cS28,fok(c,ka.P,26,300,.8,13),1.05+.15*s,.6,**gelap_(.38),sinar_k=.35,obor=.1,lampu_m=[lampu_ungu(e,.4)],ayun=.3)
# "Please. Not you too." from the other side, both of them: his tear falls, she holds on again
cS29b=KB((69.05,ikut('RM',.62,.12,1.,1.),15.5,.62,.12,-.12,1100.,(.02,.03)),(70.60,ikut('RM',.62,.12,1.,1.),18.,.58,.12,-.08,1100.,(.02,.03)),(71.50,ikut('RM',.62,.12,1.,1.),20.,.56,.12,-.05,1100.,(.02,.03)))
def S29b(t):
    c=cS29b(t); g=K(t,(70.72,0.),(70.96,1.,'o')); m=muka(t,UM,((0,'puppy-eyes'),(70.74,'normal')),((0,'ATAS'),(70.72,'KANAN'),(70.98,'ATAS')),((69.90,70.06),70.70,71.2),open=.45,kl=((0,'nangis'),(70.74,'tajem')),head=-.06*g,armL=.45+1.9*g,elbL=.3-.2*g); r=muka(t,UR,((0,'puppy-eyes'),(69.14,'normal'),(69.96,'puppy-eyes'),(70.18,'normal'),(71.42,'puppy-eyes')),((0,'BAWAH'),),(69.12,69.94,(70.9,71.0)),open=.3,head=.06,kl=((0,'nangis'),))
    L,ka,p,kb,q,lf=gantung(c,t,r,m); L+=tangis(c,t,'Raey',ka,p,(68.05,False),(69.75,True),lama=.9)+tangis(c,t,'Mia',kb,q,(69.55,True)); return dasar(c,t,L,ka,lf,cS29b,fok(c,ka.P,30,340,.65,12),1.0,.6,**gelap_(.36),sinar_k=.35,obor=.1,lampu_m=[(276,-56,-16,(.8,.25,1.3),130.)],ayun=.2)
# ==== S30: "Then FALL with her!" ==================================================================================================================================================================================
PUKUL+=[(72.20,.7,-1),(72.9,.5,1)]
cS30=KC((71.50,(206,30,-92),(262,-30,-20),-.08,1000.),(72.08,(205,31,-93),(262,-31,-20),-.05,1000.),(72.50,(216,20,-74),(262,-38,-10),.08,1120.,'j'),(73.20,(214,22,-77),(262,-40,-10),.11,1080.))
def petir(t,A_,B_,n=2,seed=3,w=8.,k=1.):
    """Ray's lightning strips in violet, from A to B"""
    L=[]
    for i in range(n):
        q=np.random.default_rng(int(t*22)*7+i+seed); A1,B1=np.array(A_,float),np.array(B_,float)+q.uniform(-1,1,3)*np.array((12,10,6)); pts=[A1+(B1-A1)*u+q.normal(0,1,3)*np.array((6,5,2))*(0<u<1) for u in np.linspace(0,1,5)]
        def f(D,Z,cam,ud,pts=pts,i=i):
            for j,(a,b) in enumerate(zip(pts,pts[1:])): d=b-a; nn=np.cross(d,(a+b)/2-cam.C); nn/=np.linalg.norm(nn)+1e-9; quad(D,Z,cam,_petir(int(t*22)+i+j),a-nn*w/2,d,nn*w,ud,op=k,tulis=False,bias=3.)
        L.append((tuple((A1+B1)/2),f))
    return L
@functools.lru_cache(None)
def _petir(i):
    F=sorted(glob.glob(SEQ+'Particles/ElectricStraight_*.png')); a=np.array(Image.open(F[i%len(F)]).convert('RGBA')).astype(np.float32)[1::3,1::3]; ys=np.where(a[...,3].max(1)>0)[0]; a=a[ys[0]:ys[-1]+1] if len(ys) else a; v=a[...,:3].max(-1,keepdims=True)/255; e=v*np.float32((190,110,255))+(v>.85)*60; return Gambar(e*0,a[...,3]/255,e*1.5)
def S30(t):
    c=cS30(t); g=K(t,(71.5,0.),(71.95,.35),(72.12,.35),(72.34,1.,'o'),(73.2,1.12)); lj=masuk((t-72.92)/.28,2.); v=suara_gelap(t); PH=di_layar(cS30(71.8),.16,-.20,190.)*(1-lj)+di_layar(cS30(73.),.06,-.10,130.)*lj; h=Hantu(t,PH+v3(0,2*sin(t*9)*v,0),k=max(.7,v),s=1.5+1.2*g,sq=.05*g*sin(t*8)); e=h.mata(c)[0]; u=K(t,(72.1,0.),(72.3,1.),(73.2,1.3))
    L,ka,p,kb,q,lf=gantung(c,t,muka(t,UR,((0,'kaget'),(72.2,'teriak')),((0,'BAWAH'),(71.62,'KIRI')),(71.60,72.14),pupil=-.3,open=.8,head=-.10*u*.6,kl=((0,'takut'),(72.2,'lebar'))),muka(t,UM,((0,'kaget'),(72.2,'teriak')),((0,'KANAN'),),(71.7,),pupil=-.3,open=.8,kl=((0,'takut'),(72.2,'lebar'))))
    L.pop(3)                                                                                       # from down here the bolt of the chain would hang right in front of her face
    for d_ in(p,q):
        if d_['say'] in(None,'diam') and t>72.25: d_['say']='u' if t<72.6 else 'e'
    L+=[h.gambar(),aura(PH+c.R[1]*34+c.R[2]*50,150*(.6+.4*g),.95)]+asap_ungu(t,PH+c.R[1]*96+c.R[2]*34,26,33,(74,22,8),2.4,1.,.85,pekat=True); L+=petir(t,PH+v3(-20,30,-6),(282,0,-32),3,3,12.,min(1,u)) if t>72.2 else []
    return dasar(c,t,L,ka,lf,cS30,(150,620,.3,7),.65,.3,**gelap_(.26),sinar_k=.2,obor=.1,lampu_m=[(e[0]-6,e[1]+20,e[2]-34,(3.6*v+1.6*u,1.*v+.5*u,5.4*v+2.2*u),300.),(282,-10,-46,(2.4*u,.9*u,3.8*u),130.)],ayun=.5,putih=.10*(72.18<=t<72.215))
# ==== S31: the blast, "come on... come ON!": wide, down to the two of them, into his face =========================================================================================================================
def pecah(t): return [kerikil(t,TF,46,201,(280,2,-20),(4,12),(60,240),.10),kerikil(t,TF+.02,30,202,(258,6,-24),(3,9),(40,170),.2),kerikil(t,73.65,20,203,(262,16,-10),(4,11),(10,60),.5),kerikil(t,75.2,16,204,(258,14,-10),(3,9),(10,50),.9)]
HID3=(*HID,'jembatan2','balok')
cS31=KB((73.20,(256.,-4.,-24.),5.9,.50,.13,.06,1220.,(.0,.0)),(73.46,(255.,-3.,-24.),5.3,.50,.14,.10,1180.,(.0,.0),'o'),(74.02,(254.,0.,-24.),5.9,.48,.12,.05,1220.,(.0,.0)),(75.06,ikut('RM',.20,0,1.),17.,.20,.04,-.03,1350.,(.02,.04),'s'),(75.46,ikut('RM',.20,0,1.),17.5,.20,.04,-.03,1350.,(.02,.04)),(75.88,ikut('R',0,0,0.),42.,-.04,.06,-.14,1600.,(-.03,.02),'j'),(76.60,ikut('R',0,0,0.),46.,-.05,.07,-.17,1600.,(-.03,.02)))
def S31(t):
    c=cS31(t); w=henti(t,TF,.06,.32); f=math.exp(-max(0,t-TF)*4.5)*(t>=TF); s=math.exp(-((t-75.8)/.25)**2); u=K(t,(75.15,0.),(75.4,1.,'o'),(76.5,.8)); co=sum(math.exp(-((t-a)/.13)**2) for a in(74.10,74.56,75.30))
    r=muka(t,UR,((0,'teriak'),(73.62,'normal'),(75.56,'teriak'),(76.18,'normal')),((0,'BAWAH'),(73.24,'C'),(73.66,'BAWAH'),(74.98,'C'),(75.20,'BAWAH')),((73.22,73.60),74.3,74.98,(76.20,76.60)),pupil=-.25*(t<73.7),open=.5,kl=((0,'sakit'),(73.62,'sakit'),(74.0,'tajem'),(75.5,'marah'),(76.18,'sakit')),head=.10*f-.08*s-.04*co,lean=-.10*u-.03*co)
    if 73.3<t<74.0 or t>76.2: r['say']='i'
    L,ka,p,kb,q,lf=gantung(c,t,r,muka(t,UM,((0,'teriak'),(74.0,'kaget'),(74.9,'puppy-eyes'),(75.3,'normal')),((0,'ATAS'),),((73.24,73.7),74.4,75.28,76.0),pupil=-.25*(t<74.9),open=.6,armL=.45+2.*u,elbL=.3-.2*u,kl=((0,'takut'),(74.9,'nangis'),(75.3,'tajem')))); L+=[tunggul(t,miring(w))]+pecah(w)+[tetes_tangan(c,t,75.02)]
    if t<74.9:
        for i,(x,y,z,a) in enumerate(((284,-6,-34,0.),(272,8,-38,.05),(296,4,-34,.10),(266,-4,-30,.17))): L.append(debu(w,TF+a,(x,y,z),.48,1.2,1.,'Explode','ungu',1 if i%2 else -1,False,6.,.9))
        for i in range(12): r_=np.random.default_rng(60+i); L.append(debu(w,TF+.08+.04*i,(r_.uniform(250,306),r_.uniform(-6,30),r_.uniform(-36,20)),.9,1.4,.75,'Debu',(1.3,1.1,1.6),1 if i%2 else -1,False,22.))
    PH=di_layar(cS31(73.9),.24,-.26,250.); h,v=hantu_dekat(t,PH,2.3); L+=[h.gambar(),aura(PH+v3(0,30,0),120,.6)]+asap_ungu(t,PH+v3(0,60,0)+c.R[2]*24,20,34,(60,26,8),2.2,1.,.8)+(petir(t,PH+v3(-20,30,-6),(284,0,-34),3,5,12.,1-ss((t-73.3)/.35)) if t<73.7 else [])
    e=h.mata(c)[0]; k=.4+.6*K(t,(75.2,0.),(76.6,1.)); z=K(t,(74.1,0.),(75.0,1.)); return dasar(c,t,L,ka,lf,cS31,fok(c,ka.P,30+30*(1-z),340+100*(1-z),.35+.4*z,8+4*z),.85+.3*z,.4+.4*z,**gelap_(.32+.10*z),sinar_k=.3+.2*z,obor=.1,lampu_m=[lampu_ungu(e,.7*(1-.5*z)),(284,-12,-50,(9*f,4.2*f,11*f),220.),(206,20,-60,(.5*k*z,1.2*k*z,1.7*k*z),120.)],ayun=.5,putih=.07*(TF<=t<TF+.034)) | dict(sembunyi=HID3)
# ==== S33: he gets on his knees, heaves, throws himself back; she swings up round him, flies over him; both hit the ground: one curve, one take ==========================================================
T0,TBR,TR,TLP=76.60,77.16,77.20,77.37                                                               # starts; the stump gives way; his feet leave it; their hands part
TJ=77.90; TJ2=78.11; TJ3=78.63; XJ=352.; PUKUL+=[(76.72,.5,1),(TJ,1.2,1),(TJ2,.7,-1),(TJ3,.6,1)]
def alas2(r,flip): return max((x-16)*flip*sin(r)+(y-16)*cos(r) for x in(8.,25.) for y in(1.,31.5))
def muka_tunggul(x,a=.21): A_,B_=putar((236,0,0),a),putar((304,0,0),a); return A_[1]+(B_[1]-A_[1])*(x-A_[0])/(B_[0]-A_[0])
def alir(*Q):
    """(time, value or dict) ... -> a smooth curve through all of them, never a stop in between"""
    T=[q[0] for q in Q]
    if isinstance(Q[0][1],dict): k=sorted({x for _,d in Q for x in d}); X=PchipInterpolator(T,np.array([[d.get(x,0.) for x in k] for _,d in Q],float)); return lambda t: dict(zip(k,map(float,X(max(T[0],min(T[-1],t))))))
    X=PchipInterpolator(T,np.array([q[1] for q in Q],float)); return lambda t: X(max(T[0],min(T[-1],t)))
roR=alir((T0,-1.47-miring(T0)),(76.74,-1.68),(76.98,-1.02),(TR,-.38),(77.55,.62),(TJ,1.42),(78.14,2.02),(78.46,1.52),(78.70,1.46),(80.2,1.46))
_A3=np.load('_cache/alas33.npy') if __import__('os').path.exists('_cache/alas33.npy') else None          # as in S8: how far the lowest drawn pixel of Raey (1) and Mia (2) lies under the middle of the card, from ukur_alas.py
def alasR(t): return alas2(float(roR(t)),-1) if _A3 is None else float(np.interp(t,_A3[0],_A3[1]))
def alasM(t,ro): return alas2(ro,1) if _A3 is None else float(np.interp(t,_A3[0],_A3[2]))
_vR=((322.-262.)/(TJ-TR),0.,(-8.+30.)/(TJ-TR)); GR=330.; _y0=muka_tunggul(262.)-alas2(-.38,-1)+1.2; _y1=-alasR(TJ); _vy=(_y1-_y0-.5*GR*(TJ-TR)**2)/(TJ-TR)
@functools.lru_cache(None)
def _jR(): P0=Pr(T0); return CubicSpline([T0,76.74,76.98,TR],np.array([P0,P0+v3(-1.2,.9,0),(246.,muka_tunggul(246.)-alas2(-1.02,-1)+1.4,-33.),(262.,_y0,-30.)]),bc_type=((1,np.zeros(3)),(1,np.array((_vR[0],_vy,_vR[2])))))
def jR(t):
    """where the middle of his body is"""
    if t<=TR: return _jR()(max(T0,t))
    if t<=TJ: q=t-TR; return v3(262.+_vR[0]*q,_y0+_vy*q+.5*GR*q*q,-30.+_vR[2]*q)
    q=t-TJ; x=322.+9.5*(1-math.exp(-q/.24)); h=5.*4*(q/.26)*(1-q/.26) if q<.26 else 1.4*4*((q-.26)/.15)*(1-(q-.26)/.15) if q<.41 else 0.; return v3(x,-alasR(t)-h,-8.)
_aH=CubicSpline([T0,76.76,77.0,TR,TLP],np.array([math.atan2(8.6,-4.2),1.86,2.62,3.62,4.55]),bc_type=((1,0.),(1,5.2)))    # the hand goes round his shoulder: down left, left, up
_rM=CubicSpline([T0,76.76,77.0,TR,TLP],np.array([swM(T0),-.10,.10,.46,.90]),bc_type=((1,0.),(1,2.4)))
cS33=KS((T0,(246,-3,-32),11.5,.34,.14,.07,1150.,(.0,.0)),(76.80,(245,-3,-32),12.2,.34,.14,.08,1150.,(.0,.0)),(77.06,(254,-10,-30),10.4,.22,.10,.03,1150.,(.0,.0)),(77.36,(284,-30,-24),8.9,.06,.05,-.03,1150.,(.0,.0)),(77.66,(313,-32,-18),8.7,-.08,.02,-.05,1150.,(.0,.0)),(77.96,(335,-18,-12),9.6,-.16,-.02,-.03,1150.,(.0,.0)),(78.30,(345,-13,-11),11.2,-.18,-.04,.0,1200.,(.0,.0)),(78.80,(353,-10,-11),13.0,-.18,-.04,.02,1250.,(.0,.0)),(80.20,(355,-9.5,-11),14.6,-.16,-.04,.03,1300.,(.0,.0)))
psR=lambda p0: alir((T0,p0),(76.76,{**p0,'lean':p0['lean']+.10,'legL':.35,'liftL':1.2,'shrug':.4}),(76.98,dict(lean=-.18,head=-.42,legL=1.05,legR=.55,liftL=1.6,liftR=1.0,footL=.5,footR=.6,armL=-1.0,elbL=-.7,rambut=-.1)),(TR,dict(lean=-.24,head=-.16,legL=.42,legR=-.22,footL=.3,footR=.5,armL=-1.7,elbL=-.3,rambut=-.35,shrug=.5)),(77.52,dict(lean=-.02,head=-.30,legL=1.0,legR=.50,liftL=.8,liftR=.4,footL=.5,footR=.3,armL=-2.3,elbL=-.2,rambut=-.5)),(TJ,dict(lean=.04,head=-.42,legL=.62,legR=.20,liftL=.4,footL=.4,footR=.3,armL=-2.0,elbL=-.3,rambut=-.3)),(78.08,dict(lean=.10,head=-.12,legL=1.05,legR=.70,liftL=.9,liftR=.6,footL=.3,footR=.1,armL=-1.2,elbL=-.4,rambut=.4,heady=.9)),(78.46,dict(lean=.0,head=-.30,legL=.34,legR=-.18,footL=.4,footR=.2,armL=-1.5,elbL=-.3,rambut=-.1)),(78.8,dict(lean=.0,head=-.24,legL=.20,legR=-.10,footL=.4,footR=.2,armL=-1.3,elbL=-.35)),(80.2,dict(lean=.0,head=-.20,legL=.22,legR=-.10,footL=.4,footR=.2,armL=-1.3,elbL=-.35)))
aR=alir((TLP,4.55),(77.58,5.15),(TJ,5.95),(78.2,6.30),(78.8,6.20),(80.2,6.20)); rR=alir((TLP,9.5),(TJ,8.8),(78.8,8.0),(80.2,8.0))
psM=lambda q0: alir((T0,q0),(76.98,dict(armL=1.5,elbL=.3,legL=-.45,legR=.10,liftL=-.8,liftR=-.5,footL=.6,footR=.5,head=-.28,shrug=1.,rambut=.45)),(TR,dict(armL=2.1,elbL=.2,legL=-.30,legR=.38,liftL=-1.0,liftR=-.4,footL=.7,footR=.6,head=-.20,shrug=.8,rambut=.6)),(77.60,dict(armL=2.5,elbL=.1,legL=.30,legR=-.42,liftL=-.5,liftR=-.9,footL=.7,footR=.6,head=-.30,shrug=.5,rambut=.5)),(TJ2,dict(armL=2.3,elbL=-.3,legL=.10,legR=-.20,footL=.7,footR=.6,head=-.42,shrug=.5,rambut=.3)),(78.36,dict(armL=1.2,elbL=-1.0,legL=1.0,legR=.6,liftL=1.2,liftR=.8,footL=.4,footR=.3,head=.25,shrug=1.,rambut=-.5)),(TJ3,dict(armL=1.7,elbL=-.4,legL=.35,legR=-.10,footL=.7,footR=.6,head=-.20,shrug=.5,rambut=.3)),(78.82,dict(armL=1.45,elbL=-.6,legL=.08,legR=-.05,footL=.8,footR=.6,head=-.40,shrug=.3,rambut=0.)),(80.2,dict(armL=1.40,elbL=-.65,legL=.05,legR=-.05,footL=.8,footR=.6,head=-.46,shrug=.3)))
@functools.lru_cache(None)
def _awal33():
    c=cS33(T0); ka,p,kb,q=duo(c,T0); g=lambda d,k: {x:float(d.get(x,0.)) for x in('lean','head','legL','legR','liftL','liftR','footL','footR','armL','elbL','rambut','shrug','heady')}; return psR(g(p,0)),psM(g(q,0)),float(np.hypot(4.2,8.6))
def bawa(t):
    """both cards while they still hold hands"""
    c=cS33(t); pr,pm,r0=_awal33(); p=pr(t); ka=Kartu(c,jR(t),roll=float(roR(t)),flip=-1,pusat=True); S=bahu(ka,p); a=float(_aH(max(T0,min(TLP,t)))); H=S+ka.r0*cos(a)*r0+v3(0,sin(a)*r0,0)-ka.n0*1.; kb=P_dari(c,H,(30.,9.2),float(_rM(max(T0,min(TLP,t)))),1,True); return c,ka,p,kb,H,S
@functools.lru_cache(None)
def _lempar():
    """how she flies on when he lets go: the speed she has at that moment, nothing added"""
    h=1/240; A_,B_=bawa(TLP-h)[3].P,bawa(TLP)[3].P; V=(B_-A_)/h; V[2]=(-14.-B_[2])/(TJ2-TLP); T=TJ2-TLP; g=2*(-alasM(TJ2,1.62)-B_[1]-V[1]*T)/T**2; return B_,V,g
rMt=alir((TLP,.90),(77.7,1.34),(TJ2,1.66)); rMj=alir((TJ2,1.66),(78.20,2.3),(78.40,5.1),(TJ3,7.86),(78.74,7.92),(78.9,7.80),(80.2,7.80))
def tarik(t):
    c=cS33(t); pr,pm,r0=_awal33()
    if t<=TLP:
        _,ka,p,kb,H,S=bawa(t); q=pm(t); d=(S-H)/(np.linalg.norm(S-H)+1e-9); p['pegang']=dict(R=tuple(H+d*.6)); q['pegang']=dict(R=tuple(H-d*.6))
    else:
        p,q=pr(t),pm(t); ka=Kartu(c,jR(t),roll=float(roR(t)),flip=-1,pusat=True); S=bahu(ka,p); a=float(aR(t)); r=float(rR(t)); p['pegang']=dict(R=tuple(S+ka.r0*cos(a)*r+v3(0,min(sin(a)*r,-1.2-S[1]),0))); B0,V,g=_lempar(); u=t-TLP; T=TJ2-TLP
        if t<=TJ2: P=B0+V*u+v3(0,.5*g*u*u,0); ro=float(rMt(t))
        else:                                                                                      # bounces once, goes head over heels, last thump
            L_=B0+V*T; x1=367.; w=min(1.,(t-TJ2)/(TJ3-TJ2)); ro=float(rMj(t)); x=L_[0]+(x1-L_[0])*(1-(1-w)**1.35) if w<1 else x1+3.*(1-math.exp(-(t-TJ3)/.12)); hop=4.5*4*w*(1-w) if w<1 else 1.6*4*((t-TJ3)/.18)*(1-(t-TJ3)/.18) if t<TJ3+.18 else 0.; P=v3(x,-alasM(t,ro)-hop,-14.)
        kb=Kartu(c,P,roll=ro,flip=1,pusat=True); hx,hy=alir((TLP,(30.,9.2)),(77.7,(28.5,7.2)),(TJ2,(27.,9.)),(78.36,(25.5,17.)),(TJ3,(27.5,12.)),(80.2,(27.,13.)))(t); q['pegang']=dict(R=(float(hx),float(hy)))
    n=napas(t,.95,K(t,(78.5,0.),(79.2,1.))); m=napas(t+.4,.95,K(t,(78.9,0.),(79.4,1.))); co=sum(math.exp(-((t-a)/.07)**2) for a in(79.33,79.56,79.80)); i1,i2,i3=[math.exp(-max(0,t-a)*8)*cos(max(0,t-a)*24)*(t>=a) for a in(TJ,TJ2,TJ3)]
    p['lean']+=.03*n; p['head']+=.02*n; p['sq']=.14*i1+.012*n; p['darah']=1.; p.update({'lantai':-1.} if t>TJ-.12 else {}); q['lean']=q.get('lean',0.)+.02*m-.10*co; q['head']+=.02*m+.18*co; q['sq']=.12*i2+.14*i3+.012*m; q['heady']=q.get('heady',0.)+.8*co+.9*abs(i3)*.6; q['shrug']+=.6*co; q['rambut']+=.1*co; return c,ka,p,kb,q
def batu_jatuh(t):
    """the ceiling comes down on the Shadow, the stump goes after him"""
    L=[]
    for i,(x,y,z,a,s,v) in enumerate(((250,-250,10,76.95,2.6,1.),(286,-270,16,77.02,3.2,-1.3),(222,-260,4,77.10,2.2,.8),(264,-300,24,77.14,3.4,.6),(306,-280,30,77.2,2.4,-1.),(238,-290,16,77.28,2.8,1.4))):
        q=t-a
        if q>0: P=(x,y+120*q+.5*520*q*q,z); L.append((P,lambda D,Z,cam,ud,P=P,s=s,v=v,q=q,i=i: papan(D,Z,cam,ud,keping(700+i,(DIRT,COB,GLA),(14,22)),P,s,1.,v*q*2.,1,tulis=True)))
    return L
def reda(t):
    """the light of the cave comes back"""
    k=K(t,(77.6,.55),(84.,1.)); return dict(redup=.36+.64*k,amb=(.20,.23,.41),kabut=(10,17,34),bulan=(46,92,134),obor=.35+.65*k,sinar_k=1.)
def puing_lantai(): return ((316,-4,-14),lambda D,Z,cam,ud: [Puing(71,TS,30,(308,-2,-4),(-.10,-1,-.30),(50,170),.60,360.,(12,2,18),(DIRT,COB,MOSS),(3,9))(D,Z,cam,ud,60.),Puing(206,TJ,26,(XJ+4,-2,-6),(.1,-1,-.2),(30,150),.7,360.,(26,2,16),(DIRT,COB),(3,8))(D,Z,cam,ud,99.)])
def puing_jatuh(w): return ((316,-4,-14),lambda D,Z,cam,ud: [Puing(71,TS,30,(308,-2,-4),(-.10,-1,-.30),(50,170),.60,360.,(12,2,18),(DIRT,COB,MOSS),(3,9))(D,Z,cam,ud,60.),Puing(206,TJ,26,(326,-2,-4),(.1,-1,-.2),(30,150),.7,360.,(26,2,16),(DIRT,COB),(3,8))(D,Z,cam,ud,w)])
def S33(t):
    c,ka,p,kb,q=tarik(t); j=max(0,t-TBR); a=miring(t)+1.1*j*j+.3*j; ge=(-5*j,.5*430*j*j,0); f=math.exp(-max(0,t-TJ)*8)*(t>=TJ); w=t
    p.update(muka(t,UR,((0,'teriak'),(78.02,'normal'),(79.6,'males')),((0,'BAWAH'),(76.96,'C'),(77.42,'KANAN'),(77.86,'C'),(78.9,'ATAS'),(79.4,'C')),((76.62,76.90),77.40,(77.84,78.46),78.88,79.36,(79.9,80.2)),pupil=-.2*(t<78),open=.5,kl=((0,'marah'),(77.24,'lebar'),(TJ-.04,'sakit'),(78.8,'capek'),(79.6,'lemes')))); q.update(muka(t,UM,((0,'teriak'),(78.40,'normal')),((0,'ATAS'),(77.42,'BAWAH'),(77.9,'C'),(79.0,'BAWAH')),(76.7,77.40,(TJ2-.04,78.92),(79.27,79.90),80.1),pupil=-.25*(t<78),open=.5,kl=((0,'takut'),(77.3,'lebar'),(TJ2-.02,'sakit'),(78.95,'capek'))))
    if TJ<t<78.25 and p['say'] in(None,'diam'): p['say']='i'
    q['tanpa_lentera']=t>=TJ2; fl=lentera(kb,q,t,.35)[1]; ll=[]
    if t>=TJ2: h=t-TJ2; x=K(t,(TJ2,366.),(78.75,397.,'o')); y=-abs(sin(pi*h/.30))*7*math.exp(-h*3.2)*(h<.9); ll,_l=lampu_lantai(t,(x,y-(4.5 if h<.62 else 0),-30.),roll=(6.283*K(t,(TJ2,0.),(78.71,1.,'o'))) if h<.62 else 0.,tegak=h>=.62); fl=(x-4,y-8,-34.)
    an=.4*K(t,(76.95,0.),(77.25,1.),(TJ-.1,1.),(TJ+.1,0.)); r_t=lambda V: v3(V[0]*cos(a)+V[1]*sin(a),-V[0]*sin(a)+V[1]*cos(a),V[2]); L=[*ll,orang('Raey',ka,p,t,an),orang('Mia',kb,q,t,an),*pecah(t),kerikil(t,TBR,40,205,(276,6,-16),(4,13),(20,120),.3),puing_jatuh(w)]
    if t<77.9: L+=[tunggul(t,a,ge),rantai(t,-.05,.07,Q0=r_t(v3(RX,RY,RZ)-PIV)+PIV+np.array(ge)),*batu_jatuh(t)]
    if t<=TLP: L.append((tuple(np.array(p['pegang']['R'])-c.R[2]*9),lengan_saja(ka,p,t,p['pegang']['R'])[1]))
    for i in range(10): r_=np.random.default_rng(80+i); L.append(debu(t,TBR+.05*i,(r_.uniform(240,306),r_.uniform(4,34),r_.uniform(8,30)),.9,1.6,.7,'Debu',(1.4,1.25,1.5),1 if i%2 else -1,False,26.))
    if t>=TJ:
        for i in range(6): L.append(debu(w,TJ+.015*i,(300+9*i,-2,8.),.55,.75+.12*(i%3),.62,'Debu',(1.5,1.4,1.5),1 if i%2 else -1,True,5.)); L.append(debu(t,TJ2+.015*i,(336+7*i,-2,6.),.50,.60+.12*(i%3),.62,'Debu',(1.5,1.4,1.5),-1 if i%2 else 1,True,5.)); L.append(debu(t,TJ3+.015*i,(352+7*i,-2,6.),.55,.65+.12*(i%3),.62,'Debu',(1.5,1.4,1.5),-1 if i%2 else 1,True,5.))
        for i in range(8): r_=np.random.default_rng(90+i); L.append(debu(t,78.2+.16*i,(r_.uniform(250,300),r_.uniform(0,40),r_.uniform(0,30)),1.3,1.7,.4,'Debu',(1.2,1.15,1.4),1 if i%2 else -1,False,34.))
    b=1-K(t,(77.35,0.),(77.7,1.)); dn=masuk((t-77.25)/.6,2.)*130; PH=v3(262,-86+dn,60); h=Hantu(t,PH,k=(.6+.4*abs(sin(t*31)))*b,s=1.7,roll=.4*(1-b),op=max(0.,b)); L+=([h.gambar(),aura(PH+v3(0,30,0),90,.5*b)] if b>.02 else [])+(asap_ungu(t,PH+v3(0,62,6),int(20*(.3+.7*b)),35,(46,22,8),2.,1.,.8*max(.15,b)) if t<78.4 else []); e=h.mata(c)[0]; k=K(t,(77.0,0.),(78.0,1.)); R_=reda(t)
    tg=lambda P: max(0.,1+P[1]/60.); bs=[(ka.P[0],ka.P[2]+1,14,6,.7*tg(ka.P)*(ka.P[0]>300)),(kb.P[0],kb.P[2]+1,14,6,.7*tg(kb.P)*(kb.P[0]>304))]; mix=lambda x,y: x+(y-x)*k
    d=dict(cam=cS33,lain=L,bayang=[x for x in bs if x[4]>.05],siluet=[bayang_tokoh('Raey',ka,p,t,(XJ-50,-90,44),.45*k,-.3),bayang_tokoh('Mia',kb,q,t,(XJ-50,-90,44),.45*k,-.3)] if t>TJ-.1 else [],lampu=[(kb.P[0]-18,kb.P[1]-36,-88,(1.4,1.2,1.05),180.),(fl[0],fl[1]-4,fl[2]-15,(2.3,1.12,.37),92.),(330,-54,-20,(.35,1.,1.2),160.),(262,-70,30,(1.*k,.9*k,1.3*k),180.),(326,-10,-40,(3.*f,2.4*f,1.8*f),110.)],lampu_m=[lampu_ungu(e,.8*b)] if b>.02 else [],sembunyi=HID3,fokus=(170,600,.35,8),mb=.5,akum=True,gesit=16*K(t,(76.9,0.),(77.1,1.),(78.5,.8),(78.75,0.)),jarak=float(c.R[2]@(ka.P-c.C)),rendah=.2,ayun=.35)
    d.update(redup=mix(.36,R_['redup']),amb=tuple(mix(x,y) for x,y in zip((.15,.14,.33),R_['amb'])),kabut=tuple(mix(x,y) for x,y in zip((10,12,30),R_['kabut'])),bulan=tuple(mix(x,y) for x,y in zip((48,60,118),R_['bulan'])),obor=mix(.1,R_['obor']),sinar_k=mix(.4,1.)); return d
# ==== S35: on their backs, from above ==============================================================================================================================================================================
def rebah(c,t,nm,x,z,putar_,p,**k):
    """somebody who lies flat on the ground, seen from above: the card lies down too"""
    return Kartu(c,(x,-3.5,z),roll=putar_,flip=1 if nm=='Raey' else -1,pusat=True,pitch=k.get('pitch',1.50))
cS35=KC((80.20,(350,-122,-58),(350,-2,-17),.14,1560.),(83.90,(350,-100,-48),(350,-2,-17),.0,1660.))
def S35(t):
    c=cS35(t); n,m=napas(t,1.05,K(t,(80.2,1.),(83.9,.6))),napas(t+.4,.95,K(t,(80.2,1.),(83.9,.6))); tr=K(t,(81.96,0.),(82.2,1.)); tm=K(t,(82.95,0.),(83.2,1.))
    p=dict(armL=1.9,elbL=-.5,armR=-1.4-.05*n,elbR=-.4,legL=.35,legR=-.30,footL=.5,footR=-.3,lean=.02*n,head=.03*n+.16*tr,sq=.018*n,darah=1.,shrug=.3*n); p.update(muka(t,UR,((0,'males'),(80.70,'normal'),(81.60,'males'),(82.04,'normal')),((0,'C'),(80.9,'ATAS'),(81.5,'C'),(82.86,'BAWAH'),(83.2,'C')),((80.0,80.66),80.88,(81.3,81.62),82.02,82.84,83.6),open=.2,kl=((0,'lemes'),(80.9,'capek'),(82.0,'lembut'))))
    q=dict(armL=1.5+.05*m,elbL=.6,armR=-1.9,elbR=.4,legL=.30,legR=-.35,footL=.5,footR=-.2,lean=.02*m,head=.03*m+.14*tm,sq=.018*m,shrug=.3*m); q.update(muka(t,UM,((0,'normal'),(80.5,'males'),(81.4,'normal'),(82.4,'males'),(82.92,'normal'),(83.4,'puppy-eyes')),((0,'ATAS'),(81.42,'C'),(82.92,'C')),((80.0,80.5),(81.0,81.40),82.90,83.38),open=.3,kl=((0,'capek'),(82.9,'lembut'),(83.4,'nangis'))))
    ka=rebah(c,t,'Raey',334.,-14.,.16,p); q['tanpa_lentera']=True; kb=rebah(c,t,'Mia',367.,-13.,-.14,q); L=[orang('Raey',ka,p,t),orang('Mia',kb,q,t),((352,-1,60),puing_lantai()[1])]; ll,fl=lampu_lantai(t,(351.,-4.,-31.),tegak=False,roll=.25); L+=ll
    return dict(cam=cS35,lain=L,bayang=[(334,-15,16,19,.60),(371,-14,16,19,.60)],lampu=[(330,-86,-52,(1.25,1.05,.92),170.),(fl[0],-16,fl[2],(1.9,1.0,.40),96.),(300,-50,30,(.3,1.0,1.2),150.)],sembunyi=(*HID3,'kecil'),fokus=(60,300,.0,8),mb=.4,ayun=.25,**reda(t))
# ==== S36 - S40: sitting, "you IDIOT", the hug: one camera from here to the end =====================================================================================================================================
XR,XM=335.,365.
def duduk(p):
    """sits on the ground, legs stretched ahead (the pose Ray approved in 'tumbuh')"""
    p['rise']=-7.0; plant(p,'L',6.4,0,-.42); plant(p,'R',6.0,0,-.55); return p
def sila(p):
    """on her knees: the lower legs go back under her"""
    p['rise']=-4.6; plant(p,'L',-5.6,0,.95); plant(p,'R',-4.4,0,.85); return p
@functools.lru_cache(None)
def _lentera():
    a=np.array(rupa.LENTERA[0],np.float32)[::rupa.LENTERA[1],::rupa.LENTERA[1]]; e=np.clip((a[...,:3].sum(-1)-470)/160,0,1)[...,None]; return Gambar(a[...,:3]*(1-.6*e),a[...,3]/255,a[...,:3]*e*.95)
LT=(350.,0.,-23.)                                                                                 # where she has put her lantern down
def lampu_lantai(t,P=LT,k=1.,roll=0.,tegak=True):
    f=k*(1+.05*sin(t*9.1)+.04*sin(t*14.3)); return [(P,lambda D,Z,cam,ud: papan(D,Z,cam,ud,_lentera(),P,1.,1.,roll,1,tegak)),pendar((P[0],P[1]-5,P[2]-.5),16,(255,170,70),.34*f)],(P[0],P[1]-9,P[2]-7,(1.30*f,.70*f,.29*f),100.)
def berdua(c,t,r,m,xr=XR,xm=XM,zr=-6.,zm=-9.):
    n,o=napas(t,.6),napas(t+.5,.65); p=duduk(dict(lean=-.10+.012*n,head=.06,armL=.50,elbL=.10,armR=-.55,elbR=-.95,darah=1.,sq=.008*n,lantai=-.6)); q=sila(dict(lean=.08+.012*o,head=-.03,armL=-.30,elbL=-.55,armR=-.35,elbR=-.6,sq=.008*o,tanpa_lentera=True))
    for a,b in((p,r),(q,m)): [a.__setitem__(k,a.get(k,0.)+v) if k in('lean','head') else a.__setitem__(k,v) for k,v in b.items()]
    ka=Kartu(c,(xr,0,zr),flip=1); kb=Kartu(c,(xm,0,zm),flip=-1); return ka,p,kb,q
def di_lantai(c,t,ka,p,kb,q,cam,fokus_,tambah=(),**k):
    ll,fl=lampu_lantai(t); o=(XR+10,-92,56); d=dict(cam=cam,lain=[*ll,orang('Raey',ka,p,t),orang('Mia',kb,q,t),puing_lantai(),*[x for x in tambah if x]],bayang=[(ka.P[0]+2,ka.P[2],13,5,.7),(kb.P[0]-1,kb.P[2],12,5,.7)],siluet=[bayang_tokoh('Raey',ka,p,t,o,.4,-.3),bayang_tokoh('Mia',kb,q,t,o,.4,-.3)],lampu=[(XR-24,-56,-74,(1.05,.92,.84),150.),fl,(XR+30,-54,40,(1.5,.82,.40),150.),(300,-60,-10,(.25,.95,1.2),150.)],sembunyi=HID3,fokus=fokus_,mb=.45,ayun=.2,**reda(t)); d.update(k); return d
TK=85.56; PUKUL.append((TK,.35,-1)); TPEL=92.18; PUKUL.append((TPEL,.25,1))
_B=(350.,-15.,-7.); _FM=(361.,-16.5,-9.); _FR=(339.,-16.5,-6.); _P=(346.,-16.5,-8.)
cAK=KB((83.90,_B,15.5,.10,.03,.03,1440.,(.0,.0)),(85.40,_B,18.,.06,.03,.01,1440.,(.0,.0)),(85.76,(353.,-16.,-8.),27.,.0,.02,-.07,1500.,(.0,.0),'j'),(86.24,(353.,-16.,-8.),26.5,.0,.02,-.06,1500.,(.0,.0)),(87.10,_FM,35.,.26,.02,.02,1650.,(.02,.01)),(89.62,_FM,41.,.28,.02,.0,1650.,(.02,.01)),(90.10,_FR,35.,-.20,.02,.03,1600.,(-.02,.01),'j'),(92.04,_FR,38.5,-.22,.02,.01,1600.,(-.02,.01)),(92.46,_P,22.,-.04,.03,-.03,1500.,(.0,.02),'j'),(95.02,_P,25.5,-.02,.03,.0,1500.,(.0,.02)),(95.40,(343.,-16.8,-8.),31.,.02,.03,.04,1500.,(.0,.01),'j'),(96.70,(344.,-16.8,-8.),30.,.02,.03,.03,1500.,(.0,.01)),(99.73,(350.,-40.,20.),3.5,.06,-.08,.0,1180.,(.0,.0),'s'))
def S36(t):
    c=cAK(t); up=K(t,(83.9,0.),(84.5,1.)); an=K(t,(85.18,0.),(85.42,1.),(TK,1.6,'i'),(TK+.05,1.6),(86.0,.4),(86.28,0.)); hit=math.exp(-max(0,t-TK)*6)*(t>=TK)
    m=muka(t,UM,((0,'puppy-eyes'),(84.04,'normal'),(84.98,'kaget'),(85.46,'teriak'),(86.20,'normal')),((0,'BAWAH'),(84.02,'C'),(84.72,'BAWAH'),(84.98,'C')),(84.0,84.70,84.96,(86.1,86.24)),open=.3+.2*an,lean=.10*(1-up)+.16*(an>1)*min(1,an-1),head=-.05*an,kl=((0,'nangis'),(84.98,'heran'),(85.44,'marah'),(86.16,'nangis')))
    if t>85.12: a=K(t,(85.12,0.),(85.42,1.),(TK,0.,'i')); w=K(t,(85.42,0.),(TK,1.,'i'),(TK+.12,1.),(86.05,0.)); m['armR']=-.35+1.35*a-1.20*w; m['elbR']=-.6-1.0*a+.55*w     # the fist goes back, then into his shoulder
    r=muka(t,UR,((0,'normal'),(TK,'kedip-mata'),(86.02,'normal')),((0,'C'),(84.70,'BAWAH'),(84.98,'C')),(84.4,84.96,(TK-.01,TK+.14)),open=.2,lean=-.12*hit-.10*(1-up),head=-.10*hit,armR=-.55+.2*hit,kl=((0,'lembut'),(84.98,'heran'),(TK,'sakit'),(86.02,'lembut')))
    if TK<=t<TK+.4: r['say']='i'
    xm=XM+1.5*K(t,(85.12,0.),(85.42,1.),(TK,0.,'i'))-K(t,(85.42,0.),(TK,6.5,'i'),(TK+.12,6.5),(86.28,0.)); ka,p,kb,q=berdua(c,t,r,m,xr=XR-1.5*hit,xm=xm); return di_lantai(c,t,ka,p,kb,q,cAK,fok(c,kb.P,26,380,.6,11),[debu(t,TK,(XR+11,-13,-14),.26,.45,.7,'Debu',(1.7,1.6,1.6),1,False)] if t>=TK else [])
def m37(t):
    la=sin(2*pi*4.2*t)*K(t,(86.31,0.),(86.45,1.),(87.2,.8),(87.4,0.)); sb=math.exp(-((t-87.44)/.10)**2)+math.exp(-((t-88.68)/.10)**2)+math.exp(-((t-89.7)/.12)**2)
    return muka(t,UM,((0,'malu-senyum'),(87.36,'puppy-eyes'),(87.52,'normal'),(88.60,'puppy-eyes'),(88.80,'normal'),(89.62,'puppy-eyes')),((0,'C'),(87.0,'BAWAH'),(87.52,'C'),(88.62,'BAWAH'),(88.82,'C')),((86.5,86.86),(87.30,87.56),88.60,88.80,(89.60,89.75),90.6,91.5),open=.3,head=.03*la-.06*sb,lean=.02*la+.03*sb,shrug=.5*abs(la)+.6*sb,kl=((0,'nangis'),(87.5,'sedih'),(88.6,'nangis'),(89.7,'lembut')))
def r38(t):
    la=sin(2*pi*3.8*t)*K(t,(89.95,0.),(90.05,1.),(90.4,.7),(90.6,0.)); o=K(t,(89.5,0.),(89.95,1.)); r=muka(t,UR,((0,'normal'),(91.70,'kedip-mata')),((0,'C'),(90.56,'KANAN'),(90.98,'BAWAH'),(91.10,'C')),(87.,88.9,(89.95,90.30),90.96,91.68),open=.15,head=-.04*la-.04*o,lean=.02*la,shrug=.5*abs(la),kl=((0,'lembut'),(89.9,'capek'),(90.5,'sinis')))
    if r['say'] in(None,'diam') and t>90.4 and r['expr']=='normal': r['say']='smirk'
    return r
def _sedih37(c,t,kb,q): return tangis(c,t,'Mia',kb,q,(86.55,True),(88.25,True))
def S37(t): c=cAK(t); ka,p,kb,q=berdua(c,t,r38(t),m37(t)); return di_lantai(c,t,ka,p,kb,q,cAK,fok(c,kb.P,26,340,.8,13),_sedih37(c,t,kb,q))
def S38(t): c=cAK(t); ka,p,kb,q=berdua(c,t,r38(t),m37(t)); return di_lantai(c,t,ka,p,kb,q,cAK,fok(c,ka.P,26,340,.8,13),_sedih37(c,t,kb,q))
def _s39(c,t):
    u=K(t,(91.95,0.),(TPEL,1.,'i'),(94.2,1.),(94.6,.93)); hit=math.exp(-max(0,t-TPEL)*5)*(t>=TPEL); lp=K(t,(95.2,0.),(95.6,1.)); xm=XM+(XR+21.-XM)*u+1.4*lp
    r=muka(t,UR,((0,'kaget'),(TPEL,'teriak'),(92.52,'kedip-mata'),(92.68,'normal'),(93.24,'males'),(94.02,'normal')),((0,'C'),(92.30,'ATAS'),(93.3,'C'),(94.04,'KANAN'),(94.62,'ATAS'),(95.14,'KANAN'),(95.9,'C')),((TPEL-.02,92.26),(92.70,93.10),93.28,(93.5,93.8),94.60,95.12,96.2),pupil=-.25*(92.2<t<92.5),open=.4,lean=-.14*hit-.06*u,head=-.14*hit-.04+.04*sin(2*pi*1.7*t)*K(t,(95.2,0.),(95.4,1.),(96.5,1.),(96.6,0.)),armL=.50+.4*hit-1.1*lp,elbL=.10-.9*lp,armR=-.55,elbR=-.95,kl=((0,'lebar'),(TPEL,'sakit'),(92.7,'lembut'),(94.0,'sakit'),(94.6,'lembut'),(95.1,'heran'),(95.9,'sinis'),(96.6,'lembut')))
    if r['say'] in(None,'diam') and t>96.6: r['say']='smirk'
    m=muka(t,UM,((0,'puppy-eyes'),(94.7,'malu-senyum'),(95.5,'kaget'),(96.1,'malu-senyum')),((0,'C'),(95.48,'BAWAH'),(96.0,'C')),((92.05,94.66),95.46,96.08),head=.15*u*(1-.5*lp),heady=1.6*u*(1-.6*lp),lean=.12*u*(1-.5*lp),kl=((0,'nangis'),(94.7,'lembut'),(95.5,'lebar'),(96.1,'lembut'))); return u,xm,r,m
def _peluk(c,t,u,xm,r,m,**k):
    ka,p,kb,q=berdua(c,t,r,m,xm=xm,zm=-9.-2.*min(1.,u))
    if u>.02: B_=ka.dunia(17.,23.5); w=ss((u-.02)/.75); B_=np.array((B_[0]+3*(1-u),B_[1]+.3*sin(t*4),kb.P[2])); q['pegang']=dict(R=tuple(B_*w+tangan_bebas(kb,q)*(1-w)))
    return ka,p,kb,q
def S39(t): c=cAK(t); ka,p,kb,q=_peluk(c,t,*_s39(c,t)); return di_lantai(c,t,ka,p,kb,q,cAK,fok(c,ka.P,28,380,.65,12),_sedih37(c,t,kb,q))
def S40(t):
    c=cAK(t); u,xm,r,m=_s39(c,t); g=K(t,(96.7,0.),(97.5,1.)); r2=muka(t,UR,((0,'normal'),),((0,'C'),),(97.58,98.9),open=.1,say='smirk',lean=-.05,head=-.02,armL=.50,elbL=.10,kl=((0,'lembut'),)); m2=muka(t,UM,((0,'malu-senyum'),),((0,'C'),),((97.2,99.73),),head=.14,lean=.10,heady=.6,kl=((0,'lembut'),))
    for a,b in((r,r2),(m,m2)):
        for k in('lean','head','heady','armL','elbL','armR','elbR','shrug'):
            if k in a or k in b: d_=dict(armR=-.55 if a is r else -.35,elbR=-.95 if a is r else -.6,armL=.50 if a is r else -.30,elbL=.10 if a is r else -.55).get(k,0.); b[k]=a.get(k,d_)*(1-g)+b.get(k,d_)*g
    ka,p,kb,q=_peluk(c,t,u,xm*(1-g)+(XR+21.5)*g,r2,m2); d=float(c.R[2]@(ka.P-c.C)); return di_lantai(c,t,ka,p,kb,q,cAK,(d+28+300*g,d+380+500*g,.65-.45*g,12-6*g),ayun=.2,gelap=K(t,(98.5,0.),(99.68,1.)))
CUT=[('S26',56.60),('S27b',62.02),('S28',63.36),('S29b',69.05),('S30',71.50),('S31',73.20),('S33',76.60),('S35',80.20),('S36',83.90),('S37',86.30),('S38',89.75),('S39',91.95),('S40',96.70)]
