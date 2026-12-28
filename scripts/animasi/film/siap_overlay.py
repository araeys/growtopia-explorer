"""python -I siap_overlay.py <overlay dir> <out dir> [name ...]: the mp4 overlays as grey bytes on disk, so every worker can share them.
Sources (Pexels licence, free to use): hujan 36344044, bara_emas 854769, cincin 30248506, spiral 34645505, ledak 35459062, kabut 9694807, uap 9694233, debu_cahaya 30922259, asap 6894947."""
import sys,os,subprocess
import numpy as np,cv2
# name: width, height, fps, seconds used, start, crop (ffmpeg), what to do with the levels, frames blended into the start so it loops
JOB={'hujan':(1280,720,60,3.,2.,'',('rata',10,235),15),'bara_emas':(960,540,50,5.,0.,'',('min',.55,250),12),'cincin':(540,540,30,5.,1.,'crop=ih:ih,',('level',14,255),10),
'spiral':(960,540,30,6.,0.,'',('high',11,120),10),'ledak':(540,960,30,3.2,0.,'',('level',16,235),0),'kabut':(640,360,25,10.,4.,'',('level',4,200),40),'uap':(640,360,25,10.,2.,'',('level',10,245),30),
'debu_cahaya':(960,540,50,4.7,0.,'',('min',1.,70),40),'asap':(640,360,30,6.,.2,'',('level',10,215),0)}
def make(n,src,out):
    w,h,fps,sec,t0,crop,(how,a,b),loop=JOB[n]; N=int(fps*sec)
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(t0),'-i',f'{src}/{n}/{n}.mp4','-vf',f'{crop}fps={fps},scale={w}:{h}:flags=area,format=gray','-frames:v',str(N),'-f','rawvideo','-'],capture_output=True,check=True).stdout
    v=np.frombuffer(r,np.uint8).reshape(-1,h,w); N=len(v); o=np.empty((N-loop,h,w),np.uint8); low=v[::max(1,N//40)].min(0).astype(np.float32) if how=='min' else 0
    low=cv2.GaussianBlur(low,(0,0),6)*a if how=='min' else 0
    yy,xx=np.mgrid[-1:1:h*1j,-1:1:w*1j]; win=np.clip((1-np.hypot(xx,yy))/.22,0,1).astype(np.float32)             # rings end in a circle, not in a square
    def lev(f):
        f=f.astype(np.float32)
        if how=='min': f=(f-low)/(b-low.mean())
        elif how=='high': f=(f-cv2.GaussianBlur(f,(0,0),a)*1.05-3)/b
        else:
            if how=='rata': g=cv2.GaussianBlur(f,(0,0),24); f-=np.maximum(g-6,0)*1.02             # the clip has lightning in it: only the drops stay
            f=(f-a)/(b-a)
        return (f.clip(0,1)*255)*(win if n=='cincin' else 1)
    for i in range(N-loop):
        f=lev(v[i])
        if loop and i<loop: k=(i+1)/(loop+1); f=f*k+lev(v[N-loop+i])*(1-k)
        o[i]=np.round(f)
    np.save(f'{out}/{n}.npy',o); print(n,o.shape,round(o.nbytes/1e6),'MB, mean',round(float(o.mean()),1),'max',int(o.max()))
def bersih(out):
    """the dust clip was filmed in a room with sunbeams that never move: on a face or a trunk they look like a stain. Only what moves stays."""
    v=np.load(f'{out}/debu_cahaya.npy',mmap_mode='r'); m=cv2.GaussianBlur(np.mean(np.asarray(v[::5]).astype(np.float32),0),(0,0),5); o=np.empty_like(v)
    for i in range(len(v)): o[i]=((v[i].astype(np.float32)-m*1.08-6)*1.45/np.maximum(.55,1-m/255)).clip(0,255)
    np.save(f'{out}/debu_bersih.npy',o); q=o[::9].astype(np.float32).mean(0); print('debu_bersih',o.shape,np.round(cv2.resize(q,(8,5),interpolation=cv2.INTER_AREA),1))
if __name__=='__main__':
    os.makedirs(sys.argv[2],exist_ok=True)
    for n in sys.argv[3:] or JOB: make(n,sys.argv[1],sys.argv[2])
    bersih(sys.argv[2])
