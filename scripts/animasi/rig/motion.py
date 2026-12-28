"""Six loops. Each function takes the time in seconds and gives a pose; hair() gives the sway of loose pieces."""
from rig2 import *
def feet(p,f=0): plant(p,'L',0,0,f); plant(p,'R',0,0,f); return p
def blink(t,*at): return max([0]+[1-abs(t-a)/.085 for a in at if abs(t-a)<.085])**.6
# ---- idle: breathing, a look over the shoulder, a small shift of weight -----------------------------------
IDLE=6.0
def idle(t):
    w=2*pi/IDLE; b=sin(3*w*t); late=sin(3*w*t-.7); lx=track(t,(2.3,0),(2.48,-4),(3.75,-4),(3.92,0)); back=ease((t-2.35)/.35)*ease((4.1-t)/.4)
    p=dict(rise=.28*b-.28,sq=.006*b,lean=.018*sin(w*t)-.02*back,heady=.28*late,head=-.045*back+.015*sin(w*t-.5),look=lx,looky=.3*back,shrug=.22*b,armL=.07+.045*late,armR=-.06-.04*late,elbL=-.16-.05*late,elbR=-.16-.05*late,blink=blink(t,1.05,2.4,3.83,5.3),brow=.5*back)
    return feet(p)
def idle_hair(t): w=2*pi/IDLE; return .05*sin(3*w*t-1.1)+.03*sin(5*w*t)+.05*bump(t,2.4,4.0,.4)
# ---- talking: a wave, then hands that follow the words ----------------------------------------------------
TEXT='halo, aku {n}! salam kenal ya!'; TALK_T=5.2
def talk(t,n='Frank'):
    tl=A.say(TEXT.format(n=n)); s0=.35; end=s0+tl[-1][0]; u=t-s0; m=A.at_say(tl,u) if 0<=u<tl[-1][0] else None
    beat=sum(math.exp(-((u-a)/.09)**2) for a,_ in [(e-.1,v) for e,v in tl if v in 'aiu'][::2]); up=ease((t-.12)/.3)*ease((2.25-t)/.35); w=sin(2*pi*2.6*t); g2=ease((t-2.35)/.35)*ease((TALK_T-.45-t)/.4)
    b=sin(2*pi*t/2.6); fin=ease((t-end-.05)/.15)*ease((TALK_T-.12-t)/.15)
    p=dict(expr='kedip-mata' if t>end+.12 and t<TALK_T-.2 else 'normal',say=m,rise=.2*b-.25-.3*beat,heady=.2*sin(2*pi*t/2.6-.7)-.45*beat,head=.05*up*w*.35-.06*g2+.05*sin(2*pi*t/2.6)+.04*fin,lean=-.03*up+.06*g2,brow=.75*min(1,beat)+.6*up+.5*fin,open=.33*max(min(1,beat),up),
        look=track(t,(2.3,0),(2.42,-4),(3.0,-4),(3.12,0)),looky=0,blink=blink(t,.2,2.36,3.06,end+.1,TALK_T-.18),
        armR=-.08-1.78*up,elbR=-.18+up*(.02+.48*w),armL=.08+.18*up-.62*g2-.1*beat*g2,elbL=-.2-1.1*g2-.35*beat*g2,shrug=.2*b)
    return feet(p)
def talk_hair(t): return .05*sin(2*pi*t/2.6-1)+.05*sin(2*pi*2*t/2.6)
# ---- walk and run -----------------------------------------------------------------------------------------
GAIT={'jalan':dict(T=.80,X=3.9,duty=.58,lift=1.5,fc=.30,fo=.55,fs=.7),'lari':dict(T=.48,X=5.0,duty=.38,lift=3.3,fc=.12,fo=.8,fs=1.25)}
SPEED={n:2*g['X']/(g['duty']*g['T']) for n,g in GAIT.items()}  # ground speed that matches the feet
def _gait(p,n,t):
    g=dict(GAIT[n]); T=g.pop('T'); ph=t/T; stride(p,'L',ph,**g); stride(p,'R',ph+.5,**g); return ph%1
def walk(t):
    ph=t/GAIT['jalan']['T']%1; a=2*pi*ph; p=dict(rise=-.45-.5*cos(2*a-.75),depth=1); _gait(p,'jalan',t); L=GAIT['jalan']['T']*6
    p.update(lean=.045+.02*cos(2*a-.4),head=-.03-.02*cos(2*a-1.1),heady=.32*cos(2*a-1.5),headx=.12*cos(2*a),armL=.56*cos(a-.12),armR=-.56*cos(a-.12),elbL=-.34-.26*max(0,-cos(a-.55)),elbR=-.34-.26*max(0,cos(a-.55)),shrug=.15*cos(2*a),blink=blink(t%L,1.3,3.9)); return p
def walk_hair(t): a=2*pi*t/GAIT['jalan']['T']; return -.08+.06*sin(2*a-1.3)
def run(t):
    T=GAIT['lari']['T']; ph=t/T%1; a=2*pi*ph; p=dict(rise=.35-1.35*cos(2*a-2.39),depth=1); _gait(p,'lari',t); L=T*8
    p.update(expr='normal',lean=.17+.03*cos(2*a-1.2),head=-.07-.035*cos(2*a-2.2),heady=.5*cos(2*a-3.2),headx=.4,armL=.95*cos(a-.1),armR=-.95*cos(a-.1),elbL=-1.35-.25*cos(a-.6),elbR=-1.35+.25*cos(a-.6),shrug=.3*cos(2*a-2.6),flop=.35*cos(2*a-3.6),brow=-.3,blink=blink(t%L,1.7)); return p
def run_hair(t): a=2*pi*t/GAIT['lari']['T']; return -.25+.09*sin(2*a-2.2)
# ---- jump: gather, push off the toes, hang, land soft, one small rebound ----------------------------------
C0,C1,C2,C3=.35,.68,.80,1.44; JUMP=2.6; HIGH=13
def jump(t):
    p={}
    if t<C1:   # gather
        k=ease((t-C0+.02)/.3); p.update(rise=-3.0*k,sq=.045*k,lean=.16*k,head=-.05*k,heady=.7*ease((t-C0-.05)/.28),armL=.07+.95*k,armR=-.06+.85*k,elbL=-.16-.35*k,elbR=-.16-.35*k,looky=-.6*k,brow=.4*k,blink=blink(t,C0+.05)); return feet(p)
    if t<C2:   # push
        k=ease((t-C1)/(C2-C1)); q=1-k; p.update(rise=-3.0*q+2.3*k,sq=.045*q-.05*k,lean=.16*q+.02*k,head=-.05*q-.05*k,heady=.7*q-.2*k,armL=1.02*q+1.75*k,armR=.79*q-1.9*k,elbL=-.51*q+.3*k,elbR=-.51*q-.3*k,looky=-.6,brow=.4+.6*k,open=k,expr='teriak' if k>.5 else 'normal'); return feet(p,.72*k)
    if t<C3:   # in the air
        u=(t-C2)/(C3-C2); v=1-2*u; tuck=ease(u/.35)*ease((1.02-u)/.38); dn=ease((u-.45)/.5)
        p.update(air=4*u*(1-u)*HIGH,sq=-.05*abs(v)**1.5,rise=0,lean=.02-.05*tuck,head=-.07*v,heady=.45*v,armL=1.75+.55*tuck-.6*dn,armR=-1.9-.5*tuck+.6*dn,elbL=.3+.15*tuck,elbR=-.3-.15*tuck,looky=lerp(-.6,.5,dn),brow=1,open=1,flop=.3*v if v>0 else 1.3*v,expr='teriak' if u<.86 else 'normal')
        p['rise']=2.3*(1-ease(u/.3)); plant(p,'L',-1.2*tuck,p['rise']+lerp(0,2.6,tuck),.72*(1-ease(u/.5))+.45*tuck); plant(p,'R',2.0*tuck,p['rise']+lerp(0,3.4,tuck),.72*(1-ease(u/.5))+.12*tuck-.12*dn*(1-tuck)); return p
    u=t-C3; s=math.exp(-5.2*u)*sin(10.5*u); s2=math.exp(-4.6*max(0,u-.05))*sin(10.5*max(0,u-.05)); q=ease(u/.14); e=math.exp(-4.5*u); calm=ease((t-JUMP+.5)/.5)
    p.update(rise=-5.0*max(s,0)+1.2*max(-s,0),sq=.10*s-.05*(1-q),lean=.02+.15*max(s,0),head=.10*s2,heady=1.7*s2-.45*(1-q),armL=lerp(lerp(1.15,.95*e*cos(7*u)+.07,q),.07,calm),armR=lerp(lerp(-1.3,-.95*e*cos(7*u)-.06,q),-.06,calm),elbL=lerp(.3,-.16+.3*e,q),elbR=-.16-.5*e,flop=-1.3*(1-q)+1.0*s2,looky=.5*(1-q),brow=1-q,open=1-ease(u/.2),blink=blink(t,C3+.12,2.45)); return feet(p)
def jump_hair(t):
    if t<C2: return .03*ease((t-C0)/.3)
    if t<C3: return .10*(1-2*(t-C2)/(C3-C2))
    u=t-C3; return -.10*math.exp(-5*u)+.12*math.exp(-3.5*u)*sin(9*u)
# ---- the 12 faces, each with a body that means it ----------------------------------------------------------
ACT={ # rise lean head heady armL elbL armR elbR shake
'normal':(0,0,0,0,.07,-.16,-.06,-.16,0),'teriak':(.3,-.05,-.09,-.4,1.85,.5,-1.95,-.5,.25),'males':(-1.0,.07,.12,1.0,-.02,-.05,-.12,-.05,0),'hmm':(-.2,-.03,-.09,0,-1.0,-1.9,-.1,-.2,0),
'malu':(-.6,.05,.12,.5,-.35,-1.0,-.45,-.7,0),'malu-senyum':(-.3,.02,-.08,.2,-1.15,-2.0,-.2,-.4,0),'kedip-mata':(.1,-.04,-.12,0,.1,-.2,-1.95,-.55,0),'licik':(-.5,.10,.05,.4,-.55,-1.4,-.75,-1.3,.08),
'jahat':(.1,-.10,-.12,-.3,.55,-1.2,-.9,-1.6,.45),'gembung':(-.4,0,.04,.7,-.15,-.3,.02,-.3,.18),'nyengir':(.2,-.03,-.06,-.2,.35,-1.1,-.6,-1.2,0),'nyengir-lirik-atas':(.1,.0,-.10,0,-.2,-.6,-.35,-.6,0),
'kaget':(.3,-.10,-.05,-.5,.62,-1.5,-.8,-1.7,.2),'puppy-eyes':(-.5,.05,-.08,.3,-.45,-2.05,-.4,-2.0,0)}
FACE_T=1.35; ORDER_=list(A.FACES); FACES_T=FACE_T*len(ORDER_)
SLIGHT={'teriak':-.4/.75,'jahat':-.4/.75,'malu-senyum':.4/1.5}  # 80%, 80% and 120% of the normal size
def pupils(e,u):
    """shocked: snap to a dot that keeps trembling. Puppy eyes: melt open, then shimmer."""
    if e=='kaget': return -ease((u-.13)/.13)*ease((FACE_T-u)/.1)*(1+.05*sin(2*pi*11*u))-.12*bump(u,.2,.4,.08)
    if e=='puppy-eyes': k=max(0,u-.16); return ease((FACE_T-u)/.1)*(1-math.exp(-7*k)*cos(9*k))*(1+.03*sin(2*pi*2.2*u)) if k else 0
    if e in SLIGHT: return SLIGHT[e]*ease((u-.12)/(.2 if SLIGHT[e]<0 else .4))*ease((FACE_T-u)/.1)
    return 0
def faces(t):
    i=int(t//FACE_T)%len(ORDER_); u=t%FACE_T; a,b=ACT[ORDER_[i-1]],ACT[ORDER_[i]]; k=ease(u/.24); pop=math.exp(-7*u)*sin(15*u)
    v=[lerp(x,y,k) for x,y in zip(a,b)]; sh=v[8]*sin(2*pi*9*t)*ease((u-.15)/.15)*ease((FACE_T-u)/.3); br=sin(2*pi*u/FACE_T); cur=ORDER_[i] if u>.05 else ORDER_[i-1]
    p=dict(expr=cur,rise=v[0]-.7*pop+.15*br+sh*.6,sq=.03*pop,lean=v[1],head=v[2]+.04*pop,heady=v[3]-.5*pop+.15*br+sh,armL=v[4]+.1*pop,elbL=v[5]+.15*pop,armR=v[6]-.1*pop+(.12*sin(2*pi*3*u) if ORDER_[i]=='kedip-mata' else 0)*k,elbR=v[7],shrug=.2*br+sh*.5,blink=max(blink(u,.05),blink(u-FACE_T,.05)),pupil=pupils(cur,u),brow=.8*k if ORDER_[i]=='kaget' else 0)
    return feet(p)
def faces_hair(t): u=t%FACE_T; return .09*math.exp(-3.5*u)*sin(11*u)+.02*sin(2*pi*t/FACE_T)
MOVES={'diem':(idle,idle_hair,IDLE),'ngomong':(talk,talk_hair,TALK_T),'ekspresi':(faces,faces_hair,FACES_T),'jalan':(walk,walk_hair,GAIT['jalan']['T']*6),'lari':(run,run_hair,GAIT['lari']['T']*8),'lompat':(jump,jump_hair,JUMP)}
def pose(move,t,name=''):
    f,h,T=MOVES[move]; t%=T; return (f(t,name) if move=='ngomong' else f(t)),(lambda d,h=h,t=t,T=T: h((t-d)%T))
