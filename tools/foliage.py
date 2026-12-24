"""Summer broadleaf branch clusters. Saturation based on June entrance foliage."""
import numpy as np
from PIL import Image, ImageDraw
from pathlib import Path
from math import cos,sin,pi,sqrt
out=Path(__file__).resolve().parents[1]/'assets/textures'
rng=np.random.default_rng(586)
rand=rng.uniform
def leaf(draw,x,y,w,direction,value):
    rgb=tuple((np.array([.76,1,.474])*value+[0,2,3]).astype(int))
    c,s=cos(direction),sin(direction)
    draw.polygon([(x+w*(a*c-b*s),y+w*(a*s+b*c)) for a,b in
        [(-1,0),(-.18,.6),(.59,.45),(1.2,0),(.28,-.49),(-.42,-.48)]],fill=rgb)
im=Image.new('RGBA',(768,768),(70,96,42,0))
draw=ImageDraw.Draw(im)
for level in range(3):
    for i in range(178):
        a,r=rand(0,2*pi),sqrt(rand(.001,1))*310
        x=379+r*cos(a)
        y=398+r*sin(a)-level*14
        tint=rand(52,86)+level*9+32*(.5-y/768)
        size=rand(21,67)
        for j in range(8):
            d=rand(0,2*pi)
            f=rand(0,size)
            X=x+f*cos(d)
            Y=y+f*sin(d)
            draw.line([(x,y),(X,Y)],fill=(52,55,29,255),width=2)
            light=tint+rand(-24,29)-sin(d)*15
            for k in range(23):
                u,v=rng.normal(0,8,2)
                leaf(draw,X+u,Y+v,rand(2,7),d+rand(-2,2),max(28,light+rand(-24,32)))
im.resize((512,512),Image.LANCZOS).save(out/'leaf.png')
im=Image.new('RGB',(512,512),'#334429')
draw=ImageDraw.Draw(im)
for i in range(2400):
    x,y=rand(0,512,2)
    color=rand(51,112)
    for j in range(16):
        u,v=rng.normal(0,6,2)
        leaf(draw,(x+u)%512,(y+v)%512,rand(1,4),rand(0,pi),color+rand(-27,27))
im.save(out/'hedgerow.png')
