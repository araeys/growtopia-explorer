"""the rarer things of the shots: the beholder, its beam, dust in the air, the breaking stump of the bridge, cast shadows"""
import math,numpy as np
from kunci import halus,tahan,R
D2=180/math.pi; PIV=(304.,14.,0.)
def ekspresi_tangkai(n0):
    """12 points round the picture swing about the body, further out = more: the eye stalks follow the body (as in the film)"""
    o=[]
    for x,y in((0,0),(1,0),(2,0),(3,0),(3,1),(3,2),(3,3),(2,3),(1,3),(0,3),(0,2),(0,1)): o.append((x*512/3,y*512/3))
    e=[]
    for x,y in o: dx,dy=x-256,y-280; th=math.atan2(dy,dx); e.append(f'a=S("Ayunan tangkai")(1);b=S("Seret tangkai")(1);w=a*Math.sin((time+{n0}/60)*5.2+{th*3:.3f})*.13+b*{math.sin(th):.3f}*.16;c=Math.cos(w);n=Math.sin(w);[256+{dx:.1f}*c-({dy:.1f})*n,280+({dx:.1f})*n+({dy:.1f})*c]')
    return e
def monster(k,E,c):
    f0=E[0][0]; D=[d for _,d in E]; col=lambda a: np.array([d[a] for d in D],float); P=col('P'); s,sq=col('s'),col('sq'); fl=D[0]['flip']; z=np.mean([c['ket'](f,d['P']) for f,d in E[::5]]); from susun import deret; tm=deret([d['fr']-1 for d in D],f0); e=ekspresi_tangkai(c['n0'])
    b=dict(t='f',d3=1,layar=.75,a=[256,256,0],p=[halus(P[:,i],.08,f0) for i in range(3)],s=halus(np.stack([s*(1+sq)/4*100*fl,s*(1-sq)/4*100,s*0+100],1),.05,f0,4),r=halus(np.unwrap(col('roll'))*D2,.15,f0),op=halus(col('op')*100,1.,f0,1),tm=tm,mb=1,**c['rentang'](E))
    c['lay3'].append((z,dict(b,n='MONSTER badan',src='monster',mat='monster',bay=1 if c.get('sil') else 0,slider=[('Ayunan tangkai',halus(col('am'),.02,f0)),('Seret tangkai',halus(col('tr'),.02,f0))],bez=[q.replace('S(','effect(') for q in e])))
    c['lay3'].append((z-.01,dict(b,n='MONSTER mata & urat menyala',src='monster nyala',mat='nyala',mode='add',bez=[q.replace('S(','thisComp.layer("MONSTER badan").effect(') for q in e])))
def sinar(k,E,c):
    from susun import putaran,deret
    f0=E[0][0]; D=[d for _,d in E]; A,H=np.array([d['A'] for d in D]),np.array([d['H'] for d in D]); d=H-A; L=np.linalg.norm(d,axis=1); m=(A+H)/2; C=np.array([c['K'][f].C for f,_ in E]); n=np.cross(d,m-C); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; w=np.array([q['w'] for q in D]); src=D[0]['g'][0]; a=c['INFO'][src]; rt=np.unwrap(np.array([putaran(u,v) for u,v in zip(d,n)])/D2,axis=0)*D2; inti=src=='sinar-inti'; P=C+(m-C)*(.98-.01*k[0] if isinstance(k[0],int) else .98)
    sx=L/a['w']*100 if inti else np.full(len(L),64/a['w']*100.)
    y=dict(t='f',n='SINAR '+('inti' if inti else f'listrik {k[1]}'),src=src,d3=1,mat='nyala',mode='add',a=[a['w']/2,a['h']/2,0],p=[halus(P[:,i],.08,f0) for i in range(3)],s=halus(np.stack([sx,w/a['h']*100,sx*0+100],1),.2,f0,4),rx=halus(rt[:,0],.2,f0),ry=halus(rt[:,1],.2,f0),r=halus(rt[:,2],.2,f0),op=halus(np.array([q['k'] for q in D])*100,1.,f0,1),**c['rentang'](E))
    if a['n']>1: y['tm']=deret([q['g'][1] for q in D],f0)
    if not inti: y['fx']=[dict(m='ADBE Tile',n='panjang sinar',v={4:halus(np.maximum(1.01,L/64)*100,1.,f0)})]
    c['lay3'].append((c['ket'](E[len(E)//2][0],P[len(E)//2]),y))
def lapisan(k,E,c):
    q=E[0][1]; nm='DEBU MELAYANG' if q['n']=='debu_bersih' else 'BARA MELAYANG'; c['S_atas'].append(dict(t='c',n=nm,src=nm,a=[960,540],p=[960,540],mode='add',op=R(min(100,q['k']*(300 if q['n']=='debu_bersih' else 200)),0),ket='partikel; atur Opacity, isi comp-nya bisa diedit'))
def tunggul(k,E,c):
    f0=E[0][0]; D=[d for _,d in E]; a=np.array([d['a'] for d in D]); g=np.array([d['geser'] for d in D]); P=np.array(PIV)+g
    for n in('SET jembatan patah','SET balok'): c['S'].append(dict(t='c',n=n,src=n,d3=1,tutup=1,a=list(PIV),p=[halus(P[:,i],.05,f0) for i in range(3)],r=halus(-a*D2,.03,f0),ket='putar layer ini = jembatannya patah',**c['rentang'](E)))
def siluet(k,E,c): c['sil_L'].extend((f,d['L'],d['k']) for f,d in E)
LAIN=dict(monster=monster,sinar=sinar,lapisan=lapisan,tunggul=tunggul,siluet=siluet)
def partikel():
    """two small comps with loose specks, used by S4 and S7"""
    C=[]
    for nm,n,col,r,v,seed in(('DEBU MELAYANG',34,(1.,.8,.6),(5,22),(10,34),3),('BARA MELAYANG',46,(1.,.45,.3),(4,15),(60,190),7)):
        q=np.random.default_rng(seed); L=[dict(t='null',n='ATUR PARTIKEL',a=[0,0],p=[0,0],slider=[('Kecepatan',1.),('Ukuran %',100.)],ket='kecepatan dan ukuran semua titik')]; A='thisComp.layer("ATUR PARTIKEL").effect'
        for i in range(n):
            x,y,s,w,h,f=q.uniform(-60,1980),q.uniform(0,1200),q.uniform(*r)*(1 if q.random()<.8 else 2.2),q.uniform(*v),q.uniform(10,60),q.uniform(.1,.4); 
            L.append(dict(t='f',n=f'titik {i+1}',src='cahaya bulat',a=[128,128],p=[0,0],s=[R(s/128*300)]*2,mode='add',fx=[dict(m='ADBE Fill',n='warna',v={3:list(col)})],ex=dict(p=f't=time*{A}("Kecepatan")(1);[{x:.0f}+{h:.0f}*Math.sin(t*{f*6.283:.3f}+{i}),((({y:.0f}-t*{w:.0f})%1200)+1200)%1200-60]',s=f'value*{A}("Ukuran %")(1)/100',op=f'{q.uniform(35,95):.0f}*(.7+.3*Math.sin(time*{f*9:.2f}+{i*2}))')))
        C.append(dict(n=nm,w=1920,h=1080,f=600,fold='PARTIKEL',L=L))
    return C
