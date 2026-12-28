"""per-shot descriptions (_cache/ae/data) -> few comps: one per scene, one per person for the whole film (_cache/ae/data2).
python -X utf8 ae/gabung.py   (needs susun.py first). Nothing in data/ is changed"""
import os,sys,re,json,pickle; [os.environ.setdefault(k,'1') for k in('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS')]
AKAR=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(AKAR); sys.path[:0]=[AKAR,AKAR+'/ae']
import adegan as F, rangka
from kunci import sambung,geser,R
D='_cache/ae/data/'; D2='_cache/ae/data2/'; INFO=json.load(open('_cache/ae/info.json',encoding='utf8')); N=[n for n,_,_ in F.CUT]; RZ=32
ADEGAN=[('1 LARI DI KORIDOR','S1','S5'),('2 LOMPAT','S6','S8'),('3 PEGANGAN','S10','S24'),('4 SHADOW','S26','S31'),('5 DITARIK DAN SELAMAT','S33','S40')]
baca=lambda p: json.load(open(p,encoding='utf8'))
# ---- the set: small groups that always go together become one comp; tiny ones that only live in a few shots lie straight in the scene
SATU={'SET koridor':('lantai','langit-langit','atap','kolom','hiasan koridor','kecil','rantai'),'SET tebing':('tebing','tiang'),'SET jembatan patah':('jembatan patah','balok'),'SET seberang':('seberang','hiasan seberang')}
LEPAS=('SET depan','SET dinding dekat','SET tebing dekat','SET jembatan')
KE={'SET '+k:b for b,q in SATU.items() for k in q}
def set2():
    S={c['n']:c for c in baca(D+'set.json')}; U={}
    for n,c in S.items():
        if n in LEPAS: continue
        b=KE.get(n,n); U.setdefault(b,dict(c,n=b,L=[]))['L'].extend(c['L'])
    return list(U.values()),S
# ---- one person, whole film
def orang():
    J=[('RAEY','orang','Raey','penuh'),('MIA','orang','Mia','penuh'),('GENGGAMAN','lengan','Raey','genggam')]; O={q[0]:({},[]) for q in J}; tot=0; tanda=[]
    for s in N:
        o=pickle.load(open(f'_cache/ae/{s}.pkl','rb')); n0=o['n0']; tot=max(tot,o['n1']); tanda.append([n0,s]); T={}
        for f,L in enumerate(o['fr']):
            for j,k,d in L: T.setdefault((j,k),[]).append((f,d))
        for (j,k),E in T.items():
            if j in('orang','lengan'):
                for ju,jj,nm,_ in J:
                    if jj==j and nm==E[0][1]['nm']:
                        for f,d in E: assert n0+f not in O[ju][0]; O[ju][0][n0+f]=d['p']
            if j=='air':
                a=0
                for i in range(1,len(E)+1):
                    if i==len(E) or E[i][0]!=E[i-1][0]+1: Q=[d for _,d in E[a:i]]; m=Q[len(Q)//2]; np=rangka.np; O['RAEY' if k[1]=='Raey' else 'MIA'][1].append(dict(jalur=m['A'],besar=m['besar'],f=np.array([d['f'] for d in Q]),fd=np.array([d['fd'] for d in Q]),pos=np.array([d['pos'] for d in Q]),arah=np.array([d['arah'] for d in Q]),r=np.array([d['r'] for d in Q]),ada=[d['ada'] for d in Q],f0=n0+E[a][0],f1=n0+E[i-1][0]+1)); a=i
    C=[]; cut=[t for t,_ in tanda]
    for ju,_,nm,mode in J:
        P,air=O[ju]; ada=sorted(P); seg=[]; a=ada[0]
        for x,y in zip(ada,ada[1:]+[None]):
            if y!=x+1 or y in cut: seg.append((a,x+1)); a=y
        isi=[P[f] if f in P else None for f in range(tot)]; akhir=P[ada[0]]
        for f in range(tot): akhir=isi[f] or akhir; isi[f]=akhir
        rangka.SEG=(tot,seg); c=rangka.rig(nm,isi,0,INFO,RZ,ju,0,mode,sorted(air,key=lambda q:q['f0'])); rangka.SEG=None
        c['tanda']=[t for t in tanda if any(a<=t[0]<b for a,b in seg)]; C.append(c); print(ju,'layer',len(c['L']),'potongan',len(seg),'kunci',json.dumps(c).count('], ['))
    return C,tot
# ---- scenes
SEKALI=re.compile(r'^(pecahan|debu|pecah$|percik|ledakan|petir|benda|air mata jatuh)')                          # one piece of rubble = one layer; these are not joined over shots
ANIM=('s','rx','ry','r','op','tm','hadapY','i','zoom')                                                          # numbers that may change from shot to shot
def waktu(e,g):
    """(time+c) or (time+c/60) in an expression, moved by g frames"""
    if isinstance(e,dict): return {k:waktu(v,g) for k,v in e.items()}
    if isinstance(e,list): return [waktu(v,g) for v in e]
    return re.sub(r'\(time\+([\d.]+)(/60)?\)',lambda m: f'(time+{R(float(m[1])-g,4)}/60)' if m[2] else f'(time+{R(float(m[1])-g/60,4)})',e)
def siap(l,s,g,n):
    """layer of a shot -> (key, layer) with names, expressions and sizes that no longer depend on the shot"""
    l=dict(l); m=re.match(r'(RAEY|MIA|GENGGAMAN) S\w+$',l['n']); nm=l['n']
    if m: rz=json_w[l['src']]/60; l['n']=nm=l['src']=m[1]; l['a']=[R(v*RZ/rz) for v in l['a']]; l['s']=skala(l['s'],rz/RZ); l['ikut']=1
    if l['t']=='c' and l['n'] in KE: l['n']=l['src']=nm=KE[l['n']]
    if nm.startswith('LAMPU') : l['n']=nm='LAMPU '+nm.split()[2]
    for k in('ex','extm','exi','bez'):
        if k in l: l[k]=waktu(l[k],g)
    if nm=='LATAR': l['fx']=[dict(m='ADBE Fill',n='warna',v={3:l.pop('col')})]; l['col']=[0,0,0]
    l.pop('f',None); l['_']=(l.pop('in',0)+g,l.pop('out',n)+g)
    ciri={k:v for k,v in l.items() if k not in ANIM+('p','a','ket','_','slider','fx','jk','i')+(('col',) if l['t']=='lampu' else ())+(('bay',) if l['t']!='lampu' else ())}; ciri['fx']=[(x['m'],x['n'],sorted(x['v'])) for x in l.get('fx',[])]; ciri['ada']=[k for k in('hadapY','slider','tm') if k in l]
    return json.dumps(ciri,sort_keys=True),l
def skala(d,q):
    f=lambda v: [R(v[0]*q,4),R(v[1]*q,4),v[2]]
    if not isinstance(d,dict): return f(d)
    return {'k':[[a,f(v),[x[0]*q,x[1]*q,x[2]],[y[0]*q,y[1]*q,y[2]]] for a,v,x,y in d['k']]}
json_w={}
def gabungin(Q,n):
    """the same layer in several shots: Q = [layer, ...] in order of time -> one layer. n: length of the scene"""
    o=dict(Q[0]); T=[l['_'] for l in Q]; gs=[l['g'] for l in Q]; J=lambda A: sambung([(a,b,geser(v,g)) for (a,b),g,v in zip(T,gs,A)],.5)
    for k in ANIM:
        if any(k in l for l in Q): o[k]=J([l.get(k,100 if k=='op' else 0) for l in Q])
    sela=[(b1,a2) for (_,b1),(a2,_) in zip(T,T[1:]) if a2>b1]
    if sela and not('ex' in o and 'op' in o['ex']):                                                            # off in the shots between
        k='i' if o['t']=='lampu' else 'op'; W=[]
        for i,(l,(a,b)) in enumerate(zip(Q,T)):
            W.append((a,b,geser(l.get(k,100),gs[i])))
            if i+1<len(T) and T[i+1][0]>b: W.append((b,T[i+1][0],0))
        o[k]=sambung(W,.5)
    if 'p' in o: o['p']=[J([l['p'][i] for l in Q]) for i in range(len(o['p']))]
    if 'a' in o:
        if all(l['a']==o['a'] for l in Q) and not any(isinstance(v,dict) for v in o['a']): pass
        else: o['a']=tegak([(a,b,[geser(v,g) for v in l['a']]) for (a,b),g,l in zip(T,gs,Q)])
    if 'slider' in o: o['slider']=[[s[0],J([l['slider'][i][1] for l in Q])] for i,s in enumerate(o['slider'])]
    if 'fx' in o: o['fx']=[dict(x,v={p:J([l['fx'][i]['v'][p] for l in Q]) for p in x['v']}) for i,x in enumerate(o['fx'])]
    if o['t']=='lampu':
        if o.get('jenis')!='ambient' : o['jk']=J([l['jk'] for l in Q])
        o['col']=J([l['col']+[1] for l in Q])
    if any(l.get('bay') for l in Q): o['bay']=max(l.get('bay',0) for l in Q)
    a,b=T[0][0],T[-1][1]; o.pop('_'); o.pop('g')
    if (a,b)!=(0,n): o['in'],o['out']=a,b
    return o
def tegak(W):
    """anchors that jump: whole vectors with hold keys"""
    K=[]
    for j,(a,b,v) in enumerate(W):
        t=sorted({a}|{k[0] for x in v if isinstance(x,dict) for k in x['h']}); at=lambda x,f: x if not isinstance(x,dict) else [w for g,w in x['h'] if g<=f][-1] if x['h'][0][0]<=f else x['h'][0][1]
        for f in t: q=[f-.5 if f==a and j else f,[at(x,f) for x in v]]; K.append(q) if not K or K[-1][1]!=q[1] else None
    return {'h':K} if len(K)>1 else K[0][1]
def adegan(judul,A,tot):
    B={s:baca(D+s+'.json') for s in A}; g0=B[A[0]][-1]['n0']; n=sum(B[s][-1]['f'] for s in A); G={}; urut=[]
    for s in A:
        for c in B[s][:-1]: json_w[c['n']]=c['w']
    for s in A:
        c=B[s][-1]; g=c['n0']-g0; hit={}; L=[]
        for l in c['L']:
            if l['t']=='c' and l['n'] in LEPAS: L+=[dict(x,n='SET '+x['n'].replace('_',' ')) for x in ISI[l['n']]['L']]
            elif l['t']=='c' and l['n'] in KE:                                                              # one of the group is enough; the one that gave the group its name wins
                i=next((i for i,x in enumerate(L) if x['t']=='c' and KE.get(x['n'])==KE[l['n']] and bool(x.get('fx'))==bool(l.get('fx'))),None)
                if i is None: L.append(l)
                elif l['n']==KE[l['n']]: L[i]=l
            else: L.append(l)
        for l in L:
            k,q=siap(l,s,g,c['f']); q['g']=g; i=hit[k]=hit.get(k,0)+1; k=(k,i)
            if SEKALI.match(q['n']): k=(k,s); q['ket']=(q['ket']+' / ' if q.get('ket') else '')+s
            if k not in G: G[k]=[]; urut.append(k)
            G[k].append(q)
    # order from the bottom up: background, the flattened far set, near set, everything in 3D (as it came), front lights, camera, flat layers, lamps
    def kelas(q):
        if q['n']=='LATAR': return 0
        if q['n'].startswith('SET'): return 1 if q.get('fx') else 2
        if q['t']=='lampu': return 9
        if q['n'] in('RIG KAMERA','KAMERA'): return 6
        if q['t']=='c' and not q.get('d3'): return 7
        if q.get('atas'): return 5
        return 4
    URUT=['gua 1 paling belakang','gua 2','gua 3','gua 4 rantai','jauh','hiasan relung','dinding','seberang dinding','seberang']; tempat={k:i for i,k in enumerate(urut)}
    urut.sort(key=lambda k:(lambda q:(kelas(q),URUT.index(q['n'][4:]) if kelas(q)==1 else 0,tempat[k]))(G[k][0])); L=[]; dipakai={}
    for k in urut:
        o=gabungin(G[k],n); nm=o['n']; h=dipakai[nm]=dipakai.get(nm,0)+1
        if h>1: o['n']=f'{nm} ({h})'
        if o.pop('ikut',0): o['mulai']=-g0
        if o['t']=='c' and o['n'].endswith('MELAYANG'): o['mulai']=G[k][0]['g']
        if re.match(r'pecahan|debu|asap',nm): o['shy']=1
        o['label']=9 if nm in('RAEY','MIA','GENGGAMAN') else 8 if o['t']=='lampu' else 2 if nm in('RIG KAMERA','KAMERA') else 13 if nm.startswith('SET') else 15 if o.get('shy') else 5 if o.get('mode')=='add' else 11; L.append(o)
    mb=sorted(m for s in A for m in [B[s][-1]['mb']]*B[s][-1]['f'])[n//2]
    return dict(n='ADEGAN '+judul,w=1920,h=1080,f=n,fold='ADEGAN',L=L,bg=B[A[0]][-1]['bg'],mb=mb,utama=1,n0=g0,tanda=[[B[s][-1]['n0']-g0,s] for s in A])
if __name__=='__main__':
    os.makedirs(D2,exist_ok=True); W=lambda n,C: json.dump(C,open(D2+n+'.json','w',encoding='utf8'))
    C,ISI=set2(); W('set',C); O,tot=orang(); W('orang',O); M=baca(D+'master.json')[0]; L=[l for l in M['L'] if l['t']!='c']; m=[]
    for i,(j,a,b) in enumerate(ADEGAN):
        c=adegan(j,N[N.index(a):N.index(b)+1],tot); W(f'adegan{i+1}',[c]); m.append(dict(t='c',n=c['n'],src=c['n'],mulai=c['n0'],a=[960,540],p=[960,540])); x=[l for l in c['L'] if not l.get('shy')]; print(c['n'],c['f'],'layer',len(c['L']),'yang kelihatan di timeline',len(x),'lampu',sum(l['t']=='lampu' for l in c['L']),'mb',c['mb'],'kunci',json.dumps(c).count('], ['))
    M['fold']='MASTER'; M['L']=m+L; M['tanda']=[[c['mulai'],c['n']] for c in m]; W('master',[M]); print('comp',len(C)+len(O)+len(m)+1,[c['n'] for c in C])
