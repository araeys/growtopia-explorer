"""python cek_loncat.py : does anything jump in one frame? For every take: body, head, arms, legs of both, and the camera"""
import os; [os.environ.setdefault(k,'1') for k in('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS')]
from multiprocessing import Pool
SAMBUNG={'S15','S18','S6','S37','S38','S39','S40'}                                                            # cuts that are not cuts: the take goes on
KUNCI=('armL','armR','elbL','elbR','legL','legR','lean','head','rise','headx','heady','sq')
def f(a):
    import numpy as np,adegan as F; n,i0,i1,lanjut=a; R={}; out=[]; asli=F.orang
    def cat(nm,ka,p,t,*x,**k): R[nm]=(ka.P.copy(),float(np.arctan2(ka.u[1]*ka.flip,ka.v[1])),{q:p.get(q,0.) for q in KUNCI},{q:(v if len(v)==3 else tuple(ka.dunia(*v))) for q,v in(p.get('pegang') or {}).items()}); return asli(nm,ka,p,t,*x,**k)
    import adegan1,adegan2,adegan3,pegangan
    for m in(adegan1,adegan2,adegan3,pegangan): m.orang=cat
    lama=None
    for i in range(i0,i1):
        t=i/60; R={}; q=F.FN[F.shot(t)](t); c=q['cam'](t); kini={k:v for k,v in R.items()}; C=(c.C.copy(),c.yaw,c.pitch,c.roll,np.log(c.F))
        if lama:
            for nm,(P,r,p,h) in kini.items():
                if nm not in lama[0]: continue
                P0,r0,p0,h0=lama[0][nm]; d=np.linalg.norm(P-P0); dr=abs(np.arctan2(np.sin(r-r0),np.cos(r-r0)))
                if d>5.5: out.append((n,round(t,3),nm,'badan',round(float(d),1)))
                if dr>.42: out.append((n,round(t,3),nm,'putar',round(float(dr),2)))
                for k in KUNCI:
                    b=.55 if k[:3] in('arm','elb','leg') else .16 if k in('lean','head','sq') else 2.2
                    if abs(p[k]-p0[k])>b and not(k in('armR','elbR') and h.get('R')): out.append((n,round(t,3),nm,k,round(float(p[k]-p0[k]),2)))
                if set(h)!=set(h0): out.append((n,round(t,3),nm,'tangan pegang/lepas',str(sorted(h0))+' -> '+str(sorted(h))))
                for k in set(h)&set(h0):
                    e=np.linalg.norm(np.array(h[k])-np.array(h0[k]))
                    if e>6.5: out.append((n,round(t,3),nm,'tangan '+k,round(float(e),1)))
            if F.shot(t) in SAMBUNG or F.shot(t)==F.shot(t-1/60):
                C0=lama[1]; d=np.linalg.norm(C[0]-C0[0])
                if d>22 or max(abs(C[j]-C0[j]) for j in(1,2,3))>.09: out.append((n,round(t,3),'kamera','',round(float(d),1)))
        lama=(kini,C)
    return out
if __name__=='__main__':
    from adegan import CUT; J=[]; g=[]
    for n,a,b in CUT:
        if n in SAMBUNG: g[-1][2]=round(b*60)
        else: g.append([n,round(a*60),round(b*60)])
    for n,a,b in g:
        for i in range(a,b,150): J.append((n,max(a,i-1),min(b,i+150),i>a))
    with Pool(4) as p: R=[x for r in p.imap(f,J,chunksize=1) for x in r]
    for x in R: print(*x)
    print(len(R),'loncatan')
