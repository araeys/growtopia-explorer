"""A small 3D stage for pixel art: a real camera (place, yaw, pitch, roll, lens), pictures standing or lying anywhere, lamps, fog, a wet road that mirrors.
World unit = one game pixel (a character is about 32 high). x right, y down (floor = 0, up is negative), z along the street."""
import os,math
HERE=os.path.dirname(os.path.abspath(__file__)).replace(os.sep,'/')
os.environ.setdefault('NUMBA_CACHE_DIR',HERE+'/_cache/numba')
import numpy as np,cv2
from numba import njit
W,H=1920,1080; sin,cos,pi=math.sin,math.cos,math.pi
J=dict(cache=True,fastmath=True,nogil=True)
v3=lambda *a: np.array(a,np.float64)
# ---- camera -----------------------------------------------------------------------------------------------------------------------------------
class Kam:
    """C: where it is. yaw 0 looks down the street (+z), pi looks back. pitch > 0 looks up. roll > 0 turns the picture clockwise."""
    def __init__(o,C,yaw=0.,pitch=0.,roll=0.,F=1400.,w=W,h=H):
        o.C=np.array(C,np.float64); o.yaw,o.pitch,o.roll,o.F,o.w,o.h=yaw,pitch,roll,F,w,h
        f=v3(sin(yaw)*cos(pitch),-sin(pitch),cos(yaw)*cos(pitch)); r=v3(cos(yaw),0,-sin(yaw)); d=np.cross(f,r)
        c,s=cos(roll),sin(roll); o.R=np.stack([c*r-s*d,s*r+c*d,f])
    @staticmethod
    def lihat(C,T,roll=0.,F=1400.,**k):
        d=np.array(T,float)-np.array(C,float); return Kam(C,math.atan2(d[0],d[2]),math.atan2(-d[1],math.hypot(d[0],d[2])),roll,F,**k)
    def ukuran(o,w,h): return Kam(o.C,o.yaw,o.pitch,o.roll,o.F*w/o.w,w,h)
    def p(o,P):
        """world point -> screen X, Y, depth"""
        q=o.R@(np.asarray(P,float)-o.C); z=q[2]
        if z<1e-3: return None
        return o.w/2+o.F*q[0]/z,o.h/2+o.F*q[1]/z,z
    def geser(o,dx=0.,dy=0.,roll=0.,maju=0.):
        """shaken: moved across the picture, in world units"""
        n=Kam(o.C+o.R[0]*dx+o.R[1]*dy+o.R[2]*maju,o.yaw,o.pitch,o.roll+roll,o.F,o.w,o.h); return n
# ---- pictures: albedo rgb, alpha, own light rgb. All levels of detail in one array -----------------------------------------------------------------
class Gambar:
    def __init__(o,alb,a=None,emi=None,mip=True):
        h,w=alb.shape[:2]; t=np.zeros((h,w,7),np.float32); a=np.ones((h,w),np.float32) if a is None else a.astype(np.float32); t[...,:3]=alb*a[...,None]; t[...,3]=a
        if emi is not None: t[...,4:]=emi*a[...,None]
        o.h,o.w=h,w; L=[t]
        while mip and min(L[-1].shape[:2])>1 and len(L)<8:
            q=L[-1]; h2,w2=max(1,q.shape[0]//2),max(1,q.shape[1]//2); L.append(np.dstack([cv2.resize(q[...,:4],(w2,h2),interpolation=cv2.INTER_AREA),cv2.resize(q[...,4:],(w2,h2),interpolation=cv2.INTER_AREA)]))
        off=0; lv=[]
        for q in L: lv.append((off,q.shape[0],q.shape[1])); off+=q.shape[0]*q.shape[1]
        o.tex=np.concatenate([q.reshape(-1,7) for q in L]).astype(np.float32); o.lv=np.array(lv,np.int32)
@njit(**J)
def _tajam(u,s):
    if s<=1: return u
    q=math.floor(u); f=u-q-.5; e=.5-.5/s; a=abs(f); return q+.5+(0. if a<=e else math.copysign(a-e,f))
@njit(**J)
def _ambil(tex,off,h,w,u,v,su,sv,wrap,c,k):
    """adds one bilinear sample * k to c. u,v in texels of this level; su,sv: screen pixels per texel (square pixels with a soft edge)"""
    u=_tajam(u,su)-.5; v=_tajam(v,sv)-.5; iu=int(math.floor(u)); fu=u-iu; iv=int(math.floor(v)); fv=v-iv
    for dv in range(2):
        j=iv+dv; wv=fv if dv else 1-fv
        if wv<=0: continue
        if wrap: j%=h
        elif j<0 or j>=h: continue
        for du in range(2):
            i=iu+du; ww=wv*(fu if du else 1-fu)
            if ww<=0: continue
            if wrap: i%=w
            elif i<0 or i>=w: continue
            q=off+j*w+i; ww*=k
            for m in range(7): c[m]+=tex[q,m]*ww
@njit(**J)
def _lampu(L,px,py,pz,nx,ny,nz,amb,o,two):
    """light falling on a point: amb + every lamp (x,y,z, r,g,b, reach, 0)"""
    o[0]=amb[0]; o[1]=amb[1]; o[2]=amb[2]
    for i in range(L.shape[0]):
        dx=L[i,0]-px; dy=L[i,1]-py; dz=L[i,2]-pz; d2=dx*dx+dy*dy+dz*dz; R=L[i,6]; q=1-d2/(R*R)
        if q<=0: continue
        d=math.sqrt(d2)+1e-3; c=(dx*nx+dy*ny+dz*nz)/d
        if two: c=abs(c)
        c=.30+.70*max(c,0.); k=q*q*c/(1+d2/(R*R*.09))
        for m in range(3): o[m]+=L[i,3+m]*k
@njit(**J)
def quad_(D,Z,tex,lv,M,R,C,F,x0,x1,y0,y1,O,U,V,N,L,amb,fog,fk,op,bias,wrap,su_,sv_,two,dorong,tulis):
    """one flat picture in space. M: inverse of [U V O] in camera space. fog: rgb far, rgb towards the moon; fk: density, floor mist, highest fog"""
    H,W=D.shape[0],D.shape[1]; h0,w0=lv[0,1]*sv_,lv[0,2]*su_; c=np.empty(7,np.float32); o=np.empty(3,np.float32); nl=lv.shape[0]
    for y in range(y0,y1):
        dy=y+.5-H/2
        for x in range(x0,x1):
            dx=x+.5-W/2; c_=M[2,0]*dx+M[2,1]*dy+M[2,2]*F
            if c_<=1e-9: continue
            z=F/c_
            if z<1. or z-bias>=Z[y,x]: continue
            uu=(M[0,0]*dx+M[0,1]*dy+M[0,2]*F)/c_; vv=(M[1,0]*dx+M[1,1]*dy+M[1,2]*F)/c_
            if uu<-.02 or uu>1.02 or vv<-.02 or vv>1.02: continue
            ux=(M[0,0]-uu*M[2,0])/c_*w0; uy=(M[0,1]-uu*M[2,1])/c_*w0; vx=(M[1,0]-vv*M[2,0])/c_*h0; vy=(M[1,1]-vv*M[2,1])/c_*h0
            u=uu*w0; v=vv*h0; lx=math.sqrt(ux*ux+vx*vx); ly=math.sqrt(uy*uy+vy*vy)
            if lx>ly: big,small,ax,ay=lx,ly,ux,vx
            else: big,small,ax,ay=ly,lx,uy,vy
            c[:]=0
            if big<=1.02:
                _ambil(tex,0,lv[0,1],lv[0,2],u,v,1/(abs(ux)+abs(uy)+1e-6),1/(abs(vx)+abs(vy)+1e-6),wrap,c,1.)
            else:
                n=int(min(8,math.ceil(big/max(small,1.)))); e=max(small,big/n,1.); l=int(math.log(e)/math.log(2.)+.5); l=min(l,nl-1); q=1./(1<<l); a=lv[l]; fu,fv=a[2]/(lv[0,2]),a[1]/(lv[0,1])
                for i in range(n): t=(i+.5)/n-.5; _ambil(tex,a[0],a[1],a[2],(u+ax*t)*fu,(v+ay*t)*fv,1/((abs(ux)+abs(uy))*fu/n+1e-6) if n==1 else 1.,1.,wrap,c,1./n)
            al=c[3]*op
            if al<=.004: continue
            if big<1: ku=(math.floor(u)+.5)/w0; kv=(math.floor(v)+.5)/h0
            else: ku=uu; kv=vv
            px=O[0]+ku*U[0]+kv*V[0]; py=O[1]+ku*U[1]+kv*V[1]; pz=O[2]+ku*U[2]+kv*V[2]; _lampu(L,px,py,pz,N[0],N[1],N[2],amb,o,two)
            wz=R[0,2]*dx+R[1,2]*dy+R[2,2]*F; r=math.sqrt(dx*dx+dy*dy+F*F); g=max(0.,wz/r)**6; f=1-math.exp(-z*fk[0]); lo=math.exp(-max(0.,-py)/fk[3])*fk[1]*(1-math.exp(-z*fk[0]*3)); f=min(fk[2],f+lo*(1-f))
            for m in range(3):
                s=(c[m]*o[m]+c[4+m])*op*(1-f)+(fog[m]*(1-g)+fog[3+m]*g)*f*al; D[y,x,m]=D[y,x,m]*(1-al)+s+dorong[m]*al
            if tulis and al>.5: Z[y,x]=z
def _bb(cam,P):
    """screen box of some points, the whole screen when one of them is behind the lens"""
    q=(np.asarray(P)-cam.C)@cam.R.T
    if (q[:,2]<1.5).all(): return None
    if (q[:,2]<1.5).any():                                                                      # cut at the lens
        e=[]; n=len(q)
        for i in range(n):
            for j in range(n):
                a,b=q[i],q[j]
                if a[2]>=1.5: e.append(a)
                if a[2]>=1.5>b[2]: k=(a[2]-1.5)/(a[2]-b[2]); e.append(a+(b-a)*k)
        q=np.array(e)
    X=cam.w/2+cam.F*q[:,0]/q[:,2]; Y=cam.h/2+cam.F*q[:,1]/q[:,2]; x0,x1=int(max(0,X.min()-2)),int(min(cam.w,X.max()+3)); y0,y1=int(max(0,Y.min()-2)),int(min(cam.h,Y.max()+3))
    return (x0,x1,y0,y1) if x1>x0 and y1>y0 else None
NOL=np.zeros(3,np.float32)
class Udara:
    """the air of a shot: ambient light, fog, lamps"""
    def __init__(o,amb=(.115,.165,.34),kabut=(16,24,44),bulan=(92,112,142),tebal=.00125,rendah=.25,mak=.93,tinggi=60.):
        o.amb=np.array(amb,np.float32); o.fog=np.array([*kabut,*bulan],np.float32); o.fk=np.array([tebal,rendah,mak,tinggi],np.float32); o.L=[]
    def lampu(o,x,y,z,col,R): o.L.append((x,y,z,*col,R,0.))
    def dekat(o,a,b):
        """lamps that reach the box a..b"""
        if not len(o.LA): return o.LA
        P=o.LA[:,:3]; q=np.clip(P,np.minimum(a,b),np.maximum(a,b)); return o.LA[((P-q)**2).sum(1)<o.LA[:,6]**2]
    def siap(o): o.LA=np.array(o.L,np.float32).reshape(-1,8); return o
def quad(D,Z,cam,g,O,U,V,ud,op=1.,bias=0.,ulang=(1,1),N=None,two=True,amb=1.,dorong=NOL,tulis=True,cermin=False):
    """picture g on the parallelogram O + u U + v V (v goes down the picture). cermin: seen in the wet road"""
    O,U,V=(np.array(a,np.float64) for a in(O,U,V)); n=np.cross(U,V) if N is None else np.asarray(N,float); n=n/(np.linalg.norm(n)+1e-9); L=ud.dekat(np.minimum.reduce([O,O+U,O+V,O+U+V]),np.maximum.reduce([O,O+U,O+V,O+U+V]))
    if cermin: m=v3(1,-1,1); O_,U_,V_=O*m,U*m,V*m
    else: O_,U_,V_=O,U,V
    b=_bb(cam,[O_,O_+U_,O_+V_,O_+U_+V_])
    if b is None: return
    M=np.stack([cam.R@U_,cam.R@V_,cam.R@(O_-cam.C)],1); de=np.linalg.det(M)
    if abs(de)<1e-6: return
    quad_(D,Z,g.tex,g.lv,np.linalg.inv(M),cam.R,cam.C,cam.F,*b,O,U,V,n,L,ud.amb*np.float32(amb),ud.fog,ud.fk,float(op),float(bias),ulang!=(1,1),float(ulang[0]),float(ulang[1]),two,np.asarray(dorong,np.float32),tulis)
# ---- sky: a panorama of square pixels ------------------------------------------------------------------------------------------------------------------
@njit(**J)
def langit_(D,P,R,F,sc,k):
    """P: (h,w,3), covers 360 degrees; row 0 = highest. sc: texels per radian; the horizon is the last row"""
    H,W=D.shape[0],D.shape[1]; h,w=P.shape[0],P.shape[1]
    for y in range(H):
        dy=y+.5-H/2
        for x in range(W):
            dx=x+.5-W/2; a=R[0,0]*dx+R[1,0]*dy+R[2,0]*F; b=R[0,1]*dx+R[1,1]*dy+R[2,1]*F; c=R[0,2]*dx+R[1,2]*dy+R[2,2]*F; u=math.atan2(a,c)*sc+w/2; v=h+math.atan2(b,math.sqrt(a*a+c*c))*sc; s=F/sc
            v=min(max(v,.5),h-.5); u=_tajam(u,s)-.5; v=_tajam(v,s)-.5; iu=int(math.floor(u)); fu=u-iu; iv=int(math.floor(v)); fv=v-iv; j0=min(max(iv,0),h-1); j1=min(j0+1,h-1); i0=iu%w; i1=(iu+1)%w
            for m in range(3): D[y,x,m]=((P[j0,i0,m]*(1-fu)+P[j0,i1,m]*fu)*(1-fv)+(P[j1,i0,m]*(1-fu)+P[j1,i1,m]*fu)*fv)*k
# ---- the road: lamps, puddles, mirror ---------------------------------------------------------------------------------------------------------------------
@njit(**J)
def jalan_(D,Z,B,S,tex,lv,wet,R,C,F,wx,wz,LS,LI,z0L,dzL,amb,fog,fk,RP,mir,riak,BY):
    """B: what the road mirrors (half size, sharp), S: the same, smeared downwards. wet: puddle depth 0..1 and two slopes per texel (h,w,3).
    RP: rings on the water (x,z,radius,width,strength). LS: all lamps, LI: per slice of z which ones reach it (-1 = none). mir: how much it mirrors. BY: shadows of feet (x,z,half width,half depth,strength)"""
    H,W=D.shape[0],D.shape[1]; h0,w0=lv[0,1],lv[0,2]; c=np.empty(7,np.float32); h2,w2=B.shape[0],B.shape[1]; nl=lv.shape[0]; ns=LI.shape[0]
    for y in range(H):
        dy=y+.5-H/2
        for x in range(W):
            dx=x+.5-W/2; ry=R[0,1]*dx+R[1,1]*dy+R[2,1]*F
            if ry<=1e-4: continue
            t=-C[1]/ry; rx=R[0,0]*dx+R[1,0]*dy+R[2,0]*F; rz=R[0,2]*dx+R[1,2]*dy+R[2,2]*F; z=t*F
            if z>=Z[y,x] or z<.5: continue
            px=C[0]+rx*t; pz=C[2]+rz*t
            # footprint of one screen pixel on the road
            a=t/ry; ux=t*R[0,0]-rx*a*R[0,1]; vx=t*R[0,2]-rz*a*R[0,1]; uy=t*R[1,0]-rx*a*R[1,1]; vy=t*R[1,2]-rz*a*R[1,1]; u=px+wx; v=pz+wz
            lx=math.sqrt(ux*ux+vx*vx); ly=math.sqrt(uy*uy+vy*vy)
            if lx>ly: big,small,ax,ay=lx,ly,ux,vx
            else: big,small,ax,ay=ly,lx,uy,vy
            c[:]=0
            if big<=1.02: _ambil(tex,0,h0,w0,u,v,1/(abs(ux)+abs(uy)+1e-6),1/(abs(vx)+abs(vy)+1e-6),1,c,1.)
            else:
                n=int(min(8,math.ceil(big/max(small,1.)))); e=max(small,big/n,1.); l=min(int(math.log(e)/math.log(2.)+.5),nl-1); q=lv[l]; fu,fv=q[2]/w0,q[1]/h0
                for i in range(n): s=(i+.5)/n-.5; _ambil(tex,q[0],q[1],q[2],(u+ax*s)*fu,(v+ay*s)*fv,1.,1.,1,c,1./n)
            iu=int(math.floor(u)); iv=int(math.floor(v)); wt=0.; sx=0.; sy=0.; near=max(0.,min(1.,1.6-big*.6))
            if big<=2.5:
                j=iv%wet.shape[0]; i=iu%wet.shape[1]; wt=wet[j,i,0]; sx=wet[j,i,1]*near; sy=wet[j,i,2]*near
            else:                                                                               # far away: the mean of a few
                for q in range(4): wt+=wet[int(v+ay*(q-1.5)*.25)%wet.shape[0],int(u+ax*(q-1.5)*.25)%wet.shape[1],0]*.25
            qx=math.floor(px)+.5 if big<1 else px; qz=math.floor(pz)+.5 if big<1 else pz; hi=0.
            for i in range(RP.shape[0]):
                ex=qx-RP[i,0]; ez=qz-RP[i,1]; d=math.sqrt(ex*ex+ez*ez)+1e-3; e=(d-RP[i,2])/RP[i,3]
                if abs(e)<2.2: g=math.exp(-e*e)*RP[i,4]*math.cos(e*3.); sx+=g*ex/d; sy+=g*ez/d; hi+=max(0.,g)*.5
            o0,o1,o2=amb[0],amb[1],amb[2]; k0=int((pz-z0L)/dzL); k0=min(max(k0,0),ns-1); s0=s1=s2=0.; ds=math.sqrt(rx*rx+ry*ry+rz*rz); ex_,ey_,ez_=rx/ds,ry/ds,rz/ds
            for n in range(LI.shape[1]):
                i=LI[k0,n]
                if i<0: break
                ex=LS[i,0]-qx; ey=LS[i,1]; ez=LS[i,2]-qz; d2=ex*ex+ey*ey+ez*ez; Rr=LS[i,6]; q=1-d2/(Rr*Rr)
                if q<=0: continue
                d=math.sqrt(d2)+1e-3; k=q*q*(.30+.70*max(0.,-ey/d))/(1+d2/(Rr*Rr*.09)); o0+=LS[i,3]*k; o1+=LS[i,4]*k; o2+=LS[i,5]*k
                # the lamp's own long glint on wet tarmac
                hx,hy,hz=ex/d-ex_,ey/d-ey_,ez/d-ez_; hn=math.sqrt(hx*hx+hy*hy+hz*hz)+1e-6; g=max(0.,-hy/hn+sx*hx/hn*.8+sy*hz/hn*.8); g=g**38*q*.55; s0+=LS[i,3]*g; s1+=LS[i,4]*g; s2+=LS[i,5]*g
            by=1.
            for i in range(BY.shape[0]):
                ex=(qx-BY[i,0])/BY[i,2]; ez=(qz-BY[i,1])/BY[i,3]; d=ex*ex+ez*ez
                if d<4: by*=1-BY[i,4]*math.exp(-d*1.3)
            o0*=by; o1*=by; o2*=by; s0*=by; s1*=by; s2*=by
            fr=.05+.95*(1-abs(ry)/ds)**4.; m=mir*(wt*(.34+.66*fr)+(1-wt)*(.07+.60*fr)); m=min(m,.96)
            X=(x+sx*riak*F/max(z,6.)*.9)*.5; Y=(y+sy*riak*F/max(z,6.)*1.6)*.5; X=min(max(X,0.),w2-1.01); Y=min(max(Y,0.),h2-1.01); i=int(X); j=int(Y); p=X-i; q=Y-j; g=max(0.,rz/ds)**6
            f=1-math.exp(-z*fk[0]); lo=fk[1]*(1-math.exp(-z*fk[0]*3)); f=min(fk[2],f+lo*(1-f)); dry=1-.42*wt
            for n in range(3):
                b=(B[j,i,n]*(1-p)+B[j,i+1,n]*p)*(1-q)+(B[j+1,i,n]*(1-p)+B[j+1,i+1,n]*p)*q; s=(S[j,i,n]*(1-p)+S[j,i+1,n]*p)*(1-q)+(S[j+1,i,n]*(1-p)+S[j+1,i+1,n]*p)*q; b=(b*wt+s*(1-wt))*(.45+.55*by); oo=(o0,o1,o2)[n]; ss=(s0,s1,s2)[n]
                v_=c[n]*oo*dry*(1-m)+c[4+n]+b*m+ss*(44+60*wt)+hi*30; D[y,x,n]=v_*(1-f)+(fog[n]*(1-g)+fog[3+n]*g)*f
            Z[y,x]=z
def irisan(LA,z0=-2400.,dz=64.,n=75,m=10):
    """for every slice of the street: the lamps that reach it, nearest first"""
    I=np.full((n,m),-1,np.int32)
    for k in range(n):
        a,b=z0+k*dz,z0+(k+1)*dz; d=np.maximum(0,np.maximum(a-LA[:,2],LA[:,2]-b)); q=np.where(d<LA[:,6])[0]; q=q[np.argsort(-(LA[q,3:6].max(1)*(1-d[q]/LA[q,6])))][:m]; I[k,:len(q)]=q
    return I,z0,dz
# ---- lens ---------------------------------------------------------------------------------------------------------------------------------------------------
@njit(**J)
def campur_(D,Z,A,B,z0,z1,k):
    """far things go soft: between z0 and z1 from sharp to A (a little) to B (a lot). A,B: smaller pictures"""
    H,W=D.shape[0],D.shape[1]; ha,wa=A.shape[0],A.shape[1]; hb,wb=B.shape[0],B.shape[1]
    for y in range(H):
        for x in range(W):
            t=(Z[y,x]-z0)/(z1-z0)*k
            if t<=0: continue
            t=min(t,1.)*2; Y=min(max((y+.5)*ha/H-.5,0.),ha-1.01); X=min(max((x+.5)*wa/W-.5,0.),wa-1.01); i=int(X); j=int(Y); p=X-i; q=Y-j; Y2=min(max((y+.5)*hb/H-.5,0.),hb-1.01); X2=min(max((x+.5)*wb/W-.5,0.),wb-1.01); i2=int(X2); j2=int(Y2); p2=X2-i2; q2=Y2-j2
            for m in range(3):
                a=(A[j,i,m]*(1-p)+A[j,i+1,m]*p)*(1-q)+(A[j+1,i,m]*(1-p)+A[j+1,i+1,m]*p)*q
                if t<1: D[y,x,m]+=(a-D[y,x,m])*t
                else: b=(B[j2,i2,m]*(1-p2)+B[j2,i2+1,m]*p2)*(1-q2)+(B[j2+1,i2,m]*(1-p2)+B[j2+1,i2+1,m]*p2)*q2; D[y,x,m]=a+(b-a)*(t-1)
def fokus(D,Z,z0,z1,k=1.,r=14.):
    """depth blur of everything further than z0; full at z1. r: blur in full-size pixels"""
    if k<=.01: return
    h,w=D.shape[:2]; s=cv2.resize(np.minimum(D,420),(w//2,h//2),interpolation=cv2.INTER_AREA); A=cv2.GaussianBlur(s,(0,0),r*.22); q=cv2.resize(s,(w//4,h//4),interpolation=cv2.INTER_AREA); B=cv2.GaussianBlur(q,(0,0),r*.25); campur_(D,Z,A,B,float(z0),float(z1),float(k))
def cahaya_bulat(D,X,Y,r,col,k=1.,Z=None,z=0.):
    """a soft glow in the air, r px wide. Z,z: hidden behind what stands in front"""
    x0,x1,y0,y1=int(max(0,X-3*r)),int(min(D.shape[1],X+3*r)),int(max(0,Y-3*r)),int(min(D.shape[0],Y+3*r))
    if x1<=x0 or y1<=y0 or k<=0: return
    _glow(D,x0,x1,y0,y1,X,Y,r,col[0]*k,col[1]*k,col[2]*k)
@njit(**J)
def _glow(D,x0,x1,y0,y1,X,Y,r,a,b,c):
    for y in range(y0,y1):
        for x in range(x0,x1):
            q=((x+.5-X)**2+(y+.5-Y)**2)/(r*r)
            if q>9: continue
            k=math.exp(-q)*(1-q/9)**2*.55+.45*(1-q/9)**2/(1+q*7); D[y,x,0]+=a*k; D[y,x,1]+=b*k; D[y,x,2]+=c*k
YY,XX=np.mgrid[0:135,0:240].astype(np.float32); _r=np.hypot(((XX+.5)/240-.5)*1.02,((YY+.5)/135-.5)*.98); VIG=cv2.resize((1-.75*np.clip(_r-.30,0,1)**1.35*2.1).clip(.25,1),(W,H),interpolation=cv2.INTER_LINEAR).astype(np.float32); GR=np.random.default_rng(1).normal(0,2.0,(H+64,W+64)).astype(np.float32)
@njit(**J)
def _akhir(D,b,V,G,i0,j0,bloom,vig,putih,gelap):
    """film curve: highlights roll off softly, shadows keep a little blue"""
    for y in range(D.shape[0]):
        for x in range(D.shape[1]):
            v=1-(1-V[y,x])*vig; g=G[i0+y,j0+x]
            for m in range(3):
                p=(D[y,x,m]+b[y,x,m]*bloom)*v/255; p=max(p,0.); p=p if p<.70 else .70+.30*(1-math.exp(-(p-.70)/.30)); p+=(p*p*(3-2*p)-p)*.42; p=p*255+g+(5.,7.,13.)[m]*(1-min(1.,p*3)); D[y,x,m]=(p+(255-p)*putih)*(1-gelap)
_V={}
def akhir(D,n,bloom=.62,vig=1.,putih=0.,gelap=0.,ca=1.0013):
    h,w=D.shape[:2]
    if (w,h) not in _V: _V[w,h]=VIG if w==W else cv2.resize(VIG,(w,h),interpolation=cv2.INTER_AREA)
    s=cv2.resize(np.minimum(D,900),(240,135),interpolation=cv2.INTER_AREA); b=np.maximum(s-150,0); b=cv2.GaussianBlur(b,(0,0),2.5)*.7+cv2.GaussianBlur(b,(0,0),9)*.6+cv2.GaussianBlur(b,(0,0),26)*.35; i,j=np.random.default_rng(n+7).integers(0,64,2)
    _akhir(D,cv2.resize(b,(w,h),interpolation=cv2.INTER_LINEAR),_V[w,h],GR,i,j,bloom,vig,float(putih),float(gelap))
    for c,k in((0,ca),(2,2-ca)): D[...,c]=cv2.warpAffine(D[...,c],np.array([[k,0,w/2*(1-k)],[0,k,h/2*(1-k)]]),(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return D
@njit(**J)
def _gerak(O,D,Z,M,R0,C0,F0,R1,C1,F1,k,mx):
    """blur along the way every pixel moved between two cameras (0 -> 1). M: somebody the camera runs along with: stays sharp, and does not smear into what is behind"""
    H,W=D.shape[0],D.shape[1]
    for y in range(H):
        for x in range(W):
            if M[y,x]: O[y,x,0]=D[y,x,0]; O[y,x,1]=D[y,x,1]; O[y,x,2]=D[y,x,2]; continue
            z=min(Z[y,x],3000.); a=(x+.5-W/2)/F1*z; b=(y+.5-H/2)/F1*z; px=C1[0]+R1[0,0]*a+R1[1,0]*b+R1[2,0]*z-C0[0]; py=C1[1]+R1[0,1]*a+R1[1,1]*b+R1[2,1]*z-C0[1]; pz=C1[2]+R1[0,2]*a+R1[1,2]*b+R1[2,2]*z-C0[2]
            q=max(R0[2,0]*px+R0[2,1]*py+R0[2,2]*pz,2.); vx=(x+.5-(W/2+F0*(R0[0,0]*px+R0[0,1]*py+R0[0,2]*pz)/q))*k; vy=(y+.5-(H/2+F0*(R0[1,0]*px+R0[1,1]*py+R0[1,2]*pz)/q))*k; l=math.sqrt(vx*vx+vy*vy)
            if l<1.: O[y,x,0]=D[y,x,0]; O[y,x,1]=D[y,x,1]; O[y,x,2]=D[y,x,2]; continue
            if l>mx: vx*=mx/l; vy*=mx/l; l=mx
            n=min(28,int(l/3)+3); r=g=bb=0.; j=0
            for i in range(n):
                s=(i+.5)/n-.5; X=min(max(int(x+vx*s+.5),0),W-1); Y=min(max(int(y+vy*s+.5),0),H-1)
                if M[Y,X]: continue
                j+=1; r+=D[Y,X,0]; g+=D[Y,X,1]; bb+=D[Y,X,2]
            if j==0: r,g,bb,j=D[y,x,0],D[y,x,1],D[y,x,2],1
            O[y,x,0]=r/j; O[y,x,1]=g/j; O[y,x,2]=bb/j
_O={}
def gerak(D,Z,c0,c1,k=.5,M=None):
    """camera motion blur; k: how much of a frame the shutter is open"""
    s=D.shape[:2]
    if s not in _O: _O[s]=np.empty_like(D)
    _gerak(_O[s],D,Z,np.zeros(s,np.uint8) if M is None else M,c0.R,c0.C,c0.F*s[1]/c0.w,c1.R,c1.C,c1.F*s[1]/c1.w,float(k),s[1]*.16); D[:]=_O[s]
