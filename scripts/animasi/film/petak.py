"""python petak.py out.png <zoom px> t,cx,cy t,cx,cy ... : big crops of full-size frames (cx,cy = 0..1 of the frame), 640 px of the 1920 frame wide unless <zoom px> says so"""
import sys; from multiprocessing import Pool
def f(a):
    import cv2; cv2.setNumThreads(1); from adegan import frame; t,x,y,s=a; d=frame(round(t*60)).clip(0,255).astype('uint8'); X=int(max(0,min(1920-s,x*1920-s/2))); h=s*9//16; Y=int(max(0,min(1080-h,y*1080-h/2))); return cv2.resize(d[Y:Y+h,X:X+s],(960,540),interpolation=cv2.INTER_AREA if s>960 else cv2.INTER_CUBIC)
if __name__=='__main__':
    from PIL import Image,ImageDraw
    s=int(sys.argv[2]); T=[tuple(map(float,x.split(','))) for x in sys.argv[3:]]
    with Pool(min(6,len(T))) as p: R=p.map(f,[(*t,s) for t in T],chunksize=1)
    o=Image.new('RGB',(1920,-(-len(T)//2)*540)); d=ImageDraw.Draw(o)
    for i,x in enumerate(R): o.paste(Image.fromarray(x),(i%2*960,i//2*540)); d.text((i%2*960+4,i//2*540+2),f'{T[i][0]:.2f}',fill='white')
    o.save(sys.argv[1])
