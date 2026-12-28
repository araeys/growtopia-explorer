"""python jadi.py : picture + sound -> ../hold-on.mp4, then checks the finished file itself"""
import subprocess,json,numpy as np,adegan as F
O='../hold-on.mp4'; r=lambda *a: subprocess.run(a,capture_output=True)
q=r('ffmpeg','-v','error','-y','-i','_cache/gambar.mp4','-i','_cache/bunyi.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',O); assert q.returncode==0,q.stderr.decode()
for s in json.loads(r('ffprobe','-v','error','-show_streams','-of','json',O).stdout)['streams']: print(s['codec_name'],s.get('width',''),s.get('height',''),s.get('avg_frame_rate'),'durasi',s['duration'],'frame',s.get('nb_frames'))
v=np.frombuffer(r('ffmpeg','-v','error','-i',O,'-vf','scale=160:90,format=gray','-f','rawvideo','-').stdout,np.uint8).reshape(-1,90,160).astype(np.float32); m=v.mean((1,2)); d=np.r_[0,abs(np.diff(v,axis=0)).mean((1,2))]
print('frame',len(v),'harus',round(F.AKHIR*60)); print('hitam:',[int(i) for i in np.where(m<3)[0]]); print('putih:',[int(i) for i in np.where(m>200)[0]]); print('frame kembar:',[int(i) for i in np.where(d[1:]<.02)[0]+1])
pot={round(a*60) for _,a,b in F.CUT}|{round(a*60)+1 for _,a,b in F.CUT}; e=[int(i) for i in range(1,len(v)) if d[i]>18 and i not in pot]; print('loncatan besar di luar cut:',e)
a=np.frombuffer(r('ffmpeg','-v','error','-i',O,'-ac','1','-ar','48000','-f','f32le','-').stdout,np.float32); h=240; g=20*np.log10(np.sqrt((a[:len(a)//h*h].reshape(-1,h)**2).mean(1))+1e-6)
for n,t in(('tembok jebol',F.TB),('sinar kena',F.TH),('jatuh',F.TS),('petir',72.18),('meledak',F.TF),('mendarat',F.TJ),('tonjok',F.TK),('peluk',F.TPEL)):
    i=int(t*200); w=slice(i-14,i+16); k=np.arange(i-14,i+16)[np.argmax(np.convolve(np.diff(g[i-15:i+17]),np.ones(2),'same')[:30])]; f=round(t*60); u=max(range(f-5,f+6),key=lambda j: d[j]); print(f'{n:12s} harus {t:6.3f}  gambar {u/60:6.3f}  suara {k/200:6.3f}  selisih {1000*(k/200-u/60):+5.0f} ms')
