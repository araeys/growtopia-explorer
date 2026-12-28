"""film frame next to the After Effects frame. python ae/banding.py out.png S28:0 S28:150 ...   (uses uji/r_<shot>_<f>_*.tif)"""
import os,sys; AK=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(AK); sys.path.insert(0,AK)
import cv2,glob,pickle,numpy as np
v=cv2.VideoCapture('../hold-on.mp4'); B=[]
for a in sys.argv[2:]:
    s,f=a.split(':'); n0=pickle.load(open(f'_cache/ae/{s}.pkl','rb'))['n0']; v.set(cv2.CAP_PROP_POS_FRAMES,n0+int(f)); ok,x=v.read(); q=sorted(glob.glob(f'ae/uji/r_{s}_{f}_*.tif')); y=cv2.imread(q[0],-1) if q else np.zeros((1080,1920,3),np.uint8); y=(y[...,:3].astype(np.float32)/(257 if y.dtype==np.uint16 else 1)).clip(0,255).astype(np.uint8); B.append(np.hstack([cv2.resize(i,(960,540),interpolation=cv2.INTER_AREA) for i in(x,y)])); print(a,'rata2 film',x.reshape(-1,3).mean(0).round(1)[::-1],'AE',y.reshape(-1,3).mean(0).round(1)[::-1])
cv2.imwrite(sys.argv[1],np.vstack(B))
