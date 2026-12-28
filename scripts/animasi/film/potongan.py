"""python potongan.py out.png : every cut of the film as a pair (middle of the shot before | first frame | ... ), from the preview, to see cuts between two angles that are almost the same"""
import sys,cv2,numpy as np
from adegan import CUT
L=[]
for i,(n,a,b) in enumerate(CUT):
    r=[]
    for t in(a+.03,(a+b)/2,b-.04):
        f=cv2.imread(f'_cache/pra/{(min(max(int(t*60+.5),-(-round(a*60)//4)*4),round(b*60)-1)//4*4):04d}.jpg'); f=cv2.resize(f,(213,120),interpolation=cv2.INTER_AREA); cv2.putText(f,f'{n} {t:.2f}',(3,11),0,.36,(255,255,255),1,cv2.LINE_AA); r.append(f)
    L.append(np.hstack(r+[np.zeros((120,3,3),np.uint8)]))
k=3; L+=[np.zeros_like(L[0])]*(-len(L)%k); m=-(-len(L)//k)
cv2.imwrite(sys.argv[1],np.hstack([np.vstack(L[j*m:(j+1)*m]) for j in range(k)]))
