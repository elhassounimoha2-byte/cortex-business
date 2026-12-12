#!/usr/bin/env python3
# Planche d'apercu du generateur : 12 tuiles depuis les captures headless
from PIL import Image, ImageDraw
import os
BASE=os.path.dirname(os.path.abspath(__file__))
EX=os.path.join(BASE,'preuves-v4','exemple')
TILES=[
 ('V18-icon','icon HERO 3D'),('V18-counter','counter bague 3D'),('V17-grid','grille 3D'),
 ('V17-gauge','jauge arc 3D'),('V17-flow','flux tunnel 3D'),('V17-pills','pilules 3D'),
 ('V15-courbe','courbe ruban 3D'),('V15-pie','camembert 3D'),('V15-bars','colonnes 3D'),
 ('V15-compare','compare 3D'),('V15-checklist','checklist 3D'),('V17-crowd','foule 3D'),
]
TW,TH,GAP,MAR=270,480,8,20
COLS=3;ROWS=4
W=COLS*TW+(COLS-1)*GAP+2*MAR
H=ROWS*(TH+22)+(ROWS-1)*GAP+2*MAR
pl=Image.new('RGB',(W,H),'#FEFEFE')
d=ImageDraw.Draw(pl)
for i,(name,label) in enumerate(TILES):
    p=os.path.join(EX,name+'.png')
    im=Image.open(p).convert('RGB')
    crop=im.crop((90,16,450,656)).resize((TW,TH),Image.LANCZOS)
    c=i%COLS;r=i//COLS
    x=MAR+c*(TW+GAP);y=MAR+r*(TH+22+GAP)
    d.text((x+2,y+2),label,fill='#0B121F')
    pl.paste(crop,(x,y+20))
    d.rectangle([x-1,y+19,x+TW,y+20+TH],outline='#0B121F')
out=os.path.join(EX,'apercu-v15.png')
pl.save(out)
print('planche ->',out,pl.size)
