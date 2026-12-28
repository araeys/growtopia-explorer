"""recorded film -> description of After Effects comps (layers, keyframes, lamps, camera) that bangun.jsx builds.
python -X utf8 ae/susun.py [shots...]  -> _cache/ae/data/<shot>.json, set.json"""
import os,sys; [os.environ.setdefault(k,'1') for k in('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS')]
AKAR=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(AKAR); sys.path[:0]=[AKAR,AKAR+'/ae']; os.makedirs('_cache/ae/data',exist_ok=True)
import math,json,pickle,numpy as np
from math import sin,cos,pi,atan2
from kunci import halus,tahan,R
from rangka import rig,D2,X0,Y0
INFO=json.load(open('_cache/ae/info.json',encoding='utf8')); V=lambda *a: np.array(a,float)
class Lensa:
    """camera with yaw, pitch, roll as in ruang.Kam"""
    def __init__(o,c):
        o.C=V(*c[:3]); y,p,r=c[3]+c[7],c[4]+c[8],c[5]+c[9]; o.F=c[6]*c[10]; f=V(sin(y)*cos(p),-sin(p),cos(y)*cos(p)); q=V(cos(y),0,-sin(y)); d=np.cross(f,q); k,s=cos(r),sin(r); o.R=np.stack([k*q-s*d,s*q+k*d,f])
    def p(o,P): q=(np.asarray(P)-o.C)@o.R.T; z=np.maximum(q[...,2],1e-3); return np.stack([960+o.F*q[...,0]/z,540+o.F*q[...,1]/z,q[...,2]],-1)
# ---- the set: which picture belongs to which group
def set_data():
    from set_gua import bangun
    s=bangun(); G={}
    for i,(g,O,U,V_,tag,k) in enumerate(s.Q):
        if str(i) not in INFO['_set']: continue
        z=O[2]
        if tag=='gua': n='SET gua 1 paling belakang' if z>=500 else 'SET gua 2' if z>=375 else 'SET gua 3' if z>=225 else 'SET gua 4 rantai'
        elif tag=='seberang': n='SET seberang dinding' if i==304 else 'SET seberang'
        elif tag=='': n=('SET hiasan relung' if z>=99 else 'SET hiasan koridor') if O[0]<100 else 'SET hiasan seberang'
        else: n='SET '+{'langit2':'langit-langit','depan_atap':'atap depan','jembatan2':'jembatan patah','tebing_dekat':'tebing dekat','dekat':'dinding dekat'}.get(tag,tag)
        G.setdefault(n,[]).append(i)
    return s,G
def putaran(U,V_):
    """directions of a picture in space -> X, Y, Z rotation in degrees"""
    u=U/np.linalg.norm(U); v=V_-u*(V_@u); v/=np.linalg.norm(v); w=np.cross(u,v); M=np.stack([u,v,w],1); y=math.asin(max(-1,min(1,M[0,2])))
    if abs(M[0,2])>.9999: x,z=0.,atan2(M[1,0],M[1,1])
    else: x,z=atan2(-M[1,2],M[2,2]),atan2(-M[0,1],M[0,0])
    return x*D2,y*D2,z*D2
def set_json():
    s,G=set_data(); C=[]
    for n,Q in G.items():
        L=[]
        for i in Q:
            g,O,U,V_,tag,k=s.Q[i]; src=INFO['_set'][str(i)]; a=INFO[src]; c=O+U/2+V_/2; x,y,z=putaran(U,V_); b=dict(t='f',src=src,d3=1,a=[a['w']/2,a['h']/2,0],p=[R(v) for v in c],s=[R(np.linalg.norm(U)/a['w']*100,4),R(np.linalg.norm(V_)/a['h']*100,4),100],rx=R(x),ry=R(y),r=R(z))
            L.append(dict(b,n=src.replace('set ',''),mat='set'))
            if src+' nyala' in INFO: L.append(dict(b,n=src.replace('set ','')+' nyala',src=src+' nyala',mat='nyala',mode='add',op=70))
        C.append(dict(n=n,w=1920,h=1080,f=6000,fold='SET',L=L))
    from susun2 import partikel; C+=partikel()
    json.dump(C,open('_cache/ae/data/set.json','w',encoding='utf8')); return {c['n']:len(c['L']) for c in C}
JAUH=['SET gua 1 paling belakang','SET gua 2','SET gua 3','SET gua 4 rantai','SET jauh','SET hiasan relung','SET dinding','SET seberang dinding','SET seberang','SET hiasan seberang']; JAUH_B=JAUH[:8]               # flattened: these get their own fog and blur
# ---- light as After Effects does it (measured): Lambert, smooth falloff to .66 of the film's reach
JK,KL,DT=.62,.85,.50                                                          # reach, strength of every lamp; how much of the lamps the people take (the rest is even light)
def ae_lampu(L,P,N):
    """sum of lamps on points P with normals N (towards the lens): L = [(pos, rgb, reach)]"""
    o=np.zeros((len(P),3))
    for p,c,Rr in L:
        d=V(*p)-P; r=np.linalg.norm(d,axis=1)+1e-6; x=np.clip(r/(Rr*JK),0,1); k=1-x*x*(3-2*x); o+=np.maximum(0,(d*N).sum(1)/r)[:,None]*k[:,None]*np.array(c)[None]*KL
    return o
def film_lampu(L,P,N):
    o=np.zeros((len(P),3))
    for p,c,Rr in L:
        d=V(*p)-P; d2=(d*d).sum(1); r=np.sqrt(d2)+1e-3; q=np.clip(1-d2/Rr**2,0,1); o+=(q*q*(.3+.7*np.abs((d*N).sum(1))/r)/(1+d2/(Rr*Rr*.09)))[:,None]*np.array(c)[None]
    return o
nz=lambda s,t,f: sin(t*f*6.283+s*1.7)*.6+sin(t*f*2.37*6.283+s*3.1)*.4
_S=None
def shot(nama):
    global _S
    o=pickle.load(open(f'_cache/ae/{nama}.pkl','rb')); n0,n1=o['n0'],o['n1']; n=n1-n0; cam=np.array(o['cam']); LU=o['luar']; K=[Lensa(c) for c in cam]; C=[]; S=[]                                          # C: comps, S: layers of the shot from the bottom up
    if _S is None: _S=set_data()
    s,G=_S; hid=o['sembunyi']; vis=pickle.load(open('_cache/ae/terlihat.pkl','rb'))[nama]; pul=range(0,n,max(1,n//12))
    S.append(dict(t='solid',n='LATAR',f=n,w=1920,h=1080,col=[R(v/255,4) for v in np.array([u['kabut'] for u in LU],float).mean(0)]))
    # ---- which set groups are in the picture
    pakai=[]
    for g,Q in G.items():
        q=[i for i in Q if s.Q[i][4] not in hid and vis.get(i,0)>.0002]
        if q: pakai.append((g,q))
    ada_sil=any(j=='siluet' for f in o['fr'][::5] for j,k,d in f); JH=list(JAUH_B if ada_sil else JAUH)
    tt=[]                                                                                                 # does the far cliff hide a part of Shadow? then it has to stay in the same 3D space as he
    for f in range(0,n,10):
        for j,k,d in o['fr'][f]:
            if j!='hantu' or d['op']<.3: continue
            X=np.array([d['P']+(K[f].R[0]*x+K[f].R[1]*y)*d['s'] for x in(-14,-5,5,14) for y in(-14,-2,10,20,28,34)])-K[f].C; sc=K[f].p(X+K[f].C); X=X[(abs(sc[:,0]-960)<960)&(abs(sc[:,1]-540)<540)]; tutup=np.zeros(len(X),bool)
            for g,Q in pakai:
                if g!='SET seberang': continue
                for i in Q:
                    _,O,U,V_,tag,_k=s.Q[i]; M=np.linalg.pinv(np.stack([U,V_,np.cross(U,V_)/np.linalg.norm(np.cross(U,V_))],1)); a_=M@(O-K[f].C); r=X@M.T; q=a_[2]/np.where(abs(r[:,2])<1e-9,1e-9,r[:,2]); uv=r[:,:2]*q[:,None]-a_[:2]; tutup|=(q>0)&(q<.98)&(uv>0).all(1)&(uv<1).all(1)
            if len(X): tt.append(tutup.mean())
    if tt: print(nama,'Shadow ketutup tebing',np.round(tt,2).tolist())
    if tt and max(tt)>.12: JH=list(JAUH_B); print(nama,'Shadow di belakang tebing',np.round(tt,2).tolist())
    elif not ada_sil and cam[:,1].mean()>-1: JH=JH[:-2]+[JH[-1],JH[-2]]
    ada_belakang=lambda g: JH.index(g) if g in JH else 99
    # ---- lamps of the set that matter here
    P,N,W=[],[],[]
    for g,Q in pakai:
        for i in Q:
            _,O,U,V_,tag,k=s.Q[i]; nn=np.cross(U,V_); nn/=np.linalg.norm(nn); a,b=np.meshgrid(np.linspace(.04,.96,max(3,min(24,int(np.linalg.norm(U)/24)))),np.linspace(.06,.94,max(3,min(9,int(np.linalg.norm(V_)/24))))); q=O+a.reshape(-1,1)*U+b.reshape(-1,1)*V_
            for j in pul:
                sc=K[j].p(q); m=(sc[:,2]>4)&(abs(sc[:,0]-960)<960)&(abs(sc[:,1]-540)<540)
                if m.any(): P.append(q[m]); N.append(np.broadcast_to(nn,(m.sum(),3))); W.append(np.full(m.sum(),1/max(1,len(q)))*vis[i])
    P,N,W=(np.concatenate(P),np.concatenate(N),np.concatenate(W)) if P else (np.zeros((1,3)),np.array([[0,0,1.]]),np.ones(1))
    pilih=[]
    for i,l in enumerate(s.L):
        if l[6] in hid: continue
        a=film_lampu([(l[:3],l[3],l[4])],P,N).max(1)*W; pilih.append((a.sum(),i))
    pilih.sort(reverse=True); tot=sum(a for a,_ in pilih)+1e-9; LS=[]; ac=0.
    for a,i in pilih:
        if a<.012*tot or len(LS)>=9: break
        LS.append(i)
    red=np.array([u['redup'] for u in LU]); ob=np.array([u['obor'] for u in LU])
    lampu=[]
    for i in LS:
        x,y,z,c,Rr,f,tag=s.L[i]; m=max(c); lampu.append(dict(t='lampu',n=('OBOR ' if f else 'CAHAYA ')+str(i),p=[R(x),R(y),R(z)],col=[R(v/m,3) for v in c],i=halus(red*(ob if f else 1)*m*100*KL,1.,0,1),jk=R(Rr*JK,1),**(dict(exi=f'q=(time+{n0}/60)*1.9*6.283; value*(1+.1*(Math.sin(q+{i*1.7:.2f})*.6+Math.sin(q*2.37+{i*3.1:.2f})*.4))') if f else {})))
    m=max(len(l) for l in o['lampu']); siluet=ada_sil
    lam_f=[]; lam_i=[]
    for i in range(m):
        E=[(f,l[i]) for f,l in enumerate(o['lampu']) if len(l)>i]; p=np.array([e[0] for _,e in E]); c=np.array([e[1] for _,e in E]); mx=c.max(1); b=c.sum(0)/max(1e-9,c.sum(0).max()); f0,f1=E[0][0],E[-1][0]+1
        if mx.max()<.02: continue
        w='merah' if b[0]>1.6*max(b[1],b[2]) else 'hangat' if b[0]>1.25*b[2] else 'ungu' if b[2]>b[1]*1.5 and b[0]>b[1]*1.2 else 'biru' if b[2]>b[0]*1.2 else 'putih'
        lam_i.append(i); lam_f.append(dict(t='lampu',n=f'LAMPU {i+1} {w}',p=[halus(p[:,j],.25,f0) for j in range(3)],col=[R(v,3) for v in b],i=halus(mx*100*KL,max(2.,mx.max()*2),f0,1),jk=R(np.median([e[2] for _,e in E])*JK,1),**({'in':f0,'out':f1} if (f0,f1)!=(0,n) else {})))
    amb=np.array([u['amb'] for u in LU],float); ti=np.random.default_rng(1).permutation(len(P))[:1500]; ex=[]
    for f in range(0,n,6):
        o3=np.zeros(3)
        for p_,c_,Rr in [((*s.L[i][:3],),[v*red[f]*(ob[f] if s.L[i][5] else 1) for v in s.L[i][3]],s.L[i][4]) for i in LS]+[tuple(l) for l in o['lampu'][f]]: d2=((V(*p_)-P[ti])**2).sum(1); q_=np.clip(1-d2/Rr**2,0,1); o3+=((q_*q_/(1+d2/(Rr*Rr*.09)))*W[ti]).sum()/W[ti].sum()*np.array(c_)*.30
        ex.append(o3)
    amb=amb+np.stack([np.interp(np.arange(n),np.arange(0,n,6),np.array(ex)[:,i]) for i in range(3)],1)*.85; am=amb.max(1); rata=amb.mean(0)/amb.mean(0).max(); lam_f.append(dict(t='lampu',jenis='ambient',n='CAHAYA RUANG',col=[R(v,3) for v in rata],i=halus(am*118,.6,0,1)))
    semua=lambda f: [((*s.L[i][:3],),[v*red[f]*(ob[f] if s.L[i][5] else 1) for v in s.L[i][3]],s.L[i][4]) for i in LS]+[tuple(l) for l in o['lampu'][f]]
    # ---- fog and blur of the far groups
    kab=np.array([u['kabut'] for u in LU],float); bul=np.array([u['bulan'] for u in LU],float)
    for g,Q in sorted(pakai,key=lambda q: ada_belakang(q[0])):
        d=dict(t='c',n=g,src=g,d3=1,tutup=1,a=[0,0,0],p=[0,0,0])
        if g in JH:
            Zs,Gs,Ys=[],[],[]
            for f in range(n):
                q=np.concatenate([s.Q[i][1]+a*s.Q[i][2]+b*s.Q[i][3]+0. for i in Q for a in(.1,.3,.5,.7,.9) for b in(.1,.5,.9)]).reshape(-1,3); sc=K[f].p(q); w=((sc[:,2]>4)&(abs(sc[:,0]-960)<1300)&(abs(sc[:,1]-540)<900)).astype(float)+1e-6; r=q-K[f].C; gg=np.maximum(0,r[:,2]/np.linalg.norm(r,axis=1))**6; Zs.append((sc[:,2]*w).sum()/w.sum()); Gs.append((gg*w).sum()/w.sum()); Ys.append((np.exp(-np.maximum(0,-q[:,1])/60)*w).sum()/w.sum())
            z=np.clip(np.array(Zs),1,1e4); gg=np.array(Gs); fk=1-np.exp(-z*.0011); lo=np.array([u['rendah'] for u in LU])*np.array(Ys)*(1-np.exp(-z*.0033)); fk=np.minimum(.9,fk+lo*(1-fk)); wk=(kab*(1-gg[:,None])+bul*gg[:,None])/255; fo=[u['fokus'] for u in LU]; bl=np.array([0. if q is None or q[2]<=.01 else (lambda t: (t*2*.44 if t<.5 else .44+(t*2-1)*.56)*q[3])(min(1.,max(0.,(zz-q[0])/(q[1]-q[0])*q[2]))) for q,zz in zip(fo,z)])
            d['fx']=[dict(m='ADBE Tint',n='KABUT',v={1:[R(v,3) for v in wk.mean(0)],2:[R(v,3) for v in wk.mean(0)],3:halus(fk*100,.5,0,1)}),dict(m='ADBE Gaussian Blur 2',n='BLUR JAUH',v={1:halus(bl*2.3,.4,0,1),3:1})]; d['ket']='kabut dan blur ikut jarak dari kamera'
        S.append(d)
    # ---- light shafts from above
    sk=np.array([u['sinar_k'] for u in LU])
    if cam[:,2].mean()<150 and any(vis.get(i,0)>.0002 for g,Q in pakai if 'gua' in g for i in Q):
        for i,(x,y,z,w,k) in enumerate(((190,-330,300,560,.50),(60,-300,235,420,.30),(400,-300,205,420,.26))): S.append(dict(t='f',n=f'SINAR ATAS {i+1}',src='sinar atas',d3=1,a=[256,256,0],p=[x,y+w/2,z],s=[R(w/512*100)]*2+[100],mat='nyala',mode='add',op=halus(k*sk*70,.5,0,1)))
    # ---- torches
    for i,q in enumerate(s.api):
        if len(q)>3 and q[3] in hid or ob.max()<=.12: continue
        z=[K[f].p(V(q[0],q[1]-12,q[2])) for f in pul]
        if not any(a[2]>4 and abs(a[0]-960)<1250 and abs(a[1]-540)<800 for a in z): continue
        S.append(dict(t='f',n=f'API {i+1}',src='api obor',d3=1,hadap=1,a=[INFO['api obor']['w']/2,INFO['api obor']['h'],0],p=[R(q[0]),R(q[1]),R(q[2])],s=halus(np.stack([62*np.minimum(1,.3+.7*ob)/INFO['api obor']['ppu']]*2+[ob*0+100],1),.05),mat='nyala',mode='add',op=78,extm=f'Math.floor(((time+{n0}/60)*18+{i*7})%{INFO["api obor"]["n"]})+.5'))
    # ---- contact shadows
    by=max(len(u['bayang']) for u in LU)
    for i in range(by):
        E=[(f,u['bayang'][i]) for f,u in enumerate(LU) if len(u['bayang'])>i]; q=np.array([(*e[:5],e[5] if len(e)>5 else 0.) for _,e in E]); f0,f1=E[0][0],E[-1][0]+1
        S.append(dict(t='f',n=f'BAYANGAN KAKI {i+1}',src='bayangan kaki',d3=1,rx=90,a=[128,128,0],p=[halus(q[:,0],.15,f0),halus(q[:,5]-.4,.05,f0),halus(q[:,1],.15,f0)],s=halus(np.stack([q[:,2]/128*100,q[:,3]/128*100,q[:,2]*0+100],1),.15,f0),op=halus(np.minimum(.95,q[:,4])*100,1.,f0,1),mat='nyala',**({'in':f0,'out':f1} if (f0,f1)!=(0,n) else {})))
    # ---- everything that lives in the shot, track by track
    T={}
    for f,L in enumerate(o['fr']):
        for j,k,d in L: T.setdefault((j,k),[]).append((f,d))
    potong=[]                                                                                            # split where a track pauses or changes its picture
    for (j,k),E in T.items():
        a=0
        for i in range(1,len(E)+1):
            if i==len(E) or E[i][0]!=E[i-1][0]+1 or (j in('papan','quad') and E[i][1]['g'][0]!=E[i-1][1]['g'][0]): potong.append((j,k,E[a:i])); a=i
    tar={}; tokoh_=[(j,k,E) for j,k,E in potong if j in('orang','lengan')]; ur=lambda E: float(np.mean([K[f].R[2]@(d['ka']['P']-K[f].C) for f,d in E]))
    # how far a card moves towards the lens (and shrinks along) so that it neither cuts through the floor nor through the person behind it. On screen nothing changes
    kis=[(x,y) for x in(4,10,16,22,28) for y in(-2,6,14,22,31)]; urut=sorted([q for q in tokoh_ if q[0]=='orang'],key=lambda q:-ur(q[2]))+[q for q in tokoh_ if q[0]=='lengan']; lam=[]
    def bidang(f,d,l):
        a=d['ka']; y,p,r=a['yaw'],a['pitch'],a['roll']; Ry=np.array([[cos(y),0,sin(y)],[0,1,0],[-sin(y),0,cos(y)]]); Rx=np.array([[1,0,0],[0,cos(p),-sin(p)],[0,sin(p),cos(p)]]); Rz=np.array([[cos(r),-sin(r),0],[sin(r),cos(r),0],[0,0,1]]); M=Ry@Rx@Rz; P0=K[f].C+(a['P']-K[f].C)*l; return M,P0,a['k']*l,a
    for j,k,E in urut:
        z=np.array([K[f].R[2]@(d['ka']['P']-K[f].C) for f,d in E]); l=min(1-6/max(z.min(),18),.93) if j=='orang' else .90
        for (j2,k2,E2),l2 in zip(urut,lam):
            D2_={f:d for f,d in E2}
            for f,d in E[::max(1,len(E)//10)]:
                if f not in D2_: continue
                M,P0,s_,a=bidang(f,d,1.); M2,P2,s2,a2=bidang(f,D2_[f],l2); nn=M2[:,2]
                for x,y in kis:
                    X=P0+M@(V((x-16)*a['flip'],y-a['y0'],0)*s_); r=X-K[f].C; q=nn@r
                    if abs(q)<1e-6: continue
                    t=nn@(P2-K[f].C)/q; Y=K[f].C+r*t; u=M2.T@(Y-P2)/s2
                    if t>0 and abs(u[0])<17 and -a2['y0']-3<u[1]<34-a2['y0']: l=min(l,t*.985)                          # t: where the card behind lies on this ray
        lam.append(max(.45,l)); tar[(j,k,E[0][0])]=lam[-1]
    lay3=[]                                                                                               # (depth, layer)
    kartu_={}
    for i,(j,k,E) in enumerate(urut):
        for f,d in E: kartu_.setdefault(f,[]).append((bidang(f,d,1.),lam[i],d['ka']))
    def tarik(E,z,P,urutP=None):
        """the film's own rule for who covers whom (tokoh.orang): things are drawn from far to near by one point each; a person covers what is there unless it is more than 6 nearer.
        What ends up in front of somebody comes along when that person moves towards the lens"""
        n_=len(E); lf=np.ones(n_); st=1 if n_<90 else 2
        for i in range(0,n_,st):
            f=E[i][0]; p_=P[i]; R2,Cc=K[f].R[2],K[f].C; r=p_-Cc; zi=R2@r; zu=zi if urutP is None else R2@(np.array(urutP)-Cc)
            for (M,P0,s_,a),l,ka in kartu_.get(f,()):
                q=M[:,2]@r
                if abs(q)<1e-6: continue
                t=M[:,2]@(P0-Cc)/q; u=M.T@(Cc+r*t-P0)/s_
                if t<=0 or abs(u[0])>26 or not -34<u[1]<34: continue
                if zi<R2@(ka['P']-Cc)-(6 if zu>R2@(ka['P']-V(0,16,0)-Cc) else 0): lf[i:i+st]=np.minimum(lf[i:i+st],max(.4,min(1.,t*l*.985)))
        o_=np.ones(n_); i=0
        while i<n_:                                                                                       # one value for every stretch in front of somebody, a short ramp outside it: on screen nobody sees it
            if lf[i]<1:
                e=i
                while e<n_ and lf[e]<1: e+=1
                m_=lf[i:e].min(); o_[i:e]=np.minimum(o_[i:e],m_)
                for h in(1,2): 
                    for w_ in(i-h,e-1+h):
                        if 0<=w_<n_: o_[w_]=min(o_[w_],m_+(1-m_)*h/3)
                i=e
            else: i+=1
        return o_,np.array([K[f].C+(p-K[f].C)*l for (f,_),p,l in zip(E,P,o_)])
    def ket(f,P): return float(K[f].R[2]@(np.asarray(P)-K[f].C))
    air={}
    for j,k,E in potong:
        if j=='air': f0=E[0][0]; D=[d for _,d in E]; m=D[len(D)//2]; air.setdefault(k[1],[]).append(dict(jalur=m['A'],besar=m['besar'],f=np.array([d['f'] for d in D]),fd=np.array([d['fd'] for d in D]),pos=np.array([d['pos'] for d in D]),arah=np.array([d['arah'] for d in D]),r=np.array([d['r'] for d in D]),ada=[d['ada'] for d in D],f0=f0,f1=E[-1][0]+1))
    BD=dict(d3=1,mat='benda')
    def rentang(E): f0,f1=E[0][0],E[-1][0]+1; return {} if (f0,f1)==(0,n) else {'in':f0,'out':f1}
    ng=0; S_atas=[]; sil_L=[]
    for j,k,E in potong:
        f0=E[0][0]; D=[d for _,d in E]; F_=[f for f,_ in E]; col=lambda a: np.array([d[a] for d in D],float); z=np.mean([ket(f,d.get('P',d.get('O',(0,0,0))) if j not in('orang','lengan') else d['ka']['P']) for f,d in E[::5]])
        if j in('orang','lengan'):
            nm=D[0]['nm']; l=tar[(j,k,f0)]; mx=max(K[f].F/max(8,ket(f,d['ka']['P']))*d['ka']['k'] for f,d in E); Rz=16 if mx<13 else 24 if mx<21 else 32; judul=(nm.upper() if j=='orang' else 'GENGGAMAN')+' '+nama+('' if f0==0 or j=='lengan' else f' b{f0}')
            C.append(rig(nm,[d['p'] for d in D],n0,INFO,Rz,judul,f0,'penuh' if j=='orang' else 'genggam',air.get(nm,[]) if j=='orang' else ())); C[-1]['f']=n; ka=[d['ka'] for d in D]; PP=np.array([K[f].C+(a['P']-K[f].C)*l for f,a in zip(F_,ka)]); arah=np.array([atan2(a['P'][0]-K[f].C[0],a['P'][2]-K[f].C[2]) for f,a in zip(F_,ka)]); yw=np.unwrap(np.array([a['yaw'] for a in ka])-arah); yw-=2*pi*round(yw.mean()/2/pi); sc=np.array([a['k']*l/Rz*100 for a in ka]); fl=np.array([a['flip'] for a in ka]); tol=.03
            # brightness: the film gives everybody a soft floor of light, so faces stay readable
            te=[]
            for f,d in E:
                M,P0,s_,a=bidang(f,d,l); Q=np.array([P0+M@(V((x-16)*a['flip'],y-a['y0'],0)*s_) for x in(9,16,23) for y in(5,16,27)]); nn=-M[:,2]; nn=nn if nn@(K[f].C-P0)>0 else -nn; e=(ae_lampu(semua(f),Q,np.broadcast_to(nn,Q.shape))*np.array([.6,.2,.2]*3)[:,None]/3).sum(0)*DT+amb[f]*1.18; te.append(np.log2(np.maximum(.02,np.array(d['terang'])*.95)/np.maximum(.02,e)))
            te=np.array(te); w=np.hanning(13); w/=w.sum(); te=np.stack([np.convolve(np.pad(te[:,i],6,'edge'),w,'valid') for i in range(3)],1)
            lay3.append((z*l,dict(t='c',n=judul,src=judul,d3=1,mat='tokoh',a=[R((16-X0)*Rz),R((ka[0]['y0']-Y0)*Rz),0],p=[halus(PP[:,i],tol,f0) for i in range(3)],s=halus(np.stack([sc*fl,sc,sc*0+100],1),.02,f0,4),rx=halus(np.array([a['pitch'] for a in ka])*D2,.08,f0),r=halus(np.unwrap([a['roll'] for a in ka])*D2,.08,f0),hadapY=halus(yw*D2,.1,f0),bay=1 if siluet else 0,op=halus(col('op')*100,1.,f0,1) if j=='orang' else 100,mb=1,fx=[dict(m='ADBE Exposure2',n='TERANG TOKOH',v={1:2,8:halus(te[:,0],.06,f0),13:halus(te[:,1],.06,f0),18:halus(te[:,2],.06,f0),22:1})],**rentang(E))))
        elif j=='quad':
            src=str(D[0]['g'][0]); a=INFO[src]; O,U,V_=col('O'),col('U'),col('V'); c=O+U/2+V_/2; l_=np.ones(len(E))
            if max(np.linalg.norm(U,axis=1).max(),np.linalg.norm(V_,axis=1).max())<60: l_,c=tarik(E,z,c,(221.,54.5,-13.4) if isinstance(k[0],tuple) and k[0][0]=='alat.py' else None)
            U,V_=U*l_[:,None],V_*l_[:,None]; z*=l_.mean(); rt=np.unwrap(np.array([putaran(u,v) for u,v in zip(U,V_)])/D2,axis=0)*D2
            lay3.append((z,dict(t='f',n=nama_benda(src,j,k),src=src,**{**BD,**(dict(mat='nyala') if a.get('nyala') else {})},a=[a['w']/2,a['h']/2,0],p=[halus(c[:,i],.03,f0) for i in range(3)],s=halus(np.stack([np.linalg.norm(U,axis=1)/a['w']*100,np.linalg.norm(V_,axis=1)/a['h']*100,O[:,0]*0+100],1),.05,f0,4),rx=halus(rt[:,0],.1,f0),ry=halus(rt[:,1],.1,f0),r=halus(rt[:,2],.1,f0),op=halus(col('op')*100,1.,f0,1),**(dict(tm=deret([d['g'][1]-a.get('awal',0) for d in D],f0)) if a['n']>1 else {}),**rentang(E))))
        elif j=='papan':
            g=D[0]['g'][0]; w,h=D[0]['w'],D[0]['h']; P_=col('P'); s_=col('s')
            if g=='puing': b=D[0]['g'][1]; ng+=1; src=f'puing {b[0]} {1+ng%4}'; a=INFO[src]; ks=math.sqrt(b[1]*b[2]/(a['w']*a['h'])); nl='pecahan '+str(ng)
            elif g=='air-jatuh': src='air jatuh'; a=INFO[src]; ks=1/40; nl='air mata jatuh'
            else: src=str(g); a=INFO[src]; ks=1/a['ppu']; nl=nama_benda(src,j,k)
            P_=P_-np.stack([s_*0,s_*np.array([d['h']*(1 if d['kaki'] else 0) for d in D])/2,s_*0],1)
            l_,P_=tarik(E,z,P_); s_=s_*l_; z*=l_.mean()
            fl=D[0]['flip']; gede=g in('lentera','hantu-punggung','lubang-tembok') or str(g).startswith(('Explode','Debu','petir')); ax=[128,150,0] if g=='air-jatuh' else [a['w']/2,a['h']/2,0]
            lay3.append((z-(1 if g=='air-jatuh' else 0),dict(t='f',n=nl,src=src,**{**BD,**(dict(mat='nyala') if a.get('nyala') else dict(mat='nyala') if g in('air-jatuh','lentera') else {})},a=ax,p=[halus(P_[:,i],.06 if len(E)<200 else .1,f0) for i in range(3)],s=halus(np.stack([s_*ks*100*fl,s_*ks*100,s_*0+100],1),.05,f0,4),r=halus(np.unwrap(col('roll'))*D2,.5,f0),op=halus(col('op')*100,1.5,f0,1),**({'layar':1} if gede else {'hadap':1}),**(dict(tm=deret([d['g'][1]-a.get('awal',0) for d in D],f0)) if a['n']>1 else {}),mb=1,**rentang(E))))
        elif j=='glow':
            c=D[0]['col']; m=max(c); r=col('r'); P_=np.array([K[f].C+(d['P']-K[f].C)*.80 for f,d in E]); r=r*.80
            lay3.append((z*.5 if k[0]!='aura' else z,dict(t='f',n='GLOW '+{'lentera':'lentera','lentera-inti':'lentera inti','aura':'aura Shadow'}.get(k[0],'cahaya'),src='cahaya bulat',d3=1,layar=1,mat='nyala',mode='add',a=[128,128,0],p=[halus((P_ if k[0]!='aura' else col('P'))[:,i],.1,f0) for i in range(3)],s=halus(np.stack([r*(1.25 if k[0]=='aura' else 1)*3/128*100]*2+[r*0+100],1),.4,f0),op=halus(np.minimum(1,col('k')*m/255)*100,1.,f0,1),fx=[dict(m='ADBE Fill',n='warna',v={3:[R(v/m,3) for v in c]})],atas=0 if k[0]=='aura' else 1,**rentang(E))))
        elif j=='hantu':
            c=np.stack([col('ax'),col('ay')],1); P_=col('P'); fr=tahan([d['fr']-1 for d in D],f0); s_=col('s'); sq=col('sq'); fl=D[0]['flip']; e=dict(d3=1,layar=.8,a=[{'x':1},{'x':1},0],p=[halus(P_[:,i],.05,f0) for i in range(3)],s=halus(np.stack([s_*(1+sq)/8*100*fl,s_*(1-sq)/8*100,s_*0+100],1),.05,f0,4),r=halus(np.unwrap(col('roll'))*D2,.3,f0),tm=fr,**rentang(E)); e['a']=[tahan([R(v*8) for v in c[:,0]],f0),tahan([R(v*8) for v in c[:,1]],f0),0]
            lay3.append((z,dict(e,t='f',n='SHADOW badan',src='hantu',mat='gelap',op=halus(col('op')*100,1.,f0,1)))); k_=col('k'); lay3.append((z-.01,dict(e,t='f',n='SHADOW mata menyala',src='hantu mata',mat='nyala',mode='add',op=halus(np.clip(k_*col('op'),0,1)*100,1.,f0,1))))
            for sd in(-1,1):
                GP=np.array([P_[i]+K[f].R[0]*sd*D[i]['dx']*s_[i]*fl for i,f in enumerate(F_)]); GP=np.array([K[f].C+(q-K[f].C)*.86 for q,f in zip(GP,F_)])
                lay3.append((z*.86,dict(t='f',n='GLOW mata '+('kiri' if sd<0 else 'kanan'),src='cahaya bulat',d3=1,layar=1,mat='nyala',mode='add',a=[128,128,0],p=[halus(GP[:,i],.08,f0) for i in range(3)],s=halus(np.stack([s_*.86*11*3/128*100]*2+[s_*0+100],1),.5,f0),op=halus(np.clip(.42*k_*col('op'),0,1)*100,1.,f0,1),fx=[dict(m='ADBE Fill',n='warna',v={3:[.81,.47,1.]})],**rentang(E))))
        elif j=='asap':
            d=D[0]; q=np.random.default_rng(d['seed']); P_=col('P'); en=f'EMITER ASAP {d["seed"]}'; lay3.append((z+30,dict(t='null',n=en,d3=1,a=[0,0,0],p=[halus(P_[:,i],.15,f0) for i in range(3)],op=halus(col('op')*100,1.,f0,1),ket='geser ini, semua asap ikut',**rentang(E)))); a=INFO[d['g'][0]]
            for i in range(d['n']):
                Tt=d['lama']*(.8+.4*q.random()); aa=q.random()*Tt; X=q.uniform(-1,1,3)*np.array(d['r']); fl=1 if q.random()<.5 else -1; u=f'u=((time+{R(n0/60+aa,4)})%{R(Tt,4)})/{R(Tt,4)};'; em=f'e=thisComp.layer("{en}").transform;'
                lay3.append((z-X[2]*.1,dict(t='f',n=f'asap {i+1}',src=d['g'][0],d3=1,hadap=1,mat='benda',a=[a['w']/2,a['h']/2,0],s=[R(d['s']/a['ppu']*100*fl),R(d['s']/a['ppu']*100),100],ex=dict(p=f'{u}{em}q=e.position;[q[0]+{R(X[0],1)},q[1]+{R(X[1],1)}-{d["naik"]}*u,q[2]+{R(X[2],1)}]',op=f'{u}{em}e.opacity*(1-Math.max(0,u-.6)*1.6)'),extm=f'{u}Math.floor(u*{a["n"]})+.5',**rentang(E))))
        elif j in('monster','sinar','lapisan','tunggul','siluet','air'): lain(j,k,E,dict(lay3=lay3,K=K,n=n,n0=n0,INFO=INFO,ket=ket,rentang=rentang,S=S,nama=nama,S_atas=S_atas,sil_L=sil_L,sil=siluet))
        else: print('belum:',j,k)
    bawah=[l for z,l in sorted(((z,l) for z,l in lay3 if not l.get('atas')),key=lambda q:-q[0])]; atas=[l for z,l in lay3 if l.get('atas')]
    S+=bawah+atas
    # ---- camera: a rig (place + pan) that carries the camera (tilt + roll + zoom). The sway sits on top as its own control
    t=(np.arange(n)+n0)/60; ay=np.array([u['ayun'] for u in LU]); gp=cam[:,8]-ay*.0042*np.sin(2*pi*1.05*t); gy=cam[:,7]-ay*.0034*np.sin(2*pi*.63*t+1.); gr=cam[:,9]-ay*.0046*np.sin(2*pi*.82*t+2.); yaw=np.unwrap(cam[:,3])*D2; T_=f'q=(time+{n0}/60)*6.2832;a=thisComp.layer("RIG KAMERA").effect("Ayunan pelan")(1);'
    S.append(dict(t='null',n='RIG KAMERA',d3=1,a=[0,0,0],p=[halus(cam[:,i],.03,0) for i in range(3)],ry=halus(yaw,.02),ex=dict(ry=T_+'value+a*.195*Math.sin(q*.63+1)+effect("Hentakan pan")(1)'),slider=[('Ayunan pelan',halus(ay,.01)),('Hentakan pan',halus(gy*D2,.015)),('Hentakan tilt',halus(gp*D2,.015)),('Hentakan roll',halus(gr*D2,.015)),('Hentakan zoom %',halus(cam[:,10]*100-100,.05))],ket='posisi dan pan kamera; goyangan diatur di Effect Controls'))
    H='thisComp.layer("RIG KAMERA").effect'; fo=[u['fokus'] for u in LU]
    S.append(dict(t='kamera',n='KAMERA',par='RIG KAMERA',p=[0,0,0],rx=halus(np.unwrap(cam[:,4])*D2,.02),r=halus(-np.unwrap(cam[:,5])*D2,.02),zoom=halus(cam[:,6],1.,0,1),ex=dict(rx=T_+f'value+a*.241*Math.sin(q*1.05)+{H}("Hentakan tilt")(1)',r=T_+f'value-a*.264*Math.sin(q*.82+2)-{H}("Hentakan roll")(1)',zoom=f'value*(1+{H}("Hentakan zoom %")(1)/100)')))
    if sil_L:                                                                                              # the lamp whose shadow the film paints really casts it here
        dj=[(np.mean([np.linalg.norm(np.array(s.L[i][:3])-L_) for _,L_,_ in sil_L[::9]]),l) for i,l in zip(LS,lampu)]+[(np.mean([np.linalg.norm(np.array(o['lampu'][f][i][0])-L_) for f,L_,_ in sil_L[::9] if len(o['lampu'][f])>i] or [1e9]),l) for i,l in zip(lam_i,lam_f)]
        a,l=min(dj,key=lambda q:q[0]); l['bay']=R(min(100,np.mean([q[2] for q in sil_L])*170),0); l['lembut']=14; print(nama,'bayangan dari',l['n'],'jarak',round(float(a),1))
    S+=S_atas+lampu+lam_f
    bg=(kab*.45+bul*.55).mean(0)/255*.55 if any('gua' in g for g,_ in pakai) else kab.mean(0)/255
    C.append(dict(n=nama,w=1920,h=1080,f=n,fold='SHOT',L=S,bg=[R(v,3) for v in bg],mb=R(LU[0]['mb']*360,0),utama=1,n0=n0)); json.dump(C,open(f'_cache/ae/data/{nama}.json','w',encoding='utf8')); nk=json.dumps(C).count('],[')
    return nama,n,'layer',len(S),[len(c['L']) for c in C],'lampu',len(lampu)+len(lam_f),'KB',os.path.getsize(f'_cache/ae/data/{nama}.json')//1024,'lam',{str(k[1][:2]):round(v,2) for k,v in tar.items()}
NB={'x_69b30ef206':'baut rantai','x_cdab9d5732':'mata rantai ujung'}
def nama_benda(src,j,k):
    if src.startswith('Debu'): return 'debu'
    for a,b in(('DarkAsap','asap'),('Explode_ungu','ledakan ungu'),('Explode','ledakan'),('GlowBreaks','percik'),('Breaks','pecah'),('lentera','LENTERA'),('petir','petir'),('hantu-punggung','SHADOW punggung'),('monster-hitam','MONSTER bayangan'),('lubang','lubang tembok'),('bara','bara')):
        if src.startswith(a): return b
    if j=='quad' and isinstance(k[0],tuple) and k[0][0]=='alat.py': return NB.get(src,f'mata rantai {k[1]+1}')
    return 'benda '+src[2:6]
def deret(I,f0):
    """frame numbers of a sequence -> time remap (1 second = 1 picture)"""
    G=[i for i in range(len(I)) if i==0 or I[i]!=I[i-1]]
    if len(G)>2 and all(I[b]==I[a]+1 for a,b in zip(G,G[1:])):
        for off in(0.,.25,.5,.75):
            a,b=G[1],G[-1]; v=(I[b]-I[a]) and (I[b]-I[a])/(b-a); q=[I[a]+.001+(i-a+off)*v for i in range(len(I))]
            if v and all(int(x)==y for x,y in zip(q,I)) and min(q)>=0: return {'k':[[f0,R(q[0],4),R(v*60,4),R(v*60,4)],[f0+len(I)-1,R(q[-1],4),R(v*60,4),R(v*60,4)]]}
    return tahan([i+.5 for i in I],f0)
def master(A):
    import adegan as F; L=[]; z=[]; Q=json.load(open('suara/kata.json',encoding='utf8')); f0=min(math.ceil(a*60-1e-4) for n,a,b in F.CUT if n in A) if len(A)<len(F.CUT) else 0; ak=0; M={}; gp=[]; pt=[]
    for s_ in A:
        o=pickle.load(open(f'_cache/ae/{s_}.pkl','rb')); n0,n1=o['n0'],o['n1']; L.append(dict(t='c',n=s_,src=s_,mulai=n0-f0,a=[960,540],p=[960,540])); ak=max(ak,n1-f0)
        for i,u in enumerate(o['luar']):
            pt.append((n0-f0+i,u['putih'])); gp.append((n0-f0+i,u['gelap']))
    L[-1]['akhir']=1; N=ak; W,B=[1,1,1],[0,0,0]; adj=lambda n,fx,**k: dict(t='adj',n=n,fx=fx,f=N,**k)
    for n,sg,o in(('BLOOM kecil',20,32),('BLOOM sedang',72,27),('BLOOM lebar',208,16)): L.append(adj(n,[dict(m='ADBE Easy Levels2',n='ambang terang',v={3:.588,4:1.588,8:1}),dict(m='ADBE Gaussian Blur 2',n='lebar cahaya',v={1:R(sg/.435,0),3:1})],mode='add',op=o,ket='cahaya bocor dari bagian terang; atur Opacity'))
    L.append(dict(t='solid',n='VINYET',f=N,col=B,op=55,elips=[1160,672,900,520]))
    L.append(adj('GRADE',[dict(m='ADBE Exposure2',n='terang total',v={3:.1375,22:1}),dict(m='ADBE HDR ToneMap',n='highlight halus',v={1:90}),dict(m='ADBE Brightness & Contrast 2',n='kontras',v={2:70}),dict(m='ADBE Pro Levels2',n='bayangan kebiruan',v={14:.0196,21:.0275,28:.051})],ket='warna akhir film: matikan mata layer ini buat lihat warna asli'))
    L.append(adj('GRAIN',[dict(m='ADBE Noise2',n='grain',v={1:1.6,2:1})]))
    for n,c,q in(('KILAT PUTIH',W,pt),('GELAP',B,gp)):
        v=np.zeros(N); 
        for f,x in q: v[f]=x
        if v.max()>0: L.append(dict(t='solid',n=n,f=N,col=c,op=halus(v*100,1.,0,1) if n=='GELAP' else tahan([R(x*100,1) for x in v])))
    for n,p_ in(('SUARA (voice)','1-voice.wav'),('SFX','2-sfx-tambahan.wav'),('SUASANA','3-suasana.wav')): L.append(dict(t='audio',n=n,file=p_,mulai=-f0,**({'penanda':[[R(a-f0/60,3),w] for _,w,a,b in Q if a*60>=f0 and a*60<f0+N]} if n.startswith('SUARA') else {})))
    c=dict(n='MASTER - HOLD ON',w=1920,h=1080,f=N,fold='MASTER',L=L,bg=B,utama=0); json.dump([c],open('_cache/ae/data/master.json','w',encoding='utf8')); return N
def lain(j,k,E,c):
    try: from susun2 import LAIN
    except ImportError: return
    if j in LAIN: LAIN[j](k,E,c)
if __name__=='__main__':
    import time; import adegan as F; w=time.time(); A=sys.argv[1:] or [n for n,_,_ in F.CUT]
    print(set_json(),round(time.time()-w,1))
    if len(A)==1: print(shot(A[0]),round(time.time()-w,1)); print('master',master(A)); sys.exit()
    from multiprocessing import Pool
    if A:
        with Pool(5) as p:
            for r in p.imap_unordered(shot,A): print(r,round(time.time()-w,1),flush=True)
    print('master',master(A))
