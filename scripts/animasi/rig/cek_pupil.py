"""Pupil sizes in the faces clip: a dot when shocked, big for puppy eyes, 80% / 120% in three of Ray's faces, untouched in the rest and in all other motions."""
import sys; from motion import *
from multiprocessing import Pool
def width(a):
    """visible width and height of the left pupil in game pixels, seen without head, hair and lids"""
    n,e,u=a; D=CAST[n](); t=ORDER_.index(e)*FACE_T+u; p,h=pose('ekspresi',t,n); S_=20; o=np.zeros((500,500,3),np.float32)
    p={k:v for k,v in p.items() if k in('expr','pupil')}; draw(o,{k:D[k] for k in('pupil1','pupil:kecil','pupil:besar','lidslide','say:diam')}|{'say:diam':None},feet(p),250,760,S_)
    ys,xs=np.where(o.max(-1)>12); return n,e,round((np.ptp(xs)+1)/S_,2),round((np.ptp(ys)+1)/S_,2),p.get('pupil',0)
if __name__=='__main__':
    with Pool(4) as pool: r=pool.map(width,[(n,e,.8) for n in CAST for e in ORDER_],chunksize=14)
    want=lambda e: (1.1,1.4) if e=='kaget' else (2.9,3.15) if e=='puppy-eyes' else (1.5,1.7) if e in('teriak','jahat') else (2.3,2.5) if e=='malu-senyum' else (1.95,2.1)
    bad=[x for x in r if not all(want(x[1])[0]<=v<=want(x[1])[1] for v in x[2:4])]
    calm=[m for m,(f,_,T) in MOVES.items() if m!='ekspresi' and any(pose(m,T*i/40,'Frank')[0].get('pupil') for i in range(40))]
    print(len(r),'pupil dicek,',len(bad),'salah ukuran',bad[:5],'| gerakan lain ikut berubah:',calm or 'tidak ada'); sys.exit(bool(bad or calm))
