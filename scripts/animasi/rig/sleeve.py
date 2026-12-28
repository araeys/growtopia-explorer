import re
from core import *
_js=open(P+'shirt_sleeves.js',encoding='utf-8').read()
SLEEVE={int(i):(t,a,b) for i,t,a,b in re.findall(r'(\d+): \["(\w+)", "(#\w+)", "(#\w+)"\]',_js)}
NONE={15320,12446}  # measured: no sleeve
# newer than the reference renderer: read off the shirt's own palette
GUESS={16100:('long','#cdeeff','#f1c93c'),16452:('long','#fc2702','#212121'),16372:('long','#753e2a','#8c573b')}
GUESS_NONE={16284}
CELL={'long':((0,0),(1,0)),'short':((2,1),(3,1))}
def info(ids):
    i=next(i for i in ids if M[i]['slot']=='Shirt'); return i,(SLEEVE.get(i) or GUESS.get(i)),('pasti' if i in SLEEVE or i in NONE else 'perkiraan')
def sleeve(ids,side,part='all'):
    """96x96 sleeve layer; part 'fill' = plain cloth over the elbow rows of a long sleeve"""
    _,s,_2=info(ids); c=Image.new('RGBA',(96,96))
    if not s: return c
    dx={'kiri':-7,'kanan':8}[side]; sh=sheet('player_sleeve.png')
    if part=='fill':
        if s[0]!='long': return c
        row=tint(sh.crop((0,18,32,19)),s[1])
        for y in (22,23): c.alpha_composite(row,(PAD+dx,PAD+y))
        return c
    for (cx,cy),col in zip(CELL[s[0]],s[1:]): c.alpha_composite(tint(sh.crop((cx*32,cy*32,cx*32+32,cy*32+32)),col),(PAD+dx,PAD+2))
    return c
