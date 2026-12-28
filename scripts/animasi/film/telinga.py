"""python telinga.py: "listens" to every sound in Ray's SFX folder (read only) and writes down how each one sounds -> sfx/katalog.json.
For every file: how long, how loud, dark or bright, how fast it starts, tonal or airy, and every separate hit inside it (start, length, peak), because many files hold a whole row of sounds."""
import os,sys,json,subprocess,math
from multiprocessing import Pool
import numpy as np
SR=22050; HERE=os.path.dirname(os.path.abspath(__file__)); SFX=os.environ.get('GT_SFX',os.path.abspath(HERE+'/../../../data/animasi/sfx')).replace(os.sep,'/').rstrip('/')+'/'; OUT=os.path.join(HERE,'sfx')
def load(p,sr=SR,limit=90):
    r=subprocess.run(['ffmpeg','-v','error','-threads','1','-t',str(limit),'-i',p,'-vn','-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True); return np.frombuffer(r.stdout,np.float32).astype(np.float64)
def hits(e,hop,top=-30.):
    """separate sounds inside one file: above top dB under the loudest, at least .09 s of quiet between them"""
    k=e>e.max()*10**(top/20); o=[]; i=0; n=len(k); gap=max(1,int(.09*SR/hop))
    while i<n:
        if k[i]:
            j=i; q=0
            while j<n and q<gap: q=0 if k[j] else q+1; j+=1
            a,b=i,j-q; m=a+int(e[a:b].argmax()); o.append((round(a*hop/SR,3),round((b-a)*hop/SR,3),round(m*hop/SR,3),round(20*math.log10(e[a:b].max()+1e-9),1))); i=j
        else: i+=1
    return o
def one(p):
    x=load(SFX+p)
    if len(x)<400: return None
    hop=220; n=len(x)//hop; e=np.sqrt((x[:n*hop].reshape(n,hop)**2).mean(1)+1e-12); N=1024; m=max(1,(len(x)-N)//512); w=np.hanning(N); st=max(1,m//1500)
    F=np.array([np.abs(np.fft.rfft(x[i*512:i*512+N]*w)) for i in range(0,m,st)]) if len(x)>N else np.abs(np.fft.rfft(np.pad(x,(0,N-len(x)))*w))[None]
    P=F**2; f=np.fft.rfftfreq(N,1/SR); s=P.sum(0)+1e-12; c=float((f*s).sum()/s.sum()); L=P.sum(1); g=L>L.max()*1e-3; fl=float(np.mean(np.exp(np.log(P[g]+1e-12).mean(1))/(P[g].mean(1)+1e-12))); peak=float((F[g].max(1)/(F[g].sum(1)+1e-9)).mean())
    a=int(e.argmax()); up=int(np.argmax(e>e.max()*.1)); dn=a+int(np.argmax(np.r_[e[a:],0]<e.max()*.1))
    return dict(p=p,dur=round(len(x)/SR,2),rms=round(20*math.log10(np.sqrt((x**2).mean())+1e-9),1),peak=round(20*math.log10(np.abs(x).max()+1e-9),1),cent=round(c),bass=round(float(s[f<200].sum()/s.sum()),2),high=round(float(s[f>5000].sum()/s.sum()),3),flat=round(fl,4),tone=round(peak,3),up=round((a-up)*hop/SR,3),down=round((dn-a)*hop/SR,3),hits=hits(e,hop)[:60])
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); L=[]
    for d,_,fs in os.walk(SFX):
        for f in fs:
            if f.lower().endswith(('.mp3','.wav','.ogg')) and 'GUN SFX' not in d: L.append(os.path.relpath(os.path.join(d,f),SFX).replace(os.sep,'/'))
    with Pool(4) as p: R=[r for r in p.imap(one,sorted(L),chunksize=8)]
    bad=[l for l,r in zip(sorted(L),R) if r is None]; R=[r for r in R if r]; json.dump(R,open(os.path.join(OUT,'katalog.json'),'w',encoding='utf8'),ensure_ascii=False); print(len(L),'files',len(R),'heard',round(sum(r['dur'] for r in R)/60),'min; not readable:',bad[:10])
