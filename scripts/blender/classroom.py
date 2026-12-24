"""The second floor above the north court. Coordinates follow the campus east/north grid."""
F2=4.55
plaster='#f1eee8'
porcelain='#d8d7d0'
skirt='#773c36'
steel='#989d9c'
ink='#292d32'
wood='#cc753e'
walnut='#8a462c'

def block(mat,l,r,a,b,lo,hi,solid=True):
    box(mat,(l+r)/2,(a+b)/2,(lo+hi)/2,r-l,b-a,hi-lo,solid)

def floor_tile(l,r,a,b,z):
    block('#ada496',l,r,a,b,z-.15,z)
    if batch=='NineClass':
        face('schoolfloor',[(l,a,z+.002),(r,a,z+.002),(r,b,z+.002),(l,b,z+.002)])
    else:
        plane('linoleum',(l+r)/2,(a+b)/2,z+.002,r-l,b-a,2.4)

def print_x(key,x,y,z,w,h,side=1):
    wall(key,(x,y-side*w/2),(x,y+side*w/2),z,h)

def print_n(key,x,y,z,w,h):
    wall(key,(x+w/2,y),(x-w/2,y),z,h)

def lobby_and_stairs():
    start('NineLobby')
    # Behind the diagonal portal the two wings form a triangular vestibule.
    p=[(75.46,211),(85.5,200.96),(85.5,211)]
    face('linoleum',[(x,y,.782) for x,y in p],[(x/2.4,y/2.4) for x,y in p])
    # Trim the floor collider to the triangle so the approach remains level.
    for j in range(20):
        depth=10.05-.5*j
        hit(85.5-.25-.5*j,211-depth/2,.69,.5,depth,.18)
    for a,b in [((75.5,210.97),(78.1,210.97)),((82.9,210.97),(85.47,210.97)),
                ((85.47,210.97),(85.47,200.96))]:
        wall(plaster,a,b,.78,3.82)
        wall(porcelain,(a[0]-.01,a[1]-.01),(b[0]-.01,b[1]-.01),.78,1.15)
    # Ground-level approach underneath the second-floor landing.
    left,centre,right = 78.05,80.31,82.57
    foot,turn,back = 222.,225.30,226.85
    low,mid = .78,(.78+F2)/2
    floor_tile(left,right,211,foot,low)
    block(plaster,76,left,211,220,low,8.04)
    block(plaster,76,left,220,foot,low,4.4)
    block(plaster,right,85.46,210.91,211.01,low,4.4)
    block(plaster,right,83,211,227,low,8.04)
    block(plaster,76,83,210.87,211,4.31,8.04)
    block(plaster,left,right,211,220,4.31,8.04)
    block(plaster,77.98,left,foot,227,low,8.04)
    # The last tread is already in the classroom corridor.
    floor_tile(left,right,220,foot,F2)
    block(plaster,left,centre,foot-.022,foot+.10,low,4.4)
    block(plaster,centre,right,foot-.10,foot,F2,8.04)
    box(porcelain,79.18,foot-.033,1.34,2.26,.025,1.12)
    box(skirt,79.18,foot-.041,.84,2.26,.041,.12)
    front('exitway',79.18,foot-.05,1.35,.73,.145)
    front('mural',79.18,219.99,5.87,1.92,.96)
    print_x('exitway',right-.015,220.86,5.19,.93,.184,-1)
    print_x('exitway',left+.015,211.92,1.48,.93,.184)
    for x,y,z in [(81.4,208.8,4.29),(80.31,213.6,4.31),(80.31,218.65,4.31),
                  (79.18,221,8.03),(80.31,225.4,8.03)]:
        post('#ac8d64',x,y,z-.085,.223,.085,24)
        ellipse('#fff3ce',(x,y,z-.073),(.193,.193,.082),20,8)
    for x,s in [(left,1),(right,-1)]:
        box(porcelain,x+.013*s,216.5,1.34,.026,11,1.12)
        box(skirt,x+.019*s,216.5,.84,.038,11,.12)
        for j in range(1,27):
            box('#afa99e',x+.028*s,211+j*11/27,1.38,.004,.005,1.04)
        for z in (1.22,1.56,1.9):
            box('#ada9a2',x+.028*s,216.5,z,.004,11,.006)
        for y in (213.6,218.65):
            box(plaster,x+s*.097,y,2.545,.194,.31,3.53)
    for y in (213.6,218.65):
        box(plaster,centre,y,4.205,4.52,.31,.21)
    # A shared U-turn landing with an exterior window above the tiled sill.
    start('NineFlights')
    floor_tile(left,right,turn,back,mid)
    block(plaster,left,right,back,227,mid,3.69)
    block(plaster,left,right,back,227,6.31,8.04)
    for x in (78.48,82.14):
        block(plaster,x-.43,x+.43,back,227,3.69,6.31)
    hit(centre,226.925,5,2.8,.135,2.62)
    front('PaneClear',centre,226.93,3.69,2.8,2.62)
    for j in range(5):
        box(trim,78.91+.70*j,226.92,5,.059,.108,2.62)
    for z in (3.69,5.17,6.31):
        box(trim,centre,226.92,z,2.8,.13,.076)
    box('#ddd9d0',centre,226.82,3.67,2.97,.29,.064)
    front('mural',centre,back-.012,6.47,2.52,1.26)
    # Opposite slopes meet flush on the full-width landing. The two handrails
    # are fixed only to the outside walls. The return has a closed side face.
    n=11
    run,rise=turn-foot,mid-low
    tread,step=run/n,rise/n
    width=right-centre
    for s in (1,-1):
        x=centre+s*width/2
        edge=centre+s*width
        a,b,z0=(foot,turn,low) if s>0 else (turn,foot,mid)
        tilt=atan2(s*rise,run)
        hit(x,(a+b)/2+.09*sin(tilt),z0+rise/2-.09*cos(tilt),
            width,hypot(run,rise)+.045,.18)
        collisions[-1].extend([0,tilt])
        for j in range(n):
            y,z=a+s*j*tread,z0+j*step
            ztop=z+step
            box('#83776c',x,y+s*tread/2,ztop-.14,width,tread,.28)
            box('#a79d90',x,y+s*(tread/2-.009),ztop-.018,width,tread+.018,.036)
            box('#554b42',x,y+s*.023,ztop+.002,width-.02,.021,.004)
            if j%2==0:
                wall('riser',(x-s*.93,y-s*.005),(x+s*.93,y-s*.005),z+.009,.129,1,.25,0,(j//2%4)*.25)
            if s<0:
                # Tile the exposed edge of the returning slab down to the lower run.
                box('#e4dfd6',centre-.036,y-.5*tread,(ztop+low)/2-.018,.07,tread,ztop-low-.036)
            box('#514e49',edge-s*.034,y+s*tread/2,ztop+.054,.068,tread,.108)
        # Continuous wall rail with short return brackets and round rosettes.
        hx=edge-s*.118
        rod('#d3d1c7',(hx,a,z0+1.00),(hx,b,z0+rise+1.00),.036,16)
        rod('#d3d1c7',(hx,turn,mid+1),(hx,turn+.41,mid+1),.036,16)
        for k in (0,3,6,9,11):
            y,z=a+s*k*tread,z0+step*k+.90
            rod(steel,(hx,y,z),(hx,y,z+.10),.016,10)
            rod(steel,(hx,y,z),(edge,y,z),.016,10)
            rod('#888985',(edge,y,z),(edge-.028*s,y,z),.047,14)
        for y0,y1,h0,h1 in [(foot,turn,low if s>0 else F2,mid),(turn,back,mid,mid)]:
            xx=edge-.009*s
            for k in range(3):
                dz=k*.39
                q=[(xx,y0,h0+dz),(xx,y1,h1+dz),(xx,y1,h1+dz+.39),(xx,y0,h0+dz+.39)]
                face('#e2e1da',q if s<0 else q[::-1])
                rod('#b2b0aa',(xx-s*.005,y0,h0+dz+.39),(xx-s*.005,y1,h1+dz+.39),.004,4)
            count=round((y1-y0)/.38)
            for j in range(count):
                post('#b6b4ad',xx-s*.005,y0+(y1-y0)*j/count,h0+(h1-h0)*j/count,.004,1.17,4)
        box('#908f88',edge-.045*s,226.23,5.34,.089,.19,.16)
        ellipse('#f9f2de',(edge-.134*s,226.23,5.33),(.117,.104,.077),16,8)

def door_leaf(name,x,y,z,width,sign,angle=0,glass=False):
    """Author in hinge space, then assemble in world space for the Blender master."""
    start(name)
    h=2.54 if glass else 2.27
    cx=sign*width/2
    if glass:
        for u in [.045,width-.045]:
            box(steel,u*sign,0,h/2,.09,.09,h)
        for v in (.1,1,2.48):
            box(steel,cx,0,v,width,.098,.13)
        front('PaneDoor',cx,0,.12,width-.13,2.37)
        for side in (-1,1):
            if side<0: front('push',cx,side*.04,1.27,width-.14,.17)
            else: print_n('exitway',cx,side*.04,1.27,width-.14,.17)
    else:
        ivory='#f5e6cd'
        # A real oval cutout with a recessed two-sided pane and a bevel.
        for k in range(32):
            def ring(j,outer=False,depth=0):
                c,s=cos(j*pi/16),sin(j*pi/16)
                if outer:
                    scale=1/max(abs(c),abs(s))
                    return (cx+width*.5*c*scale,depth,h*.5*(1+s*scale))
                return (cx+.162*c,depth,1.5+.39*s)
            face('PaneClear',[ring(k),ring(k+1),(cx,0,1.5)])
            for inside in (True,False):
                a,b=ring(k,inside,-.035),ring(k+1,inside,-.035)
                c,d=ring(k+1,inside,.035),ring(k,inside,.035)
                face(ivory,[a,d,c,b] if not inside else [a,b,c,d])
            for side in (-1,1):
                zside=side*.035
                q=[ring(k,False,zside),ring(k,True,zside),ring(k+1,True,zside),ring(k+1,False,zside)]
                face(ivory,q if side<0 else q[::-1])
        for side in (-1,1):
            for dz in (.22,.83,2.08):
                box('#d0bd9e',cx,side*.042,dz,width-.19,.018,.027)
            for dx in (-.5,.5):
                box('#d0bd9e',cx+dx*(width-.19),side*.042,.53,.027,.018,.62)
            for j in range(32):
                def edge(k):
                    return (cx+.162*cos(k*pi/16),side*.046,1.5+.39*sin(k*pi/16))
                a,b=edge(j),edge(j+1)
                rod('#b6a48d',a,b,.018,6)
            if side>0 and name.endswith('Front'): print_n('quiet',cx,.055,.43,width-.25,.19)
    for side in (-1,1):
        u=sign*(width-.16)
        for v in (.94,1.34):
            rod(steel,(u,0,v),(u,side*.147,v),.025,10)
        rod('#c8b9a3',(u,side*.147,.94),(u,side*.147,1.34),.024,10)
        rod('#504843',(u,0,.81),(u,side*.069,.81),.042,12)
    for i,(u,v,w) in enumerate(verts):
        verts[i]=(x+u*cos(angle)-v*sin(angle),y+u*sin(angle)+v*cos(angle),z+w)

# Divide the full length between the gable and the stair core equally.
# Original authoring coordinates span X=66..76, Y=211..220.
BAY=(76.-28.5)/6
rooms=[(n,76.-(n-8)*BAY,BAY/10) for n in range(9,15)]

def prefix(n):
    return 'Nine' if n==9 else 'Room%d'%n

def graphic(key,n):
    return key if n==9 else key+str(n)

def floor_doors():
    for sign,name in [(-1,'EntryLeft'),(1,'EntryRight')]:
        door_leaf(name,85.5+(sign-7.65)/sqrt(2),211-(sign+7.65)/sqrt(2),.78,.99,-sign,-pi/4,True)
    for n,left,scale in rooms:
        door_leaf(prefix(n)+'Front',left+.67*scale,220,F2,1.31*scale,1)
        door_leaf(prefix(n)+'Rear',left+9.65*scale,220,F2,1.31*scale,-1)

def corridor():
    start('NineCorridor')
    # Keep individual surfaces within the WebGL per-mesh local light budget.
    block('#ada496',28.5,78.05,220,223.24,F2-.15,F2)
    for n,left,scale in rooms:
        start(prefix(n)+'Hall')
        right=left+BAY if n!=9 else 78.05
        w=right-left
        face('hall_tiles',[(left,220,F2+.002),(right,220,F2+.002),
                           (right,223.24,F2+.002),(left,223.24,F2+.002)],
                           rectuv(w/4.8,1,(left-28.5)/4.8))
        box(plaster,(left+right)/2,221.6,8.025,w,3.2,.026)
    start('NorthSills')
    block(plaster,28.5,78.05,223.24,223.44,F2,5.63)
    block(plaster,28.5,77.98,223.24,223.44,7.79,8.04)
    block(cream,28.5,77.98,223.24,227,4.4,F2)
    block(plaster,28.5,30,223.22,223.44,5.63,7.79)
    block(plaster,76,78.05,219.9,220,F2,8.04)
    hit(54,223.17,6.71,48,.1,2.18)
    for j in range(17):
        box(plaster,30+3*j-(.17 if j==16 else 0),223.22,6.71,.39,.44,2.16)
    box(skirt,53.25,223.16,F2+.05,49.5,.12,.1)
    box('#524e4c',53.25,220.21,7.76,49.5,.15,.14)
    box(porcelain,53.25,223.21,F2+.55,49.5,.05,1.1)
    # Daylit end of the passage, with a low sill and a guard rail.
    block(plaster,28.5,28.7,220,223.44,F2,5.55)
    block(plaster,28.5,28.7,220,223.44,7.6,8.04)
    for a,b in [(220,220.48),(222.8,223.44)]:
        block(plaster,28.5,28.7,a,b,5.55,7.6)
    hit(28.59,221.64,6.57,.18,2.32,2.05)
    print_x('PaneClear',28.6,221.64,5.55,2.32,2.05)
    for j in range(5):
        box(trim,28.6,220.48+.58*j,6.57,.13,.061,2.05)
    for h in (5.55,6.83,7.6): box(trim,28.6,221.64,h,.14,2.37,.075)
    box(trim,28.68,221.64,5.55,.37,2.5,.065)
    rod(steel,(28.79,220.32,5.85),(28.79,222.96,5.85),.032)
    for y in (220.34,222.94): rod(steel,(28.65,y,5.85),(28.79,y,5.85),.032)
    print_n('floor_guide',77.02,220.16,5.93,1.73,.65)
    for j in range(16):
        if j%2==0: start('HallWindow%d'%j)
        x=31.5+j*3
        front('PaneClear',x,223.14,5.63,2.62,2.16)
        for k in range(5):
            box(trim,x+(k-2)*.646,223.14,6.71,.06,.145,2.19)
        for z in (5.63,6.935,7.76):
            box(trim,x,223.14,z,2.65,.145,.075)
        box(trim,x,223.03,5.63,2.83,.39,.085)
        for k in range(4):
            box('#a19b91',x+(k-1.5)*.646,223.01,6.26,.026,.044,.155)
        if j%2:
            post('#9f8355',x,221.63,7.935,.235,.10,20)
            ellipse('#ffebc2',(x,221.63,7.94),(.2,.2,.09),20,6)
        if j%3==0:
            box('#eae7df',x,221.59,7.93,.22,3.2,.21)
    for n,left,scale in rooms:
        start(prefix(n)+'Passage')
        for l,r in [(0,.65),(2,8.32),(9.67,10)]:
            a,b=left+l*scale,left+r*scale
            block(plaster,a,b,219.9,220.1,F2,8.04)
            box(porcelain,(a+b)/2,220.11,F2+.55,b-a,.03,1.1)
            box(skirt,(a+b)/2,220.14,F2+.07,b-a,.045,.14)
            for k in range(1,round((b-a)/.38)):
                box('#b6b1aa',a+k*.38,220.127,5.17,.006,.004,.96)
            for z in (4.99,5.32):
                box('#b6b1aa',(a+b)/2,220.127,z,b-a,.004,.006)
        for offset in (1.325,8.995):
            x=left+offset*scale
            block(plaster,x-.675*scale,x+.675*scale,219.9,220.1,F2+2.89,8.04)
            for side in (-1,1):
                box('#e8d4b4',x+side*.703*scale,220,F2+1.47,.075,.28,2.94)
            for z in (2.31,2.89):
                box('#decfb8',x,220,F2+z,1.43*scale,.27,.073)
            box('#decfb8',x,220,F2+2.59,.064,.19,.59)
            front('PaneClear',x,220,F2+2.31,1.34*scale,.58)
            if offset != 1.325: continue  # Only the front entrance has a sign.
            blade=x-.88*scale
            box(steel,blade,220.56,7.26,.047,.91,.39)
            for side in (-1,1):
                print_x(graphic('nine',n),blade+side*.026,220.56,7.08,.87,.363,side)
            box(ink,blade,220.25,7.59,.2,.24,.21)
            print_n(graphic('nine',n),x,220.152,7.56,.75,.313)
        for key,offset,w,h in [('wishes',4.67,3.42,1.64),('schedule',7.27,1.14,1.4)]:
            x=left+offset*scale
            box(steel,x,220.147,6.45,w*scale+.063,.044,h+.065)
            print_n(graphic(key,n),x,220.173,6.45-h/2,w*scale,h)
        for x in (left+2*scale+.18,left+2*scale+.47):
            post('#b41c23',x,220.36,F2,.127,.56,16,.115)
            ellipse('#c42121',(x,220.36,F2+.55),(.117,.117,.075),14,6)
            box(ink,x+.05,220.36,F2+.666,.19,.05,.06)
            box('#ffebce',x,220.485,F2+.32,.106,.01,.204)
            rod(ink,(x,220.36,F2+.644),(x-.15,220.36,F2+.4),.016,6)
    for i,base in enumerate([31.5,39,46.5,54,61.5,69]):
        start('NineLockers%d'%i)
        box('#8e8d86',base+3,222.945,5.095,6,.51,1.09,True)
        box('#e4e1d9',base+3,222.92,5.645,6.03,.57,.055)
        for j in range(15):
            x=base+.2+.4*j
            for k in range(3):
                z=F2+.24+k*.337
                box('#cfcec4' if (j+k)%3 else '#dcdbd2',x,222.67,z,.392,.049,.326)
                box('#ebe6d9',x-.113,222.638,z+.107,.112,.011,.043)
                box(steel,x+.127,222.618,z+.016,.023,.068,.104)
                box(ink,x+.079,222.628,z-.017,.022,.048,.045)
                if (j*5+k)%4:
                    box('#ac8148',x+.08,222.601,z-.045,.041,.032,.053)

def study_shell():
    start('NineClass')
    floor_tile(66,76,211,220,F2)
    box(plaster,71,215.51,8.025,9.65,8.98,.026)
    block(plaster,66,66.23,211,220,F2,8.04)
    block(plaster,75.81,76,211,220,F2,8.04)
    box(skirt,66.24,215.46,4.622,.04,8.91,.144)
    box(skirt,75.79,215.46,4.622,.04,8.91,.144)
    box(skirt,71.16,219.87,4.622,6.32,.06,.144)
    print_x('limewash',66.232,215.56,F2,8.68,3.47)
    print_x('limewash',75.808,215.56,F2,8.68,3.47,-1)
    front('limewash',71.16,219.898,F2,6.32,3.47)
    # Three clear bays to the courtyard, with a sill, grilles, radiators and folds.
    block(plaster,66,76,211,211.22,4.4,5.46)
    block(plaster,66,76,211,211.22,7.72,8.04)
    hit(71,211.1,6.58,10,.16,2.3)
    for j in range(4):
        box(cream,66.32+3.12*j,211.09,6.6,.54,.28,2.31)
    for x in (67.88,71,74.12):
        front('PaneClear',x,211.07,5.46,2.62,2.26)
        for k in range(5):
            box(trim,x+(k-2)*.655,211.07,6.59,.056,.132,2.26)
        for z in (5.46,6.54,7.72):
            box(trim,x,211.07,z,2.73,.18,.08)
        for z in (5.48,6.41):
            box(trim,x,210.86,z,2.71,.09,.061)
        for j in range(15):
            box(trim,x+(j-7)*.185,210.86,5.945,.031,.041,.94)
        for j in range(18):
            box('#e0dbcc',x+(j-8.5)*.101,211.304,4.99,.081,.14,.61)
        for z in (4.746,5.24):
            box('#c6bbaa',x,211.34,z,2.02,.07,.043)
        rail=7.84
        rod(steel,(x-1.55,211.43,rail),(x+1.55,211.43,rail),.022)
        for side in (-1,1):
            for k in range(36):
                def fold(t,h):
                    return (x+side*(1.55-t*(.047+.008*(7.8-h))/3),211.43+.054*cos(t*pi/6)+.009*sin(h*3+t*.4),h+.016*sin(t*.6)*(7.82-h))
                for a,b in [(5.26,5.68),(5.68,6.42),(6.42,7.52),(7.52,7.82)]:
                    q=[fold(k,a),fold(k+1,a),fold(k+1,b),fold(k,b)]
                    uv=rectuv(1/36,(b-a)/2.56,k/36,(a-5.26)/2.56)
                    face('drape',q,uv)
                    face('drape',q[::-1],uv[::-1])
    for x,s in [(66.25,1),(75.79,-1)]:
        box(walnut,x+s*.03,215.46,6.37,.099,5.58,1.69)

        box(steel,x+s*.134,215.46,5.523,.175,5.59,.051)
        for line in range(4): box('#999b96',x+s*.348,212.13,7.34+line*.02,.017,.97,.008)
        box('#ede9dc',x+s*.17,212.13,7.45,.31,1.12,.365)
        box('#6e7676',x+s*.335,212.13,7.36,.021,.982,.061)
        for dy in (-1,1):
            box(ink,x+s*.14,215.46+dy*2.41,7.53,.233,.22,.41)
            rod('#474848',(x+s*.25,215.46+dy*2.41,7.53),(x+s*.27,215.46+dy*2.41,7.53),.089,14)

    box('#568490',66.263,218.91,6.29,.061,1.15,1.44)
    front('duty',68.75,219.887,5.81,.84,1.08)
    for x in (68.17,68.28,68.39):
        box('#ebe6db',x,219.875,5.711,.085,.029,.086)
        box('#d6d0c7',x,219.854,5.718,.04,.019,.05)
    box('#98958e',75.75,219.77,6.235,.08,.08,3.37)
    hit(75.47,212.16,F2+.465,.42,1.075,.93)
    # Wall clock with bezel and hour marks.
    for x,r,mat in [(66.31,.229,ink),(66.342,.203,'#fff7df')]:
        rod(mat,(x-.08,215.46,7.562),(x,215.46,7.562),r,32)
    for j in range(12):
        t=j*pi/6
        box(ink,66.347,215.46+.177*sin(t),7.562+.177*cos(t),.012,.016,.023)
    for t,r in [(1.8,.099),(2.85,.158)]:
        rod(ink,(66.36,215.46,7.562),(66.36,215.46+r*sin(t),7.562+r*cos(t)),.009)
    # Exposed surface wiring alongside the window wall.
    for x in (66.39,75.63):
        post('#81827c',x,211.46,F2,.055,3.47)
        for h in (4.8,6.45,7.55):
            post('#535553',x,211.46,h,.067,.045)
    # Ceiling beams, suspended fluorescent fittings and fans.
    for x in (69.44,72.56):
        box(plaster,x,215.52,7.954,.21,8.93,.17)
    for x in (67.9,71,74.1):
        for y in (212.47,215.5,218.53):
            for u in (-.52,.52):
                post(steel,x+u,y,7.57,.009,.47,6)
            box('#a7a49c',x,y,7.584,1.39,.194,.064)
            for v in (-.055,0,.055):
                rod('#fffde6',(x-.66,y+v,7.533),(x+.66,y+v,7.533),.021,8)
    for x in (69.44,72.56):
        for y in (213.6,217.4):
            post(steel,x,y,7.342,.033,.55)
            post(trim,x,y,7.21,.136,.148,16)
            for j in range(3):
                t=x+y+j*tau/3
                def blade(u,v):
                    return x+u*cos(t)-v*sin(t),y+u*sin(t)+v*cos(t),7.287+v*.21
                q=[blade(.09,-.042),blade(.716,-.072),blade(.72,.071),blade(.09,.046)]
                face('#b3b4b0',q[::-1])
                face(trim,q)
    box(plaster,68.43,215.52,7.931,.18,8.93,.19)
    window_details()

def room_identity(n):
    start(prefix(n)+'Identity')
    print_x(graphic('lesson',n),66.339,215.46,5.575,5.46,1.59)
    print_x('newyear' if n==9 else 'back'+str(n),75.701,215.46,5.575,5.46,1.59,-1)
    print_x(graphic('wishes',n),75.796,219,5.74,1.23,1.34,-1)
    sx,sy=66.754,214.966
    z=F2+.16
    print_n(graphic('class_std',n),sx,sy+.013,z+.737,.332,.227)
    front(graphic('class_std',n),sx,sy-.013,z+.737,.332,.227)
    if n==9:
        for x in [75.66,68.54]:
            for j in range(80):
                def knot(k): return (x,212.74+k*.068,(7.26 if x>70 else 7.93)-.17*abs(sin(k*pi/16)))
                rod(['#ce3052','#ecc146','#9e4c9b'][j//16%3],knot(j),knot(j+1),.029 if j%2 else .041,6)
    
    personal_effects(n)

def window_details():
    for x in (67.88,71,74.12):
        # Slotted sash tracks, latch tongues, stone sill and radiator feed.
        box('#d1c6b3',x,211.199,5.442,2.78,.32,.067)
        for h in (5.51,6.49,6.59,7.67):
            box('#877e73',x,211.149,h,2.62,.014,.015)
        for s in (-1,1):
            for z in (6.12,6.97):
                u=x+s*.655
                box('#887e71',u,211.15,z,.048,.029,.112)
                rod(steel,(u,211.17,z),(u+s*.086,211.193,z+.036),.014,6)
            for j in range(5):
                u=x+s*(1.07+j*.11)
                post(steel,u,211.43,7.796,.013,.055,6)
            for h in (4.746,5.24):
                rod('#b6ac9e',(x+s*.9,211.32,h),(x+s*1.26,211.32,h),.028)
            post('#bfbaac',x+s*1.26,211.32,F2,.028,.72)
            post('#8c8071',x+s*1.09,211.32,5.24,.019,.079)
            post('#802d28',x+s*1.09,211.32,5.313,.051,.021,10)
    for x,s in [(66.25,1),(75.79,-1)]:
        for y in (211.73,211.82,211.91):
            box('#95938b',x+s*.331,y,7.54,.018,.05,.009)
        box('#afd577',x+s*.336,212.54,7.47,.017,.034,.015)
        for j in range(8):
            box('#414744',x+s*.366,211.73+j*.114,7.352,.033,.009,.051)
    # Motor end caps, concentric vent rings and blade brackets.
    for x in (69.44,72.56):
        for y in (213.6,217.4):
            for h,r in [(7.196,.098),(7.18,.064),(7.344,.142),(7.364,.09)]:
                post('#99978f',x,y,h,r,.021,16,r*.88)
            for j in range(3):
                t=x+y+j*tau/3
                rod('#85847d',(x,y,7.265),(x+.24*cos(t),y+.24*sin(t),7.265),.021,6)
    for x in (67.9,71,74.1):
        for y in (212.47,215.5,218.53):
            for side in (-1,1):
                box('#c6c1b5',x+side*.664,y,7.55,.038,.198,.089)
                post('#8b8984',x+side*.52,y,7.99,.046,.03,10)

def personal_effects(n):
    # Window-side reading corner. Vary the height, contents and plant placement.
    rng=random.Random(814*n)
    tints=['#44667b','#985242','#4d7166','#bd9352','#784956','#877860']
    accent=tints[(n-9)%6]
    shelf=75.47
    y=212.16
    top=F2+.93
    for dy in (-.52,.52):
        box('#996340',shelf,y+dy,(F2+top)/2,.42,.036,top-F2)
    for z in (F2+.06,F2+.414,top):
        box('#c79e72',shelf,y,z,.423,1.06,.033)
    for level in range(2):
        v=y-.49
        for j in range(rng.randrange(14,23)):
            w=rng.uniform(.022,.045)
            h=rng.uniform(.195,.31)
            u=shelf+rng.uniform(-.025,.02)
            z=F2+.077+level*.354
            box(rng.choice(tints),u,v+w/2,z+h/2,.25,w,h)
            box('#ebdaba',u-.126,v+w/2,z+.072,.004,w*.77,.046)
            box('#ede5d1',u,v+w/2,z+h,.236,w*.83,.002)
            v+=w+.003
    for i in range(1+n%2):
        u,v=shelf,y+.32*(-1)**i
        z=top+.017
        post(accent,u,v,z,.087,.154,14,.128)
        post('#ded1b5',u,v,z+.135,.136,.034,14)
        post('#463828',u,v,z+.169,.12,.005)
        for j in range(13):
            angle=j*2.4+n
            h=rng.uniform(.14,.45)
            r=rng.uniform(.09,.216)
            def leaf(t,w):
                return (u+r*t*cos(angle)-w*sin(angle),v+r*t*sin(angle)+w*cos(angle),
                        z+.173+h*(t*1.96-1.32*t*t)-abs(w)*.42)
            for k in range(4):
                a,b=k*.25,(k+1)*.25
                for sign in (-1,1):
                    q=[leaf(a,0),leaf(b,0),leaf(b,sign*.041*sin(b*pi)),leaf(a,sign*.041*sin(a*pi))]
                    face('#608245' if sign>0 else '#4c753f',q)
                    face('#819b57',q[::-1])
    # A few canvas totes on the desk hooks, as in the view from the front door.
    for row in range(7):
        x=68.86+.838*row
        for col,y in enumerate((212,212.63,214.05,214.68,216.28,216.91,218.34,218.97)):
            side=1 if col%2 else -1
            if rng.random()<.21:
                v=y+side*.305
                c=rng.choice([accent,'#d7ccbc','#a6b2b5','#323948'])
                def bag(t,k):
                    return (x+(.134+.017*k)*cos(t),
                            v+(.051+.009*cos(t*7))*sin(t),
                            F2+.145+.119*k+.014*cos(4*t))
                for j in range(16):
                    a,b=tau*j/16,tau*(j+1)/16
                    for k in range(3):
                        face(c,[bag(a,k),bag(b,k),bag(b,k+1),bag(a,k+1)])
                for s in (-1,1):
                    rod(c,(x+s*.11,v,F2+.496),(x,y+side*.283,F2+.685),.011,6)
                box(steel,x,y+side*.278,F2+.69,.04,.064,.018)
            # Stitched pencil cases and zipper pulls at the outer edge.
            if rng.random()<.26:
                v=y-.106
                z=F2+.816
                mat=rng.choice([accent,'#3c505c','#bfa99d'])
                rod(mat,(x+.18,v-.102,z),(x+.18,v+.102,z),.032,10)
                box('#c9bba1',x+.18,v,z+.032,.007,.19,.004)
                box(steel,x+.19,v+.076,z+.035,.029,.011,.006)
    # Teacher's register and a small pile of corrected exercise books.
    for j in range(2+n%4):
        x,y=67.45+.007*sin(j*n),216.105+.009*cos(j)
        z=F2+.972+.017*j
        box('#e1d9c4',x,y,z+.007,.248,.16,.014)
        box(accent,x,y,z+.015,.255,.165,.002)
        box('#f4eddb',x+.066,y,z+.017,.052,.091,.002)
    rod('#ae352b',(67.17,216.041,5.53),(67.265,216.15,5.53),.007)

def furniture():
    rng=random.Random(201809)
    # Thin, rolled edges on moulded desk tops.
    def desktop(x,y,z,tint):
        def rim(h,r):
            return [(x+(.207+r*cos(i*pi/8))*dx,y+(.271+r*sin(i*pi/8))*dy,z+h)
                    for dx,dy in [(1,1),(-1,1),(-1,-1),(1,-1)]
                    for i in (range(5) if dx*dy>0 else range(4,-1,-1))]
        prev=rim(.744,.018)
        face(tint,prev[::-1])
        for h,r in [(.75,.026),(.773,.026),(.781,.023),(.784,.016)]:
            cur=rim(h,r)
            for i in range(len(cur)):
                face(tint,[prev[i-1],prev[i],cur[i],cur[i-1]])
            prev=cur
        face(tint,prev)
    covers=['#92b9cc','#b66f60','#b3bb82','#eac994','#87a99f','#cda0a5','#4b7596']
    jackets=['#205270','#253147','#3799bd','#994d4d','#3c3d40','#e0d6c8']
    def stack(x,y,z,n):
        # Slight offsets, uneven paper edges and independently rotated covers.
        for j in range(n):
            dx,dy=rng.uniform(-.024,.024),rng.uniform(-.019,.019)
            a=rng.uniform(-.116,.116)
            w=rng.uniform(.235,.281)
            d=rng.uniform(.171,.207)
            h=rng.uniform(.008,.029)
            def pt(u,v,e):
                return x+dx+u*cos(a)-v*sin(a),y+dy+u*sin(a)+v*cos(a),e
            def page(s,t,e):
                return [pt(i*s/2,k*t/2,e) for i,k in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            c=rng.choice(covers)
            lo=page(w,d,z)
            hi=page(w,d,z+h)
            for k in range(4):
                face(c if k==0 else rng.choice(['#efe9db','#e2dccc','#d7d0bf']),[lo[k-1],lo[k],hi[k],hi[k-1]])
            face(c,page(w+.004,d+.006,z+h+.001))
            z+=h+.001
        if n and rng.random()<.62:
            face('worksheet',page(w*.975,d*.955,z+.001),[(0,1),(0,0),(1,0),(1,1)])
        elif n:
            face('textbook',page(w,d,z+.001),[(0,1),(0,0),(1,0),(1,1)])
        return z
    def bottle(x,y,z):
        post(rng.choice(['#43596e','#b4cfd3','#e0e3df','#b99a90','#9eabb1']),x,y,z,.038,.19,10)
        post('#c6b08a',x,y,z+.19,.038,.032,10,.025)
        post('#34414e',x,y,z+.222,.029,.026,10)
        post('#edebdb',x,y,z+.073,.039,.061,12)
    def chair(x,y,z,tint):
        for side in (-1,1):
            v=y+side*.19
            rod('#676966',(x+.09,v,z+.04),(x-.121,v,z+.414),.022,6)
            rod('#686a69',(x-.105,v,z+.406),(x+.19,v,z+.765),.02,6)
            box('#4d4740',x,v,z+.029,.435,.055,.058)
        box(tint,x,y,z+.442,.39,.428,.05)
        # Contoured moulded backs with open ventilation slots and a handhold.
        def panel(t,lo,hi):
            return (x+.16+.122*(hi-.59)+.044*(1-t*t),y+.216*t,z+hi+lo)
        def strip(a,b,bot,top):
            def curve(t):
                return .012*sin(2*t*pi)+.014*t*t
            q=[panel(t,curve(t),u) for t,u in [(a,bot),(b,bot),(b,top),(a,top)]]
            face(tint,q)
            face(tint,q[::-1])
        for i in range(14):
            a,b=i/7-1,(i+1)/7-1
            mid=(a+b)*.5
            for lo,hi in [(.562,.631),(.647,.682),(.698,.733),(.749,.784)]:
                strip(a,b,lo,hi if .14<abs(mid)<.85 else hi+.016)
            if abs(mid)>.28: strip(a,b,.784,.815 if abs(mid)>.85 else .851)
            strip(a,b,.84,.864 if abs(mid)<.85 else .847)
    for row in range(7):
        start('NineDesks%02d'%row)
        for col,y in enumerate([212,212.63,214.05,214.68,216.28,216.91,218.34,218.97]):
            x=68.86+.838*row
            tint=rng.choice(['#e9ac78','#e5a071','#dfa071','#df9665','#e7a373'])
            z=F2
            # Two bent side frames, wire book basket, cubby and pencil groove.
            for side in (-1,1):
                v=y+side*.251
                box('#595857',x,v,z+.028,.47,.048,.05)
                rod('#737572',(x+.125,v,z+.04),(x-.118,v,z+.695),.022,6)
                box('#a76945',x,v,z+.654,.41,.026,.142)
            box('#a9633b',x-.197,y,z+.646,.029,.531,.174)
            box(tint,x,y,z+.576,.417,.536,.036)
            desktop(x,y,z,tint)
            box('#8e4828',x-.186,y,z+.785,.012,.406,.003)
            box('#776e62',x,y,z+.145,.315,.475,.024)
            for j in range(15):
                v=y-.204+j*.029
                h=rng.uniform(.195,.303)
                offset=.014*sin(j*3.7+row)
                # Expose the page edges towards the front, leave a slim coloured spine.
                box(rng.choice(['#eee6d7','#dfd1b6','#dcdad7']),x+offset,v,z+.156+h/2,.213,.025,h)
                box(rng.choice(covers),x+offset,v+.013,z+.156+h/2,.22,.003,h+.005)
            for dx in (-.144,.144):
                for j in range(8):
                    box(steel,x+dx,y+(j-3.5)*.065,z+.224,.006,.006,.162)
                box(steel,x+dx,y,z+.303,.008,.471,.009)
            for side in (-1,1):
                box(steel,x,y+side*.23,z+.303,.293,.008,.009)
                for j in range(4):
                    box(steel,x+(j-1.5)*.062,y+side*.23,z+.224,.006,.006,.162)
            stack(x+.01,y-.094,z+.786,rng.choice([0,0,1,2,3,4,5,6,7,8]))
            if rng.random()<.46: stack(x,y+.135,z+.786,rng.randrange(1,4))
            else:
                box('#fff8e8',x+.088,y+.134,z+.79,.22,.172,.008)
                face('exercise',[(x-.021,y+.049,z+.795),(x+.197,y+.049,z+.795),
                                 (x+.197,y+.219,z+.795),(x-.021,y+.219,z+.795)],[(0,1),(0,0),(1,0),(1,1)])
                rod('#283b51',(x+.103,y+.062,z+.801),(x+.083,y+.198,z+.801),.006,7)
                rod(steel,(x+.103,y+.062,z+.801),(x+.106,y+.046,z+.801),.005,7,.001)
                rod('#9badb8',(x+.089,y+.16,z+.806),(x+.083,y+.198,z+.806),.002,5)
            if rng.random()<.15: bottle(x-.176,y+.228,z+.786)
            chair(x+.404,y,z,tint)
            if rng.random()<.27:
                color=rng.choice(jackets)
                for j in range(16):
                    def drape(i,k):
                        t=i/16-.5
                        return (x+.612+.024*cos(i*1.8)+[.042,.014,-.057,-.145][k],
                                y+t*(.52-.07*sin(pi*k/3)),z+[.393+.062*cos(i*.5),.878,.888,.465][k]+.022*cos(t*5))
                    for k in range(3):
                        q=[drape(j,k),drape(j+1,k),drape(j+1,k+1),drape(j,k+1)]
                        face(color,q)
                        face(color,q[::-1])
            if row==0 and not col%2:
                hit(71.375,y+.315,F2+.4,5.48,1.2,.80)
    start('NineTeacher')
    z=F2+.16
    block('#bba792',66.23,67.75,211.56,218.42,F2,z,False)
    face('platform',[(66.23,211.56,z+.002),(67.75,211.56,z+.002),(67.75,218.42,z+.002),(66.23,218.42,z+.002)])
    for k in range(11):
        box('#786855',67.752,211.82+k*.6,z-.08,.006,.007,.156)
    hit(66.9,214.99,F2+.077,1.34,6.86,.153)
    tilt=atan2(.156,.35)
    hit(67.717,214.99,F2+.037,6.86,.384,.09)
    collisions[-1].extend([pi/2,tilt])
    # Grey steel teacher's desk, with square tube legs, low side rails and inset drawers.
    for y in (214.75,216.17):
        for x in (67.16,67.60):
            box('#a09d95',x,y,z+.395,.033,.033,.787)
            box('#464341',x,y,z+.015,.037,.037,.026)
            box('#797672',x,y,z+.087,.034,.034,.008)
        box('#999993',67.38,y,z+.178,.46,.023,.025)
        box('#868888',67.38,y,z+.653,.45,.029,.172)
        box('#aaa9a4',67.38,y,z+.59,.459,.033,.012)
    box('#969591',67.38,215.46,z+.781,.598,1.606,.032)
    box('#c2c2bc',67.38,215.46,z+.802,.61,1.62,.014)
    box('#676868',67.38,215.46,z+.747,.526,1.5,.031)
    box('#aaa9a4',67.38,215.46,z+.662,.47,1.405,.161)
    for y in (215.115,215.805):
        box('#8b8b86',67.14,y,z+.665,.014,.666,.127)
        box(steel,67.123,y,z+.69,.022,.091,.012)
    hit(67.38,215.46,z+.4,.54,1.6,.816)
    # Cantilever chair faces the class. The newspaper/cushion rests on the seat.
    for y in (215.25,215.65):
        def frame(t):
            return 66.713-.195*cos(t),y,z+.247+.184*sin(t)
        for k in range(12):
            rod('#524443',frame((k/12-.5)*pi),frame(((k+1)/12-.5)*pi),.029,10)
        for height in (.063,.431):
            rod('#524443',(66.707,y,z+height),(66.988,y,z+height),.028,10)
        box('#562e21',66.79,y,z+.029,.43,.064,.055)
        rod('#504544',(66.554,y,z+.418),(66.419,y,z+.895),.017,10)
    box('#793d29',66.773,215.45,z+.459,.466,.448,.046)
    for j in range(5):
        box('#713a28',66.51-j*.015,215.45,z+.595+j*.065,.04,.47,.057)
    for j in range(10):
        def cushion(k,side):
            return 66.565+.043*k,215.45+side*.211,z+.488+.026*((k-5)/5)**2+.005*sin(k+side)
        face('cushion',[cushion(j,-1),cushion(j+1,-1),cushion(j+1,1),cushion(j,1)],rectuv(.1,1,j*.1))
    # Small red-headed class standard beside the window side of the chair.
    # Its face points towards the front doorway, independent of the desk.
    start('NineStandard')
    sx,sy=66.754,214.966
    post('#545555',sx,sy,z+.004,.113,.021,28)
    post('#a7a7a3',sx,sy,z+.025,.035,.048,16,.016)
    post('#a6a69f',sx,sy,z+.062,.012,.721,14)
    box('#9b9890',sx,sy,z+.851,.345,.023,.243)

    # Keyboard, mouse, gooseneck microphone, chalk boxes, pen and loose paper.
    start('NineSupplies')
    top=z+.81
    box('#262a2c',67.32,215.72,top+.003,.318,.574,.006)
    box('#3c4143',67.32,215.65,top+.017,.149,.383,.023)
    for i in range(5):
        for j in range(16):
            box('#72777a' if j%6 else '#565a5a',67.268+i*.026,215.487+j*.022,top+.031,.023,.019,.006)
    ellipse('#191c20',(67.31,215.924,top+.024),(.054,.035,.023),14,7)
    box('#eee8dc',67.35,215.234,top+.006,.276,.21,.011)
    face('worksheet',[(67.212,215.129,top+.013),(67.488,215.129,top+.013),
                      (67.488,215.339,top+.013),(67.212,215.339,top+.013)],[(1,0),(1,1),(0,1),(0,0)])
    rod('#494041',(67.227,215.194,top+.019),(67.397,215.16,top+.019),.005,8)
    for i,c in enumerate(['#74aeb2','#ded8c3','#9f4c46']):
        box(c,67.43,214.755+i*.082,top+.037,.119,.073,.073)
        box('#f4eee4',67.49,214.755+i*.082,top+.037,.003,.05,.039)
    post('#34312f',67.46,215.06,top,.037,.086,14)
    for j in range(6):
        rod(rng.choice(covers),(67.46,215.06,top+.035),(67.43+.012*j,215.06+.022*cos(j),top+.151+.015*sin(j)),.004,6)
    post('#303031',67.244,214.82,top,.048,.019)
    rod(ink,(67.244,214.82,top+.019),(67.229,214.82,top+.215),.006)
    rod(ink,(67.229,214.82,top+.215),(67.156,214.82,top+.269),.009)
    # Storage by the radiator and red stacked chairs visible behind the lectern.
    box('#b3afa4',66.593,214.342,z+.272,.474,.712,.531)
    for j in range(3):
        box('#e4e1d8',66.835,214.342,z+.098+.173*j,.012,.69,.159)
        box('#484747',66.845,214.342,z+.13+.173*j,.015,.088,.012)
    stack(66.625,214.325,z+.54,5)
    for j in range(4):
        box('#a92f28',66.695,213.72,z+.348+j*.049,.44,.437,.035)
        box('#b2362f',66.47+j*.024,213.72,z+.615+j*.048,.025,.44,.379)
    for i in (-1,1):
        for j in (-1,1): box('#b2392d',66.695+i*.182,213.72+j*.18,z+.17,.036,.038,.342)
    post('#cb3a29',66.76,211.94,z,.17,.333,16,.21)
    post('#852d25',66.76,211.94,z+.333,.196,.003,16)
    for j in range(6):
        rod('#f0ded2',(66.385,213.1+.06*j,5.56),(66.447,213.109+.06*j,5.56),.006,8)
    # Two board tracks and centre divider.
    for y in (212.75,215.29,218.17):
        box('#806242',66.356,y,6.37,.048,.041,1.622)
    for h in (5.574,7.169):
        box('#b19b71',66.361,215.46,h,.036,5.47,.019)
    for y in (212.86,215.18,215.41,218.06):
        for z in (6.16,6.42):
            rod(steel,(66.36,y,z),(66.413,y,z),.009)
        rod(steel,(66.413,y,6.16),(66.413,y,6.42),.012)
    for y in (214.11,217.42):
        box('#3a3836',66.399,y,5.562,.078,.167,.023)
        box('#b67634',66.399,y,5.587,.081,.17,.03)
    for j,tint in enumerate(['#f7cd79','#ffffff','#ffaaaa','#bce6f2']):
        rod(tint,(66.41,216.3+j*.15,5.558),(66.38,216.402+j*.15,5.558),.009)
    # Exposed conduit, speaker leads and camera brackets in the reference.
    for x in (66.28,75.76):
        rod('#c3c2b9',(x,211.53,7.66),(x,219.72,7.66),.017)
    for j in range(3):
        box(ink,66.38,218.43+j*.306,7.38+.05*cos(j),.222,.253,.341)
        rod('#484744',(66.49,218.43+j*.306,7.38),(66.512,218.43+j*.306,7.38),.084,16)
    for i in range(2):
        def wire(t):
            return 66.332,217.28+t*.98,5.46-.17*sin(pi*t)-.049*sin(t*14+i*2)
        for j in range(24): rod(ink,wire(j/24),wire((j+1)/24),.006,6)
    for x,y in [(66.56,211.66),(75.48,213.8),(75.48,216.96)]:
        post('#dbd8cb',x,y,7.39,.069,.209,12)
        ellipse(ink,(x,y,7.382),(.057,.057,.053),12,5)
    # Electrical cabinet beside the board.
    for y in (218.64,219.18):
        box('#c6c7c3',66.306,y,6.28,.045,.522,1.31)
        box(ink,66.34,y,6.28,.024,.029,.135)
        for i in range(5): box('#676d69',66.33,y,6.7+i*.033,.009,.32,.011)
    for j in range(2):
        box('#e0ddd5',66.25,218.88,5.395+j*.135,.047,.25,.105)

def classroom():
    lobby_and_stairs()
    corridor()
    first=len(collisions)
    study_shell()
    furniture()
    start('FloorAssembly')
    parts=[o for o in objects if o.name.startswith(('NineClass','NineDesks','NineTeacher','NineSupplies','NineStandard'))]
    template=collisions[first:]
    del collisions[first:]
    # Place the original last so copies always inherit the authoring transform.
    for n,left,scale in reversed(rooms):
        def place(ob):
            ob.location.x=left+(ob.location.x-66)*scale
            ob.scale.x=scale
        for src in parts:
            ob=src if n==9 else src.copy()
            if n!=9:
                ob.name=src.name.replace('Nine',prefix(n))
                scene.collection.objects.link(ob)
                objects.append(ob)
            if 'Desks' in src.name:
                # Rotate the seven sets of personal belongings on the same grid.
                row=int(src.name[-2:])
                ob.location.x+=.838*((row+n-9)%7-row)
            place(ob)
        for original in template:
            row=original.copy()
            row[0]=row[0].replace('Nine',prefix(n))
            row[1]=round(left+(row[1]-66)*scale,4)
            if len(row)==9:
                # Only the ramp's horizontal run changes.
                run=row[6]*cos(row[8])*scale
                rise=row[6]*sin(row[8])
                row[6],row[8]=hypot(run,rise),atan2(rise,run)
            else:
                row[4]=round(row[4]*scale,4)
            collisions.append(row)
        room_identity(n)
        start('FloorAssembly')
        place(objects[-1])
    floor_doors()

def bake_furniture_shading():
    """Bake short-range ambient occlusion into the shared finish layer for WebGL."""
    from mathutils.bvhtree import BVHTree
    parts=[o for o in objects if o.name.startswith(('NineDesks','NineClass','NineTeacher','NineSupplies','NineStandard','NineLockers','NineFlights'))]
    points,polys=[],[]
    for ob in parts:
        base=len(points)
        matrix=ob.matrix_world
        points.extend(matrix @ v.co for v in ob.data.vertices)
        polys.extend(tuple(base+i for i in poly.vertices) for poly in ob.data.polygons)
    if not polys: return
    tree=BVHTree.FromPolygons(points,polys)
    directions=[Vector(v).normalized() for v in [(i,j,k) for i in (-1,1) for j in (-1,1) for k in (-1,1)]
                +[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]]
    for ob in parts:
        mesh=ob.data
        layer=mesh.color_attributes['Finish'].data
        rgb=np.empty((len(layer),4),dtype=np.float32)
        layer.foreach_get('color_srgb',rgb.ravel())
        # Keep coloured paper and steel legs legible in the shaded side of the room.
        rgb[:,:3]**=.81
        weights=np.ones(len(mesh.polygons),dtype=np.float32)
        counts=np.empty(len(mesh.polygons),dtype=np.int32)
        mesh.polygons.foreach_get('loop_total',counts)
        slot=mesh.materials.find(palette)
        matrix=ob.matrix_world
        normal_matrix=matrix.to_3x3().inverted().transposed()
        for poly in mesh.polygons:
            if poly.material_index!=slot: continue
            n=(normal_matrix @ poly.normal).normalized()
            p=matrix @ poly.center+n*.002
            dark=0.
            for d in directions:
                dot=n.dot(d)
                if dot<=.05: continue
                hitdist=tree.ray_cast(p,d,.45)[3]
                if hitdist is not None:
                    dark+=dot*(1-hitdist/.45)
            weights[poly.index]=1.03-.089*dark
        rgb[:,:3]*=np.repeat(weights,counts)[:,None]
        layer.foreach_set('color_srgb',rgb.clip(0,1).ravel())
