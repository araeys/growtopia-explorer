"""python pratinjau.py <workers> : every 4th frame of the film, small and fast (640x360); with <from> <to> (frames) only that part again -> _cache/pra/NNNN.jpg. Then strips can be cut from it"""
import sys,os; [os.environ.setdefault(k,'1') for k in('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS')]; from multiprocessing import Pool
def f(n):
    import cv2; cv2.setNumThreads(1); from adegan import frame; d=frame(n,640,360,cepat=True).clip(0,255).astype('uint8'); cv2.imwrite(f'_cache/pra/{n:04d}.jpg',d[...,::-1],[1,88]); return n
if __name__=='__main__':
    os.makedirs('_cache/pra',exist_ok=True); baru=len(sys.argv)>3; a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,5984)
    with Pool(int(sys.argv[1])) as p: [None for _ in p.imap_unordered(f,[n for n in range(a-a%4,b,4) if baru or not os.path.exists(f'_cache/pra/{n:04d}.jpg')],chunksize=6)]
