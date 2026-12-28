"""python urut.py out.png <from> <to> <step> [width]: preview frames in order on one sheet, with the word that is spoken"""
import sys,cv2,numpy as np,json
K=json.load(open('suara/kata.json',encoding='utf8')); a,b,s=map(float,sys.argv[2:5]); w=int(sys.argv[5]) if len(sys.argv)>5 else 320; o=[]
for i in range(int((b-a)/s+1e-6)+1):
    t=a+i*s; n=int(t*60/4+.5)*4; f=cv2.imread(f'_cache/pra/{n:04d}.jpg')
    if f is None: continue
    f=cv2.resize(f,(w,w*9//16),interpolation=cv2.INTER_AREA); k=' '.join(x[1] for x in K if x[2]<=n/60<x[3]).encode('ascii','ignore').decode(); cv2.putText(f,f'{n/60:.2f} {k}',(4,12),0,.42,(0,0,0),3,cv2.LINE_AA); cv2.putText(f,f'{n/60:.2f} {k}',(4,12),0,.42,(255,255,255),1,cv2.LINE_AA); o.append(f)
c=1920//w; o+=[np.zeros_like(o[0])]*(-len(o)%c); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[j:j+c]) for j in range(0,len(o),c)]))
