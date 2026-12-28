"""python dari_jadi.py out.png <width> <first> <last> <step> [x0,y0,x1,y1 in 1920x1080]: frames in order, read from the FINISHED pieces"""
import sys,glob,os,cv2,numpy as np
o,w,a,b,s=sys.argv[1],*map(int,sys.argv[2:6]); c=tuple(map(int,sys.argv[6].split(','))) if len(sys.argv)>6 else (0,0,1920,1080); h=w*(c[3]-c[1])//(c[2]-c[0]); L=[]
for p in sorted(glob.glob('_cache/potong/[0-9]*_S*.mp4')):
    if 'tmp' in p: continue
    n=int(os.path.basename(p)[:5])
    if n>b or n+24<=a: continue
    v=cv2.VideoCapture(p)
    while 1:
        ok,f=v.read()
        if not ok: break
        if a<=n<=b and (n-a)%s==0: f=cv2.resize(f[c[1]:c[3],c[0]:c[2]],(w,h),interpolation=cv2.INTER_AREA if w<c[2]-c[0] else cv2.INTER_CUBIC); cv2.putText(f,f'{n} {n/60:.2f}',(4,13),0,.45,(255,255,255),1,cv2.LINE_AA); L.append(f)
        n+=1
k=1920//w; L+=[np.zeros((h,w,3),np.uint8)]*(-len(L)%k); cv2.imwrite(o,np.vstack([np.hstack(L[i:i+k]) for i in range(0,len(L),k)]))
