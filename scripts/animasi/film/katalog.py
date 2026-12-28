"""Katalog semua block yang bisa ditaro: sambungan (st 2/5), mendatar (3/14), tegak (7), tempelan (4/9), satuan (1)."""
import sys,os,json,numpy as np; from PIL import Image,ImageDraw; from collections import Counter; from blok import *
bukan=('player_','st_','char')
PAKAI={20,37,107,129}   # baju, komponen, pet item, dll
def bisa(x):
    return x['id']%2==0 and not x['texture'].startswith(bukan) and x['action'] not in PAKAI and not x['name'].endswith('Seed') and x['spread_type'] and x['id'] not in(0,)
B=[x for x in DB.values() if bisa(x)]
# buang gambar kembar (item yang gambarnya sama persis)
lihat=set(); U=[]
for x in B:
    k=(x['texture'],x['tx'],x['ty'],x['spread_type'])
    if k in lihat: continue
    try: t=ubin(x['id'])
    except Exception: continue
    if t[...,3].max()==0: continue
    lihat.add(k); U.append(x)
if __name__=='__main__':
    print(len(B),len(U),Counter(x['spread_type'] for x in U)); print(Counter(x['action'] for x in U).most_common(30))
    os.makedirs('../katalog-block',exist_ok=True)
    kel={'sambung':[x for x in U if x['spread_type'] in(2,5,10)],'mendatar':[x for x in U if x['spread_type'] in(3,14,6)],'tegak-tempel':[x for x in U if x['spread_type'] in(7,4,9,8)],
         'satuan':[x for x in U if x['spread_type'] in(1,)]}
    for n,L in kel.items():
        L.sort(key=lambda x:x['id'])
        if n=='sambung': gw,gh,z,K,N=4,3,1,14,14*11
        elif n=='mendatar': gw,gh,z,K,N=4,1,1,14,14*24
        elif n=='tegak-tempel': gw,gh,z,K,N=1,3,1,40,40*14
        else: gw,gh,z,K,N=1,1,1,44,44*38
        cw,ch=gw*32+6,gh*32+15
        if n=='satuan': cw=42
        for h in range(0,len(L),N):
            S=L[h:h+N]; R=-(-len(S)//K); o=Image.new('RGB',(K*cw,R*ch),(78,86,100)); d=ImageDraw.Draw(o)
            for k,x in enumerate(S):
                G=np.full((gh,gw),x['id'])
                if n=='tegak-tempel' and x['spread_type'] in(4,9,8): G[:]=0; G[1]=x['id']
                try: A=susun(G)
                except Exception: continue
                im=Image.fromarray(A); X,Y=k%K*cw,k//K*ch; o.paste(im,(X+2,Y+12),im)
                d.text((X+1,Y),str(x['id'])+((' '+x['name'][:16]) if gw==4 else ''),fill='white')
            o.save(f'../katalog-block/{n}-{h//N+1}.png'); print(n,h//N+1,len(S),o.size)
