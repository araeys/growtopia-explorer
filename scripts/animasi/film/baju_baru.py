"""python baju_baru.py <slot> <from id> <out.png> : every wearable of a slot, newest first"""
from baju import *
from collections import Counter
if __name__=='__main__':
    sl,a,out=sys.argv[1],int(sys.argv[2]),sys.argv[3]; b=int(sys.argv[4]) if len(sys.argv)>4 else 10**6
    L=sorted((i for i in M.values() if i['slot']==sl and i['id']%2==0 and a<=i['id']<b),key=lambda i:-i['id']); print(sl,len(L),Counter(i['render_profile'] for i in L).most_common(5)); K=16; w,h=116,150
    o=Image.new('RGB',(K*w,-(-len(L)//K)*h),(70,78,92)); d=ImageDraw.Draw(o)
    for k,i in enumerate(L):
        x,y=k%K*w,k//K*h; d.text((x+1,y),f"{i['id']}{'*' if i['has_anim'] or i['frames']>1 else ''} {i['name'][:13]}",font=f,fill='white')
        try:
            c=Image.new('RGBA',(96,96))
            if sl=='Back': [c.alpha_composite(l) for l in item_layers(i)]; c.alpha_composite(compose('Tone 8',[]))
            else: c=compose('Tone 8',[i['id']])
            c=c.crop((19,8,77,74)).resize((116,132),0); o.paste(c,(x,y+14),c)
        except Exception as e: d.text((x+4,y+60),str(e)[:14],font=f,fill='red')
    o.save(out); print(o.size)
