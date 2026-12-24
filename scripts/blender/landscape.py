"""Avenue furniture, vegetation, hardscape, water and skyline."""
def plane_tree(x,y,h,near=False):
    # Tapered pollarded trunk with offset branch junctions. Leaf clouds are
    # card clusters with alpha scissor in the Web material.
    rng=random.uniform
    skin=random.choice(['#968877','#a59881','#837763','#938474'])
    dx=rng(-.044,.044)*h
    mid=(x+dx,y,h*.31)
    rod(skin,(x,y,0),mid,h*.019,8 if near else 5,h*.013)
    if near:
        post('#cdc8b4',x,y,0,h*.0196,1.09,7,h*.018)
        hit(x,y,1.5,.36,.36,3)
    a=rng(0,6)
    for i in range(5 if near else 3):
        t=a+i*2.4
        r=rng(.09,.236)*h if i else 0
        cx,cy,cz=x+r*cos(t),y+r*sin(t),h*(rng(.54,.77) if i else .81)
        end=(cx,cy,cz)
        rod(skin,mid,end,.011*h,5,.003*h)
        if near:
            # A solid, shaded inner canopy below the finer, translucent leaf tips.
            ellipse('hedgerow',(cx,cy,cz),(.104*h,.106*h,.127*h),7,4)
            for j in (-1,1):
                w=.221*h
                face('leaf',[(cx+u*w,cy+v*w,cz+w*(.47*j+.28*v+.12*u))
                             for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]])
            rod(skin,Vector(mid).lerp(Vector(end),.59),(cx-.107*h*sin(t),cy+.107*h*cos(t),cz+.05*h),.006*h,5,.002*h)
        for k in range(3 if near else 2):
            d=t+k*pi/(3 if near else 2)
            w=h*rng(.216,.303)
            shift=rng(-.68,.68)*w
            pts=[(cx+u*w*cos(d)-v*shift*sin(d),cy+u*w*sin(d)+v*shift*cos(d),cz+v*w*1.07)
                 for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            face('leaf',pts)

def trees():
    rng=random.uniform
    for s in (-1,1):
        for k in range(3):
            start('PlaneTrees_%d_%d'%(s,k))
            for j in range(8):
                y=13+(8*k+j)*9.63
                if abs(y-59)<5 or abs(y-201)<4.7: continue
                plane_tree(s*rng(10.9,11.8),y+rng(-.8,.8),rng(10.6,14.2),True)
            for y in range(18+75*k,91+75*k,24):
                if abs(y-59)<4.5: continue
                x=s*9.81
                post('#626660',x,y,0,.104,4.65,7,.055)
                post('#484439',x,y,4.6,.218,.28,7,.33)
                ellipse('#ede7c9',(x,y,5.048),(.306,.306,.387),8,5)
                post(dark,x,y,5.3,.38,.22,8,.072)
        start('Borders_%d'%s)
        for y in [21,38,79,99,120,142,163,184,213,229]:
            box('#79786d',s*11.46,y,.13,2.78,14,.26)
            box('hedgerow',s*11.46,y,.445,2.47,13.87,.57)
            hit(s*11.46,y,.379,2.5,13.95,.76)
        for y in (245,256,268,282):
            plane_tree(s*53,y,rng(9,12),True)
        start('CourtyardOrchard_%d'%s)
        for x in [22,34,46,57]:
            for y in [79,91,103]:
                if y==103 and x==57: continue
                box('#92806f',s*x,y,.11,2.81,2.81,.18)
                plane_tree(s*x,y,rng(6.8,10.2),True)
        for j in range(8):
            x=s*(16+7*j)
            box('hedgerow',x,294.1,.72,6.5,2.7,1.38)
            hit(x,294.1,.7,6.5,2.7,1.4)
            if j%2: plane_tree(x,294.1,rng(4,6))
    # Areas between buildings traced on the 1500 px satellite crop.
    for k,(x1,y1,x2,y2,n) in enumerate([
        (-118,7,-22,50,57),(23,7,118,46,57),(146,6,226,70,55),
        (-128,70,-103,145,22),(-118,154,-24,194,58),(25,157,49,193,14),
        (-123,231,-60,284,41),(60,234,117,281,31),
        (90,289,119,385,33),(148,266,221,325,39),
        (-128,326,-78,389,28),(-108,451,-35,512,28),
        (-319,9,-315,399,45),(229,40,235,483,48),
        (-426,7,-365,425,209),(-320,534,239,542,61),
        (-291,-89,234,-80,48)]):
        start('Grove_%02d'%k)
        for _ in range(n):
            plane_tree(rng(x1,x2),rng(y1,y2),rng(6,12))

def pagoda(x,y):
    start('GardenPavilion')
    post('#a7a393',x,y,0,4,.4,6)
    hit(x,y,2,5.6,5.6,4)
    for i in range(6):
        a=tau*i/6
        post('#842c22',x+2.84*cos(a),y+2.84*sin(a),.4,.146,5.21,8)
        for rad,z in [(4,3.63),(3.25,5.64)]:
            def q(j,h):
                r=rad*(1-.94*h)
                b=a+j*pi/3
                return (x+r*cos(b),y+r*sin(b),z+2.17*h*h+.84*(1-h)**4*abs(j*2-1)**3)
            for j in range(8):
                for k in range(5):
                    quad=[q(j/8,k/5),q((j+1)/8,k/5),q((j+1)/8,(k+1)/5),q(j/8,(k+1)/5)]
                    face('#325249',quad)
                    face('#634434',quad[::-1])
                    if j==0: rod('#8b9480',quad[0],quad[-1],.071,5)
            post('#42453a',x,y,z+1.55,.91,.61,8,.182)
    post('#936f41',x,y,7.72,.281,.8,8,.042)

def plaza():
    start('Avenue')
    plane('tile',0,150,.042,20,300,3.6)
    for s in (-1,1):
        plane('brick',s*13.47,120,.029,6.8,240,3)
        for k in [5.48,9.06]:
            plane('#867872',s*k,121,.055,.16,236)
    for i in range(1,31):
        plane('#857973',0,7.2*i,.056,19.97,.132)
    for i in range(13):
        y=71+12.4*i
        if abs(y-201)<6: continue
        box('#868173',0,y,.11,4.87,6.84,.21)
        box('hedgerow',0,y,.49,4.58,6.55,.72)
        hit(0,y,.435,4.58,6.51,.87)
    start('MainPlaza')
    plane('tile',0,259,.07,105,65,3.6)
    for i in range(-7,8):
        plane('#ab8c82',i*7.2,259,.084,.31,64.8)
    for i in range(1,9):
        plane('#ac9086',0,226.5+7.2*i,.086,104,.31)
    plane('asphalt',0,285,.106,251,9.3)
    for x in range(-121,124,7):
        for s in [-1,1]: plane(trim,x,285+3.82*s,.123,3,.093)
    for x in range(-47,48,4):
        if abs(x)>13: ellipse('#918980',(x,278,.338),(.25,.25,.249),9,6)
    start('FlagSquare')
    for k in range(4):
        box('#6f625d',0,273,.21+k*.228,4.7-k*.47,3.1-k*.34,.23)
    hit(0,273,.5,4.35,2.8,1)
    post(metal,0,273,1,.115,15.6,12,.052)
    ellipse('#dec178',(0,273,16.62),(.132,.132,.133))
    for k in range(12):
        def p(j,z):
            t=j/12
            return (3.51*t,273+.24*sin(t*7),13.98+2.34*z-.47*t+.093*sin(t*8))
        face('flag',[p(k,0),p(k+1,0),p(k+1,1),p(k,1)],rectuv(1/12,1,k/12))

def campus_edges():
    start('Perimeter')
    for x,y,w,d in [(-333,270,.48,540),(244,270,.48,540),(-44.5,540,577,.48),(-179,0,308,.48),(134.5,0,219,.48)]:
        box('#acaa9d',x,y,.38,w,d,.76)
        hit(x,y,2,w,d,4)
        for z in [.8,1.41,2.03]:
            box('#465051',x,y,z,w,d,.075)
        n=int(max(w,d)/5)
        for j in range(n):
            t=(j+.5)/n-.5
            a,b=x+(w*t if w>d else 0),y+(d*t if w<d else 0)
            box('concrete',a,b,1.15,.55,.55,2.3)
            if y==0:
                for u in range(1,17):
                    box('#4b5350',a+u*.29,b,1.42,.04,.06,1.24)
    hit(-43,-78,2,580,1,4)
    for x in [-333,244]: hit(x,-39,2,1,78,4)
    start('WestBank')
    for j in range(65):
        x=-500-random.uniform(0,250)
        y=random.uniform(-80,516)
        w,d=random.uniform(14,58),random.uniform(10,28)
        h=random.uniform(8,18)
        box('#acaba0',x,y,h/2,w,d,h)
        wall('wing',(x+w/2+.08,y-d/2),(x+w/2+.08,y+d/2),.1,h-.36,ceil(d/7),ceil(h/3))
    start('Skyline')
    for j in range(5):
        start('City_%d'%j)
        for i in range(13):
            if j<3:
                x=-393+52*i
                y=591+j*67+random.uniform(-9,9)
                h=random.randint(13,26)*3 if i in range(1,7) else random.randint(5,14)*3
            elif j==3:
                x,y,h=-327+48*i,-122,random.randint(6,11)*3
            else:
                x,y,h=320,41*i,random.randint(5,16)*3
            box('#bcaf9f',x,y,h/2,34,19,h)
            box('#a39b91',x,y,h+1,18,12,2)
            for s in (-1,1):
                wall('wing',(x-17*s,y-s*9.56),(x+17*s,y-s*9.56),.12,h-.18,5,h/3)
                wall('wing',(x+17.06*s,y-s*6),(x+17.06*s,y+s*6),.15,h-.22,2,h/3)

def landscape():
    start('Ground')
    plane('grass',0,204,-.064,4200,4200,8)
    hit(-37,220,-.501,680,700,1)
    plane('asphalt',0,-26,.01,135,54)
    for s in (-1,1):
        for j in range(16):
            plane('#cfcabb',s*(15+3*j),-23,.024,.078,13)
        plane('tile',s*12,-1.8,.033,4,7)
    for x,y,w,d in [(0,-63,1160,21),(0,556,1160,22),(262,251,23,608),(-136,259,10,494),(129,254,12,500)]:
        plane('asphalt',x,y,.005 if w>d else .012,w,d)
    for y in [58,201,337,421,505]:
        plane('asphalt',49,y,.032,373,7.5)
    plane('tile',0,321,.01,234,15)
    plane('water',-351,264,.021,24,596,11)
    for x in [-364,-338]:
        plane('concrete',x,264,.03,2,596)
    plane('water',165,294,.014,29,16,6)
    for s in [-1,1]:
        box('#aca599',165,294+s*8,.26,30,.72,.51)
        box('#aca599',165+s*14.65,294,.26,.72,16,.51)
    hit(165,294,.4,30,16.7,.8)
    pagoda(143,294)
    plaza()
    trees()
    campus_edges()
