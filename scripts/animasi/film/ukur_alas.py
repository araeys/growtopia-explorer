"""measures how far the lowest drawn pixel of somebody who tumbles lies under the middle of the card (scarf and lantern not counted) -> _cache/alas8.npy (S8, Raey) and alas33.npy (S33, both).
Run again after a change of rS8, sudut8, roR, rMj, psR or psM"""
import copy,sys,numpy as np,tokoh
tokoh.syal=lambda *a:None
import adegan2 as A,adegan3 as B
from tokoh import gambar,lapis,Kartu,v3
c=copy.copy(A.cS8(14.2)); c.R=np.eye(3); c.w,c.h=960,540; c.F=1200.
def bawah(nm,ka,p,t): P=np.array(ka.P); c.C=P+v3(0,0,-100); l=lapis(960,540); gambar(l,c,nm,ka,p,t,False,0.,0.); n=(l[...,3]>128).sum(1); return (np.where(n>7)[0].max()+1-270)/12.
def halus(E): q=np.exp(-.5*(np.arange(-6,7)/2.2)**2); q/=q.sum(); S=np.convolve(np.pad(E,6,'edge'),q,'valid'); return S+.5*np.maximum(0,E-S)
def catat(nm,T,*E): S=[halus(np.array(e)) for e in E]; np.save('_cache/'+nm,np.array([T,*S])); print(nm,*[(np.round(e[::12],1).tolist(),'sink max',round(float((np.array(e)-s).max()),2)) for e,s in zip(E,S)])
if 'S8' in sys.argv or len(sys.argv)<2:
    T=np.arange(A.TS-.1,17.35,1/60); c.C=v3(0,0,0); P=v3(300,-16,-17); d=copy.copy(c); d.C=P+v3(0,0,-100); catat('alas8.npy',T,[bawah('Raey',Kartu(d,P,roll=A.sudut8(t),pusat=True),A.rS8(t),t) for t in T])
if 'S33' in sys.argv or len(sys.argv)<2:
    T=np.arange(B.TJ-.1,80.25,1/60); E=[[],[]]
    for t in T:
        _,ka,p,kb,q=B.tarik(t); q['tanpa_lentera']=True
        for e,nm,k,o in((E[0],'Raey',ka,p),(E[1],'Mia',kb,q)): o=dict(o); g=(o.get('pegang') or {}).get('R'); o['pegang']={'R':g} if g is not None and len(g)==2 else {}; e.append(bawah(nm,k,o,t))
    catat('alas33.npy',T,*E)
