"""The body of somebody as After Effects layers (parts, parents, joints, keyframes). Everything inside one comp, 16 picture px = 1 game px under the layer AKAR"""
import math,json,numpy as np
import kunci
from kunci import tahan,sambung,R
SEG=None                                                                                       # (frames, [(from, to), ...]): one person over many shots; keys never run across a cut
def halus(Y,tol,f0=0,n=3):
    if SEG is None or len(Y)!=SEG[0]: return kunci.halus(Y,tol,f0,n)
    return sambung([(a,b,kunci.halus(Y[a:b],tol,a,n)) for a,b in SEG[1]])
def pupil(q,f0):
    """pupils jump: hold keys, unless they follow something in that shot"""
    o=lambda a,b,f: (lambda c: [tahan([R(v,1) for v in c[:,j]],f) for j in(0,1)] if len(set(map(tuple,np.round(c,1))))<=8 else [kunci.halus(c[:,j],.3,f) for j in(0,1)])(q[a:b])
    if SEG is None or len(q)!=SEG[0]: return o(0,len(q),f0)
    W=[(a,b,o(a,b,a)) for a,b in SEG[1]]; return [sambung([(a,b,v[j]) for a,b,v in W]) for j in(0,1)]
SIDE={'L':'kiri','R':'kanan'}; SH={'L':(9,18),'R':(24,18)}; EL={'L':(9,22.5),'R':(24,22.5)}; HIP={'L':(11,21),'R':(22,21)}; ANK={'L':(11,28.5),'R':(22,28.5)}; NECK=(16,15.5); WAIST=(16,25); GT=(23.2,22.6); MATA=((12.,18.,14.8),(20.,27.,23.6)); PUPIL={'kecil':(1.25,-.9,-.4),'besar':(3,-.5,-.5)}
X0,Y0,LB=-14.,-18.,60.                                                                       # the comp shows this square of the card (game px)
D2=180/math.pi; TR=.12                                                                       # how exact: degrees
def putar(a): return np.unwrap(np.asarray(a,float))*D2
def rig(nm,P,n0,INFO,Rz,judul,f0=0,mode='penuh',air=()):
    """P: one pose per frame. mode 'genggam': only the forearm that closes round her hand"""
    n=len(P); g=lambda k: np.array([p[k] for p in P],float); L=[]; S=16.; U=lambda q,o: [R((q[0]-o[0])*S),R((q[1]-o[1])*S)]; O={}
    def lay(nama,src,piv,par,rot=None,geser=None,skala=None,**k):
        """a part that turns round piv (card px); par: the layer it hangs on; O = where the top left corner of every layer lies"""
        i=INFO[src]; o=(i['x'],i['y']); O[nama]=o; po=O[par]; q=np.zeros((n,2))+np.array(piv,float) if geser is None else np.array(piv,float)+geser; q=(q-np.array(po))*S; d=dict(t='f',n=nama,src=src,par=par,a=U(piv,o),p=[halus(q[:,0],.35,f0),halus(q[:,1],.35,f0)],**k)
        if rot is not None: d['r']=halus(rot,TR,f0)
        if skala is not None: d['s']=halus(skala*100,.4,f0)
        L.append(d); return d
    def nol(nama,piv,par,rot=None,geser=None,**k):
        O[nama]=piv; q=np.zeros((n,2))+np.array(piv,float)+(0 if geser is None else geser); q=(q-np.array(O[par]))*S if par else q; d=dict(t='null',n=nama,par=par,a=[0,0],p=[halus(q[:,0],.35,f0),halus(q[:,1],.35,f0)],shy=1,**k)
        if rot is not None: d['r']=halus(rot,TR,f0)
        L.append(d); return d
    kol=lambda x,y: np.stack([np.broadcast_to(x,(n,)),np.broadcast_to(y,(n,))],1).astype(float)
    sq=g('sq'); O['AKAR']=(16.,32.); L.append(dict(t='null',n='AKAR',a=[0,0],p=[R((16-X0)*Rz),R((32-Y0)*Rz)],s=halus(np.stack([(1+.8*sq),(1-sq)],1)*Rz/S*100,[.15*Rz/16]*2,f0),ket='seluruh badan: skala dan jongkok'))
    nol('PINGGUL',WAIST,'AKAR',geser=kol(0,g('pinggul')))
    far=halus(np.log2(np.maximum(.05,g('far'))),.015,f0); gen=mode=='genggam'; tampak={} if not gen else {'mati':1}
    badan_=dict(nama='badan',src=f'{nm} badan',piv=WAIST,par='PINGGUL',rot=putar(g('badan')))
    lay(**badan_,**tampak); bd=L.pop()                                                                # placed later in the pile, but its corner is needed now
    kep=dict(n='kepala'); lay('kepala',f'{nm} kepala',NECK,'badan',rot=putar(g('kepala')),geser=kol(g('kx'),g('ky'))); kp=L.pop()
    def lengan(sd,**k):
        q=SIDE[sd]; ad=nm=='Raey' and sd=='R' and any(p['darah'] for p in P); sh=dict(redup=far) if sd=='R' else {}; o=[]
        for bg in('atas','bawah'):
            src=f'{nm} tangan-{q}-{bg}'+(' darah' if ad else ''); e=dict(tm=tahan([p['darah'] for p in P],f0)) if ad else {}
            if bg=='atas': lay(f'tangan {q} atas',src,SH[sd],'badan',rot=putar(g('atas'+sd)),geser=kol(0,g('bahu')),skala=np.stack([np.ones(n),g('atasS'+sd)],1),**sh,**e,**({'mati':1} if gen else {}))
            else: lay(f'tangan {q} bawah',src,(SH[sd][0],0),f'tangan {q} atas',rot=putar(g('bawah'+sd)),geser=kol(0,18+g('sikuY'+sd)),skala=np.stack([np.ones(n),g('bawahS'+sd)],1),**sh,**e); L[-1]['a']=U(EL[sd],(INFO[src]['x'],INFO[src]['y']))
    if gen:
        L.append(bd); lengan('R'); L[-1]['redup']=-.074; return comp(judul,L,Rz,n)
    if nm=='Raey':                                                                                     # the scarf hangs behind him: ten joints
        lay('syal',f'{nm} aksesoris',(16,17),'badan',geser=kol(0,g('syalY'))); sy=L.pop()
        for q,(ax,ay) in enumerate(((9.5,17.6),(11.,17.2))):
            pr='badan'; wd=INFO[f'Raey syal {q+1}-1']; Ls=(wd['h']/S-.8); gg=g(f'syalP{q}')
            for i in range(5):
                nm_=f'syal {q+1} sendi {i+1}'; r=putar(g(f'syal{q}{i}'))
                if i==0: nol(nm_,(ax,ay),pr,rot=r)
                else: L.append(dict(t='null',n=nm_,par=pr,a=[0,0],p=[0,halus(Ls*gg*S,.35,f0)],r=halus(r,TR,f0),shy=1)); O[nm_]=(0,0)
                L.append(dict(t='f',n=f'syal {q+1} kain {i+1}',src=f'Raey syal {q+1}-{i+1}',par=nm_,a=[R(-wd['x']*S),0],p=[0,0],s=halus(np.stack([np.ones(n),gg],1)*100,.4,f0))); pr=nm_
    lengan('R')
    for sd in 'RL':
        q=SIDE[sd]; sh=dict(redup=far) if sd=='R' else {}; lay(f'kaki {q}',f'{nm} kaki-{q}',HIP[sd],'PINGGUL',rot=putar(g('kaki'+sd)),geser=kol(0,g('angkat'+sd)),**sh); lay(f'sepatu {q}',f'{nm} sepatu-{q}',ANK[sd],f'kaki {q}',rot=putar(g('sepatu'+sd)),**sh)
    L.append(bd); muka=lambda nama,src,**k: lay(nama,src,(16,8),'kepala',**k)
    muka('mata',f'{nm} mata'); k=g('pupil'); w=np.minimum(1,abs(k)); T=np.array([PUPIL['kecil'] if x<0 else PUPIL['besar'] for x in k]); lx,ly=g('look'),g('looky')
    for i in(1,2):
        a=INFO[f'{nm} pupil{i}']; d=2+(T[:,0]-2)*w; c=(a['x']+1,a['y']+1); lay(f'pupil {i}',f'{nm} pupil{i}',c,'kepala'); e=L[-1]; q=(np.stack([c[0]+lx+T[:,1]*w,c[1]+ly+T[:,2]*w],1)-np.array(O['kepala']))*S
        e['p']=pupil(q,f0); e['s']=halus(np.stack([d,d],1)/2*100,1.,f0)
    kul=[R(v,4) for v in INFO[nm+' kulit']['warna']]
    for sd,(x0,x1,xm),(e0,e1),s in(('L',MATA[0],(9.5,19.),-1),('R',MATA[1],(19.,27.),1)):               # the lids: skin between the eyes and the head
        k_,pu=g('kelopak'+sd),g('putar'+sd)*s; y=3+5.05*k_+abs(np.tan(pu))*3.6*k_**5; o=O['kepala']; ada=[int(v>.004) if p['kelopak_gbr'] is None else 0 for v,p in zip(k_,P)]
        L.append(dict(t='solid',n='kelopak '+SIDE[sd],col=kul,w=int((e1-e0)*S),h=int(9*S),par='kepala',a=[R((xm-e0)*S),int(9*S)],p=[R((xm-o[0])*S),halus((y-o[1])*S,.35,f0)],r=halus(pu*D2,.15,f0),ex=dict(s=f'[100,Math.max(0,transform.position[1]/{int(S)}+{R(o[1]+.6)})/9*100]')))
    if any(p['kelopak_gbr'] for p in P): muka('kedip khusus',f'{nm} kedip khusus',tm=tahan([nomor(INFO,f'{nm} kedip khusus',p['kelopak_gbr']) for p in P],f0))
    L.append(kp)
    if nm=='Mia':
        for sd,(x0,x1,xm),s in(('L',MATA[0],-1),('R',MATA[1],1)):                                        # her lashes ride on the outer end of the lid
            k_,pu=g('kelopak'+sd),g('putar'+sd)*s; y=np.where(g('bulu')>0,3+5.05*k_+abs(np.tan(pu))*3.6*k_**5+np.tan(pu)*((x0-.2 if s<0 else x1+.2)-xm),np.array([(p['bulu2'] or 6)*.5 for p in P])); lay('bulu mata '+SIDE[sd],f'Mia bulu mata {SIDE[sd]}',(0,0),'kepala'); e=L[-1]; o=O['kepala']; e['a']=[64,64]; e['s']=[50,50]; e['p']=[R(((x0-.2 if s<0 else x1+.2)-o[0])*S),halus((y-o[1])*S,.35,f0)]
    for nama,jn in(('alis','alis'),('pipi','pipi'),('mulut','mulut')):
        if any(p[jn] for p in P): muka(nama,f'{nm} {jn}',tm=tahan([nomor(INFO,f'{nm} {jn}',p[jn]) for p in P],f0),**(dict(geser=kol(0,g('alisY'))) if jn=='alis' else {}),ket=' / '.join(f'{i} {v}' for i,v in enumerate(INFO[f'{nm} {jn}']['isi'])))
    if nm=='Raey': L.append(sy)
    else: lay('aksesoris',f'{nm} aksesoris',(16,17),'badan')
    ram=g('rambut')
    for nama,src,py in(('rambut','rambut',3.),('topi','topi',0.)):
        lay(nama,f'{nm} {src}',(16,8),'kepala',geser=kol(0,g('flop'))); L[-1]['warp']=lengkung(INFO[f'{nm} {src}'],py); 
        if nama=='rambut': L[-1]['ayun']=halus(ram,.006,f0,4)
    if nm=='Raey':
        if any(p['luka'] for p in P): muka('luka di muka','Raey luka',op=tahan([100*int(p['luka']) for p in P],f0))
    elif any(p['noda'] for p in P): muka('darah di pipi','Mia darah di pipi',tm=tahan([p['noda'] for p in P],f0))
    for m,A in enumerate(air):                                                                          # tears: a wet line that draws itself, and the drop
        o=O['kepala']; Q=(A['jalur']-np.array(o))*S; L.append(dict(t='garis',n=f'air mata {m+1} jejak',par='kepala',a=[0,0],p=[0,0],titik=[[R(a,1),R(b,1)] for a,b in Q[::2]],tebal=R(.5*A['besar']*S,1),col=[.80,.92,1],ujung=halus(A['f']*100,.4,A['f0']),op=halus(A['fd']*15,.5,A['f0']),**{'in':A['f0'],'out':A['f1']}))
        q=(A['pos']-np.array(o))*S; e=[i for i,v in enumerate(A['ada']) if v]
        if e: e1=e[-1]+1; L.append(dict(t='f',n=f'air mata {m+1} tetes',src='air mata',par='kepala',a=[128,150],p=[halus(q[:e1,0],.3,A['f0']),halus(q[:e1,1],.3,A['f0'])],r=halus(np.unwrap(A['arah'][:e1])*D2-90,.6,A['f0']),s=halus(np.stack([A['r'][:e1]]*2,1)*S/40*100,.4,A['f0']),**{'in':A['f0'],'out':A['f0']+e1}))
    lengan('L')
    if nm=='Mia' and any(p['lenteraAda'] for p in P): lay('lentera','Mia lentera',GT,'badan',rot=putar(g('lentera'))); O_=INFO['Mia lentera']; L[-1]['a']=[R(-O_['x']*S),R(-O_['y']*S)]; L[-1].update(op=tahan([100*int(p['lenteraAda']) for p in P],f0))
    return comp(judul,L,Rz,n)
def nomor(INFO,k,v):
    if not v: return 0
    K=INFO[k]['kunci']; v=json.dumps(v) if not isinstance(v,str) else v; return K.index(v)
def comp(n,L,Rz,fr): return dict(n=n,w=int(LB*Rz),h=int(LB*Rz),f=fr,fold='KARAKTER',L=L)
def lengkung(i,py):
    """the film bends hair sideways by k*|y-py|^1.5/8: the same bend as the side of a Bezier Warp"""
    h=i['h']/16; t=np.linspace(0,1,60); y=i['y']+t*h; s=np.abs(y-py)**1.5/8*16; B=np.stack([(1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3],1); return [R(v,3) for v in np.linalg.lstsq(B,s,rcond=None)[0]]
