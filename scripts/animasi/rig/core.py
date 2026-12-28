import json,os,glob,functools
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=os.path.abspath(os.path.dirname(__file__)+'/../../..').replace(os.sep,'/')+'/'; P=R+'public/'; T=os.path.dirname(os.path.abspath(__file__)).replace(os.sep,'/')+'/'
M={i['id']:i for i in json.load(open(P+'wearables_manifest.json',encoding='utf-8'))['items']}
PAD=32  # 96x96 canvas, player origin at 32,32
@functools.lru_cache(None)
def sheet(n): return Image.open(P+'tilesheets/'+n).convert('RGBA')
def tint(im,hexc):
    c=[int(hexc[i:i+2],16) for i in (1,3,5)]; a=np.array(im.convert('RGBA')).astype(int)
    for k in range(3): a[...,k]=a[...,k]*c[k]//255
    return Image.fromarray(a.astype('uint8'),'RGBA')
HEAD=(0,-16); LONG=(-23,10)
def place(it):
    if it.get('offset'): o=it['offset']; return (o['x'],o['y'])
    s,k=it['slot'],it.get('kind')
    if s=='Hand' and it['render_profile']=='long_64x32': return LONG
    if s=='Face' and k in (16,23,24): return HEAD
    if s=='Hair' and k in (12,17,19,47): return {12:(0,0),17:(0,0),19:(0,-22),47:(0,-6)}[k]
    return {'Hair':HEAD,'Hat':HEAD,'Hand':(-7,18)}.get(s,(0,0))
def item_layers(it):
    """96x96 layers: one image, or [left, right] for shoes"""
    w,h={'standard_32':(32,32),'feet_32x64':(32,64),'mount_32x64':(32,64),'long_64x32':(64,32),'large_64':(64,64)}[it['render_profile']]
    s=sheet(it['texture']); out=[]
    tints=it.get('tints') or [None]; full=[]
    for n,t in enumerate(tints):
        x,y=(it['tx']+n)*w,it['ty']*h; c=s.crop((x,y,x+w,y+h)); full.append(tint(c,t) if t else c)
    im=Image.new('RGBA',(w,h)); [im.alpha_composite(f) for f in full]
    ox,oy=place(it); parts=[im.crop((0,0,32,32)),im.crop((0,32,32,64))] if it['render_profile'] in('feet_32x64','mount_32x64') else [im]
    for p in parts:
        c=Image.new('RGBA',(96,96)); c.alpha_composite(p,(PAD+ox,PAD+oy)); out.append(c)
    return out
