import sys; sys.path.insert(0,'../rig')
import re
from cast import *
from sleeve import info
f=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',11)
def tampil(ids,tone,Z=3):
    try: c=compose(tone,ids)
    except Exception as e: return None
    return c.crop((25,14,71,66)).resize((46*Z,52*Z),0)
W=dict(Shirt=r'jacket|vest|adventur|explor|hoodie|leather|coat|tunic|scarf|travel|hunter|thief|rogue|ranger|scout|survivor|raider|sweater|flannel|armor|suit|shirt|uniform|garb',Hair=r'.',Feet=r'boot|shoe|sneaker|kick',Pants=r'.')
bas={'Shirt':[M_ for M_ in[1]],}
def cari(sl,rx): return [i for i in M.values() if i['slot']==sl and i['id']%2==0 and re.search(rx,i['name'],re.I) and not i['has_anim'] and i['frames']<=1 and i['render_profile'] in('standard_32','feet_32x64')]
if __name__=='__main__':
    sl=sys.argv[1]; L=cari(sl,W[sl]); L=[x for x in L if x['id']>=int(sys.argv[2])]; print(len(L)); K=20
    o=Image.new('RGB',(K*94,-(-len(L)//K)*122),(70,78,92)); d=ImageDraw.Draw(o)
    for k,i in enumerate(L):
        im=tampil([i['id']],'Tone 8',2); x,y=k%K*94,k//K*122
        if im: o.paste(im,(x,y+12),im)
        d.text((x+1,y),str(i['id'])+' '+i['name'][:9],font=f,fill='white')
    o.save(sys.argv[3])
