"""draws the set through a camera, then whoever stands in it"""
from set_gua import *
import glob,re
SEQ=AS+'sequences/'
PX={'Debu':4,'Breaks':4,'Explode':2,'DarkAsap':4,'Percikan':2,'PercikanKecil':3,'SlidingParticles':3,'FastMove':3,'FireBurning':4,'SmallFire':3,'ParticleRun':2,'GlowBreaks':4,'DungeonHD':4,'Bat':3,'IceBreaks':2,'GlowExplode':3,'FlameBreak':2,'ElectricStraight':3,'FlameThrowParticle':3,'SunOrb':4,'Explode2':3,'Percikan2':3,'PercikanAsap':3}
@functools.lru_cache(None)
def urutan(n,emi=0.,warna=(1,1,1),dir_='Particles'):
    """one of Ray's sequences, back at its real pixel size. emi: how much it shines by itself"""
    o=[]
    for f in sorted(f for f in glob.glob(SEQ+dir_+'/'+n+'_*.png') if re.fullmatch(re.escape(n)+r'_\d+\.png',os.path.basename(f))):
        k=PX[n]; a=np.array(Image.open(f).convert('RGBA')).astype(np.float32)[k//2::k,k//2::k]; c=(np.stack([np.interp(a[...,:3]@np.float32((.3,.59,.11)),(0,70,130,190,255),v) for v in((26,74,150,214,255),(12,30,76,170,250),(52,150,244,255,255))],-1).astype(np.float32) if warna=='ungu' else a[...,:3]*np.float32(warna)); o.append(Gambar(c*(1-min(1,emi)),a[...,3]/255,c*emi if emi else None))
    return o
def main(n,u,emi=0.,warna=(1,1,1)):
    q=urutan(n,emi,warna); i=int(u*len(q)); return q[i] if 0<=u and i<len(q) else None
def papan(D,Z,cam,ud,g,P,s=1.,op=1.,roll=0.,flip=1,kaki=False,dorong=NOL,tulis=False,bias=0.,amb=1.):
    """a picture that faces the lens. kaki: P is the middle of its bottom edge"""
    if op<=.004 or g is None: return
    c,n=cos(roll),sin(roll); r,d=(v3(*cam.R[0]),v3(*cam.R[1])) if not kaki else (v3(*cam.R[0]),v3(0,1,0))
    if kaki: r[1]=0; r/=np.linalg.norm(r)
    U=(r*c+d*n)*g.w*s; V=(-r*n+d*c)*g.h*s; O=np.asarray(P,float)-U/2*1.-V*(1. if kaki else .5)
    if flip<0: O=O+U; U=-U
    quad(D,Z,cam,g,O,U,V,ud,op=op,dorong=dorong,tulis=tulis,bias=bias,amb=amb)
nz=lambda s,t,f: sin(t*f*6.283+s*1.7)*.6+sin(t*f*2.37*6.283+s*3.1)*.4
def udara(t,tambah=(),redup=1.,sembunyi=(),amb=(.24,.29,.47),kabut=(9,19,36),bulan=(44,100,136),tebal=.0011,rendah=.10,mak=.90,tinggi=60.,obor=1.):
    ud=Udara(amb,kabut,bulan,tebal,rendah,mak,tinggi); s=bangun()
    for i,(x,y,z,c,R,f,tag) in enumerate(s.L):
        if tag in sembunyi: continue
        k=redup*((1+.10*nz(i,t,1.9))*obor if f else 1.); ud.lampu(x,y,z,tuple(v*k for v in c),R)
    for q in tambah: ud.lampu(*q[:3],q[3],q[4])
    ud.obor=obor; return ud.siap()
@functools.lru_cache(None)
def _bay():
    y,x=np.mgrid[-16:16,-16:16]+.5; d=np.sqrt(x*x+y*y)/16; a=np.clip(1.25*(1-d),0,1); a=np.round(a*5)/5; return Gambar(np.zeros((32,32,3),np.float32),a.astype(np.float32),None,mip=True)
def bayangan(D,Z,cam,ud,B):
    """soft contact shadows on the floor: (x, z, half width, half depth, strength[, floor height])"""
    for q in B:
        x,z,w,d,k=q[:5]; y=q[5] if len(q)>5 else 0.
        if k>.01: quad(D,Z,cam,_bay(),(x-w,y-.35,z+d),(2*w,0,0),(0,0,-2*d),ud,op=min(.95,k),bias=2.5,tulis=False)
_buf={}; SINAR=((190,-330,300,560,.50),(60,-300,235,420,.30),(400,-300,205,420,.26))
def bingkai(cam,ud,lain=(),bayang=(),t=0.,w=W,h=H,sembunyi=(),jauh=True,saring=None,ganti=None,sinar_k=1.,siluet=()):
    """lain: (point, f(D,Z,cam,ud)) drawn from far to near, after the set. saring(tag, corner): False = not drawn"""
    if (w,h) not in _buf: _buf[w,h]=(np.empty((h,w,3),np.float32),np.empty((h,w),np.float32))
    D,Z=_buf[w,h]; cam=cam.ukuran(w,h); D[:]=ud.fog[:3]; Z[:]=1e9; s=bangun(); L=[]
    for g,O,U,V,tag,k in s.Q:
        if tag in sembunyi or (saring and not saring(tag,O)): continue
        c=O+U/2+V/2; z=cam.R[2]@(c-cam.C); L.append(((0 if tag in('gua','jauh','dinding','lantai','langit2','dekat','tebing','tebing_dekat') else 1),-z,g,O,U,V,k))
    L.sort(key=lambda q:(q[0],q[1])); depan=[]
    for a,z,g,O,U,V,k in L: quad(D,Z,cam,g,O,U,V,ud,**k)
    bayangan(D,Z,cam,ud,bayang)
    for f in siluet: f(D,Z,cam,ud)
    for x,y,z,sk,k in SINAR:
        if k*sinar_k>.01: g=sinar(); quad(D,Z,cam,g,(x-sk/2,y,z),(sk,0,0),(0,sk,0),ud,op=k*sinar_k,tulis=False)
    api=urutan('FireBurning',1.15)
    X=[((q[0],q[1],q[2]),lambda D,Z,cam,ud,q=q,i=i: papan(D,Z,cam,ud,api[int(t*18+i*7)%len(api)],q[:3],.62*min(1,.3+.7*getattr(ud,'obor',1.)),1.,0,1,True)) for i,q in enumerate(s.api) if not(len(q)>3 and q[3] in sembunyi) and getattr(ud,'obor',1.)>.12]+list(lain)
    for P,f in sorted(X,key=lambda q:-(cam.R[2]@(np.array(q[0],float)-cam.C))): f(D,Z,cam,ud)
    return D,Z
if __name__=='__main__':
    import sys,time
    T=dict(samping=Kam.lihat((-620,-34,-190),(-600,-60,40),0,1180),depan=Kam.lihat((-300,-26,-60),(-620,-62,30),0,1200),tebing=Kam.lihat((250,30,-60),(-60,-60,10),0,1000),jurang=Kam.lihat((150,-60,-330),(180,-30,100),0,1050),seberang=Kam.lihat((300,-30,-150),(420,-30,60),0,1100),rendah=Kam.lihat((-800,-7,-62),(-812,-14,60),0,1000))
    for n in(sys.argv[1:] or T):
        a=time.time(); c=T[n]; hid=('dekat',) if n in('samping','rendah','jurang','seberang') else ('depan','depan_atap'); D,Z=bingkai(c,udara(1.,sembunyi=hid),t=1.,sembunyi=hid); D=akhir(D.copy(),3); print(n,round(time.time()-a,1)); Image.fromarray(D.clip(0,255).astype('uint8')).save(f'_cache/cek/set_{n}.png')
