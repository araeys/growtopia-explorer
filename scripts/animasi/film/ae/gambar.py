"""every picture the After Effects project uses, as PNG with sharp pixels -> ../ae/(Footage)/..."""
import os,sys; [os.environ.setdefault(k,'1') for k in('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS')]
AKAR=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(AKAR); sys.path.insert(0,AKAR)
import glob,pickle,json,shutil,numpy as np,cv2
import adegan as F,tokoh,rupa,rig2,efek,bayang,tangis,blok as B,assets as A_
from set_gua import bangun,sinar; from tokoh import D_
OUT=AKAR+'/../ae/(Footage)'; INFO={}                                             # INFO[name] = dict(path, w, h (px), n (frames), ppu (px per unit), ...)
def tulis(p,a):
    """a: RGBA float, straight alpha. Colour runs on under the edge, so scaling never shows a dark fringe"""
    a=np.clip(a,0,255); f=OUT+'/'+p; os.makedirs(os.path.dirname(f),exist_ok=True); m=(a[...,3]>0).astype(np.uint8); rgb=a[...,:3].astype(np.uint8)
    if 0<m.mean()<1:
        for _ in range(3):
            q=cv2.dilate(m,np.ones((3,3),np.uint8)); w=cv2.blur(m.astype(np.float32),(3,3))+1e-6; b=cv2.blur((rgb*m[...,None]).astype(np.float32),(3,3))/w[...,None]; n=(q>0)&(m==0); rgb[n]=b[n].clip(0,255); m=q
    cv2.imwrite(f,np.dstack([rgb[...,::-1],a[...,3].astype(np.uint8)]),[cv2.IMWRITE_PNG_COMPRESSION,4])
def lurus(a): a=a.astype(np.float32).copy(); a[...,:3]/=np.maximum(a[...,3:]/255,1/255); return a
def besar(a,k): return a.repeat(k,0).repeat(k,1)
def reg(n,p,a,ppu,frames=1,**k): INFO[n]=dict(p=p,w=int(a.shape[1]),h=int(a.shape[0]),n=frames,ppu=ppu,**k)
def deret(n,fold,L,ppu,**k):
    """a numbered sequence; frame i is the picture for value i"""
    for i,a in enumerate(L): tulis(f'{fold}/{n}/{n}_{i:03d}.png',a)
    if len(L)==1: tulis(f'{fold}/{n}/{n}_001.png',L[0]); L=[*L,L[0]]
    reg(n,f'{fold}/{n}/{n}_000.png',L[0],ppu,len(L),**k)
def satu(n,fold,a,ppu,**k): tulis(f'{fold}/{n}.png',a); reg(n,f'{fold}/{n}.png',a,ppu,**k)
# ---- people: 16 px for every game pixel, every part on its own
CX,CY,CW,CH=6.,-4.,28.,24.                                                      # the face board: everything that changes on a face lies on the same board (head px)
def papan_muka(img,M):
    """img: rig part (premultiplied) with matrix M (img px -> head px)"""
    s=16; k=np.diag([s,s,1.])@rig2.T_(-CX,-CY)@M; w,h=int(CW*s),int(CH*s); l=cv2.warpAffine(img,(np.diag([2,2,1.])@k)[:2],(w*2,h*2),flags=cv2.INTER_NEAREST if abs(M[0,1])<1e-9 and False else cv2.INTER_LINEAR); return lurus(cv2.resize(l,(w,h),interpolation=cv2.INTER_AREA))
def bagian(D,k): a,s,x,y=D[k]; return a,rig2.T_(x,y)@np.diag([1/s,1/s,1.])
def tokoh_png(nm,P):
    D=D_(nm); f='karakter/'+nm; urut={}
    for k in('tangan-kiri-atas','tangan-kiri-bawah','tangan-kanan-atas','tangan-kanan-bawah','kaki-kiri','kaki-kanan','sepatu-kiri','sepatu-kanan','badan','kepala','mata','pupil1','pupil2','aksesoris','topi'):
        a,s,x,y=D[k]; q=16//int(s); satu(f'{nm} {k}',f,lurus(besar(a,q) if q>1 else a),16.,x=float(x),y=float(y))
    a,s,x,y=D['rambut']; m=int(8*s); a=np.pad(a,((0,0),(m,m),(0,0))); satu(f'{nm} rambut',f,lurus(besar(a,2)),16.,x=float(x)-8,y=float(y))
    if nm=='Raey':
        for q,(a,n,w) in enumerate(D['ekor']):
            L=n/5
            for i in range(5): r=a[int(i*L*8):int(min(n,(i+1)*L+.8)*8)]; satu(f'Raey syal {q+1}-{i+1}',f,lurus(besar(r,2)),16.,x=-w/2,y=0.)
    else: a,s,x,y=rupa.LENTERA; satu('Mia lentera',f,lurus(besar(a,2)),16.,x=float(x),y=float(y))
    for jenis in('mulut','alis','pipi','kelopak_gbr'):
        S=sorted({(p[jenis] if jenis!='mulut' else p[jenis]) for p in P if p.get(jenis)},key=str)
        if not S: continue
        L=[]
        for v in S:
            im=v[0] if jenis=='mulut' else v; a,M=bagian(D,im)
            if jenis=='mulut': m=np.eye(3); m[0,0],m[0,2],m[1,1],m[1,2]=v[1]; M=m@M
            L.append(papan_muka(a,M))
        deret(f'{nm} '+{'mulut':'mulut','alis':'alis','pipi':'pipi','kelopak_gbr':'kedip khusus'}[jenis],f,[np.zeros_like(L[0])]+L,16.,x=CX,y=CY,isi=['kosong']+[str(v[0] if jenis=='mulut' else v).split(':')[1] for v in S],kunci=[None]+[json.dumps(v) if not isinstance(v,str) else v for v in S])
    ad=sorted({p['darah'] for p in P if p['darah']})
    if ad and nm=='Raey':
        for sd,n in(('atas',0),('bawah',1)): L=[D['tangan-kanan-'+sd]]+[rupa.lengan_luka(nm,q,False)[n] for q in range(1,13)]; deret(f'Raey tangan-kanan-{sd} darah',f,[lurus(besar(a[0],2)) for a in L],16.,x=float(L[0][2]),y=float(L[0][3]))
    if nm=='Raey': a,s,x,y=rupa.tempelan('Raey',None,True,0); satu('Raey luka',f,lurus(besar(a,2)),16.,x=float(x),y=float(y))
    else:
        deret('Mia darah di pipi',f,[np.zeros((544,672,4),np.float32)]+[lurus(besar(rupa.tempelan('Mia',None,False,q)[0],2)) for q in(1,2,3)],16.,x=-4.,y=-10.)
        c=np.float32(rupa.warna(rupa.GARIS['Mia']))
        for sd,ab in((-1,'kiri'),(1,'kanan')):                                       # lashes at the outer corner; (2,2) of the picture = the corner of the lid
            a=np.zeros((4*32,4*32,4),np.float32)
            for dx,dy,w in((0.,-1.1,.8),(.75,-1.55,.55)): u=2+sd*dx; y1=-.1 if dx==0 else dy+.55; cv2.rectangle(a,(int((u-w/2)*32),int((2+dy)*32)),(int((u+w/2)*32)-1,int((2+y1)*32)-1),c.tolist(),-1)
            satu(f'Mia bulu mata {ab}',f,a,32.,x=-2.,y=-2.)
    q=D['kelopak'][0]; INFO[nm+' kulit']=dict(warna=[float(v)/255 for v in q[q.shape[0]//2,q.shape[1]//2,:3]])
# ---- the set, particles
def pisah(t,h,w):
    """texture -> (own colour RGBA, own light RGBA or None)"""
    t=t.reshape(h,w,7); al=t[...,3:4]; c=t[...,:3]/np.maximum(al,1e-3); e=t[...,4:]/np.maximum(al,1e-3); return np.dstack([c,al*255]),(np.dstack([e,al*255]) if e.max()>3 else None)
def cahaya(e):
    """light on black -> light with its brightness as alpha, for Add"""
    c=np.clip(e[...,:3]*(e[...,3:]/255),0,255); m=c.max(-1,keepdims=True); a=np.clip(m,0,255); return np.dstack([np.clip(c/np.maximum(m,1)*255,0,255),a])
def main():
    S=[n for n,_,_ in F.CUT]; O={s:pickle.load(open(f'_cache/ae/{s}.pkl','rb')) for s in S}; P={'Raey':[],'Mia':[]}; T=set(); PU=set()
    for o in O.values():
        for f in o['fr']:
            for j,k,d in f:
                if j in('orang','lengan'): P[d['nm']].append(d['p'])
                if 'g' in d: (PU.add(d['g'][1]) if d['g'][0]=='puing' else T.add(d['g'][0]))
    for nm in P: tokoh_png(nm,P[nm])
    H=pickle.load(open('_cache/ae/terlihat.pkl','rb')); Q=bangun().Q; pakai=sorted(set().union(*[{k for k,v in h.items() if v>.0002} for h in H.values()])|{i for i,q in enumerate(Q) if q[4] in('jembatan2','balok')}); NM={}; ST={}
    for i in pakai:
        g,tag=Q[i][0],Q[i][4]
        if id(g) in NM: ST[i]=NM[id(g)]; continue
        a,e=pisah(g.tex[:g.h*g.w],g.h,g.w); k=max(1,min(4,4096//max(g.w,g.h))); n=f'set {tag or "hiasan"} {i:03d}'; satu(n,'set',besar(a,k),float(k))
        if e is not None and (cahaya(e)[...,3]>40).mean()>.0004: satu(n+' nyala','set',besar(cahaya(e),k),float(k))
        NM[id(g)]=n; ST[i]=n
    INFO['_set']={str(i):n for i,n in ST.items()}
    for n in sorted(T):
        L=[np.load(p) for p in sorted(glob.glob(f'_cache/ae/tex/{n}@*.npy'))]
        if not L: print('hilang',n); continue
        k=max(1,min(8,512//max(L[0].shape[:2]))); q=[pisah(a,*a.shape[:2]) for a in L]; em=np.mean([e[...,:3][e[...,3]>9].mean() if e is not None and (e[...,3]>9).any() else 0 for _,e in q]); al=np.mean([a[...,:3][a[...,3]>9].mean() if (a[...,3]>9).any() else 0 for a,_ in q]); ny=em>al*.8
        if n.startswith('DarkAsap') or n=='lentera': q=[(np.dstack([a[...,:3]+(e[...,:3] if e is not None else 0),a[...,3]]),None) for a,e in q]; ny=False
        L2=[besar(np.dstack([e[...,:3],a[...,3]]) if ny and e is not None else a,k) for a,e in q]; h,w=max(a.shape[0] for a in L2),max(a.shape[1] for a in L2); L2=[np.pad(a,(((h-a.shape[0])//2,h-a.shape[0]-(h-a.shape[0])//2),((w-a.shape[1])//2,w-a.shape[1]-(w-a.shape[1])//2),(0,0))) for a in L2]
        (deret if len(L2)>1 else (lambda n,f,L,p,**k: satu(n,f,L[0],p,**k)))(n,'partikel',L2,float(k),nyala=bool(ny),awal=min(int(p[-7:-4]) for p in glob.glob(f'_cache/ae/tex/{n}@*.npy')))
    for b in sorted({p[0] for p in PU}):                                                # a small box of broken pieces, used for all debris
        t=B.ubin(b,255 if b not in(F.KOLOM,F.JEM) else 66 if b==F.KOLOM else 24)
        for i in range(4):
            r=np.random.default_rng(b*7+i); w,h=((14,11),(10,13),(16,14),(8,8))[i]; x,y=int(r.integers(0,33-w)),int(r.integers(0,33-h)); a=t[y:y+h,x:x+w].astype(np.float32).copy(); a[...,:3]=np.clip(a[...,:3]*1.15,0,255); yy,xx=np.mgrid[:h,:w]; m=np.ones((h,w),bool)
            for cx,cy in((0,0),(w,0),(0,h),(w,h)): q=r.uniform(.12,.40)*(w+h)/2; m&=abs(xx+.5-cx)+abs(yy+.5-cy)>q
            a[~m,3]=0; satu(f'puing {b} {i+1}','partikel/puing',besar(a,8),8.)
    api=[pisah(g.tex[:g.h*g.w],g.h,g.w) for g in F.urutan('FireBurning',1.15)]; deret('api obor','partikel',[besar(np.dstack([e[...,:3],a[...,3]]),8) for a,e in api],8.,nyala=True)
    g=sinar(); e=g.tex[:g.h*g.w].reshape(g.h,g.w,7)[...,4:]; m=e.max(-1,keepdims=True); satu('sinar atas','cahaya',np.dstack([e/np.maximum(m,1)*255,m]),1.)
    y,x=np.mgrid[-128:128,-128:128]+.5; d=np.sqrt(x*x+y*y)/128*3; q=d*d; k=np.exp(-q)*np.clip(1-q/9,0,1)**2*.55+.45*np.clip(1-q/9,0,1)**2/(1+q*7); satu('cahaya bulat','cahaya',np.dstack([np.full((256,256,3),255.),k/k.max()*255]),1.)
    d=np.sqrt(x*x+y*y)/128; a=np.clip(1.25*(1-d),0,1); satu('bayangan kaki','cahaya',np.dstack([np.zeros((256,256,3)),a*255]),1.)
    c=[efek._mon(i) for i in range(1,34)]; deret('monster','makhluk',[np.dstack([a*(1-e[...,None]*.85),al*255]) for a,al,e in c],4.); deret('monster nyala','makhluk',[cahaya(np.dstack([a*e[...,None]*1.25,al*255])) for a,al,e in c],4.)
    bd,mt=[],[]
    for i in range(1,12): g=bayang._hantu(i,10); a,e=pisah(g.tex[:g.h*g.w],g.h,g.w); bd.append(besar(a,8)); mt.append(besar(cahaya(e),8))
    deret('hantu','makhluk',bd,8.); deret('hantu mata','makhluk',mt,8.)
    for n,bg in(('air mata',(196,150,128)),('air jatuh',(70,84,104))):                      # a drop as the film draws it, on skin and in the dark
        D=np.zeros((256,256,3),np.float32)+np.float32(bg); D0=D.copy(); tangis._tetes(D,np.full((256,256),1e9,np.float32),128.,150.,1.,40.,np.array((0.,1.))); M1=np.zeros((256,256,3),np.float32); M2=M1+255; Zz=np.full((256,256),1e9,np.float32); X,Y=np.meshgrid(np.arange(256)+.5-128,np.arange(256)+.5-150); r=40.; u=Y; v=X; tl=2.1*r; kk=np.clip(-u/tl,0,1); w=np.where(u>0,np.sqrt(np.maximum(0,r*r-u*u)),r*(1-kk)**1.25*(1+.55*kk)); e=np.where(u>0,r-np.hypot(u,v),(w-np.abs(v))*.94); al=np.clip(e+.5,0,1); satu(n,'partikel',np.dstack([D,al*255]),40.)
    json.dump(INFO,open('_cache/ae/info.json','w',encoding='utf8'),indent=0); print(len(INFO),'gambar/deret')
if __name__=='__main__': main()
