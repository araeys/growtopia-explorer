"""few smooth keyframes out of a number for every frame. One piece = one cubic (exactly what a bezier with 33.33% influence draws in After Effects)"""
import numpy as np
from numba import njit
@njit(cache=True)
def _cocok(Y,a,b,S):
    """best slopes (per frame) for the piece a..b; -> worst error"""
    n=b-a; C=Y.shape[1]; w=0.
    s11=s12=s22=0.
    for i in range(1,n):
        u=i/n; p=u*(1-u)*(1-u); q=-u*u*(1-u); s11+=p*p; s12+=p*q; s22+=q*q
    d=s11*s22-s12*s12
    for c in range(C):
        y0,y1=Y[a,c],Y[b,c]; r1=r2=0.
        if n<3 or d<1e-12:
            m0=m1=y1-y0
            if n==2: m0=m1=y1-y0; e=Y[a+1,c]-(y0+y1)/2; m0+=4*e; m1-=4*e
        else:
            for i in range(1,n):
                u=i/n; h=y0+(y1-y0)*u*u*(3-2*u); e=Y[a+i,c]-h; r1+=e*u*(1-u)*(1-u); r2+=-e*u*u*(1-u)
            m0=(r1*s22-r2*s12)/d; m1=(s11*r2-s12*r1)/d
        for i in range(1,n):
            u=i/n; h=y0+(y1-y0)*u*u*(3-2*u)+m0*u*(1-u)*(1-u)-m1*u*u*(1-u); w=max(w,abs(Y[a+i,c]-h))
        S[c,0]=m0/n; S[c,1]=m1/n
    return w
@njit(cache=True)
def _potong(Y):
    """greedy: every piece as long as it fits (error <= 1; Y already divided by its tolerance)"""
    N,C=Y.shape; K=np.zeros(N,np.int64); SI=np.zeros((N,C)); SO=np.zeros((N,C)); S=np.zeros((C,2)); k=0; a=0
    while a<N-1:
        b=a+1; L=1; best=a+1
        while a+L<=N-1 and _cocok(Y,a,a+L,S)<=1.: best=a+L; L*=2
        lo=best; hi=min(N-1,a+L)
        for e in range(hi,lo,-max(1,(hi-lo)//12)):
            if _cocok(Y,a,e,S)<=1.: lo=e; break
        while lo<N-1 and _cocok(Y,a,lo+1,S)<=1.: lo+=1
        _cocok(Y,a,lo,S); SO[k]=S[:,0]; SI[k+1]=S[:,1]; K[k]=a; k+=1; a=lo
    K[k]=N-1; return K[:k+1],SI[:k+1],SO[:k+1]
def R(x,n=3):
    x=round(float(x),n); return int(x) if x==int(x) else x
def halus(Y,tol,f0=0,n=3):
    """Y: (frames,) or (frames, dims). -> a plain number / list when nothing moves, else {'k': [[frame, value, slope in, slope out] ...]}"""
    Y=np.asarray(Y,float); satu=Y.ndim==1; Y=Y[:,None] if satu else Y; T=np.broadcast_to(np.asarray(tol,float),(Y.shape[1],)); o=lambda v: R(v[0],n) if satu else [R(x,n) for x in v]
    if (Y.max(0)-Y.min(0)<=T*1.2).all(): return o((Y.max(0)+Y.min(0))/2)
    K,A,B=_potong(Y/T); A,B=A*T*60,B*T*60; return {'k':[[int(k+f0),o(Y[k]),o(a),o(b)] for k,a,b in zip(K,A,B)]}
def tahan(V,f0=0):
    """a value that jumps: hold keys"""
    if all(v==V[0] for v in V): return V[0]
    return {'h':[[i+f0,V[i]] for i in range(len(V)) if i==0 or V[i]!=V[i-1]]}
def geser(d,g):
    """the same keys, g frames later"""
    if not isinstance(d,dict) or not g: return d
    return {k:[[q[0]+g,*q[1:]] for q in v] for k,v in d.items()}
def sambung(W,maju=0):
    """pieces [(from, to, value or keys), ...] in order of time -> one row of keys that jumps at every seam (fifth number 1 = hold until the next key).
    maju: how many frames before a piece starts the jump comes (.5 where motion blur looks between the frames)"""
    if all(not isinstance(v,dict) for _,_,v in W) and all(v==W[0][2] for _,_,v in W): return W[0][2]
    K=[]
    for j,(a,b,v) in enumerate(W):
        nol=lambda x: [0]*len(x) if isinstance(x,list) else 0
        q=[[a,v,nol(v),nol(v),1]] if not isinstance(v,dict) else [[f,x,nol(x),nol(x),1] for f,x in v['h']] if 'h' in v else [[*k[:4],k[4] if len(k)>4 else 0] for k in v['k']]; q[-1][4]=1
        if j and maju:
            if q[0][4]: q[0][0]=a-maju
            else: q.insert(0,[a-maju,q[0][1],nol(q[0][1]),nol(q[0][1]),1])
        elif j and q[0][0]>a: q.insert(0,[a,q[0][1],nol(q[0][1]),nol(q[0][1]),1])
        for k in q:
            if K and K[-1][4] and k[4] and K[-1][1]==k[1]: continue
            K.append(k)
    return {'k':K} if len(K)>1 else K[0][1]
def nilai(d,f):
    """what After Effects will show at frame f (for checks)"""
    if not isinstance(d,dict): return d
    if 'h' in d: return [v for g,v in d['h'] if g<=f][-1] if f>=d['h'][0][0] else d['h'][0][1]
    K=d['k']
    if f<=K[0][0]: return K[0][1]
    for (a,y0,_,m0,*h),(b,y1,m1,*_) in zip(K,K[1:]):
        if h and h[0]:
            if f<b: return y0
            continue
        if f<=b: n=b-a; u=(f-a)/n; m0,m1=np.array(m0)*n/60,np.array(m1)*n/60; y0,y1=np.array(y0),np.array(y1); return y0+(y1-y0)*u*u*(3-2*u)+m0*u*(1-u)**2-m1*u*u*(1-u)
    return K[-1][1]
