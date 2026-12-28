from cast import *
from sleeve import sleeve,info
def flat(n,sk,shade):
    im=base(n); a=np.array(im); a[a[...,3]>0,:3]=shade; return tint(Image.fromarray(a),sk)
def game(tone,ids):
    """same order as the page"""
    sk=C[tone]; c=Image.new('RGBA',(96,96)); eq={M[i]['slot']:M[i] for i in ids}
    for l in (base('Tangan Kanan',sk),sleeve(ids,'kanan'),base('Kaki Kiri',sk),base('Kaki Kanan',sk),base('Body',sk),base('Bola Mata'),base('Pupil'),flat('Tutup Mata',sk,230),base('Head Bolong',sk),flat('Mulut',sk,120)): c.alpha_composite(l)
    for s in ORDER:
        if s in eq: [c.alpha_composite(l) for l in item_layers(eq[s])]
    c.alpha_composite(base('Tangan Kiri',sk)); c.alpha_composite(sleeve(ids,'kiri')); return c
def cut(im,f):
    a=np.array(im); y,x=np.mgrid[0:96,0:96]; a[~f(x-PAD,y-PAD)]=0; return Image.fromarray(a)
def stack(*L):
    c=Image.new('RGBA',(96,96)); [c.alpha_composite(l) for l in L if l]; return c
ELBOW=23; ANKLE=28  # pixel rows where the arm and the leg bend
LEGS={'kiri':(7,14),'kanan':(19,25)}  # columns that move with a leg; the crotch between them stays on the hips
def leg_area(x,y,side):
    """trouser pixels that move with this leg; lower down there is no crotch left"""
    x0,x1=LEGS[side]; half=(x<17) if side=='kiri' else (x>=17)
    return (y>=25)&half&((y>=ANKLE)|((x>=x0)&(x<x1)))
# extra pieces that swing on their own: slot, name, pixels, pivot
SPLIT={'Tunas':('Hat','bunga',lambda x,y:y<-3,(17,-3)),'Zela':('Hair','kepang',lambda x,y:(x<9)&(y>=5),(3,5))}
KEEP ={'Tunas':lambda x,y:y>=-4,'Zela':lambda x,y:~((x<9)&(y>=6))}
def build(name,tone,ids):
    sk=C[tone]; eq={M[i]['slot']:item_layers(M[i]) for i in ids}; P_={}
    one=lambda s: eq[s][0] if s in eq else None
    for side,src in(('kiri','Tangan Kiri'),('kanan','Tangan Kanan')):  # same cut as Ray's TanganAtas / TanganBawah
        a=stack(base(src,sk),sleeve(ids,side)); m0={'kiri':8,'kanan':23}[side]; nub=lambda x,r,y: (y==r)&(x>=m0)&(x<=m0+1)
        P_[f'tangan-{side}-atas']=cut(a,lambda x,y:(y<=22)|nub(x,23,y)); P_[f'tangan-{side}-bawah']=cut(a,lambda x,y:(y>=22)|nub(x,21,y))
    pants=one('Pants'); shoes=eq.get('Feet',[None,None]); hip=pants
    if pants:
        hip=cut(pants,lambda x,y:(y<=26)|((y==27)&~leg_area(x,y,'kiri')&~leg_area(x,y,'kanan')))
    for k,(side,src) in enumerate((('kiri','Kaki Kiri'),('kanan','Kaki Kanan'))):
        cloth=cut(pants,lambda x,y:leg_area(x,y,side)) if pants else None
        whole=stack(base(src,sk),cloth,shoes[k]); P_[f'sepatu-{side}']=cut(whole,lambda x,y:y>=ANKLE)
        a=np.array(cut(whole,lambda x,y:y<=ANKLE)); r=a[PAD+ANKLE]; r[r[:,3]<255]=0; P_[f'kaki-{side}']=Image.fromarray(a)
    P_['badan']=stack(base('Body',sk),hip,one('Shirt'))
    P_['aksesoris']=one('Chest')
    P_['bola-mata']=base('Bola Mata'); P_['pupil']=base('Pupil'); P_['kelopak-mata']=flat('Tutup Mata',sk,230); P_['kepala']=base('Head Bolong',sk); P_['mulut']=flat('Mulut',sk,120)
    P_['muka']=one('Face'); P_['rambut']=one('Hair'); P_['topi']=one('Hat')
    if name in SPLIT:
        slot,extra,f,_=SPLIT[name]; src=one(slot); P_[extra]=cut(src,f); P_['topi' if slot=='Hat' else 'rambut']=cut(src,KEEP[name])
    return {k:v for k,v in P_.items() if v is not None}
# back to front
Z=['tangan-kanan-atas','tangan-kanan-bawah','kaki-kanan','sepatu-kanan','kaki-kiri','sepatu-kiri','badan','bola-mata','pupil','kelopak-mata','kepala','mulut','aksesoris','muka','kepang','rambut','bunga','topi','tangan-kiri-atas','tangan-kiri-bawah']
def flatten(p): return stack(*[p[z] for z in Z if z in p])
if __name__=='__main__':
    out=Image.new('RGB',(12*150,3*180),(58,64,88))
    for k,(n,t,tone,ids) in enumerate(ALL):
        a=game(tone,ids); b=flatten(build(n,tone,ids)); d=np.any(np.array(a)!=np.array(b),axis=2)&((np.array(a)[...,3]>0)|(np.array(b)[...,3]>0)); ys,xs=np.where(d)
        print(f'{n:12}{d.sum():4} beda',sorted(set(zip((xs-PAD).tolist(),(ys-PAD).tolist())))[:14], list(build(n,tone,ids))[7:])
        for r,im in enumerate((a,b,Image.fromarray(np.dstack([np.where(d,255,0)]*2+[np.zeros_like(d,int),np.where(d,255,0)]).astype('uint8'),'RGBA'))): im=im.crop((23,14,73,66)).resize((150,156),0); out.paste(im,(k*150,r*180+10),im)
    out.save(T+'diff.png')
