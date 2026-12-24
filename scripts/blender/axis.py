"""The entrance, memorial, avenue and main elevation, facing local -Y."""
trim,metal,granite,dark = '#e4e1d8','#989fa0','#716e6b','#38444b'
cream,peach,rose = '#e3dfd3','#ec9982','#b85551'
marble = '#f4f1e7'

def stairs(x,y,w,count,rise=.155,tread=.36):
    for i in range(count):
        h=(count-i)*rise
        box('#b8b3aa',x,y-(i+.5)*tread,h/2,w,tread,h)
        box('#87827a',x,y-(i+1)*tread-.01,h-.028,w,.025,.05)
    hit(x,y-count*tread/2,count*rise/2,w,count*tread,count*rise)

def doors(x,y,z,w,h):
    front('blue',x,y,z,w,h)
    for t in [0,.71,1]:
        box(metal,x,y-.07,z+t*h,w,.125,.095)
    n=ceil(w/1.25)
    for i in range(n+1):
        p=x+w*(i/n-.5)
        box('#b9bcbb',p,y-.06,z+h*.5,.074,.11,h)
        if i%2:
            for s in (-1,1):
                box(trim,p+s*.15,y-.19,z+1.2,.03,.07,.68)

def gate():
    start('SouthGate')
    # 2025 full elevation. 24.4 m clear opening, mullion centres 5 bays in.
    box('panel',0,0,10,24.42,3.7,3.2)
    front('gate',0,-1.862,8.4,24.4,3.2)
    box('#797f80',0,0,8.38,24.48,3.76,.1)
    for i in range(-6,7):
        x=i*1.65
        post(metal,x,-.3,11.6,.026,2.83,6)
        # Folded cloth, with alternating wind across a row of flagstaffs.
        for j in range(6):
            def point(k,top):
                t=k/6
                return (x-t*(.46+.19*cos(i)), -.3+.43*sin(4*t+i)*t,14.38-top*(1.73-.23*t)-.42*t+.31*sin(i+4*t)*t)
            q=[point(j,1),point(j,0),point(j+1,0),point(j+1,1)]
            for side in (q,q[::-1]): face('#b4142a' if j%4 else '#d12333',side)
    for i in range(-5,6):
        post(trim,i*1.95,-.89,8.29,.16,.06)
    for s in [-1,1]:
        x=s*14.6
        box('panel',x,0,7,4.8,5.4,14,True)
        box('#787979',x,0,.75,4.83,5.42,1.5)
        box(metal,x,0,14.04,4.86,5.48,.09)
        box(dark,x,-2.72,5.36,.93,.08,5.96)
        front('reflect',x,-2.77,2.45,.8,5.76)
        # Guard room and staggered side fins seen in sohu_morning/12.
        box('panel',s*20.4,1.65,2.42,6.8,6,4.84,True)
        doors(s*20.4,-1.39,.87,5.5,2.47)
        box(trim,s*20.4,1.4,4.9,7.13,6.55,.2)
        for j in range(3):
            hh=6.8-j*1.79
            box('panel',s*(17.48+j*3.44),-2.1,hh/2,.85,3.6,hh,True)
        x=s*8.85
        post('#a39e92',x,0,0,.645,8.38,32)
        hit(x,0,4.2,1.25,1.25,8.4)
        for k in range(9):
            post('#74716d',x,0,k+.16,.651,.028,32)
        for h,r,d in [(0,.77,.36),(7.97,.74,.18),(8.13,.83,.2)]:
            post('#a7a29b',x,0,h,r,d,32)
        # Sliding comb fence is open in the middle. Flat rails cross the opening.
        box(dark,s*8.52,.93,.18,7.35,.16,.34)
        hit(s*8.52,.93,.94,7.35,.16,1.88)
        # Recessed dark plinth only, leave daylight above it.
        for h in [.18,.36,1.74,1.91]:
            box('#626d75',s*8.52,.74,h,7.38,.12,.09)
        for j in range(37):
            box(dark,s*(4.93+.2*j),.76,1,.053,.075,1.8)
        for j in range(4):
            box(metal,s*(4.88+2.4*j),.74,.98,.145,.19,1.96)
        for j in range(3):
            ellipse('#aca093',(s*(5.1+j*2.05),-1.67,.3),(.285,.285,.285))
        box('#296185',s*13.33,-2.8,2.97,.82,.1,1.9)
        for j in range(5):
            box(trim,s*13.33,-2.857,2.56+.16*j,.58,.03,.047)
    for y in (.69,1):
        box('#726761',0,y,.046,24,.067,.034)

def fillet_frame(x,y,z,w,h):
    # Carved bevel to recessed opening, through both faces.
    def ring(xpad,zpad,d):
        return [(x+i*(w/2-xpad),y+d,z+h/2+j*(h/2-zpad)) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    loops=[ring(0,0,-.52),ring(.07,.08,-.56),ring(.44,.71,-.15),
           ring(.44,.71,.15),ring(.07,.08,.56),ring(0,0,.52)]
    for k,a in enumerate(loops):
        b=loops[(k+1)%6]
        for j in range(4):
            face(['#e2cbaa','#d8c09f','#b49b7e','#d8c09f','#e2cbaa','#c0a98d'][k],[a[j-1],a[j],b[j],b[j-1]])

def monument():
    start('PinMemorial')
    y=49
    for z,r,h,mat in [(0,7.1,.52,'#535454'),(.52,7,.46,'#4d5d32'),(.98,4.92,.22,'#bba489'),
                      (1.2,4.57,.49,'#a08167'),(1.69,4.16,.5,'#b29275'),(2.19,3.75,.52,'#a37e60')]:
        post(mat,0,y,z,r,h,56)
        if z>1.1: post('#dcc6aa',0,y,z+h-.05,r+.04,.06,56)
        if z>=1.2:
            for j in range(36):
                a=tau*j/36+.3*z
                post('#7a624d',r*cos(a),y+r*sin(a),z,.022,h-.06,4)
    profile=[(7.13,.50),(7.13,.94),(7.02,1.12),(6.57,1.18),(5.36,1.14),(5.1,.9),(5.1,.61)]
    for i in range(80):
        def pt(j,k):
            r,z=profile[k]
            a=tau*j/80
            return (r*cos(a),y+r*sin(a),z+.033*sin(a*23))
        for k in range(6):
            face('hedgerow',[pt(i,k),pt(i+1,k),pt(i+1,k+1),pt(i,k+1)],rectuv(.39,.25,i*.39,k*.25))
    hit(0,y,1.34,7,7,2.68)
    for i in range(-3,4):
        hit(i*1.8,y,.52,1.78,2*sqrt(7.1**2-(i*1.8)**2),1.04)
    for s in (-1,1): fillet_frame(1.61*s,y,2.71,1.84,3.21)
    fillet_frame(0,y,5.92,1.9,3.13)
    box('#d1b998',0,y,5.97,3.46,.92,.14)
    # White carved standing youth. Elliptical sections describe legs,
    # flared shirt, waist, chest and neck, with independently posed limbs.
    def loft(rows):
        for k,(x,b,z,rx,ry) in enumerate(rows):
            r=[(x+rx*cos(j*pi/9),y+b+ry*sin(j*pi/9),z) for j in range(18)]
            if k:
                for j in range(18):
                    face(marble,[last[j-1],last[j],r[j],r[j-1]])
            else: face(marble,r[::-1])
            last=r
        face(marble,last)
    post(marble,0,y-1.3,2.71,.52,.12,24)
    for s in [-1,1]:
        ellipse(marble,(s*.14,y-1.42,2.91),(.13,.252,.106))
        loft([(s*.135,-1.31,2.94,.106,.112),(s*.15,-1.3,3.26,.119,.143),
              (s*.14,-1.32,3.64,.146,.14),(s*.14,-1.28,4.03,.17,.186),(s*.13,-1.3,4.48,.18,.195)])
    loft([(0,-1.30,4.27,.35,.22),(.008,-1.31,4.54,.294,.20),(0,-1.3,4.65,.26,.17),
          (0,-1.31,4.78,.289,.205),(-.015,-1.32,5,.387,.22),(-.03,-1.29,5.14,.41,.155),
          (-.025,-1.30,5.23,.142,.124),(-.02,-1.33,5.36,.11,.115)])
    ellipse(marble,(0,y-1.35,5.53),(.18,.183,.246),20,12)
    ellipse(marble,(0,y-1.51,5.54),(.038,.047,.067))
    ellipse('#dfdcd2',(0,y-1.31,5.645),(.196,.197,.163),20,10)
    for s in [-1,1]:
        a=(.361*s,y-1.32,5.052)
        b=(.56*s,y-1.39,5.47 if s==-1 else 4.65)
        c=(.42*s,y-1.53,5.98 if s==-1 else 4.23)
        for p,r in [(a,.14),(b,.10),(c,.093)]: ellipse(marble,p,(r,r,r*1.22))
        rod(marble,a,b,.145,14,.1)
        rod(marble,b,c,.105,14,.065)
        rod(marble,a,Vector(a).lerp(Vector(b),.53),.17,14,.15)

def roof(x,y,w,d,h,top='roof_gray'):
    plane(top,x,y,h+.013,w,d,5)
    for s in (-1,1):
        box(trim,x,y+s*(d/2-.11),h+.23,w,.22,.46)
        box(trim,x+s*(w/2-.11),y,h+.23,.22,d,.46)
    for s in (-1,1):
        depth=min(d*.7,1.8)
        box('#aaa9a1',x+s*w*.28,y,h+.185,2.3,depth,.37)
        box('#797e7b',x+s*w*.28,y,h+.409,2.4,depth+.1,.08)

def main_building():
    start('MainHall')
    f=297
    box(peach,0,f+13,11.85,21,26,23.7,True)
    roof(0,f+13,21,26,23.7)
    box(cream,0,f-.26,23.72,21.52,.62,.45)
    front('atrium',0,f-.18,8,14.4,15.42)
    for k in range(-5,6): box('#3e6469',1.2*k,f-.2,15.7,.033,.04,15.35)
    for i in range(1,12): box('#436a70',0,f-.21,8+i*1.28,14.4,.045,.03)
    for s in (-1,1):
        start("Coral_"+("East" if s==1 else "West"))
        front('main',s*8.87,f-.024,.9,3.24,22.3,1,5)
        box(peach,s*10.37,f-.18,11.86,.29,.42,23.72)
        box(peach,s*7.31,f-.19,11.87,.24,.47,23.74)
        box(peach,s*16.22,f+13,11.3,11.45,22,22.6,True)
        roof(s*16.22,f+13,11.45,22,22.6)
        front('main',s*12.93,f+1.96,.92,4.86,21.38,1,5)
        front('reflect',s*18.22,f+1.94,1.02,4.22,19.97)
        for i in range(5):
            for x,y in [(s*8.87,f),(s*12.97,f+2)]:
                z=1.03+i*(4.46 if y==f else 4.27)
                ac=x+.83
                box('#d1ccc0',ac,y-.28,z+.47,.86,.5,.59)
                post('#83847c',ac,y-.54,z+.24,.09,.44,8)
                box(trim,x,y-.11,z+1.36,2.2,.24,.09)
                box(trim,x,y-.08,z+2.48,.061,.17,2.21)
                box(trim,x,y-.08,z+2.98,2.22,.17,.062)
        # Long pale window bands on either side of the coral core.
        start('MainWing_'+('East' if s==1 else 'West'))
        x=41.98*s
        box(cream,x,312,9.9,40.04,18,19.8,True)
        roof(x,312,40.04,18,19.8)
        front('wing',x,302.96,.61,40,18.7,5,5)
        wall('wing',(x+20,321.05),(x-20,321.05),.61,18.7,5,5)
        box(rose,x,302.8,19.67,40.12,.45,.27)
        for i in range(6):
            box('#cf7668',s*(22+i*8),302.77,9.93,.55,.54,19.86)
        for i in range(5):
            for j in range(10):
                px=x-18+j*4
                box(trim,px,302.86,2.51+3.74*i,.072,.15,2.12)
                box('#d2d0c4',px-.33*(-1)**j,302.71,1.08+3.74*i,.91,.49,.56)
                box('#82827f',px-.33*(-1)**j,302.45,1.08+3.74*i,.63,.07,.37)
            box(trim,x,302.81,1.56+3.74*i,40,.3,.132)
            box('#a3a099',x,302.89,3.54+3.74*i,40,.19,.07)
        front('mottoL' if s==-1 else 'mottoR',x,302.74,19.9,33,2.44)
        box(peach,s*67,312,10.8,10,21,21.6,True)
        roof(s*67,312,10,21,21.6)
        front('main',s*64,301.47,.82,4,20,1,5)
        front('reflect',s*68.7,301.45,.85,4.22,20)
        wall('wing',(s*72.03,312-10*s),(s*72.03,312+10*s),.76,20,3,5)
    start('Portico')
    doors(0,f-.14,1.17,14.5,6.78)
    stairs(0,f-4.6,20,8)
    box('concrete',0,f-2.3,.62,19.99,4.6,1.24,True)
    box(dark,0,f-3.03,8,19.6,6.1,.64)
    box(metal,0,f-3.03,8.36,19.8,6.16,.14)
    for x in [-8.32,-4.18,4.18,8.32]:
        post('#b0a79a',x,f-4.05,1.2,.369,6.58,24)
        hit(x,f-4.05,4.26,.7,.7,7.6)
    start('SteelDome')
    post('#d7d5c9',0,f+5.55,23.68,5.64,.82,48,5.14)
    for j in range(12):
        def pt(i,k):
            a,b=i*tau/48,k*pi/24
            return (5.1*cos(a)*cos(b),f+5.55+5.1*sin(a)*cos(b),24.49+4.51*sin(b))
        for i in range(48):
            face(['#a8b1b5','#b4bdc1','#aebabe'][(i+j)%3],[pt(i-1,j),pt(i,j),pt(i,j+1),pt(i-1,j+1)][:3 if j==11 else 4])
            if i%2==0: rod('#7c868b',pt(i,j),pt(i,j+1),.029,5)
