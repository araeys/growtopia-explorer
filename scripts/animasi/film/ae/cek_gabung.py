"""is every layer of data/ still there, with the same numbers on every frame, in data2/? Also between the frames (motion blur looks there). python -X utf8 ae/cek_gabung.py"""
import os,sys,re,json; AK=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(AK); sys.path[:0]=[AK,AK+'/ae']
import numpy as np, gabung as G, bisect
from collections import defaultdict
from kunci import nilai as _n
b=G.baca; F=np.array
def nilai(d,f):
    if isinstance(d,dict):
        K=d.get('k') or d['h']; i=max(0,bisect.bisect_right([k[0] for k in K],f)-1)
        if 'h' in d: return K[i][1]
        return _n({'k':K[i:i+2]},f)
    return d
S={n:b(G.D+n+'.json') for n in G.N}; A=[b(G.D2+f'adegan{i+1}.json')[0] for i in range(5)]; O={c['n']:c for c in b(G.D2+'orang.json')}; besar=defaultdict(lambda:(0,'')); hilang=[]; jumlah=0
def beda(k,x,y,info):
    global jumlah; jumlah+=1; d=float(np.abs(F(x,float)-F(y,float)).max()) if np.shape(x)==np.shape(y) else 1e9
    if d>besar[k][0]: besar[k]=(d,info)
def aktif(l,f,n): return l.get('in',0)<=f<l.get('out',n)
for c in A:
    for g,s in c['tanda']:
        o=S[s][-1]; n=o['f']; W={x['n']:x['w'] for x in S[s][:-1]}; calon=defaultdict(list)
        for l in c['L']: calon[re.sub(r' \(\d+\)$','',l['n'])].append(l)
        terpakai=set()
        for l0 in o['L']:
            if l0['t']=='c' and l0['n'] in G.LEPAS or G.SEKALI.match(l0['n']): continue                      # rubble is compared as a whole at the end
            if l0['n'] in G.KE and l0['n']!=G.KE[l0['n']] and any(x['n']==G.KE[l0['n']] and bool(x.get('fx'))==bool(l0.get('fx')) for x in o['L']): continue
            G.json_w.update(W); _,l=G.siap(l0,s,g,n); a,e=l['_']; fr=sorted({a,a+1,(a+e)//2,e-1}|set(range(a,e,max(1,(e-a)//9)))); best=None
            for m in calon[l['n']]:
                if (id(m) in terpakai and l0['n'] not in G.KE) or m['t']!=l['t'] or m.get('src')!=l.get('src') or not all(aktif(m,f,c['f']) for f in fr): continue
                q=0. if 'p' not in l else sum(float(np.abs(F([nilai(v,f) for v in m['p']],float)-F([nilai(G.geser(v,g),f) for v in l['p']],float)).max()) for f in fr[::3])
                if l['t']=='lampu' and l.get('jenis')!='ambient': q+=abs(nilai(m['i'],fr[1])-nilai(G.geser(l['i'],g),fr[1]))
                if l['t']!='lampu': q+=sum(abs(nilai(m.get('op',100),f)-nilai(G.geser(l.get('op',100),g),f)) for f in fr)+(sum(abs(nilai(m['tm'],f)-nilai(G.geser(l['tm'],g),f)) for f in fr) if 'tm' in l and 'tm' in m else 0)
                if best is None or q<best[0]: best=(q,m)
            if best is None: hilang.append((s,l0['n'])); continue
            m=best[1]; terpakai.add(id(m))
            for f in fr:
                for dt in(0,-.25,.25):
                    t=f+dt; tt=max(t,a) if dt<0 and f==a else min(t,e-1) if dt>0 and f==e-1 else t; I=f'{s} {l0["n"]} f{t-g}'; v=lambda d: nilai(G.geser(d,g),t)
                    for k in G.ANIM:
                        if k in l or k in m:
                            x=l.get(k,100 if k=='op' else 0); beda(k,v(x),nilai(m.get(k,100 if k=='op' else 0),t),I)
                    if 'p' in l: beda('p',[v(x) for x in l['p']],[nilai(x,t) for x in m['p']],I)
                    if 'a' in l: beda('a',[v(x) for x in l['a']],nilai(m['a'],t) if isinstance(m['a'],dict) else m['a'],I)
                    for x,y in zip(l.get('slider',[]),m.get('slider',[])): beda('slider '+x[0],v(x[1]),nilai(y[1],t),I)
                    for x,y in zip(l.get('fx',[]),m.get('fx',[])):
                        for p in x['v']: beda('fx '+x['n'],v(x['v'][p]),nilai(y['v'][p] if p in y['v'] else y['v'][str(p)],t),I)
                    if l['t']=='lampu': beda('col',l['col'],(lambda z:z[:3])(nilai(m['col'],t)),I); beda('jk',l.get('jk',0),nilai(m.get('jk',0),t),I)
            for k in('ex','extm','exi','bez'):
                if json.dumps(l.get(k))!=json.dumps(m.get(k)): hilang.append((s,l0['n'],k))
        # nothing of another shot may be visible here
        for m in c['L']:
            if id(m) in terpakai or G.SEKALI.match(re.sub(r' \(\d+\)$','',m['n'])): continue
            for f in(g,g+n//2,g+n-1):
                if aktif(m,f,c['f']) and nilai(m['i'] if m['t']=='lampu' else m.get('op',100),f)>0 and not(m['n'].startswith('SET') and m['t']=='f') and not('ex' in m and 'op' in m['ex']): hilang.append((s,'KELEBIHAN',m['n'])); break
def kan(l,g,n):
    f=lambda d: [[k[0]+g,k[1]] for k in (d.get('k') or d['h'])] if isinstance(d,dict) else d
    return json.dumps([l['src'],l.get('in',0)+g,l.get('out',n)+g,[f(x) for x in l['p']],f(l['s']),f(l.get('op',100)),f(l.get('tm',0)),f(l.get('r',0))])
from collections import Counter
for c in A:
    lama=Counter(kan(l,g,S[s][-1]['f']) for g,s in c['tanda'] for l in S[s][-1]['L'] if G.SEKALI.match(l['n'])); baru=Counter(kan(l,0,c['f']) for l in c['L'] if G.SEKALI.match(re.sub(r' \(\d+\)$','',l['n']))); print(c['n'],'pecahan dll.',sum(lama.values()),sum(baru.values()),'beda',sum(((lama-baru)+(baru-lama)).values()))
print('scene: angka dibandingin',jumlah); [print(f'  {k}: beda paling besar {v[0]:.4f}  {v[1]}') for k,v in sorted(besar.items())]; print('masalah',len(hilang),hilang[:20])
besar.clear(); hilang.clear(); jumlah=0
for s in G.N:
    n0=S[s][-1]['n0']
    for c in S[s][:-1]:
        nm=c['n'].split()[0]; q=c['w']/60/G.RZ; M={l['n']:l for l in O[nm]['L']}; n=c['f']; lay=[l for l in S[s][-1]['L'] if l['n']==c['n']][0]; a,e=lay.get('in',0),lay.get('out',n)
        for l in c['L']:
            if l['n'].startswith('air mata'):
                m=[x for x in O[nm]['L'] if x['n'].split()[-1]==l['n'].split()[-1] and x['n'].startswith('air mata') and x['in']==l['in']+n0 and x['out']==l['out']+n0]; m=[x for x in m if json.dumps(x.get('titik'))==json.dumps(l.get('titik'))]
                if not m: hilang.append((c['n'],l['n'])); continue
                m=m[0]
            elif l['n'] not in M: hilang.append((c['n'],l['n'])); continue
            else: m=M[l['n']]
            for f in range(a,e,max(1,(e-a)//25)):
                t=f+n0; I=f'{c["n"]} {l["n"]} f{f}'; v=lambda d: nilai(d,f)
                if not a<=f<e: continue
                ak=l['n']=='AKAR'
                for k in('s','rx','ry','r','op','redup','ayun','ujung'):
                    if k in l or k in m: std=100 if k in('op','s') else 0; x=v(l[k]) if k in l else std; y=nilai(m[k],t) if k in m else std; x=F(x,float)/(q if ak and k=='s' else 1); y=F(y,float); y=x+((y-x+180)%360-180) if k=='r' else y; beda(k,np.broadcast_to(x,y.shape) if x.ndim==0 else x,np.broadcast_to(y,x.shape) if y.ndim==0 else y,I)
                if 'p' in l: beda('p',F([v(x) for x in l['p']],float)/(q if ak else 1),[nilai(x,t) for x in m['p']],I)
                beda('a',l.get('a',[0,0]),m.get('a',[0,0]),I)
                x,y=l.get('tm',0),m.get('tm',0); beda('tm (gambar ke-)',int(v(x)),int(nilai(y,t)),I)
                if l.get('src','')+(' darah' if 'tangan-kanan' in l.get('src','') and nm!='MIA' and not l['src'].endswith('darah') and m['src'].endswith('darah') else '')!=m.get('src',''): hilang.append((c['n'],l['n'],l['src'],m['src']))
print('orang: angka dibandingin',jumlah); [print(f'  {k}: beda paling besar {v[0]:.4f}  {v[1]}') for k,v in sorted(besar.items())]; print('masalah',len(hilang),sorted(set((h[1],*h[2:]) for h in hilang)),hilang[:6])
