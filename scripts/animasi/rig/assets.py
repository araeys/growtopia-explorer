"""Ray's own animation PNGs (416x416, 8 px per game pixel; Evelyn 496x576, 16 px) as layers for any character."""
import os
import numpy as np
from PIL import Image
from pupil import pupil,iris,detail
ART=os.environ.get('GT_ASET',os.path.abspath(os.path.dirname(__file__)+'/../../../data/animasi/aset')).replace(os.sep,'/').rstrip('/')+'/'
FRANK=(8,9,15); EVELYN=(16,0,4)  # px per game pixel, player origin on the canvas in game pixels
TONE7=np.array([255,206,180.])   # the skin tone Ray's face PNGs are painted in
def art(f): return Image.open(ART+f).convert('RGBA')
def small(im,sp=FRANK):
    """back to one pixel per game pixel, on a 52x52 canvas"""
    s=sp[0]; return np.array(im)[s//2::s,s//2::s].copy()
def skin_factor(a):
    f=a[...,0]/255.; ok=(np.abs(a[...,:3]-f[...,None]*TONE7).max(-1)<=5)&(a[...,3]>0); return f,ok
def retint(a,hexc):
    """only pixels that are a shade of the skin follow the new tone; a blush keeps part of its own pink"""
    t=np.array([int(hexc[i:i+2],16) for i in(1,3,5)]); f,ok=skin_factor(a); o=a.copy(); o[ok,:3]=np.round(f[ok][:,None]*t).clip(0,255)
    c=a[...,:3].astype(float); pink=~ok&(a[...,3]>0)&(c[...,0]-c[...,1]>45); k=np.where(c[...,0]-c[...,1]>100,.5,0)[...,None]
    o[pink,:3]=np.round(c*k+c/TONE7*t*(1-k)).clip(0,255)[pink]; return o
def wider(a):
    """one pixel more on both sides so closing leaves no gap, but never past the edge of the head"""
    b=np.maximum(np.maximum(a,np.roll(a,1,1)),np.roll(a,-1,1)); b[(HEAD[...,3]==0)&(WHITE[...,3]==0)]=0; return b
def tall(im):
    """Evelyn's lid is only as tall as the resting eye: grow the skin up and sideways, so closing it leaves no gap"""
    a=np.array(im); y=np.where(a[...,3]>0)[0].min(); a[y-48:y]=a[y]
    for d in(-6,6): b=np.roll(a,d,1); m=(a[...,3]==0)&(b[...,3]>0); a[m]=b[m]
    return Image.fromarray(a)
def under(a):
    """grow a lid one pixel under the head, so no gap shows when the head turns"""
    o=a.copy()
    for dy,dx in((0,1),(0,-1),(1,0),(-1,0)): b=np.roll(a,(dy,dx),(0,1)); m=(o[...,3]==0)&(b[...,3]>0)&(HEAD[...,3]>0); o[m]=b[m]
    return o
def big(a,s=8): return Image.fromarray(a.repeat(s,0).repeat(s,1))
NAMES={1:'normal',2:'teriak',3:'males',4:'hmm',5:'malu',6:'malu-senyum',7:'kedip-mata',8:'licik',9:'jahat',10:'gembung',11:'nyengir',12:'nyengir-lirik-atas'}
HEAD=small(art('Frank Set/Head.png')); WHITE=small(art('Frank Set/Mata Putih.png')); LID=small(art('Frank Set/TutupMata.png')); LID[...,:3][LID[...,3]>0]=LID[LID[...,3]>0][0,:3]
def split(n):
    """one face -> lids inside the eye holes, brows, blush, mouth, and how far the pupils moved"""
    a=small(art(f'Emotions/{n}.png')); solid=HEAD[...,3]>0; y,x=np.mgrid[0:52,0:52]; gy=y-15
    rgb=a[...,:3].astype(int); grey=(rgb.max(-1)-rgb.min(-1)<=12); dark=grey&(rgb.max(-1)<60); light=grey&(rgb.min(-1)>200)
    diff=solid&np.any(np.abs(rgb-HEAD[...,:3].astype(int))>3,axis=-1); hole=~solid&(a[...,3]>0)
    pink=diff&(rgb[...,0]-rgb[...,1]>60)&(rgb[...,2]>rgb[...,1])
    mouth=diff&~pink&((gy>=10)|dark|light); brow=diff&~pink&~mouth
    lid=hole&~dark&~light
    def pick(m): o=np.zeros_like(a); o[m]=a[m]; return o
    ys,xs=np.where(hole&dark); return dict(lid=pick(lid),brow=pick(brow),blush=pick(pink),mouth=pick(mouth)),(int(ys.max())-15-6 if len(ys) else 0,sorted(set(xs-9)))
FACES={NAMES[n]:split(n) for n in NAMES}
def _mouth(f): return small(art(f'Emotions/Mouth Talk/{f} Mouth.png'))
MOUTHS={'diam':FACES['normal'][0]['mouth'],'a':_mouth('A'),'e':_mouth('E'),'i':_mouth('II'),'u':_mouth('U'),'m':_mouth('PH')}
# In Ray's finished films all of them are shrunk to 80% around the same point: (14,11) in the file ends up at (13.9,11.7)
TALK=(.8,14,11,13.9,11.7)
# The faces get the same 80%, the wide toothy grins only 60%: in the files they are half a face wide. (scale, file x, y, lands on x, y)
GRIN={'nyengir':(.6,18.5,11.5,17.8,12.8),'nyengir-lirik-atas':(.6,18.5,12.5,17.8,12.9)}
# closed mouths go up so the lips stay on the line where they rest in the films
RAISE={'normal':1.25,'males':1.25,'hmm':1.25,'malu-senyum':1.25,'kedip-mata':1.25,'licik':1.25,'malu':.45,'puppy-eyes':1.25}
# Two faces Ray asked for on top of his 12, put together from his own pieces; the pupil size does the acting
_none=np.zeros_like(HEAD); _f=lambda n,k: FACES[n][0][k]
def _pout(a): o=a.copy(); y,x=np.where(a[...,3]>0); e=(x==x.min())|(x==x.max()); o[y[e],x[e]]=0; o[y[e]+1,x[e]]=a[y[e],x[e]]; return o  # corners one pixel down
FACES['kaget']=dict(lid=_none,brow=_f('teriak','brow'),blush=_none,mouth=MOUTHS['u']),(0,[])
FACES['puppy-eyes']=dict(lid=_none,brow=_f('malu','brow'),blush=_f('malu','blush'),mouth=_pout(_f('normal','mouth'))),(0,[])
# pupil size -> width in game pixels, and how far its middle moves: a tiny one sits in the middle of the wide eye
PUPIL={'kecil':(1.25,-.9,-.4),'besar':(3,-.5,-.5)}
SOUND={**dict.fromkeys('a','a'),**dict.fromkeys('eknghdtlr','e'),**dict.fromkeys('iyscjzx','i'),**dict.fromkeys('uowq','u'),**dict.fromkeys('mbpfv','m')}
def say(text):
    """[(end time, mouth)]. Vowels hold; quick consonants only show when the lips really close or the teeth show."""
    t=0; out=[]
    for c in text.lower():
        if c in ' ,.!?': v,d='diam',{' ':.06}.get(c,.22)
        elif c not in SOUND: continue
        elif c in 'aiueo': v,d=SOUND[c],.17
        elif c in 'mbpfv': v,d='m',.09
        elif c in 'scjz': v,d='i',.09
        else: v,d=(out[-1][1] if out and out[-1][1]!='diam' else 'e'),.05
        t+=d
        if out and out[-1][1]==v: out[-1]=(t,v)
        else: out.append((t,v))
    return out
def at_say(tl,t):
    if t<0: return 'diam'
    for e,v in tl:
        if t<e: return v
    return 'diam'
WARNA={'navy':'#2f3754','ungu':'#534c69','cokelat':'#5a3a29','hazel':'#83683a','biru':'#2f5c9c','biru muda':'#4f9fd0','hijau':'#3c7546','teal':'#2b7576','merah':'#98303a','pink':'#c05f8a','emas':'#bd8a26','abu':'#646c79','hitam':'#17141c'}
# measured in the films: centre of both pupils in game pixels (they hang from the resting lid), and their size: 2x2 game pixels, like Pupil Biasa
CENTRES={8:((17,6),(25,6),2),16:((17.2,6),(25.2,6),2)}
def both(sp,one,size='normal'):
    """the same picture on both eyes, on the canvas of that character"""
    s,ox,oy=sp; *cs,_=CENTRES[s]; c=Image.new('RGBA',(416,416) if s==8 else (496,576)); _,dx,dy=PUPIL.get(size,(2,0,0))
    for x,y in cs: c.paste(one,(round((x+dx+ox)*s-one.width/2),round((y+dy+oy)*s-one.height/2)))
    return c
def eyes(h,sp,size='normal'):
    """both pupils on the canvas of that character, as one PNG"""
    return both(sp,pupil(h,sp[0]//8,size),size)
if __name__=='__main__':
    from PIL import ImageDraw,ImageFont
    F=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18); o=Image.new('RGB',(6*300,4*250),(30,32,44)); d=ImageDraw.Draw(o)
    for k,(n,(L,(dy,xs))) in enumerate(FACES.items()):
        for r,tone in enumerate(('#ffceb4','#785c50')):
            c=Image.new('RGBA',(416,416)); T=lambda a: big(retint(a,tone))
            p=eyes(WARNA['navy'],FRANK); q=Image.new('RGBA',(416,416)); q.paste(p,(0,dy*8))
            for l in(big(WHITE),q,T(L['lid']),T(HEAD),T(L['brow']),big(L['blush']),T(L['mouth'])): c.alpha_composite(l)
            c=c.crop((104,112,296,256)).resize((288,216),0); x,y=k%6*300,(k//6*2+r)*250; o.paste(c,(x,y),c); d.text((x+8,y+218),n,font=F,fill=(255,230,120))
    o.save('../look/faces.png')
    # check: put back together with the plain pupil, every face must equal Ray's own file
    P=small(art('Frank Set/Pupil Biasa.png'))
    for n,nm in NAMES.items():
        L,(dy,xs)=FACES[nm]; c=Image.new('RGBA',(52,52))
        for a in(WHITE,np.roll(P,dy,0),L['lid'],HEAD,L['brow'],L['blush'],L['mouth']): c.alpha_composite(Image.fromarray(a))
        a=np.array(c).astype(int); b=small(art(f'Emotions/{n}.png')).astype(int); e=np.abs(a-b).max(-1)>3; ys,xx=np.where(e); print(n,nm,'beda',e.sum(),list(zip((ys-15).tolist(),(xx-9).tolist()))[:8])
    print(say('halo, aku Frank!'))
