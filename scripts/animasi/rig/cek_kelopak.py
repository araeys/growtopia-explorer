"""No eyelid may show outside the head. Checks the exported PNGs and the drawing itself, for everybody."""
import sys; from pack import *
def silhouette(D):
    """head plus the eye holes, as drawn at rest"""
    H,W=600,600; S=14; o=np.zeros((H,W,3),np.float32); keep={k:D[k] for k in('kepala','mata')}; o[:]=0
    for k in keep: a,s,x,y=D[k]; paste(o,np.dstack([np.repeat(a[...,3:],3,2),a[...,3:]]),np.array([[S,0,W/2-16*S],[0,S,60],[0,0,1.]])@T_(x,y+4)@np.diag([1/s,1/s,1.]),1,False)
    return o[...,0]>0
def lidmask(D,l,m=np.eye(3)):
    H,W=600,600; S=14; o=np.zeros((H,W,3),np.float32); a,s,x,y=l; paste(o,np.dstack([np.repeat(a[...,3:],3,2),a[...,3:]]),np.array([[S,0,W/2-16*S],[0,S,60],[0,0,1.]])@T_(0,4)@m@T_(x,y)@np.diag([1/s,1/s,1.]),1,False); return o[...,0]>40
bad=0
for n in CAST:
    D=CAST[n](); sil=silhouette(D); r=[]
    for nm,o in(('terbuka',-2),('setengah',-1),('santai',0),('turun',1.5),('merem',3 if D.get('lidslide') else 3.3)): c=lidmask(D,D['kelopak'],lidmove(D,o))&~sil; r.append((nm,int(c.sum())))
    for e in A.FACES:
        if f'lid:{e}' in D: c=lidmask(D,D[f'lid:{e}'])&~sil; r.append((e,int(c.sum())))
    x=[q for q in r if q[1]>12]; bad+=len(x); print(f'{n:12}',x or 'aman')
sys.exit(bool(bad))
