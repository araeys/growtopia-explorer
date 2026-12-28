"""Everything Ray can drop into an editor: pupils in every colour, and all characters cut like the Frank Set."""
from rig2 import *
import shutil,json,sys
from pupil import SHAPES
OUT=sys.argv[1].rstrip('/')+'/'; assert OUT.endswith('/karakter-animasi/')
SIZE={8:(416,416),16:(496,576)}
def save(im,p): os.makedirs(os.path.dirname(p),exist_ok=True); im.save(p,optimize=True)
# ---- pupils ----
def pupils():
    from pupil import detail,iris
    P=OUT+'pupil/'; SUB={'normal':'','kecil':'kecil (kaget)/','besar':'besar (puppy eyes)/'}
    for who,sp in(('Frank 416x416',A.FRANK),('Evelyn 496x576',A.EVELYN)):
        k=sp[0]//8
        for z,sub in SUB.items():
            d=f'{P}{who}/{sub}'; glint=A.both(sp,detail(k,z),z)
            for n,h in A.WARNA.items(): save(A.eyes(h,sp,z),f'{d}{n}.png')
            save(A.both(sp,iris('#ffffff',k,z),z),f'{d}_1 warna (ganti ini).png'); save(glint,f'{d}_2 kilau (taruh di atasnya).png')
            a=A.both(sp,iris(A.WARNA['ungu'],k,z),z); a.alpha_composite(glint); assert not np.any(np.abs(np.array(a).astype(int)-np.array(A.eyes(A.WARNA['ungu'],sp,z)))>1),'two layers must equal the ready-made one'
# ---- characters ----
NAME={'tangan-kiri-atas':'TanganAtas','tangan-kiri-bawah':'TanganBawah','tangan-kanan-atas':'TanganAtas Belakang','tangan-kanan-bawah':'TanganBawah Belakang','kaki-kiri':'KakiKiri','sepatu-kiri':'SepatuKiri','kaki-kanan':'KakiKanan','sepatu-kanan':'SepatuKanan','badan':'Body','mata':'Mata Putih','kelopak':'TutupMata','kepala':'Head','aksesoris':'Aksesoris','muka':'Aksesoris Muka','kepang':'Kepang','rambut':'Rambut','bunga':'Bunga','topi':'Topi','kacamata':'Kacamata',**{f'helai{i}':f'Rambut {i}' for i in range(1,8)}}
LAYER={'lid':'kelopak (belakang Head)','brow':'alis','blush':'pipi merah','mouth':'mulut'}
SAY={'diam':'Diam','a':'A','e':'E','i':'I','u':'U dan O','m':'M B P'}
def place(l,sp,m=np.eye(3)):
    """one layer on the full canvas, straight alpha. A tip that sticks out gets a canvas 8 px bigger on every side, so its middle still lines up."""
    a,s,ox,oy=l; k,cx,cy=sp; w,h=SIZE[k]; M=np.diag([k,k,1.])@T_(cx,cy)@m@T_(ox,oy)@np.diag([1/s,1/s,1.])
    if np.allclose(m,np.eye(3)):  # untouched pixels, no resampling
        r=round(k/s); b=a.repeat(r,0).repeat(r,1); x,y=round(M[0,2]),round(M[1,2]); o=np.zeros((h+400,w+400,4),np.float32); o[200+y:200+y+b.shape[0],200+x:200+x+b.shape[1]]=b
        e=0 if not outside(o,w,h,0) else 8; assert not outside(o,w,h,e),'keluar kanvas'; o=o[200-e:200+h+e,200-e:200+w+e]
    else: q=4; o=cv2.resize(cv2.warpAffine(a,(np.diag([q,q,1.])@M)[:2],(w*q,h*q),flags=cv2.INTER_NEAREST),(w,h),interpolation=cv2.INTER_AREA)
    al=o[...,3:]; o=np.dstack([o[...,:3]*255/np.maximum(al,1),al]); return Image.fromarray(o.round().clip(0,255).astype('uint8'))
def outside(o,w,h,e): l=o[...,3].copy(); l[200-e:200+h+e,200-e:200+w+e]=0; return l.any()
def fit(im,size): e=(im.width-size[0])//2; return im.crop((e,e,e+size[0],e+size[1]))
PIVOT={'tangan-kiri-atas':SHOULDER['L'],'tangan-kanan-atas':SHOULDER['R'],'tangan-kiri-bawah':ELB['L'],'tangan-kanan-bawah':ELB['R'],'kaki-kiri':HIP['L'],'kaki-kanan':HIP['R'],'sepatu-kiri':ANK['L'],'sepatu-kanan':ANK['R'],'badan':WAIST,'aksesoris':WAIST,'kepang':(3,5),'bunga':(17,-3)}
PARENT={'tangan-kiri-atas':'Body','tangan-kanan-atas':'Body','tangan-kiri-bawah':'TanganAtas','tangan-kanan-bawah':'TanganAtas Belakang','kaki-kiri':'pinggul','kaki-kanan':'pinggul','sepatu-kiri':'KakiKiri','sepatu-kanan':'KakiKanan','badan':'pinggul','aksesoris':'Body','kepala':'Body'}
def character(n,iris):
    D=CAST[n](); sp=A.EVELYN if n=='Evelyn' else A.FRANK; d=f'{OUT}{n}/'; full=Image.new('RGBA',SIZE[sp[0]]); info={}
    order=[z for z in reversed(Z) if z in D and z not in('lid','brow','blush','mulut','pupil1','pupil2')]; order.insert(order.index('mata'),'pupil')
    for i,z in enumerate(order,1):
        im=A.eyes(A.WARNA[iris],sp) if z=='pupil' else place(D[z],sp); nm='Pupil' if z=='pupil' else NAME[z]; save(im,f'{d}{i:02} {nm}.png')
        pv=PIVOT.get(z,NECK)
        if z.startswith('helai'): pv=D['strands'][int(z[5:])][0]
        info[nm]={'urutan':i,'titik_putar':[round((pv[0]+sp[1])*sp[0]),round((pv[1]+sp[2])*sp[0])],'ikut':PARENT.get(z,'Head')}
    for v,nm in SAY.items(): save(place(D['say:'+v],sp,mouthmove(D,v,'normal')),f'{d}Mulut/{nm}.png')
    for e in A.FACES:
        for k,nm in LAYER.items():
            if f'{k}:{e}' in D and not(k=='brow' and D.get('poni')): save(place(D[f'{k}:{e}'],sp,mouthmove(D,None,e) if k=='mouth' else np.eye(3)),f'{d}Ekspresi/{e} - {nm}.png')
    # stack the saved files again, back to front, and compare with the drawing the videos use
    for f in sorted((f for f in os.listdir(d) if f.endswith('.png')),reverse=True):
        full.alpha_composite(fit(Image.open(d+f).convert('RGBA'),full.size)); big_=Image.open(d+f).size!=full.size
        if big_: print('kanvas 432:',n,f)
        if f.endswith(' Head.png'): full.alpha_composite(Image.open(d+'Mulut/Diam.png'))
    s=sp[0]; ref=np.zeros((*SIZE[s][::-1],3),np.float32); ref[:]=128; p=dict(say='diam'); draw(ref,D,p,(16+sp[1])*s,(32+sp[2])*s,s)
    bg=Image.new('RGBA',full.size,(128,128,128,255)); bg.alpha_composite(full); e=np.abs(np.array(bg)[...,:3].astype(float)-ref).max(-1); return n,info,int((e>40).sum()),len(order),full
def job(a): return character(*a)
def portraits():
    """the small heads in lihat.html"""
    from motion import feet
    os.makedirs(OUT+'_lihat',exist_ok=True)
    for n in CAST:
        im=[]
        for bg in(0,255): o=np.zeros((200,200,3),np.float32); o[:]=bg; draw(o,CAST[n](),feet({}),100,250,5); im.append(o)
        al=1-(im[1]-im[0]).mean(-1)/255; Image.fromarray(np.dstack([im[0]/np.maximum(al,1e-3)[...,None],al*255]).clip(0,255).astype('uint8')).save(f'{OUT}_lihat/{n}.png',optimize=True)
if __name__=='__main__':
    from multiprocessing import Pool
    pupils(); portraits(); iris={'Frank':'cokelat','Frank Hero':'cokelat','Evelyn':'navy',**IRIS}
    with Pool(3) as pool: res=pool.map(job,[(n,iris[n]) for n in CAST])
    rig={'kanvas':{'semua':[416,416],'Evelyn':[496,576]},'catatan':'01 = paling depan. Titik putar dalam piksel kanvas, 0,0 di kiri atas. Kaki ikut pinggul, bukan Body, jadi badan bisa miring tanpa narik kaki.','karakter':{n:i for n,i,*_ in res}}
    json.dump(rig,open(OUT+'rig.json','w',encoding='utf-8'),indent=1,ensure_ascii=False)
    os.makedirs(OUT+'_lihat',exist_ok=True); open(OUT+'_lihat/data.js','w',encoding='utf-8').write('const RIG='+json.dumps({'karakter':rig['karakter'],'ekspresi':list(A.FACES),'warna':A.WARNA,'pupil':{'bentuk':SHAPES,'geser':{'normal':(2,0,0),**A.PUPIL}}},ensure_ascii=False)+';')
    for n,_,bad,k,_2 in res: print(f'{n:12}{k:3} layer, beda {bad} px')
