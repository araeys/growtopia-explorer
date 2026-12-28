"""the set as one flat picture, the way it would stand in World Planner -> ../set-2d.png (no light, no camera, only the blocks)"""
from set_gua import *
from set_gua import _petak
s=bangun(); X0,X1,Y0,Y1=-544,640,-224,192; c=np.zeros((Y1-Y0,X1-X0,3),np.float32); c[:]=(9,16,26); L=[]
for g,O,U,V,tag,k in s.Q:
    if tag in('depan','dekat','depan_atap') or abs(U[2])>1 or abs(V[2])>1 or U[1] or V[0] or U[0]<=0: continue
    L.append((O[2],g,O,U,V,tag))
for z,g,O,U,V,tag in sorted(L,key=lambda q: -q[0]):
    q=g.tex[:g.h*g.w].reshape(g.h,g.w,7); t=np.maximum(q[...,:3],q[...,4:7]); a=q[...,3:4].copy(); w,h=int(round(U[0])),int(round(V[1])); y,x=int(round(O[1]))-Y0,int(round(O[0]))-X0          # colours are premultiplied
    if (w,h)!=(g.w,g.h): t=cv2.resize(t,(w,h),interpolation=0); a=cv2.resize(a,(w,h),interpolation=0)[...,None]
    k=1. if z<100 else .72 if z<260 else .5; a0,b0,a1,b1=max(0,x),max(0,y),min(c.shape[1],x+w),min(c.shape[0],y+h)
    if a1<=a0 or b1<=b0: continue
    p=c[b0:b1,a0:a1]; p*=1-a[b0-y:b1-y,a0-x:a1-x]; p+=t[b0-y:b1-y,a0-x:a1-x]*k
G=np.full((6,17),DIRT); G[0]=MOSS; g=B.susun(G).astype(np.float32); x=-X0-17*N; p=c[-Y0:-Y0+192,max(0,x):-X0]; g=g[:,max(0,-x):]; p*=1-g[...,3:]/255; p+=g[...,:3]*(g[...,3:]/255)          # the ground under the corridor: in the film it is the floor, laid down
print(c.max(),c.shape); m=255. if c.max()>3 else 1.; o=(c/m*255).clip(0,255).astype(np.uint8)
Image.fromarray(o).resize((o.shape[1]*2,o.shape[0]*2),0).save('../set-2d.png')
