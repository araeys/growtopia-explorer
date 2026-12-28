from core import *
B=P+'Base Set GT/'
SK='#ffe9c8'
def base(n,c=None):
    im=Image.open(B+n+'.png').convert('RGBA'); im=tint(im,c) if c else im; o=Image.new('RGBA',(96,96)); o.alpha_composite(im,(PAD,PAD)); return o
def dummy():
    return [base('Tangan Kanan',SK),base('Kaki Kiri',SK),base('Kaki Kanan',SK),base('Body',SK),base('Bola Mata'),base('Pupil'),base('Head Bolong',SK),base('Mulut')],base('Tangan Kiri',SK)
eye=np.array(base('Bola Mata'))[...,3]>0; mouth=np.array(base('Mulut'))[...,3]>0
def mask(im): return np.array(im)[...,3]>40
def box(m):
    ys,xs=np.where(m); return (xs.min()-PAD,ys.min()-PAD,xs.max()-PAD,ys.max()-PAD)
def ok(it):
    if it.get('faded') or it.get('no_sprite'): return None
    s=it['slot']
    try: L=item_layers(it)
    except Exception: return None
    m=np.any([mask(l) for l in L],axis=0)
    if m.sum()<6: return None
    x0,y0,x1,y1=box(m); e=(m&eye).sum()/eye.sum(); mo=(m&mouth).sum()/mouth.sum()
    if s in('Hair','Hat','Face') and (e>.12 or mo>.3): return None
    if s=='Hair' and (y1>26 or x0<0 or x1>31): return None
    if s=='Hat' and (y1>16): return None
    if s=='Pants' and (y0<20 or y1>30 or x0<4 or x1>27): return None
    if s=='Shirt' and (y0<11 or y1>28 or x0<2 or x1>29): return None
    if s=='Chest' and (y0<9 or y1>29): return None
    if s=='Feet' and (it['render_profile']!='feet_32x64' or y0<18 or y1>32): return None
    if s=='Hand' and (it.get('kind') in(11,30,34) or it['render_profile'] not in('standard_32','long_64x32')): return None
    return (x0,y0,x1,y1,round(e,2),round(mo,2))
if __name__=='__main__':
    import sys
    lo=int(sys.argv[1]); f=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',12)
    for s in ('Shirt','Pants','Feet','Hair','Hat','Face','Chest','Hand','Back'):
        its=[i for i in M.values() if i['slot']==s and i['id']>=lo and ok(i)]; its.sort(key=lambda i:i['id'])
        cols=12; W,H=132,172; rows=(len(its)+cols-1)//cols; o=Image.new('RGB',(cols*W,max(1,rows)*H),(70,76,100)); d=ImageDraw.Draw(o)
        bk,fr=dummy()
        for n,i in enumerate(its):
            c=Image.new('RGBA',(96,96)); L=item_layers(i)
            if s=='Back': c.alpha_composite(L[0])
            [c.alpha_composite(b) for b in bk]
            if s!='Back': [c.alpha_composite(l) for l in L]
            c.alpha_composite(fr); c=c.crop((26,18,70,68)).resize((132,150),0) 
            X,Y=n%cols*W,n//cols*H; o.paste(c,(X,Y),c); an='*' if i['has_anim'] or i['frames']>1 else ''
            d.text((X+2,Y+142),f"{i['id']}{an}",font=f,fill=(255,235,90)); d.text((X+2,Y+155),i['name'][:21],font=f,fill=(255,255,255))
        o.save(T+f'scan_{s}.png'); print(s,len(its),o.size)
