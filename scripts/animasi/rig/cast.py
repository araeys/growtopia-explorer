from scan import *
C={'White':'#f0f0f0','Tone 8':'#ffe9c8','Tone 5':'#e1ac96','Tone 4':'#c39582','Tone 1':'#785c50','Light Green':'#b1dda3','Aqua':'#41c2c5','Light Blue':'#afc6ed'}
# name, line, skin tone, ids
UNIK=[('Tunas','Bocah yang kepalanya numbuh bunga','Tone 8',[15482,15366,15368,15302]),
('Pingo','Bocah kutub, nyasar ke mana-mana','Tone 8',[15088,16100,16098,16090,16242]),
('Bara','Rambutnya api beneran, orangnya kalem','Tone 4',[15318,16452,16140,15586]),
('Zela','Pemburu monster, kepangnya panjang','Tone 8',[15740,15320,16142,16092,16052]),
('Kapten Boko','Bajak laut yang takut air','Tone 4',[15972,15308,16372,15300,15302]),
('Pipo','Badut yang mukanya sedih terus','White',[16468,15976,16476,16474,15714]),
('Nana','Dagang jus, topinya ikut dijual','Tone 4',[16192,16188,16004,16256,15360]),
('Tanu','Anak tanuki penjaga hutan','Tone 5',[16350,15306,16284,16364,16294,16290])]
NORMAL=[('Dimas','Anak kampus biasa','Tone 4',[12502,11396,8190,12366]),
('Sasa','Tetangga yang baik','Tone 8',[16472,12446,13728,14176]),
('Pak Harun','Bapak-bapak kompleks','Tone 4',[2468,7900,7896,13338]),
('Miko','Adek kecil, energinya nggak abis','Tone 1',[72,12488,13728,11708])]
ALL=UNIK+NORMAL
ORDER=['Pants','Feet','Shirt','Chest','Face','Hair','Hat','Hand']
def compose(tone,ids):
    sk=C[tone]; c=Image.new('RGBA',(96,96)); eq={M[i]['slot']:M[i] for i in ids}; assert len(eq)==len(ids),ids
    if 'Back' in eq: [c.alpha_composite(l) for l in item_layers(eq['Back'])]
    for n,s in(('Tangan Kanan',1),('Kaki Kiri',1),('Kaki Kanan',1),('Body',1),('Bola Mata',0),('Pupil',0),('Head Bolong',1),('Mulut',0)): c.alpha_composite(base(n,sk if s else None))
    for s in ORDER:
        if s in eq: [c.alpha_composite(l) for l in item_layers(eq[s])]
    c.alpha_composite(base('Tangan Kiri',sk)); return c
if __name__=='__main__':
    f=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',15); Z=8; W,H=370,440; o=Image.new('RGB',(W*4,H*3),(58,64,88)); d=ImageDraw.Draw(o)
    for k,(n,t,tone,ids) in enumerate(ALL):
        c=compose(tone,ids).crop((25,14,71,66)).resize((46*Z,52*Z),0); X,Y=k%4*W,k//4*H; o.paste(c,(X,Y),c); d.text((X+8,Y+416),n+' | '+', '.join(str(i) for i in ids),font=f,fill=(255,255,255))
        for i in ids:
            if not ok(M[i]) : print('CHECK',n,M[i]['name'])
            if M[i]['has_anim'] or M[i]['frames']>1: print('ANIM',n,M[i]['name'])
    o.save(T+'cast.png')
