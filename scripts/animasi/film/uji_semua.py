"""python uji_semua.py : builds every shot at start, middle, end without drawing, then draws it tiny: catches mistakes before a long render"""
import os; [os.environ.setdefault(k,"1") for k in("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMBA_NUM_THREADS")]
import traceback
from multiprocessing import Pool
def f(a):
    import cv2; cv2.setNumThreads(1); from adegan import frame; n,t=a
    try: frame(round(t*60),320,180,cepat=True); return None
    except Exception as e: return n,round(t,2),traceback.format_exc().splitlines()[-5:]
if __name__=='__main__':
    from adegan import CUT; J=[(n,a+(b-a)*u) for n,a,b in CUT for u in(.001,.25,.5,.75,.985)]
    with Pool(6) as p: R=[x for x in p.imap_unordered(f,J,chunksize=5) if x]
    S=set()
    for x in R:
        if x[0] not in S: print(*x[:2],*x[2],sep='\n   ')
        S.add(x[0])
    print(len(J),'dicoba,',len(R),'salah')
