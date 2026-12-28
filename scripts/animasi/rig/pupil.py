"""Ray's pupil, 16x16 px (2x2 game pixels), measured from a finished Evelyn frame: a 6x6 dark middle,
a 2x2 glint top right and a single faint dot bottom left. Only the iris carries the colour."""
import numpy as np
from PIL import Image
def hexrgb(h): return tuple(int(h[i:i+2],16) for i in(1,3,5))
def up(im,k): return im.resize((im.width*k,im.height*k),0)
# width in px on the 416 canvas, corner cut off, then (colour, x, y, w, h). kecil = shocked, besar = puppy eyes: the same pupil, exactly 3 game pixels wide
DARK=(10,8,14,110); GLINT=(240,248,255,250); DOT=(225,225,250,170)
SHAPES={'normal':(16,0,[(DARK,5,5,6,6),(GLINT,12,2,2,2),(DOT,2,13,1,1)]),
        'kecil':(10,0,[(DARK,3,3,4,4),(GLINT,7,1,2,2)]),
        'besar':(24,0,[(DARK,7,7,10,10),(GLINT,18,3,3,3),(DOT,3,19,2,2)])}
def iris(h,k=1,size='normal'):
    n,c,_=SHAPES[size]; a=np.zeros((n,n,4),np.uint8); a[:]=hexrgb(h)+(255,)
    for y in(slice(0,c),slice(n-c,n)):
        for x in(slice(0,c),slice(n-c,n)): a[y,x]=0
    return up(Image.fromarray(a),k)
def detail(k=1,size='normal'):
    n,_,r=SHAPES[size]; a=np.zeros((n,n,4),np.uint8)
    for col,x,y,w,h in r: a[y:y+h,x:x+w]=col
    return up(Image.fromarray(a),k)
def pupil(h,k=1,size='normal'):
    c=iris(h,k,size); c.alpha_composite(detail(k,size)); return c
def detail12():
    a=np.zeros((12,12,4),np.uint8); a[4:8,4:8]=(10,8,14,110); a[1:3,9:11]=(240,248,255,250); a[10,1]=(225,225,250,170); return Image.fromarray(a)
def pupil12(h):
    """the same pupil redrawn for the 416 canvas, where it is only 12 px wide"""
    c=Image.new('RGBA',(12,12),hexrgb(h)+(255,)); c.alpha_composite(detail12()); return c
