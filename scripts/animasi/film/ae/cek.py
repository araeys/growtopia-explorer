"""renders frames of the open project through MASTER and lays film|AE pairs on sheets. python -X utf8 ae/cek.py out_prefix [S28:150 ...] (nothing = the middle of every shot)"""
import os,sys,json,subprocess,pickle,glob,time; AK=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(AK); sys.path.insert(0,AK)
import cv2,numpy as np,adegan as F
N={}
for n,a,b in F.CUT: o=pickle.load(open(f'_cache/ae/{n}.pkl','rb')); N[n]=(o['n0'],o['n1']-o['n0'])
A=[(a.split(':')[0],int(a.split(':')[1])) for a in sys.argv[2:]] or [(n,int(N[n][1]*.55)) for n in N]; v=cv2.VideoCapture('../hold-on.mp4'); w=time.time()
for k in range(0,len(A),8):
    B=A[k:k+8]; [os.remove(p) for p in glob.glob('ae/uji/r_*.tif')]; json.dump(dict(render=[['MASTER - HOLD ON',N[s][0]+f,f'r_{s}_{f}'] for s,f in B]),open('ae/uji/jadi.json','w')); subprocess.run(['bash','ae/jalan.sh','jadi.jsx','400'],capture_output=True); P=[]
    for s,f in B:
        v.set(cv2.CAP_PROP_POS_FRAMES,N[s][0]+f); _,x=v.read(); q=glob.glob(f'ae/uji/r_{s}_{f}_*.tif'); y=cv2.imread(q[0],-1) if q else None; y=np.zeros((1080,1920,3),np.uint8) if y is None else (y[...,:3].astype(np.float32)/(257 if y.dtype==np.uint16 else 1)).clip(0,255).astype(np.uint8); m=lambda i:i.reshape(-1,3).mean(0).round().astype(int)[::-1].tolist(); print(f'{s}:{f}',m(x),m(y),end='  '); h=np.vstack([cv2.resize(i,(800,450),interpolation=cv2.INTER_AREA) for i in(x,y)]); cv2.putText(h,f'{s}:{f}',(8,24),0,.7,(255,255,255),2); P.append(h)
    while len(P)%4: P.append(P[0]*0)
    p=f'{sys.argv[1]}{k//8+1}.png'; cv2.imwrite(p,np.vstack([np.hstack(P[i:i+4]) for i in range(0,len(P),4)])); print('\n',p,round(time.time()-w),'s',flush=True)
