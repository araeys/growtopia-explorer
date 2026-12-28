"""The Shadow: Ray's own GhostFloats sequence (horned skull in a cape), made nearly black, eyes that burn with the voice. Frames 1-8 fly sideways, 9-11 hang upright"""
from efek import *
UNGU=(206,120,255)
@functools.lru_cache(None)
def _hantu(n,k):
    """k: how bright the eyes are, 0..10"""
    a=np.array(Image.open(ENT+f'GhostFloats_{n:03d}.png').convert('RGBA')).astype(np.float32)[2::4,2::4]; v=a[...,:3].max(-1); al=np.clip(a[...,3]/255*1.35,0,1); e=np.clip((v-95)/110,0,1)**1.3; e=np.where(v>195,1.,e*.55); c=np.stack([v*.34+6,v*.26+3,v*.44+12],-1)*(1-e[...,None]); inti=(v>195)[...,None]
    g=e[...,None]*np.float32(UNGU)*(1-inti)+inti*np.float32((248,226,255)); return Gambar(c,al,g*(k/10)*1.35)
MT={**{i:((44.5,38.),(55.,38.)) for i in range(1,9)},9:((31,22.5),(41.5,22.5)),10:((31,22.5),(41.5,22.5)),11:((23,19.5),(33.5,19.5))}
class Hantu:
    """P: the point between the eyes. mendatar: flies in sideways. flip -1 faces left"""
    def __init__(o,t,P,k=1.,s=1.,roll=0.,flip=-1,mendatar=False,op=1.,sq=0.,fr=None): o.t,o.P,o.k,o.s,o.roll,o.flip,o.op,o.sq=t,np.array(P,float),k,s,roll,flip,op,sq; o.fr=fr or (1+int(t*8)%8 if mendatar else 9+int(t*3)%2)
    def basis(o,cam): c,n=cos(o.roll),sin(o.roll); r=cam.R[0]; d=v3(0,1,0)*.8+cam.R[1]*.2; return (r*c+d*n)*o.s*(1+o.sq),(-r*n+d*c)*o.s*(1-o.sq)
    def mata(o,cam):
        u,v=o.basis(cam); (x1,y1),(x2,y2)=MT[o.fr]; m=(x2-x1)/2; return o.P-u*m*o.flip-cam.R[2]*2,o.P+u*m*o.flip-cam.R[2]*2
    def gambar(o,amb=1.):
        def f(D,Z,cam,ud):
            g=_hantu(o.fr,max(0,min(10,int(round(o.k*10))))); u,v=o.basis(cam); (x1,y1),(x2,y2)=MT[o.fr]; cx,cy=(x1+x2)/2,(y1+y2)/2; O=o.P-u*cx*o.flip-v*cy
            if o.op<=.02: return
            z0=Z.copy(); quad(D,Z,cam,g,O,u*64*o.flip,v*64,getattr(ud,'mon',ud),op=o.op,amb=amb,tulis=o.op>.10); m=Z!=z0; q=getattr(ud,'tajam',None); ud.tajam=m if q is None else q|m          # no depth blur on him, ever: the same sharp pixels in every shot
            for e in o.mata(cam):
                q=cam.p(e)
                if q and q[2]>4: s=cam.F/q[2]*o.s; cahaya_bulat(D,q[0],q[1],min(s*11,cam.w*.4),UNGU,.40*o.k*o.op); cahaya_bulat(D,q[0],q[1],min(s*4,cam.w*.2),(255,220,255),.45*o.k*o.op)
        return (tuple(o.P),f)
@functools.lru_cache(None)
def _punggung(n):
    """his back: the same pixels, as sharp as in every other shot, without a face; a little lighter at the shoulders"""
    g=np.array(Image.open(ENT+f'GhostFloats_{n:03d}.png').convert('RGBA')).astype(np.float32)[2::4,2::4]; a=np.pad(np.clip(g[...,3]/255*1.35,0,1),12); y=np.arange(a.shape[0],dtype=np.float32)[:,None]; k=np.floor(np.clip(1-(y-14)/34,0,1)*4)/4*np.ones_like(a); return Gambar(np.stack([10+9*k,6+5*k,18+15*k],-1).astype(np.float32),a)
def punggung(t,P,s=2.,roll=0.,op=1.,fr=9):
    """the Shadow from behind, close to the lens: only a dark shape"""
    P=np.array(P,float)
    def f(D,Z,cam,ud):
        c,n=cos(roll),sin(roll); r,d=cam.R[0],cam.R[1]; u,v=(r*c+d*n)*s,(-r*n+d*c)*s; g=_punggung(fr); quad(D,Z,cam,g,P-u*g.w/2-v*30,u*g.w,v*g.h,ud,op=op,tulis=True)
    return (tuple(P),f)
def asap_ungu(t,P,n=10,seed=1,r=(26,18,8),s=1.4,lama=1.1,op=.85,k=1.,naik=14.,pekat=False):
    """his dark smoke, puff after puff, around P"""
    L=[]; q=np.random.default_rng(seed); g=urutan('DarkAsap',.25,(.62,.50,.80))
    for i in range(n):
        T=lama*(.8+.4*q.random()); a=q.random()*T; X=q.uniform(-1,1,3)*np.array(r); u=((t+a)%T)/T; f=1 if q.random()<.5 else -1; Q=np.array(P,float)+X-v3(0,naik*u,0); L.append((tuple(Q),lambda D,Z,cam,ud,Q=Q,u=u,f=f: papan(D,Z,cam,getattr(ud,'mon',ud) if pekat else ud,g[min(len(g)-1,int(u*len(g)))],Q,s,op*k*(1-max(0,u-.6)*1.6),0,f)))
    return L
