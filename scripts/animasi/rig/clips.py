"""One 60 fps clip per character and motion (640x760), and per motion a grid with everybody."""
from motion import *
import subprocess,sys
from multiprocessing import Pool
FPS=60; S=10; W,H=640,760; FLOOR=H-84
BG={'Frank':(30,44,66),'Frank Hero':(38,30,62),'Evelyn':(46,40,62),'Tunas':(38,52,46),'Pingo':(36,50,70),'Bara':(58,32,34),'Zela':(44,36,66),'Kapten Boko':(34,50,66),'Pipo':(54,38,54),'Nana':(58,48,30),'Tanu':(40,50,38),'Dimas':(38,46,66),'Sasa':(56,40,46),'Pak Harun':(40,52,42),'Miko':(34,50,68)}
F=lambda n,s: ImageFont.truetype('C:/Windows/Fonts/'+n,s)
def ff(size,out,crf): return subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{size[0]}x{size[1]}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','2','-crf',str(crf),'-preset','medium','-g','15','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
def text(name,mv,t):
    if mv=='ekspresi': return ORDER_[int(t//FACE_T)%len(ORDER_)].replace('-',' ')
    if mv=='ngomong':
        s=TEXT.format(n=name); u=t-.35
        if u<=0: return ''
        n=next((i for i in range(1,len(s)+1) if (A.say(s[:i]) or [(0,'')])[-1][0]>u),len(s)); return s[:n]
    return ''
def clip(a):
    name,mv,out=a; cv2.setNumThreads(1); D=CAST[name](); T=MOVES[mv][2]; N=round(T*FPS); c=np.array(BG[name],np.float32); v=SPEED.get(mv,0)*S
    base=np.zeros((H,W,3),np.float32); y=np.linspace(0,1,H)[:,None,None]; base[:]=c*(.72+.5*y); base[FLOOR:]=c*.62; base[FLOOR:FLOOR+6]=c*1.75
    gap=v*T/max(1,round(v*T/110)) if v else 110; p_=ff((W,H),out,17)
    for i in range(N):
        t=i/FPS; im=base.copy(); off=v*t%gap
        if v:
            for q in range(-1,8): x=q*gap-off; xa,xb=max(0,int(x)),min(W,int(x)+42); im[FLOOR+22:FLOOR+28,xa:max(xa,xb)]=c*.9
        p,h=pose(mv,t,name); draw(im,D,p,W/2,FLOOR,S,hair=h); o=Image.fromarray(im.clip(0,255).astype('uint8')); d=ImageDraw.Draw(o)
        if name: d.text((W/2,H-30),name,font=F('segoeuib.ttf',30),fill=(236,238,248),anchor='mm')
        s=text(name,mv,t)
        if s: d.text((W/2,40),s,font=F('segoeuib.ttf',32),fill=(255,214,120),anchor='mm')
        p_.stdin.write(o.tobytes())
    p_.stdin.close(); return p_.wait()
def grid(a):
    mv,d=a; names=list(CAST); n=len(names); cmd=['ffmpeg','-y','-v','error']
    for x in names: cmd+=['-i',f'{d}/{mv}/{x}.mp4']
    f=''.join(f'[{i}:v]scale=320:380:flags=area[v{i}];' for i in range(n))+''.join(f'[v{i}]' for i in range(n))+f'xstack=inputs={n}:layout='+'|'.join(f'{i%5*320}_{i//5*380}' for i in range(n))+'[o]'
    return subprocess.call(cmd+['-filter_complex',f,'-map','[o]','-c:v','libx264','-crf','18','-preset','medium','-g','15','-pix_fmt','yuv420p','-movflags','+faststart',f'{d}/{mv}/_semua.mp4'])
if __name__=='__main__':
    d=sys.argv[1]; mv=sys.argv[2:] or list(MOVES)
    for m in mv: os.makedirs(f'{d}/{m}',exist_ok=True)
    jobs=sorted(((n,m,f'{d}/{m}/{n}.mp4') for m in mv for n in CAST),key=lambda j:-MOVES[j[1]][2])
    with Pool(4) as pool: r=pool.map(clip,jobs,chunksize=1); assert not any(r)
    with Pool(1) as pool: assert not any(pool.map(grid,[(m,d) for m in mv]))
    print('ok',len(jobs))
