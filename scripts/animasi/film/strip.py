"""python strip.py out.png <first> <last> <step> [width] [x0,y0,x1,y1 of 640x360]: frames in order from the preview"""
import sys,cv2,numpy as np
o,a,b,s=sys.argv[1],*map(int,sys.argv[2:5]); w=int(sys.argv[5]) if len(sys.argv)>5 else 320; c=tuple(map(int,sys.argv[6].split(','))) if len(sys.argv)>6 else (0,0,640,360); h=w*(c[3]-c[1])//(c[2]-c[0]); L=[]
for n in range(a,b+1,s): f=cv2.resize(cv2.imread(f'_cache/pra/{n:04d}.jpg')[c[1]:c[3],c[0]:c[2]],(w,h),interpolation=cv2.INTER_AREA if w<c[2]-c[0] else cv2.INTER_CUBIC); cv2.putText(f,f'{n} {n/60:.2f}',(4,13),0,.42,(255,255,255),1,cv2.LINE_AA); L.append(f)
k=1920//w; L+=[np.zeros((h,w,3),np.uint8)]*(-len(L)%k); cv2.imwrite(o,np.vstack([np.hstack(L[i:i+k]) for i in range(0,len(L),k)]))
