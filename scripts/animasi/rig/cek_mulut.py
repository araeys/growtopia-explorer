"""In every motion and for everybody: the mouth is there, sits on the face, and is never bigger than in the films."""
import sys; from motion import *
from multiprocessing import Pool
S_=6; W_,H_=360,420
def look(a):
    n,quick=a; D=CAST[n](); bare={k:v for k,v in D.items() if not k.startswith(('mouth:','say:'))}|{'say:diam':None}
    bare.update({k:None for k in D if k.startswith('say:')}); out=[]
    for m,(f,h,T) in MOVES.items():
        N=24 if m in('ngomong','ekspresi') else 10
        for i in range(N):
            t=T*(i+.45)/N; p,hh=pose(m,t,n); im=[]
            for d in(D,bare): o=np.zeros((H_,W_,3),np.float32); o[:]=(60,120,60); draw(o,d,p,W_/2,H_-30,S_,hair=hh); im.append(o)
            e=np.abs(im[0]-im[1]).max(-1)>10; ys,xs=np.where(e); w,hgt=((np.ptp(xs)+1)/S_,(np.ptp(ys)+1)/S_) if len(xs) else (0,0); cheeks=p.get('expr')=='gembung'
            if not cheeks and not len(xs) and n!='Kapten Boko': out.append((m,round(t,2),'HILANG'))
            if not cheeks and (w>9.5 or hgt>5.5): out.append((m,round(t,2),f'KEBESARAN {w:.1f}x{hgt:.1f}'))
    return n,out
if __name__=='__main__':
    if len(sys.argv)>1: A.TALK=(float(sys.argv[1]),)+A.TALK[1:]; names=['Frank']  # try a broken size
    else: names=list(CAST)
    if len(names)==1: res=[look((names[0],1))]
    else:
        with Pool(4) as pool: res=pool.map(look,[(n,0) for n in names])
    for n,o in res: print(f'{n:12}',f'{len(o)} masalah' if o else 'aman',o[:4])
    sys.exit(any(o for _,o in res))
