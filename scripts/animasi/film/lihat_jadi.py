"""python lihat_jadi.py <film.mp4> out.png <width> <from> <to> <step>  or  ... <width> t t t t : frames out of the finished film on one sheet, with the spoken word"""
import sys,cv2,json,numpy as np
K=json.load(open('suara/kata.json',encoding='utf8')); F_,O,w=sys.argv[1],sys.argv[2],int(sys.argv[3]); T=[float(x) for x in sys.argv[4:]]
if len(T)==3 and T[2]<=2: T=[T[0]+i*T[2] for i in range(int((T[1]-T[0])/T[2]+1e-6)+1)]
v=cv2.VideoCapture(F_); o=[]; pos=-1
for t in sorted(T):
    n=round(t*60)
    if pos<0 or n<pos or n-pos>200: v.set(1,n); pos=n
    while pos<n: v.grab(); pos+=1
    ok,f=v.read(); pos+=1
    if not ok: continue
    f=cv2.resize(f,(w,w*9//16),interpolation=cv2.INTER_AREA); k=' '.join(x[1] for x in K if x[2]<=t<x[3]).encode('ascii','ignore').decode()
    for c,b in(((0,0,0),3),((255,255,255),1)): cv2.putText(f,f'{t:.2f} {k}',(4,13),0,.42,c,b,cv2.LINE_AA)
    o.append(f)
c=1920//w; o+=[np.zeros_like(o[0])]*(-len(o)%c); cv2.imwrite(O,np.vstack([np.hstack(o[i:i+c]) for i in range(0,len(o),c)])); print(len(o))
