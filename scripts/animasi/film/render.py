"""python render.py <workers> [shot ...]: draws the film in pieces of 24 frames that never cross a cut (_cache/potong). Named shots are drawn again. Without sound -> _cache/gambar.mp4"""
import os; [os.environ.setdefault(k,v) for k,v in dict(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMBA_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1').items()]
import sys,subprocess,time,glob; from multiprocessing import Pool
HERE=os.path.dirname(os.path.abspath(__file__)); PART=os.path.join(HERE,'_cache','potong'); ST=24
def daftar():
    from adegan import CUT; L_={}; return [(n,i,min(round(b*60),i+L_.get(n,ST))) for n,a,b in CUT for i in range(round(a*60),round(b*60),L_.get(n,ST))]
nama=lambda j: os.path.join(PART,f'{j[1]:05d}_{j[0]}.mp4')
def piece(j):
    import cv2; cv2.setNumThreads(1); from adegan import frame; p=nama(j); t=time.time()
    f=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','16','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',p+'.tmp.mp4'],stdin=subprocess.PIPE)
    for i in range(j[1],j[2]): f.stdin.write(frame(i).clip(0,255).astype('uint8').tobytes())
    f.stdin.close(); assert f.wait()==0; os.replace(p+'.tmp.mp4',p); return j,round(time.time()-t)
if __name__=='__main__':
    os.makedirs(PART,exist_ok=True); t=time.time(); A=daftar(); mau=sys.argv[2:]; [os.remove(nama(j)) for j in A if j[0] in mau and os.path.exists(nama(j))]; J=sorted([j for j in A if not os.path.exists(nama(j))],key=lambda j: {'S6':0,'S7':1,'S3':2}.get(j[0],3)); print(len(J),'potong',flush=True)
    with Pool(int(sys.argv[1])) as p:
        for k,j in enumerate(p.imap_unordered(piece,J,chunksize=1)): print(f'{k+1}/{len(J)} {j} {time.time()-t:.0f}s',flush=True)
    l=os.path.join(PART,'daftar.txt'); open(l,'w').write(''.join(f"file '{os.path.basename(nama(j))}'\n" for j in A)); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',l,'-c','copy',os.path.join(HERE,'_cache','gambar.mp4')],check=True); print('SELESAI',round(time.time()-t))
