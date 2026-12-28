"""python lembar.py out.png <width> t t t ... : frames of the film on one sheet"""
import os; [os.environ.setdefault(k,"1") for k in("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMBA_NUM_THREADS")]
import sys; from multiprocessing import Pool
def f(a):
    import cv2; cv2.setNumThreads(1); from adegan import frame; t,w=a; d=frame(round(t*60),960,540) if w<=640 else frame(round(t*60)); d=d.clip(0,255).astype('uint8'); return cv2.resize(d,(w,w*9//16),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    from PIL import Image,ImageDraw
    w=int(sys.argv[2]); T=[float(x) for x in sys.argv[3:]]
    if len(T)==3 and T[2]<1: a,b,s=T; T=[a+i*s for i in range(int((b-a)/s+1e-6)+1)]
    with Pool(min(6,len(T))) as p: R=p.map(f,[(t,w) for t in T],chunksize=1)
    k=1920//w; h=w*9//16; o=Image.new('RGB',(k*w,-(-len(T)//k)*h)); d=ImageDraw.Draw(o)
    for i,x in enumerate(R): o.paste(Image.fromarray(x),(i%k*w,i//k*h)); d.text((i%k*w+4,i//k*h+2),f'{T[i]:.2f}',fill='white')
    o.save(sys.argv[1]); print(len(T))
