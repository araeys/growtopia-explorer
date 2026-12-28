"""Poses and drawing. Angles in radians (positive = clockwise on screen), lengths in game pixels, characters face right."""
from chars import *
import assets as A, cv2, math
sin,cos,pi=math.sin,math.cos,math.pi
SIDE={'L':'kiri','R':'kanan'}
SHOULDER={'L':(9,18),'R':(24,18)}; ELB={'L':(9,22.5),'R':(24,22.5)}; HIP={'L':(11,21),'R':(22,21)}; ANK={'L':(11,28.5),'R':(22,28.5)}
SOLE={'L':((-3,3.5),(6,3.5)),'R':((-2,3.5),(5,3.5))}; SHIN=7.5; NECK=(16,15.5); WAIST=(16,25)
def T_(x,y): return np.array([[1,0,x],[0,1,y],[0,0,1.]])
def R_(p,a):
    c,q=cos(a),sin(a); return T_(*p)@np.array([[c,-q,0],[q,c,0],[0,0,1.]])@T_(-p[0],-p[1])
def turn(p,a): return p[0]*cos(a)-p[1]*sin(a),p[0]*sin(a)+p[1]*cos(a)
def ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*t
def bump(t,a,b,r=.12): return ease((t-a)/r)*ease((b-t)/r)  # 0 -> 1 -> 0 between a and b
def track(t,*keys):
    """eased value through (time, value) keys"""
    if t<=keys[0][0]: return keys[0][1]
    for (t0,a),(t1,b) in zip(keys,keys[1:]):
        if t<t1: return lerp(a,b,ease((t-t0)/(t1-t0)))
    return keys[-1][1]
# --- feet: say where a foot is, the leg follows ----------------------------------------------------------
def plant(p,s,ax=0,clear=0,f=0):
    """ankle ax px in front of the hip, sole 'clear' px over the floor, foot turned by f. p['rise'] lifts the hips."""
    low=max(turn(q,f)[1] for q in SOLE[s]); a=-math.asin(max(-.95,min(.95,ax/SHIN))); need=32+p.get('rise',0)-clear-low
    p['leg'+s]=a; p['lift'+s]=max(-1.5,HIP[s][1]+SHIN*cos(a)-need); p['foot'+s]=f
def stride(p,s,ph,X,duty,lift,fc,fo,fs):
    """One foot over a stride. It lands on the heel, rolls flat, pushes off from the toe and swings through."""
    ph%=1; heel,toe=SOLE[s]
    def ankle(q):
        f=-fc*(1-ease(q/.18)) if q<.18 else fo*ease((q-.55)/.45); c=heel if f<0 else toe if f>0 else (0,0); return X*(1-2*q)+c[0]-(turn(c,f)[0] if f else c[0]),f
    if ph<duty: ax,f=ankle(ph/duty); return plant(p,s,ax,0,f)
    q=(ph-duty)/(1-duty); (a0,_),(a1,_)=ankle(1),ankle(0); f=lerp(fo,fs,ease(q/.3)) if q<.3 else lerp(fs,-fc,ease((q-.3)/.62)); plant(p,s,lerp(a0,a1,ease(q)),lift*sin(pi*q**.85),f)
# --- drawing ----------------------------------------------------------------------------------------------
Z=['tangan-kanan-atas','tangan-kanan-bawah','kaki-kanan','sepatu-kanan','kaki-kiri','sepatu-kiri','badan','mata','pupil1','pupil2','lid','kelopak','kepala','brow','blush','mulut','aksesoris','muka','kepang','rambut','helai1','helai2','helai3','helai4','helai5','helai6','helai7','bunga','topi','kacamata','tangan-kiri-atas','tangan-kiri-bawah']
ZM=[z for z in Z if z!='mulut']; ZM.insert(ZM.index('muka')+1,'mulut')
def lidmove(D,o):
    """Lid o px lower than at rest. Lashes slide; a plain lid stretches from the brow, and shrinks towards row 1, so it never leaves the head."""
    if D.get('lidslide'): return T_(0,o)
    return np.diag([1,(5+o)/5,1.]) if o>=0 else T_(0,1)@np.diag([1,(4+o)/4,1.])@T_(0,-1)
def mouthmove(D,say,e):
    """where a mouth goes and how big it is: always the size Ray uses in the films"""
    if say is None and e=='gembung': return np.eye(3)  # puffed cheeks, not a mouth
    grin=say is None and e in A.GRIN; k,x0,y0,x1,y1=A.GRIN[e] if grin else A.TALK; up=A.RAISE.get(e,0) if say is None or (say=='diam' and e in('normal','males','hmm')) else 0
    x,y=D.get('geser',(0,0))
    if x:  # inside the beard
        side=say is None and e in('malu','malu-senyum','kedip-mata','licik','jahat'); x=-.6 if say=='u' or (say is None and e=='kaget') else 1.3 if grin else 3.2 if side else x; up=0 if side else up
    return T_(x+x1,y+y1-up)@np.diag([k,k,1.])@T_(-x0,-y0)
def swell(D,z,k):
    """the pupil at k: -1 shocked, 0 as always, 1 puppy eyes. Grows from its own middle."""
    a,s,x,y=D[z]; n=a.shape[0]/s; nm='kecil' if k<0 else 'besar'; size,dx,dy=A.PUPIL[nm]; w=min(1,abs(k)); d=lerp(n,size,abs(k)); p,q=D['pupil:'+nm]; v=ease((abs(k)-.55)/.45)
    return p*(1-v)+q*v,p.shape[0]/d,x+n/2+dx*w-d/2,y+n/2+dy*w-d/2
def bend(a,s,y0,py,k):
    """curve a hanging or standing piece away from its root row"""
    if abs(k)<1e-3: return a
    h,w=a.shape[:2]; y,x=np.mgrid[0:h,0:w].astype(np.float32); d=np.abs(y/s+y0-py); return cv2.remap(a,x-(k*d**1.5*s/8).astype(np.float32),y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
def root_(p,cx,gy,S,flip=1):
    """the whole character on screen. roll: lean or fall over the feet (nothing goes through the floor); flip between -1 and 1: turning round like a card"""
    q,a=p.get('sq',0),p.get('roll',0); up=p.get('air',0)
    if a: y0=p.get('atas',-1); up+=max(0,max((x-16)*sin(a)+(y-32)*cos(a) for x in(6.5,25.5) for y in(y0,32)))-max(0,9.5*abs(sin(a)))*(1-min(1,abs(a)/.35))
    return np.array([[S*flip,0,cx-16*S*flip],[0,S,gy-32*S-up*S],[0,0,1.]])@R_((16,32),a)@T_(16,32)@np.diag([1+.8*q,1-q,1.])@T_(-16,-32)
def draw(dst,D,p,cx,gy,S,flip=1,hair=None):
    """dst: float32 RGB. cx: middle of the character, gy: floor line. hair(delay) gives the sway of loose pieces."""
    g=lambda k,d=0: p.get(k,d); hair=hair or (lambda d: g('sway'))
    if D.get('jas'):  # a long coat would go through the floor in a deep crouch: the hips stay higher and the legs keep up
        r=max(g('rise'),-1.5); d=r-g('rise'); p={**p,'rise':r,'liftL':g('liftL')-d,'liftR':g('liftR')-d,'lean':g('lean')*.5,'heady':g('heady')+.6*d}; g=lambda k,d=0: p.get(k,d)
    root=root_(p,cx,gy,S,flip); hips=root@T_(0,-g('rise')); tor=hips@R_(WAIST,g('lean')); head=tor@T_(g('headx'),g('heady'))@R_(NECK,g('head')); M_={'badan':tor,'aksesoris':tor}; look=(g('look'),g('looky'))
    for s,n in SIDE.items():
        up=tor@T_(0,-g('shrug'))@R_(SHOULDER[s],g('arm'+s)); M_[f'tangan-{n}-atas']=up; M_[f'tangan-{n}-bawah']=up@R_(ELB[s],g('elb'+s))
        leg=hips@T_(0,-g('lift'+s))@R_(HIP[s],g('leg'+s)); M_[f'kaki-{n}']=leg; M_[f'sepatu-{n}']=leg@R_(ANK[s],g('foot'+s)-g('leg'+s))
    e=g('expr','normal'); dy=D.get('dy:'+e,0); shade=1-.16*g('depth')
    M_['pupil1']=M_['pupil2']=head@T_(look[0],look[1]+dy); M_['brow']=head@T_(0,-g('brow'))
    lid=g('blink'),-3*(g('open') if e=='normal' else 1); sw=hair(0); say=g('say',None)
    for z in (Z if not D.get('mulutdepan') else ZM):
        a=D.get(z); m=M_.get(z,head)
        if z in('lid','brow','blush'): a=D.get(f'{z}:{e}'); a=None if z=='brow' and D.get('poni') else a
        elif z=='mulut':
            a=D.get('mouth:'+e) if say is None and e!='normal' else D['say:'+(say or 'diam')]; m=head@mouthmove(D,say,e)
        elif z=='kelopak':  # slides down behind the head, like Ray's TutupMata
            # at rest it covers the top two rows of the eye, exactly where Ray's file has it; 'open' lifts it away
            c,rest=lid
            if c<=.01 and rest<=-3: continue
            o=lerp(rest,3 if D.get('lidslide') else 3.3,c); m=head@lidmove(D,o)
        elif z=='kepang': m=head@R_((3,5),-hair(.12)*2.2)
        elif z=='bunga': m=head@T_(0,g('flop'))@R_((17,-3),hair(.1)*1.6)
        elif z in('rambut','topi'): m=head@T_(0,g('flop'))
        elif z.startswith('helai') and a is not None: pv,amp,dl=D['strands'][int(z[5:])]; m=head@T_(0,g('flop')*(.4 if amp else .25))@R_(pv,hair(dl)*amp*(1 if pv[1]<-3 else -1))
        if a is None: continue
        if z in('pupil1','pupil2') and g('pupil'): a=swell(D,z,g('pupil'))
        a,s,ox,oy=a
        if z=='mata' and not D.get('lidslide'):  # no eye white behind the lid, or a thin light line shows at the edge of the head
            k=int(max(0,5+lerp(lid[1],3.3,lid[0])-.5-oy)*s) if lid[0]>.01 or lid[1]>-3 else 0
            if k>=a.shape[0]: continue
            a=a[k:]; oy+=k/s
        if z in('rambut','topi'): a=bend(a,s,oy,{'rambut':3,'topi':0}[z],sw*1.2)
        if z=='bunga': a=bend(a,s,oy,-3,sw*1.5)
        paste(dst,a,m@T_(ox,oy)@np.diag([1/s,1/s,1.]),shade if z.endswith('-kanan') or z.startswith('tangan-kanan') else 1,S<s)
def paste(dst,a,m,shade,shrink):
    h,w=a.shape[:2]; c=(m@np.array([[0,w,0,w],[0,0,h,h],[1,1,1,1.]]))[:2]; x0,y0=np.floor(c.min(1)).astype(int)-1; x1,y1=np.ceil(c.max(1)).astype(int)+1
    x0,y0,x1,y1=max(0,x0),max(0,y0),min(dst.shape[1],x1),min(dst.shape[0],y1)
    if x1<=x0 or y1<=y0: return
    # drawn at double size first: warpAffine alone would drop pixels when a layer gets smaller
    k=2; l=cv2.warpAffine(a,(np.diag([k,k,1.])@T_(-x0,-y0)@m)[:2],((x1-x0)*k,(y1-y0)*k),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); l=cv2.resize(l,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
    r=dst[y0:y1,x0:x1]; r*=1-l[...,3:]/255; r+=l[...,:3]*shade
