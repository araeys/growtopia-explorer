"""python sinkron.py : does a mouth open when a voice sounds? speech band energy of Ray's file against the open/closed mouths, moved by -10..+10 frames"""
import wave,numpy as np,adegan as F; NF=round(F.AKHIR*60)
from scipy.signal import butter,sosfilt
from gerak import kata
with wave.open('../stem/1-voice.wav') as w: a=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).mean(1)
b=sosfilt(butter(3,[350,3200],'band',fs=48000,output='sos'),a); e=np.array([np.sqrt((b[i*800:i*800+800]**2).mean()) for i in range(NF)]); e=np.log(e+50)
m=np.array([any((kata(i/60,*U) or 'diam')!='diam' for U in(F.UR,F.UM)) for i in range(NF)],float)
for d in range(-10,11,2): q=np.roll(m,d); print(d,round(float(np.corrcoef(q[20:-20],e[20:-20])[0,1]),3),end=' | ')
print()
for n,U in(('Raey',F.UR),('Mia',F.UM)): c=[x for x in U if x[1]]; print(n,'ganti mulut:',len(c),'per detik ngomong:',round(sum(1 for x in c if x[1]!='diam')/max(.1,sum(b[0]-a[0] for a,b in zip(c,c[1:]) if a[1]!='diam')),1))
