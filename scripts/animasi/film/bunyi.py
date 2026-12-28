"""the sound of HOLD ON (whole voice-over) -> _cache/bunyi.wav, plus three tracks for Ray's editor in ../stem: 1-voice.wav, 2-sfx-tambahan.wav, 3-suasana.wav (same start, just stack them).
The voice file leads and is not cut. Everything else is a thin layer under it, on times taken from the shots"""
import subprocess,functools,math,json,os,wave,numpy as np
from scipy.signal import oaconvolve,butter,sosfilt,resample_poly,lfilter; from scipy.ndimage import minimum_filter1d,gaussian_filter1d
import adegan as F
HERE=os.path.dirname(os.path.abspath(__file__)).replace(os.sep,'/')
SR=48000; END=F.AKHIR; N=int(END*SR); SFXR=os.environ.get('GT_SFX',HERE+'/../../../data/animasi/sfx').replace('\\','/').rstrip('/')+'/'; KAT=json.load(open('sfx/katalog.json',encoding='utf8')); db=lambda v: 10**(v/20); LOG=[]; T=np.arange(N)/SR; TB,TH,TS,TP=F.TB,F.TH,F.TS,F.TP
def filt(x,kind,f,o=2): return sosfilt(butter(o,f,kind,fs=SR,output='sos'),x,axis=0)
def env(n,a,r): e=np.ones(n); a=min(int(a*SR),n); r=min(int(r*SR),n); e[:a]*=.5-.5*np.cos(np.linspace(0,np.pi,a)); e[n-r:]*=.5+.5*np.cos(np.linspace(0,np.pi,r)); return e
class Bus:
    def __init__(s): s.x=np.zeros((N+8*SR,2),np.float32); s.w=s.x.copy()
    def put(s,x,t,g=1.,pan=0.,wet=0.):
        i=int(round(t*SR)); n=min(len(x),len(s.x)-i); x=x[:n]; y=x if x.ndim==2 else np.stack([x*math.cos((pan+1)*math.pi/4),x*math.sin((pan+1)*math.pi/4)],1); y=(y*g).astype(np.float32); s.x[i:i+n]+=y; s.w[i:i+n]+=y*wet
    def jadi(s,room=.7,ekor=.7):
        r=np.random.default_rng(5); n=int(3*SR); q=np.arange(n)/SR; ir=r.standard_normal((n,2))*np.exp(-q/ekor)[:,None]*np.clip(q/.012,0,1)[:,None]; ir=filt(filt(ir,'low',3000,1),'high',160); ir=(ir/np.sqrt((ir**2).sum(0)).mean()).astype(np.float32)
        for c in(0,1): s.x[:N,c]+=oaconvolve(s.w[:N,c],ir[:,c])[:N].astype(np.float32)*room
        return s.x[:N].astype(np.float64)
def baca(p,ch=1): r=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True); return np.frombuffer(r.stdout,np.float32)
@functools.lru_cache(None)
def ray(akhir): p=[q['p'].replace('\\','/') for q in KAT if q['p'].replace('\\','/').endswith(akhir)]; assert p,akhir; return baca(p[0] if ':' in p[0] else SFXR+p[0])
def keras(x,win=.10): m=x if x.ndim==1 else x.mean(1); w=max(1,min(len(m),int(win*SR))); c=np.cumsum(np.r_[0.,m.astype(np.float64)**2]); return math.sqrt(max(1e-12,(c[w:]-c[:-w]).max()/w))
def puncak(x): return int(np.convolve(x**2,np.ones(480)/480,'same').argmax())/SR
norm=lambda x: x*db(-20)/keras(x)
def R(n,a=0.,b=99.,rate=1.,lo=None,hi=None,i=.003,o=.06):
    x=ray(n); x=x[int(a*SR):int(min(b,len(x)/SR)*SR)]; x=x.copy() if abs(rate-1)<.01 else resample_poly(x,200,max(1,int(round(200*rate)))).astype(np.float32)
    if lo: x=filt(x,'low',lo)
    if hi: x=filt(x,'high',hi)
    return norm(x*env(len(x),i,o)).astype(np.float32)
S=Bus(); M=Bus()                                                                                  # S: what happens. M: the air of the place
def ef(x,t,g,pan=0.,wet=.2,nama='',sync=True,bus=None): a=puncak(x) if sync else 0.; (bus or S).put(x,max(0,t-a),db(g),pan,wet); LOG.append((round(t,3),nama,round(g,1)))
def bising(lama,lo,hi,seed): return filt(filt(np.random.default_rng(seed).standard_normal(int(lama*SR)),'low',hi),'high',lo)
def kerikil(lama,seed,padat,lo=4200,hi=300,p=1.5):
    """bits of stone on stone"""
    n=int(lama*SR); r=np.random.default_rng(seed); x=np.zeros(n+9000)
    for t0 in r.random(int(lama*padat))**p*lama: L=int(r.uniform(.006,.05)*SR); i=int(t0*SR); f=r.uniform(300,2200); q=np.arange(L)/SR; x[i:i+L]+=(r.standard_normal(L)*.6+np.sin(2*np.pi*f*q))*np.exp(-q*r.uniform(70,220))*r.uniform(.1,1.)**2
    return norm(filt(filt(x,'low',lo),'high',hi)).astype(np.float32)
def setrum(lama,seed,padat=90):
    """crackle: many tiny snaps"""
    n=int(lama*SR); r=np.random.default_rng(seed); x=np.zeros(n+4000)
    for t0 in r.random(int(lama*padat))*lama: L=int(r.uniform(.0008,.010)*SR); i=int(t0*SR); x[i:i+L]+=r.standard_normal(L)*np.exp(-np.arange(L)/L*4)*r.uniform(.2,1.)**2*2
    return norm(filt(x[:n],'high',900)).astype(np.float32)
def bawah(lama,f0,f1,p=3.): n=int(lama*SR); q=np.arange(n)/SR; f=f1+(f0-f1)*np.exp(-q*14); return norm(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-q*p)*env(n,.002,.1)).astype(np.float32)
def ulang(n,a,b,t0,t1,g,masuk,keluar,lo=None,rate=1.,nama=''):
    """one long bed out of a short piece: copies that fade into each other"""
    x=ray(n)[int(a*SR):int(b*SR)].copy(); x=x if abs(rate-1)<.01 else resample_poly(x,200,max(1,int(round(200*rate)))).astype(np.float32); x=filt(x,'low',lo) if lo else x; x=norm(x); L=int((t1-t0)*SR); k=int(1.5*SR); u=np.linspace(0,np.pi/2,k); w=np.ones(len(x)); w[:k]=np.sin(u); w[-k:]=np.cos(u); y=np.zeros(L+len(x)); i=0
    while i<L: y[i:i+len(x)]+=x*w; i+=len(x)-k
    M.put((y[:L]*env(L,masuk,keluar)).astype(np.float32),t0,db(g)); LOG.append((t0,nama,g))
# ---- Ray's file ------------------------------------------------------------------------------------------------------------------------------------------------
SUARA=os.environ.get('GT_SUARA',HERE+'/../../../data/animasi/suara.mp3')
V=baca(SUARA,2).reshape(-1,2).astype(np.float64); print('voice',round(len(V)/SR,3),'dtk'); V=np.vstack([V,np.zeros((max(0,N-len(V)),2))])[:N]
# ---- the air: the cave, his cold drone, the warm one ----------------------------------------------------------------------------------------------------------------------
ulang('MIX/RUMBLE AMBIENT (10).wav',2,24,0.,END,-17,.6,1.4,180,1.,'udara gua')
ulang('MIX/DEEP DRONE (32).wav',3,28,41.60,77.3,-15,.5,.5,220,1.,'dengung si Shadow')
ulang('MIX/ETHERAL DRONE (43).wav',4,19,62.4,71.4,-19,2.5,.4,700,1.,'dengung haru')
ulang('MIX/ETHERAL DRONE (43).wav',4,19,84.5,END,-18,3.,1.2,700,1.,'dengung lega')
# ---- S1, S2: air of the cave ---------------------------------------------------------------------------------------------------------------------------------------------
ef(R('MIX/DEEP WHOOSH (4).wav',0,1.,1.1),1.45,-9,.2,.2,'pilar lewat depan kamera')
# ---- S3: through the wall --------------------------------------------------------------------------------------------------------------------------------------------------------
ef(R('Free Sfx Pack/Lit rock hit.mp3',0,1.5,.82),TB,-2.5,-.25,.3,'tembok jebol'); ef(R('Free Sfx Pack/Bass Explosion.mp3',0,1.1,1.,900),TB,-6,-.2,.2,'tembok jebol: bass'); ef(kerikil(.9,31,90,5200),TB+.06,-10,-.2,.25,'pecahan batu',False)
# ---- S4: it gets closer ------------------------------------------------------------------------------------------------------------------------------------------------------------------
ef(R('MIX/Riser Dark.wav',.1,1.5,1.05,1600,None,.6,.05),8.05,-13,0,.1,'dia makin deket',False); ef(bawah(.7,90,40,4),9.18,-9,-.2,.2,'matanya nyala',False)
# ---- S5: the broken end, the charge ------------------------------------------------------------------------------------------------------------------------------------------------------------
q=np.arange(int(.40*SR))/SR; ef(norm((bising(.40,500,3800,7)*(1+.6*np.sin(2*np.pi*31*q)))*np.interp(q,[0,.03,.25,.40],[0,1,.7,0])).astype(np.float32),9.60,-8.5,.1,.25,'ngerem: sepatu nyeret di batu',False); ef(kerikil(.5,41,80),9.66,-13,.15,.2,'ngerem: kerikil',False); ef(kerikil(1.1,42,16,3600,350,1.),9.98,-14,.45,.55,'batu jatuh ke jurang',False)
L_=11.30-10.05; q=np.arange(int(L_*SR))/SR; f=70+330*(q/L_)**2.2; ph=2*np.pi*np.cumsum(f)/SR; ef(norm((np.sin(ph)+.5*np.sin(2.01*ph)+.25*np.sign(np.sin(.5*ph)))*(.08+.92*(q/L_)**1.8)*(1+.25*np.sin(2*np.pi*(9+16*q)*q))*env(len(q),.05,.012)).astype(np.float32),10.05,-10.5,-.3,.3,'ngumpulin tenaga',False); ef(setrum(L_,43,70)*np.linspace(.15,1,int(L_*SR)).astype(np.float32),10.05,-13,-.3,.25,'ngumpulin tenaga: setrum',False)
# ---- S6: the beam, the bridge -------------------------------------------------------------------------------------------------------------------------------------------------------------------
ef(R('Free Sfx Pack/Lit energy release .mp3',0,.9,.9),TH-.02,-3,-.3,.3,'sinar nembak'); q=np.arange(int(.62*SR))/SR; ef(norm((np.sign(np.sin(2*np.pi*82*q))*.4+np.sin(2*np.pi*164*q)+bising(.62,700,5000,44)*.5)*env(len(q),.01,.18)).astype(np.float32),TH-.03,-11,-.3,.3,'sinar: dengung',False); ef(setrum(.62,45,220),TH-.03,-10,-.3,.2,'sinar: setrum',False)
ef(R('Free Sfx Pack/Bass Explosion.mp3',0,2.2,1.,2400,None,.001,.9),TH+.01,-1.5,-.15,.3,'jembatan meledak'); ef(R('Free Sfx Pack/Lit rock hit.mp3',0,1.6,.9),TH+.05,-4,-.1,.3,'jembatan hancur'); ef(kerikil(1.6,46,70,4600),TH+.12,-11,0,.4,'pecahan jembatan',False)
# ---- S7: he reaches --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
ef(R('SLOW MOTION/Intense slow mo.wav',.2,1.1,1.,3600,None,.12,.15),12.06,-13,0,.3,'slow motion',False); ef(R('Free Sfx Pack/Lit heartbeat1.mp3',.95,1.75,.95,420),12.50,-1,0,.05,'detak jantung')
# ---- S8: the ledge ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
ef(R('HITS/Solid hit two.wav',0,.7,1.),TS,-2.5,.1,.3,'BRUK',False); ef(bawah(.5,120,42,5),TS,-3,0,.1,'BRUK: bass',False); ef(kerikil(.8,47,60),TS+.02,-11,.1,.3,'batu mental',False)
q=np.arange(int(.40*SR))/SR; ef(norm(bising(.40,400,3000,8)*np.interp(q,[0,.05,.40],[0,1,0])).astype(np.float32),TS+.12,-13,.1,.2,'nyeret di lantai',False); [ef(R('HITS/Solid hit two.wav',0,.4,v),TS+a,g,.1,.25,'guling: badannya kena lantai',False) for a,g,v in((.27,-7,1.25),(.47,-9,1.4),(.66,-12,1.5),(.90,-14,1.6))]; ef(norm(bising(.9,250,1500,81)*np.interp(np.arange(int(.9*SR))/SR,[0,.1,.5,.9],[0,1,.6,0])).astype(np.float32),TS+.05,-13,.1,.25,'guling: nyeret',False); [ef(R('Free Sfx Pack/Lit cloth roll 2 .mp3',0,.4,1.3),a,-15,.05,.1,'nendang nendang kesakitan',False) for a in(13.95,14.30,14.64)]
q=np.arange(int(.22*SR))/SR; tok=norm((np.sin(2*np.pi*760*q)*np.exp(-q*46)+.7*np.sin(2*np.pi*1310*q)*np.exp(-q*70)+.35*np.random.default_rng(4).standard_normal(len(q))*np.exp(-q*300))).astype(np.float32); ef(tok,F.TB2,-4,.05,.25,'TOK: batu kena kepala',False); ef(tok,16.40,-15,.1,.3,'batunya jatuh ke lantai',False); ef(R('Free Sfx Pack/Lit cloth roll 1.mp3',0,.7,1.),16.62,-16,.05,.1,'bangun',False)
# ---- S9: Mia? ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
ef(R('MIX/Cinematic Boom Soft.wav',0,1.3,1.,500),17.50,-11,0,.2,'sadar',False); ef(R('MIX/QUICK WHOOSH (7).wav',0,.5,1.1),TP+.02,-10,0,.15,'balik badan')
ps=filt(np.random.default_rng(9).standard_normal(int(.12*SR)),'low',900)*np.exp(-np.arange(int(.12*SR))/SR*52); ps=norm(ps+.8*np.sin(2*np.pi*95*np.arange(len(ps))/SR)*np.exp(-np.arange(len(ps))/SR*38)).astype(np.float32)
for n,a in enumerate((TP+.188,TP+.423,TP+.658)): ef(ps,a,-7,-.1*n,.25,'langkah',False); ef(kerikil(.2,60+n,60),a,-17,-.1*n,.2,'langkah: kerikil',False)
# ---- S10 - S13: the chain, the dive, the hand -----------------------------------------------------------------------------------------------------------------------------------------------------------------
RTI='336 SFX/MIX/chainsrattling-78193.mp3'
ef(R('MIX/AIRY WHOOSH (1).wav',.2,1.2,1.1),19.70,-11,0,.2,'kamera turun ke jurang'); ef(R('memes/Comical Creaking Sound.mp3',.1,1.,.6,1500),19.9,-17,.2,.4,'rantai: krek',False)
for a,b,t,g in((2.,3.1,19.42,-13.),(5.,5.6,21.30,-9.),(6.,6.7,22.34,-8.5),(8.,8.8,23.35,-12.),(9.,10.2,24.40,-10.)): ef(R(RTI,a,b,.85,6500,None,.01,.3),t,g,-.2,.45,'rantai',False)
BUK=R('HITS/Solid hit two.wav',0,.6,1.15); ef(BUK,F.TD,-7,.05,.25,'BUK: dia tengkurep',False); ef(kerikil(.7,51,40),F.TD+.02,-15,.05,.35,'kerikil',False)
ef(R('MIX/QUICK WHOOSH (7).wav',0,.5,1.3),24.55,-12,0,.15,'Mia loncat'); ef(R('Free Sfx Pack/Lit body punch low.mp3',0,.5,1.),F.TG,-6,0,.15,'TAP: tangannya ketangkep'); ef(bawah(.5,95,40,5),F.TG,-7,0,.1,'TAP: bass',False)
ef(R(RTI,12.,14.,.8,3500,None,.02,1.2),24.8,-17,-.3,.5,'rantai kosong ayun ayun',False); ef(kerikil(.8,52,14),26.86,-17,.1,.45,'kerikil jatuh',False)
# ---- drops ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
tes=R('mixed sound effcts/water-droplet-drip.mp3',.02,.35,.8,2600,None,.001,.1); ef(tes,F.T_J,-12,0,.35,'darah netes ke pipi Mia')
for a in(34.62,35.34,45.12,45.78,62.62,75.02): ef(tes,a+.02,-19,0,.6,'darah netes: lepas dari tangan',False)
# ---- S20: he slips -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
q=np.arange(int(.5*SR))/SR; ef(norm(bising(.5,350,3200,12)*np.interp(q,[0,.04,.3,.5],[0,1,.5,0])).astype(np.float32),F.SLIP,-9,.05,.25,'keseret',False); ef(bawah(.6,90,38,4),F.SLIP,-7,0,.15,'keseret: bass',False); ef(kerikil(1.2,53,38,4600,300,1.2),F.SLIP+.05,-12,.1,.45,'keseret: kerikil',False)
# ---- S21: the lights go out, eyes ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
MATI=R('MIX/Cinematic Boom Soft.wav',.1,1.2,1.25,420)
for n,a in enumerate((40.72,41.02,41.34)): ef(MATI,a+.03,-8+n,.5-.5*n,.35,'obor mati'); q=np.arange(int(.35*SR))/SR; ef(norm(bising(.35,300,2200,60+n)*np.exp(-q*11)*np.clip(q/.01,0,1)).astype(np.float32),a,-14,.5-.5*n,.3,'obor mati: fuuh',False)
ef(R('MIX/Cinematic Boom 3.mp3',0,2.4,1.,900,None,.001,1.),41.72,-3.5,.2,.3,'MATANYA NYALA',False); ef(R('Free Sfx Pack/Dark whoosh2.mp3',0,2.2,.9,2600),42.0,-10,.25,.35,'Shadow muncul',False)
ef(R('Free Sfx Pack/Dark whoosh1.mp3',.2,2.2,1.,1800),43.55,-14,.2,.3,'Shadow deketin'); ef(R('Free Sfx Pack/Dark whoosh1.mp3',.2,2.2,.9,1800),50.2,-15,.2,.3,'Shadow deketin')
for a in(64.98,66.0,67.0,68.0): ef(R('Free Sfx Pack/Lit heartbeat1.mp3',0,.9,.95,420),a,-9,0,.05,'detak jantung',False)
# ---- S30, S31: "then FALL with her", the blast ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
ef(R('MIX/Riser Dark.wav',.1,1.9,1.6,2000,None,.4,.04),71.1,-11,.2,.15,'dia ngumpulin tenaga',False); ef(R('HITS/Thunder.wav',0,1.6,1.),72.19,-5,.2,.35,'petir nyamber',False); ef(setrum(1.05,61,170),72.18,-10,.2,.25,'petir: setrum',False); q=np.arange(int(1.05*SR))/SR; ef(norm((np.sign(np.sin(2*np.pi*61*q))*.4+np.sin(2*np.pi*122*q)+bising(1.05,600,4200,64)*.4)*np.linspace(.3,1,len(q))*env(len(q),.01,.05)).astype(np.float32),72.18,-12,.2,.25,'petir: dengung',False)
TF=F.TF; ef(R('Free Sfx Pack/Bass Explosion.mp3',0,2.3,.92,2400,None,.001,.9),TF+.01,-1.5,.1,.35,'BLEDAK'); ef(R('Free Sfx Pack/Lit rock hit.mp3',0,1.8,.85),TF+.04,-4,.1,.3,'jembatan pecah'); ef(kerikil(2.2,62,60,4600),TF+.10,-11,0,.45,'pecahan',False)
ef(BUK,73.65,-8,0,.3,'jembatan miring',False); ef(kerikil(1.4,63,30),73.68,-13,0,.4,'miring: kerikil',False); ef(R('memes/Comical Creaking Sound.mp3',.1,1.,.45,900),74.0,-15,.1,.4,'batu bergeser',False); ef(kerikil(1.6,64,24),75.2,-14,.05,.45,'kerikil',False)
# ---- S33: he pulls, everything comes down ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
ef(R('MIX/HIT WHOOSH (1).wav',0,1.,1.),F.TR,-6,0,.2,'DITARIK'); ef(R('Free Sfx Pack/Lit rock hit.mp3',0,1.8,.78),F.TBR+.02,-4,-.15,.35,'jembatannya copot'); ef(R('MIX/QUICK WHOOSH (7).wav',0,.6,.9),77.55,-8,.1,.2,'melayang'); ef(R('Free Sfx Pack/Lit cloth roll 1.mp3',0,.6,1.1),76.80,-13,0,.1,'dia berlutut',False)
for a,g,p in((77.62,-9,-.3),(77.80,-8,-.35),(78.55,-13,-.4)): ef(R('Free Sfx Pack/Bass Explosion.mp3',0,1.3,1.1,700),a,g,p,.4,'batu atap jatuh'); 
ef(kerikil(2.4,65,46,4200),F.TBR+.04,-11,-.3,.5,'runtuhan',False); ef(R('Free Sfx Pack/Dark whoosh2.mp3',0,1.8,1.1,2200),77.28,-9,-.3,.4,'Shadow ketimpa',False)
# ---- S34: the ground ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
ef(R('HITS/Solid hit two.wav',0,.7,1.),F.TJ,-2.5,-.05,.3,'BRUK: Raey',False); ef(bawah(.5,120,42,5),F.TJ,-3,0,.1,'BRUK: bass',False); ef(R('HITS/Solid hit two.wav',0,.6,1.25),F.TJ2,-6,.15,.3,'BRUK: Mia',False); ef(R('HITS/Solid hit two.wav',0,.6,1.1),F.TJ3,-6,.2,.3,'BRUK: Mia guling, oof',False); ef(kerikil(.6,68,50),F.TJ3+.02,-15,.2,.3,'kerikil',False); ef(kerikil(1.,66,60),F.TJ+.02,-12,.1,.3,'batu mental',False)
q=np.arange(int(.30*SR))/SR; ting=norm((np.sin(2*np.pi*2140*q)*np.exp(-q*26)+.6*np.sin(2*np.pi*3390*q)*np.exp(-q*34)+.4*np.sin(2*np.pi*890*q)*np.exp(-q*44)).astype(np.float64)).astype(np.float32)
for a,g in((F.TJ2+.30,-15),(F.TJ2+.60,-19)): ef(ting,a,g,.15,.3,'lentera mental: ting',False)
ef(kerikil(2.4,67,7,4200,300,1.1),79.3,-19,-.2,.6,'sisa kerikil',False)
# ---- the camera: a soft low rush under the moves that belong to a shouted word -------------------------------------------------------------------------------------------------------------------------------
ANG=R('MIX/AIRY WHOOSH (1).wav',.2,1.1,1.25,1500)
for a,g in((3.44,-15),(18.70,-13),(22.42,-15),(31.06,-15),(39.52,-13),(55.62,-15),(65.50,-9),(66.64,-13),(75.66,-11)): ef(ANG,a,g,0,.15,'kamera maju')
ef(R('MIX/Cinematic Boom Soft.wav',0,1.3,1.,420),65.47,-5,0,.2,'DARE',False)
ef(R('Free Sfx Pack/Lit body punch low.mp3',0,.4,1.1),F.TNO+.05,-9,0,.15,'tangannya digenggam lagi')
# ---- S36, S39: the punch, the hug ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
ef(R('Free Sfx Pack/Lit cloth roll 1.mp3',0,.7,1.),83.95,-16,0,.1,'bangun duduk',False); ef(R('Free Sfx Pack/Lit cloth roll 2 .mp3',0,.6,1.4),85.44,-14,.1,.1,'ngayun'); ef(R('Free Sfx Pack/Lit body punch low.mp3',0,.5,1.05),F.TK,-6,0,.12,'BUK: ditonjok')
ef(R('Free Sfx Pack/Lit cloth roll 2 .mp3',0,.9,1.1),92.06,-11,0,.12,'nyungsep meluk'); ef(R('Free Sfx Pack/Lit body punch low.mp3',0,.5,.85,700),F.TPEL,-8,0,.12,'PELUK'); ef(R('Free Sfx Pack/Lit cloth roll 1.mp3',0,.7,1.),95.25,-18,0,.1,'lepas dikit',False)
# ---- mix ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
s=filt(S.jadi(.7,.75),'high',30); m=filt(M.jadi(0.,.5),'high',30); kata=np.zeros(N)
for l,w,a,b in json.load(open('suara/kata.json',encoding='utf8')):
    if '[' not in w and ']' not in w: kata[int(a*SR):int(b*SR)]=1
d_=gaussian_filter1d(kata,int(.03*SR)); s*=(1-.45*d_)[:,None]; m*=(1-.25*d_)[:,None]                                               # the layers step back while somebody talks
def lufs(x):
    y=lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585],x,axis=0); y=lfilter([1,-2,1],[1,-1.99004745483398,.99007225036621],y,axis=0); p=(y**2).sum(1); h=int(.1*SR); c=np.add.reduceat(p,np.arange(0,len(p)//h*h,h))/h; b=np.convolve(c,np.ones(4)/4,'valid'); l=-.691+10*np.log10(np.maximum(b,1e-12)); g1=b[l>-70]; r=-.691+10*np.log10(g1.mean())-10; return -.691+10*np.log10(b[l>max(-70,r)].mean())
def licin(k,mn,sg): h=SR//1000; n=len(k)//h; q=k[:n*h].reshape(n,h).min(1); q=gaussian_filter1d(minimum_filter1d(q,mn),sg); return np.interp(np.arange(len(k)),np.arange(n)*h+h/2,q)
V=V*db(1.); s=s*db(8.); m=m*db(10.); f=np.ones(N); a=int(.02*SR); f[:a]=np.linspace(0,1,a); a=int(.5*SR); f[-a:]=.5+.5*np.cos(np.linspace(0,np.pi,a)); s*=f[:,None]; m*=f[:,None]; a=int(.05*SR); V[-a:]*=np.linspace(1,0,a)[:,None]; y=V+s+m
print('LUFS voice',round(lufs(V),1),'sfx',round(lufs(s),1),'suasana',round(lufs(m),1))
for _ in range(3): y=y*db(-14.-lufs(y)); k=np.minimum(1,.82/np.maximum(1e-9,np.abs(y).max(1))); y=np.clip(y*licin(k,15,4)[:,None],-.89,.89)
print('LUFS campur',round(lufs(y),1),'puncak',round(float(abs(y).max()),2),'limiter',round(20*math.log10(float(k.min())),1),'dB')
def tulis(p,x):
    with wave.open(p,'wb') as wv: wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((x*32767).clip(-32768,32767).astype('<i2').tobytes())
os.makedirs('../stem',exist_ok=True); tulis('_cache/bunyi.wav',y); tulis('../stem/1-voice.wav',V*min(1,.89/abs(V).max())); tulis('../stem/2-sfx-tambahan.wav',s*min(1,.89/abs(s).max())); tulis('../stem/3-suasana.wav',m*min(1,.89/abs(m).max()))
r=lambda x: 20*math.log10(1e-6+float(np.sqrt((x**2).mean())))
for n,a,b in F.CUT: i=slice(int(a*SR),int(b*SR)); print(f'{n:4s}{a:6.2f} voice {r(V[i]):6.1f}  sfx {r(s[i]):6.1f}  suasana {r(m[i]):6.1f}')
b=kata>0; print('pas ada yang ngomong, voice di atas layer:',round(r(V[b])-r((s+m)[b]),1),'dB'); json.dump(sorted(LOG),open('_cache/bunyi.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
