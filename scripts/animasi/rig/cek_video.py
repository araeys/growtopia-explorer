"""Every finished clip against a fresh drawing of the same moments: python cek_video.py <folder with the motions> [motion...]"""
import sys
from clips import *
def check(a):
    f,m,n=a; cv2.setNumThreads(1); c=cv2.VideoCapture(f'{f}/{m}/{n}.mp4'); N=round(MOVES[m][2]*FPS); q=len(ORDER_) if m=='ekspresi' else 9; want={int(N*(i+.5)/q) for i in range(q)}; D=CAST[n](); worst=0; seen=0
    for i in range(N):
        ok,x=c.read()
        if not ok: return m,n,f'berhenti di frame {i}'
        if i not in want: continue
        x=x[...,::-1].astype(np.float32); im=x.copy(); p,h=pose(m,i/FPS,n); draw(im,D,p,W/2,FLOOR,S,hair=h); e=(np.abs(im-x).max(-1)>34).astype('uint8'); worst=max(worst,int(cv2.erode(e,np.ones((3,3),np.uint8)).sum())); seen+=1
        # and nothing may be drawn far away from the character (a giant piece would be)
        side=x[120:FLOOR-10,W-40:W]; worst=max(worst,int((np.abs(side-np.median(side,1,keepdims=True)).max(-1)>40).sum()))
    return m,n,worst if seen==q else 'kurang frame'
if __name__=='__main__':
    f=sys.argv[1]; mv=sys.argv[2:] or list(MOVES)
    with Pool(4) as pool: r=pool.map(check,[(f,m,n) for m in mv for n in CAST],chunksize=1)
    # a few pixels are only video compression
    bad=[x for x in r if isinstance(x[2],str) or x[2]>25]; print(len(r),'video dicek,',len(bad),'bermasalah',bad[:12]); sys.exit(bool(bad))
