"""Every character as named layers: (premultiplied pixels, px per game pixel, x, y in game pixels)."""
from parts import *
import assets as A
from pupil import pupil
def part(im,sp):
    s,ox,oy=sp; a=np.array(im).astype(np.float32); ys,xs=np.where(a[...,3]>0)
    if not len(ys): return None
    k=s//8; y0,x0=max(0,ys.min()//s*s-s),max(0,xs.min()//s*s-s); a=a[y0:ys.max()+1+s,x0:xs.max()+1+s]; a[...,:3]*=a[...,3:]/255
    return a,s,x0/s-ox,y0/s-oy
def from96(im): return part(im.resize((96*8,96*8),0),(8,PAD,PAD))
def face(D,tone,iris,sp,lids=None):
    """Ray's faces, mouths and pupils in this skin tone"""
    f=lambda a: part(A.big(A.retint(a,tone)),A.FRANK)
    for n,(L,(dy,_)) in A.FACES.items():
        for k,a in L.items():
            if a[...,3].any(): D[f'{k}:{n}']=f(A.under(a) if k=='lid' else a)
        D['dy:'+n]=dy
    for v,a in A.MOUTHS.items(): D['say:'+v]=f(a)
    *cs,size=A.CENTRES[sp[0]]; p=np.array(pupil(A.WARNA[iris],2)).astype(np.float32)
    for k,(x,y) in enumerate(cs,1): D[f'pupil{k}']=(p,32/size,x-size/2,y-size/2)
    def soft(n,to): a=np.array(pupil(A.WARNA[iris],1,n).resize((to,to),0)).astype(np.float32); a[...,:3]*=a[...,3:]/255; return a
    D['pupil:kecil']=soft('normal',80),soft('kecil',80); D['pupil:besar']=soft('besar',96),soft('besar',96)
    D['kelopak']=lids or f(A.wider(A.LID)); D['lidslide']=lids is not None
def cut_im(im,box,s):
    """keep one box, given in px of the image's own grid"""
    a=np.array(im); m=np.zeros(a.shape[:2],bool); x0,y0,x1,y1=[v*s for v in box]; m[y0:y1,x0:x1]=1; a[~m]=0; return Image.fromarray(a)
def shifted(im,dx): c=Image.new('RGBA',im.size); c.paste(im,(dx,0)); return c
def legs(D,side,im,sp):
    s,ox,oy=sp; a=np.array(im); r=(ANKLE+oy)*s; u=a.copy(); u[r+s:]=0; lo=a.copy(); lo[:r]=0; D[f'kaki-{side}']=part(Image.fromarray(u),sp); D[f'sepatu-{side}']=part(Image.fromarray(lo),sp)
def arms(D,up,low,sp):
    for side,dx in(('kiri',0),('kanan',15)): D[f'tangan-{side}-atas']=part(shifted(up,dx*sp[0]),sp); D[f'tangan-{side}-bawah']=part(shifted(low,dx*sp[0]),sp)
def frank(hero=False):
    g=lambda n: A.art(f'Frank Set/{n}.png'); sp=A.FRANK; D={}
    if hero: arms(D,g('HeroMode/HeroTanganAtas'),g('HeroMode/HeroTanganBawah'),sp); legs(D,'kiri',g('HeroMode/Hero KakiLeft'),sp); legs(D,'kanan',g('HeroMode/HeroKakiRight'),sp); D['badan']=part(g('HeroMode/BodyHero'),sp)
    else: arms(D,g('TanganAtas'),g('TanganBawah'),sp); legs(D,'kiri',g('Sandal Kiri'),sp); legs(D,'kanan',g('SandalKanan'),sp); D['badan']=part(g('Body'),sp)
    D['mata']=part(g('Mata Putih'),sp); D['kepala']=part(g('Head'),sp); face(D,'#ffceb4','cokelat',sp)
    for i in range(1,8): D[f'helai{i}']=part(g(f'AnimeHair ({i})'),sp)
    # root of every strand, how far it swings, and its delay
    D['strands']={1:((17,4),0,0),2:((9,0),1.2,.25),3:((13.5,-1.5),.7,.12),4:((17,-6.5),1.0,.18),5:((25,-4.5),1.3,.3),6:((22.5,-1.5),.6,.08),7:((29,5.5),1.1,.22)}; return D
def evelyn():
    g=lambda n: A.art(f'Evelyn.png/{n}.png'); sp=A.EVELYN; D={}
    arms(D,g('Hand Atas Evelyn'),g('Hand Bawah Evelyn'),sp); legs(D,'kiri',g('Left Leg Evelyn'),sp); legs(D,'kanan',g('Right Leg Evelyn'),sp)
    D['badan']=part(g('Body Evelyn'),sp); D['mata']=part(g('Mata Putih Evelyn'),sp); D['kepala']=part(g('Head Evelyn'),sp)
    face(D,'#ffe9c8','navy',sp,part(A.tall(g('Mata TutupEvelyn')),sp)); h=g('Hair Cut Evelyn')
    D['helai1']=part(cut_im(h,(0,0,18,36),16),sp); D['helai2']=part(cut_im(h,(18,0,31,36),16),sp); D['kacamata']=part(g('Glasses Evelyn'),sp)
    D['strands']={1:((9.5,3),.9,.15),2:((27,2.5),.9,.22)}; D['poni']=D['jas']=True; return D
IRIS={'Tunas':'hijau','Pingo':'biru','Bara':'merah','Zela':'ungu','Kapten Boko':'teal','Pipo':'biru muda','Nana':'cokelat','Tanu':'emas','Dimas':'cokelat','Sasa':'hazel','Pak Harun':'abu','Miko':'cokelat'}
# Kapten Boko's mouth has to sit in the gap of his beard, Pipo's goes over his face paint
FIX={'Kapten Boko':{'geser':(2.2,1.2)},'Pipo':{'mulutdepan':True}}
def mine(name,tone,ids):
    P_=build(name,tone,ids); D={k:from96(v) for k,v in P_.items() if k not in('bola-mata','pupil','kelopak-mata','mulut')}
    D['mata']=part(A.big(A.WHITE),A.FRANK); face(D,C[tone],IRIS[name],A.FRANK); D['strands']={}; D.update(FIX.get(name,{}))
    return D
CAST={'Frank':frank,'Frank Hero':lambda: frank(True),'Evelyn':evelyn,**{n:(lambda n=n,t=t,i=i: mine(n,t,i)) for n,_,t,i in ALL}}
