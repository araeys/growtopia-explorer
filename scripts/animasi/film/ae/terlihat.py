"""which pieces of the set are really seen in every shot -> _cache/ae/terlihat.pkl {shot: {index: share of the picture}}"""
import os,sys; [os.environ.setdefault(k,'1') for k in('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS')]
AKAR=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(AKAR); sys.path.insert(0,AKAR)
import pickle,math,numpy as np,adegan as F,ruang,alat
from set_gua import bangun
GB=('gua','jauh','dinding','lantai','langit2','dekat','tebing','tebing_dekat')
def satu(s):
    a,b=next((a,b) for n,a,b in F.CUT if n==s); Q=bangun().Q; w,h=480,270; D=np.zeros((h,w,3),np.float32); Z=np.empty((h,w),np.float32); ud=ruang.Udara().siap(); H={}; T=np.linspace(a,b-1/60,9 if b-a>1 else 5)
    for t in T:
        q=F.FN[s](t); cam=alat.goyang(q['cam'],t,q.get('ayun',0.)).ukuran(w,h); hid=q.get('sembunyi',()); Z[:]=1e9; own=np.full((h,w),-1); L=[]
        for i,(g,O,U,V,tag,k) in enumerate(Q):
            if tag in hid: continue
            L.append((0 if tag in GB else 1,-(cam.R[2]@(O+U/2+V/2-cam.C)),i))
        for _,_,i in sorted(L): g,O,U,V,tag,k=Q[i]; Z0=Z.copy(); ruang.quad(D,Z,cam,g,O,U,V,ud,**k); own[Z!=Z0]=i
        for i,c in zip(*np.unique(own,return_counts=True)):
            if i>=0: H[int(i)]=max(H.get(int(i),0),c/(w*h))
    return s,H
if __name__=='__main__':
    from multiprocessing import Pool; S=[n for n,_,_ in F.CUT]; Q=bangun().Q
    with Pool(5) as p: H=dict(p.map(satu,S,chunksize=1))
    pickle.dump(H,open('_cache/ae/terlihat.pkl','wb')); al=set().union(*[set(k for k,v in h.items() if v>.0002) for h in H.values()]); print('dipakai',len(al),'dari',len(Q))
    from collections import Counter
    for s in S: q={k for k,v in H[s].items() if v>.0002}; print(s,len(q),dict(Counter(Q[i][4] for i in q)))
