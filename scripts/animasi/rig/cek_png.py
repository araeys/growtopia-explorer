"""The exported PNG files themselves: eyelids inside the head, every layer present, no mouth bigger than in the films."""
import sys,os,numpy as np
from PIL import Image
P=sys.argv[1]; bad=0; load=lambda f: np.array(Image.open(f).convert('RGBA'))[...,3]
for n in sorted(os.listdir(P)):
    d=f'{P}/{n}'
    if n.startswith('_') or n in('pupil','gerak') or not os.path.isdir(d): continue
    top=[f for f in os.listdir(d) if f.endswith('.png')]; g=lambda k: load(next(f'{d}/{f}' for f in top if f.endswith(f' {k}.png')))
    s=(g('Head')>0)|(g('Mata Putih')>0); r=int(((g('TutupMata')>0)&~s).sum())+sum(int(((load(f'{d}/Ekspresi/{f}')>0)&~s).sum()) for f in os.listdir(d+'/Ekspresi') if 'kelopak' in f); bad+=r; u=16 if n=='Evelyn' else 8
    for q in('Mulut','Ekspresi'):
        for f in os.listdir(f'{d}/{q}'):
            if q=='Mulut' or ('mulut' in f and 'gembung' not in f):
                ys,xs=np.where(load(f'{d}/{q}/{f}')>40); w=(xs.max()+1-xs.min())/u; h=(ys.max()+1-ys.min())/u; lim=8.2 if 'nyengir' in f else 5.9
                if w>lim or h>3.5: bad+=1; print('  KEBESARAN',n,f,w,h)
    print(f'{n:12}{len(top):3} layer {len(os.listdir(d+"/Ekspresi")):3} ekspresi {len(os.listdir(d+"/Mulut"))} mulut, keluar kepala: {r}')
sys.exit(bool(bad))
