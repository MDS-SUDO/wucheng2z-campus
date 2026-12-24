"""Teaching courts, north extension traced from the July plan, residences."""
def building(x,y,w,d,h=19.6,levels=5,style='teach',details=False,interior=False):
    top=h-.46
    color=peach if style=='main' else cream
    if interior:
        # Leave a two-storey void for the lobby, stair, corridor and all six classrooms.
        for l,r,lo,hi in [(28.5,97.5,8.04,top),
                          (83,97.5,0,8.04),(28.5,76,0,4.4)]:
            box(color,(l+r)/2,y,(lo+hi)/2,r-l,d,hi-lo,True)
    else:
        box(color,x,y,top/2,w,d,top)
        hit(x,y,h/2,w,d,h)
    roof(x,y,w,d,top,'roof_dark' if style in ('teach','wing') else 'roof_gray')
    # Continuous red courses, white returns and a charcoal coping on all four sides.
    for sign in (-1,1):
        box('#48494c',x,y+sign*(d/2-.09),top+.41,w+.08,.34,.1)
        box('#48494c',x+sign*(w/2-.09),y,top+.41,.34,d+.08,.1)
        if style not in ('teach','wing'): continue
        for j in range(levels):
            z=.44+(top-.5)/levels*j
            if interior and j in (0,1): continue
            box('#c16859',x,y+sign*(d/2+.083),z+.14,w+.18,.194,.224)
            box('#b65f55',x+sign*(w/2+.086),y,z+.14,.194,d+.21,.224)
            box('#e8e0d2',x,y+sign*(d/2+.122),z+.305,w+.24,.208,.098)
        if d>22:
            for j in range(levels):
                z=.53+(top-.5)/levels*(j+.31)
                box('#c57668',x+sign*(w/2+.109),y,z,.233,d-.36,.14)
            for j in range(1,round(d/8.5)):
                box('#dd8a75',x+sign*(w/2+.087),y+d*(j/round(d/8.5)-.5),top/2,.21,.21,top)
        if style=='wing' and w>35:
            for j in range(1,round(w/8)):
                box('#cd766b',x+w*(j/round(w/8)-.5),y+sign*(d/2+.094),top/2,.28,.25,top)
    floor=(top-.5)/levels
    u=max(1,round(w/({'main':4,'wing':8}.get(style,9))))
    a=x-w/2
    b=x+w/2
    f=y-d/2
    for s in (1,-1):
        if interior and s==1:
            # Keep texture repeats aligned across the portal and the three windows.
            for l,r,z0,z1 in [(a,76,.38,4.4),(83,b,.38,8.04),(a,b,8.04,top-.13)]:
                wall(style,(l,f-.021),(r,f-.021),z0,z1-z0,(r-l)*u/w,(z1-z0)*levels/(top-.51),
                     (l-a)*u/w,(z0-.38)*levels/(top-.51))
        elif interior:
            for l,r,z0,z1 in [(a,b,.38,3.69),(a,78.91,3.69,4.4),(81.71,b,3.69,6.31),
                                   (78.2,78.91,4.4,6.31),(78.2,b,6.31,8.04),(a,b,8.04,top-.13)]:
                wall(style,(r,y+d/2+.021),(l,y+d/2+.021),z0,z1-z0,(r-l)*u/w,(z1-z0)*levels/(top-.51),
                     (b-r)*u/w,(z0-.38)*levels/(top-.51))
        else:
            wall(style,(x-w/2*s,y-s*(d/2+.021)),(x+w/2*s,y-s*(d/2+.021)),.38,top-.51,u,levels)
        side=style if d>=22 else 'wing'
        length=d-1.5 if d>=22 else d*.56
        wall(side,(x+s*(w/2+.024),y-s*length/2),(x+s*(w/2+.024),y+s*length/2),.46,top-.61,max(1,round(length/(4 if side=='main' else 8))),levels)
        if d>24:
            for j in range(levels):
                box('#d59084',x+s*(w/2+.05),y,.57+floor*j,.124,d,.144)
    box('#a99f96',x,y,.24,w+.12,d+.12,.48)
    box(rose,x,y,top-.14,w+.52,d+.52,.21)
    box(trim,x,y,top-.235,w+.75,d+.75,.21)
    if details:
        for j in range(levels):
            z=.38+floor*j
            if interior and j==1: continue
            end=76 if interior and j==0 else b
            box('#d8998b',(a+end)/2,f-.074,z+floor*.31,end-a,.132,.15)
            if style=='teach':
                box(trim,(a+end)/2,f-.144,z+floor*.63,end-a,.097,.061)
                box('#948f84',(a+end)/2,f-.143,z+floor*.592,end-a,.086,.049)
                for k in range(u):
                    ac=a+w/u*(k+.056)
                    if ac>end: continue
                    for dy in [.45,.67]:
                        box('#c9c5b9',ac,f-.242,z+floor*dy,.71,.46,.53)
                        box('#716d67',ac-.055,f-.48,z+floor*dy,.47,.046,.37)
                    for dx in (.407,.718):
                        box(trim,a+w/u*(k+dx),f-.079,z+.56*floor,.115,.14,.51*floor)
            elif style=='wing':
                for k in range(2*u):
                    px=a+w/(2*u)*(k+.5)
                    box(trim,px,f-.11,z+floor*.55,.09,.21,.56*floor)
                    box(trim,px,f-.11,z+floor*.72,w/(2*u),.23,.088)
                    ax=px+(-1)**k*.74
                    box('#c7c4bf',ax,f-.274,z+.446,.85,.55,.61)
                    box('#807a72',ax,f-.564,z+.446,.65,.06,.43)
            elif style=='main':
                for k in range(u):
                    box(trim,a+w/u*(k+.5),f-.085,z+floor*.31,w/u*.63,.2,.085)
                    box(trim,a+w/u*(k+.5),f-.08,z+floor*.52,.06,.14,.43*floor)
        # Weather covers and rainwater leaders at the ends of the long wings.
        for px in (a+.26,b-.26):
            post('#c8c3ba',px,f-.27,.26,.073,top-.57,8)
            for j in range(levels):
                post('#747573',px,f-.27,1.1+j*floor,.088,.063,8)
        for k in range(u+1):
            if interior and 66<a+k*w/u<83: continue
            if interior and k:
                for lo,hi in [(0,4.4),(8.04,top)]:
                    box('#da9886',a+k*w/u,f-.12,(lo+hi)/2,.138,.24,hi-lo)
                continue
            box('#da9886' if style=='teach' else '#cb715b',a+k*w/u,f-.12,top/2,.138,.24,top)
    else:
        for k in range(1,u,2):
            box('#d3a18e',a+k*w/u,f-.079,top/2,.24,.16,top)

def lobby(x,f,label=None):
    box('#484e4f',x,f-.08,2.05,6.84,.31,4.1)
    doors(x,f-.27,.11,6.61,3.38)
    box('#e0dace',x,f-1.6,3.75,8.1,3.3,.37)
    box('#86635c',x,f-1.6,4,8.3,3.4,.16)
    for s in (-1,1):
        post(metal,x+3.17*s,f-2.67,0,.155,3.77)
        hit(x+3.17*s,f-2.67,1.9,.29,.29,3.8)
    if label:
        box('#36434c',x,f-1.58,4.46,6,.24,1.51)
        front(label,x,f-1.714,3.73,5.94,1.48)

def stairwell(x,y,inward,photo=False):
    """A quarter-circle in the re-entrant corner, opening into the court.

    x,y is the intersection of the two inner wall planes. The sign, canopy
    and central pair of doors share the 45-degree bisector. The camera in
    BV1Jvu46iEdm (02:01–02:04) sees the sign between both teaching wings.
    """
    from mathutils.geometry import tessellate_polygon
    theta=inward*pi/4
    def local(u,r,z):
        return (x+u*cos(theta)+r*sin(theta),y+u*sin(theta)-r*cos(theta),z)
    def arc(t,r,z):
        a=theta+(t-.5)*pi/2
        return (x+r*sin(a),y-r*cos(a),z)

    # Fascia with closed upper and lower faces, stopping at the inner walls.
    def sector(r,z,h,mat,inner=0):
        for i in range(32):
            a,b=i/32,(i+1)/32
            p,q=arc(a,r,z),arc(b,r,z)
            v,w=arc(a,r,z+h),arc(b,r,z+h)
            face(mat,[p,q,w,v])
            if inner:
                m,n=arc(a,inner,z),arc(b,inner,z)
                j,k=arc(a,inner,z+h),arc(b,inner,z+h)
                face(mat,[j,v,w,k])
                face(mat,[m,n,q,p])
                face(mat,[n,m,j,k])
            else:
                face(mat,[(x,y,z+h),v,w])
                face(mat,[(x,y,z),q,p])

    if photo:
        radius=9.6
        north_portal(radius,local,arc,sector,theta)
    else:
        radius=6.55
        sector(radius+.13,19.34,.5,'#c89c88')
        sector(radius+.22,19.84,.21,rose)
        sector(radius+1.13,3.76,.11,'#e1d3bb')
        sector(radius+1.18,3.87,.31,'#b87c69')
        for i in range(32):
            a,b=i/32,(i+1)/32
            # Use the full rectified photo only once, with no marks baked into it.
            wall('glass',arc(a,radius,0)[:2],arc(b,radius,0)[:2],4.18,15.16,1/32,1,a)
        for i in range(9):
            post('#365654',*arc(i/8,radius+.008,0)[:2],4.18,.031,15.16,6)

        # Recessed portal between two glazed returns. Threshold and upper light
        # follow the same orientation as the three cast letters above the canopy.
        half=2.8
        recess=4.95
        for s in [-1,1]:
            a=local(s*half,recess,0)
            b=arc(.5+.5*s,6.15,0)
            if s<0: a,b=b,a
            wall('reflect',a[:2],b[:2],.03,3.73)
            col=local(s*2.46,6.04,0)
            post('#a99c8c',*col[:2],0,.19,3.77,16)
            hit(*col[:2],1.88,.37,.37,3.76)
        for i in range(4):
            a=-half+i*1.4
            wall('blue',local(a,recess,0)[:2],local(a+1.4,recess,0)[:2],.03,3.73,.26,.58,.24*i,0)
            if i in (1,2):
                u=(i-1.5)*.32
                rod(trim,local(u,recess+.14,.86),local(u,recess+.14,1.61),.028,8)
        for i in range(5):
            u=-half+i*1.4
            rod(metal,local(u,recess+.035,.03),local(u,recess+.035,3.76),.065,6)
        for z in [.08,2.78,3.65]:
            rod(metal,local(-half,recess+.055,z),local(half,recess+.055,z),.065,6)

        # Approximate the curved footprint with narrow strips instead of a
        # protruding square collider. Keep the shallow door recess accessible.
        for j in range(12):
            dx=(j+.5)*.5
            d=min(sqrt(6.15**2-dx**2),recess*sqrt(2)-dx)
            hit(x+inward*dx,y-d/2,1.88,.5,d,3.76)

    # Cast metal faces are independent of texture seams and stand proud of
    # the glass mullions. Contour coordinates are in millimetres, Y up.
    letters=json.loads(Path(__file__).with_name('teaching_letters.json').read_text())
    # The photo puts the centres 22%, 47%, 74% down the clear glazing.
    heights=(15.72,12.22,8.53) if photo else (15.92,11.96,8.0)
    scale=.00104 if photo else .00123
    for c,z in zip('教学楼',heights):
        paths=[[Vector((u*scale,v*scale,0)) for u,v in ring] for ring in letters[c]]
        # Blender's scan fill may bridge unrelated strokes of 学. Triangulate
        # each island separately, retaining any reverse-wound counters of 楼.
        def area(path):
            return sum(path[i-1].cross(v).z for i,v in enumerate(path))/2
        def contains(path,pt):
            inside=False
            for i,b in enumerate(path):
                a=path[i-1]
                if (a.y>pt.y)!=(b.y>pt.y) and pt.x<(pt.y-a.y)*(b.x-a.x)/(b.y-a.y)+a.x:
                    inside=not inside
            return inside
        def triangles():
            for outer in paths:
                if area(outer)<=0: continue
                group=[outer]+[h for h in paths if area(h)<0 and contains(outer,h[0])]
                pts=[pt for ring in group for pt in ring]
                for tri in tessellate_polygon(group):
                    yield [pts[j] for j in tri]
        def at(pt,r):
            return local(pt.x+(.22 if photo else 0),r,z+pt.y)
        front_r=radius+.24
        rear_r=radius+.085
        filled=0
        for a,b,d in triangles():
            filled+=abs((b-a).cross(d-a).z)*.5
            if (b-a).cross(d-a).z<0: b,d=d,b
            face('#ffda73',[at(pt,front_r) for pt in (a,b,d)])
            face('#ad6920',[at(pt,rear_r) for pt in (d,b,a)])
        assert abs(filled-sum(map(area,paths)))<.0001, (c,filled,sum(map(area,paths)))
        for path in paths:
            for j,b in enumerate(path):
                a=path[j-1]
                face('#9a5b22',[at(a,rear_r),at(b,rear_r),at(b,front_r),at(a,front_r)])


def north_portal(radius,local,arc,sector,theta):
    """East court photo. Work in metres along the facade (u) and outwards (r)."""
    sector(radius+.1,18.8,.22,'#473f39')
    sector(radius+.46,19.02,.64,'#e8a273')
    sector(radius+.49,19.66,.39,'#c97668')
    # The landing is above the vestibule. Only the outer rim rises above F2.
    sector(radius,4.31,.09,'#efe6d8')
    sector(radius,4.40,.21,'#aea08a',9.55)
    sector(radius+1.1,4.61,.14,'#aea08a',9.55)
    sector(radius+1.15,4.75,.49,'#e2bd96',9.55)
    sector(radius+1.16,5.24,.05,'#ecdbbd',9.55)
    # Fourteen panes around the curve. Reflections break at the mullions.
    panes=['#476367','#537773','#547873','#537d7b','#6b9aa1','#91cada','#a7e2ef',
           '#b3ecf6','#b3e5f2','#a4d4de','#9cd3db','#8abcd0','#608c92','#46696a']
    for i,tint in enumerate(panes):
        a,b=i/len(panes),(i+1)/len(panes)
        for j in range(8):
            z=5.29+j*1.689
            mat=tint
            if j==0 or (j==1 and i>=8) or (j==2 and i>=11):
                mat=['#4e696b','#749190','#567578','#799b9d'][i%4]
            if i<5 and j%2==0:
                mat=['#395656','#47645e','#486862','#4b706e','#608d93'][i]
            def panel(r,z,h,finish):
                wall(finish,arc(a,r,0)[:2],arc(b,r,0)[:2],z,h)
            panel(radius,z,1.689,mat)
            panel(radius+.005,z,1.689,"PaneBlue")
            panel(radius+.009,z,.021,'#456268')
            if i in (2,5,8,11) and j in (2,4,6):
                # Top-hung vent with a dark opening under the projecting sash.
                panel(radius+.02,z+.025,.72,'#182b30')
                p,q=arc(a,radius+.19,z+.16),arc(b,radius+.19,z+.16)
                face('#527982',[p,q,arc(b,radius+.025,z+.735),arc(a,radius+.025,z+.735)])
                rod('#263f43',p,q,.026,6)
        post('#314c50',*arc(a,radius,0)[:2],5.29,.018,13.51,6)
    # Dark recessed doors, transom lights, two round columns and stone treads.
    recess=7.65
    def line(u,v,r,z,h,mat):
        wall(mat,local(u,r,0)[:2],local(v,r,0)[:2],z,h)
    for i in range(12):
        u=i-6
        if i not in (5,6):
            line(u,u+1,recess,.78,2.56,'PaneDoor')
            line(u,u+1,recess+.036,.78,.17,metal)
        line(u,u+1,recess,3.34,1.05,'PaneDoor')
    for i in range(-6,7):
        if i: post(metal,*local(i,recess+.055,0)[:2],.78,.047,3.83,6)
    for z in (3.34,4.48):
        line(-6,6,recess+.09,z,.11,metal)
    for sign in (-1,1):
        a,b=local(sign*6,recess,0),local(sign*7.1,7.1,0)
        if sign<0: a,b=b,a
        wall('PaneDoor',a[:2],b[:2],.78,3.56)
        col=local(sign*2.66,9.2,0)
        post('#d5cabb',*col[:2],.78,.34,3.83,20)
        hit(*col[:2],2.3,.66,.66,4.6)
    def slab(u,r,end,z):
        face('#baaea0',[local(-u,end,z),local(u,end,z),local(u,r,z),local(-u,r,z)])
        for side in (-1,1):
            a,b=local(side*u,r,0),local(side*u,end,0)
            if side<0: a,b=b,a
            wall('#998c7f',a[:2],b[:2],0,z)
    slab(7.1,7.1,9.85,.78)
    line(-7.1,7.1,9.85,0,.78,'#998c7f')
    for k in range(5):
        r=9.85+k*.36
        z=.78-k*.15
        slab(6.55,r,r+.36,z)
        line(-6.55,6.55,r+.36,z-.15,.15,'#857c70')
        line(-6.55,6.55,r+.37,z-.035,.035,'#ddd3bf')
    for side in (-1,1):
        u=side*2.1-1
        face('#e3b348',[local(u,26,.055),local(u+.12,26,.055),
                         local(u+.12,11.65,.055),local(u,11.65,.055)])
    # A ramp over the treads lets the capsule walk up to the landing.
    def solid(r,z,w,h,d,tilt=0):
        hit(*local(0,r,0)[:2],z,w,d,h)
        collisions[-1].extend([theta,tilt])
    for side in (-1,1):
        hit(*local(side*3.9,recess,0)[:2],2.65,5.8,.2,3.8)
        collisions[-1].extend([theta,0])
    solid(recess,3.95,2.0,1.22,.2)
    solid(8.475,.39,14.2,.78,2.75)
    slope=atan2(.75,1.8)
    solid(10.75-.09*sin(slope),.405-.09*cos(slope),13.1,.18,hypot(.75,1.8)+.1,slope)


def lecture():
    start('Auditorium')
    box('#ccc7bc',-26,394,9.55,68,51,19.1,True)
    roof(-26,394,68,51,19.1)
    box('panel',-26,367,13.71,32,5,11.6)
    box('#494746',-26,364.37,13.47,28,.35,7.74)
    for i in range(-21,22):
        box('#262d34',-26+.636*i,364.06,13.48,.24,.55,7.68)
    front('auditorium',-26,363.72,12.27,9,2.26)
    stairs(-26,363,30,36,.184,.39)
    box('concrete',-26,365.75,6.21,31,5.53,.86)
    doors(-26,368.24,6.63,28,5.06)
    for i in range(-2,3):
        x=-26+i*7.4
        post('#b0aa9e',x,365.04,0,.46,10.11,16)
        rod(cream,(x,363,7.71),(x,349,1.09),.068)
        for k in range(13):
            post(trim,x,362.91-k*1.14,6.6-k*.536,.043,1.14,6)
    for s in (-1,1):
        x=-26+25*s
        box('panel',x,369,10.3,15.8,15,20.6,True)
        front('hall',x,361.45,1.04,12.66,18.22,3)
        wall('hall',(x+7.94*s,369-s*6),(x+7.94*s,369+s*6),1.04,18.22,3)
        wall('hall',(-26+s*34.04,395-s*17),(-26+s*34.04,395+s*17),.8,16.5,9)
    plane('tile',-26,388,.016,90,94)

def north():
    # Plan pixels: on zongpingtu_clean, use 40m/309px scale bar,
    # centre of office projection (932,1948) at (0,310). Rotate +4.5 deg
    # in image coordinates to align the office axis to local grid north.
    def survey(u,v):
        x,y=(u-932)*40/309,(1948-v)*40/309
        t=radians(4.5)
        return x*cos(t)-y*sin(t),310+x*sin(t)+y*cos(t)
    x,y=survey(1020,650)
    a,b=survey(1208,848)
    start('Teaching04')
    building(x,y,43,10.8,20.1,5,'main',True)
    building(a,b,32.6,14.7,20.1,5,'main',True)
    west=a-13.2
    gap=y-5.4-(b+7.35)
    building(west,b+7.35+gap*.5,6.2,gap,20.1,5,'main')
    lobby(a,b-7.35,'four')
    start("Teaching04Garden")
    for sx in (a-11,a+11):
        box('hedgerow',sx,b-9,.48,9.3,2,.92)
        hit(sx,b-9,.48,9.3,2,.92)

    plane('brick',x+10,y-11,.026,71,58)
    for j in range(4):
        plane_tree(x-16+j*7,y-10,5.6,True)
        plane_tree(x-18+j*6,y-34,6.9,True)
    # The eastern edge of 7 is cut off in the clean crop. Reconstruct
    # length from the 6-floor gross area and 16.2 m measured depth.
    u,v=survey(2187,332)
    length=8878/6/16.2
    x,y=u+length/2,v-8.1
    start('Dormitory07')
    building(x,y,length,16.2,23.2,6,'wing',True)
    for i in (-1,1):
        building(x+i*38,y-8.96,11.7,1.74,23.2,6,'main')
    lobby(x,y-8.1,'seven')
    start("Dormitory07Garden")
    plane('brick',x,y-12,.022,length+6,22)
    for sign in (-1,1):
        for i in range(5):
            xx=x+sign*(9+7*i)
            box('hedgerow',xx,y-12.2,.46,6.85,2,.92)
            hit(xx,y-12.2,.46,6.83,2,.92)
            plane_tree(xx,y-12.2,5.8,True)
    start('NorthServices')
    building(49,389,68,15,14.1,4,'wing')
    building(67,404,18,15,14.1,4,'wing')
    for i,(x,y) in enumerate([(90,484),(189,484),(103,442),(191,442),(195,390),(195,342)]):
        start('Residence_%02d'%(i+1))
        building(x,y,71,16.8,19.4,6,'wing')
        lobby(x,y-8.4)
    for r in range(4):
        start('Faculty_Row_%d'%r)
        for i in range(3 if r>1 else 2):
            x=-269+i*82
            y=422+r*34
            building(x,y,70,15,12.4,4,'wing')
            for s in [-1,1]:
                face('#9d5d4d',[(x-35*s,y-8*s,12.42),(x+35*s,y-8*s,12.42),(x+35*s,y,14.21),(x-35*s,y,14.21)])
                face(cream,[(x+s*35,y-s*8,12.41),(x+s*35,y+s*8,12.41),(x+s*35,y,14.21)])

def districts():
    for s,name in [(-1,'West'),(1,'East')]:
        start('TeachingCourt_'+name)
        plane('brick',s*58,108,.021,89,86)
        building(s*57,139,76,15,details=True)
        building(s*88,102,14,59,details=True)
        building(s*71,79,20,13,details=True)
        lobby(s*39,131.5)
        start('CourtStair_'+name)
        stairwell(s*(88-14/2),139-15/2,-s)
        start('TeachingNorth_'+name)
        building(s*63,219,69,16,details=True,interior=s>0)
        if s>0:
            building(92,185,13,52,15.9,4)
            # Four-storey return, with the orange spandrel over the ground floor.
            box('#df8958',85.39,185,4.48,.19,52,1.48)
            box('#9d9285',85.4,185,1,.12,52,1.95)
            box('#9d9285',52,210.88,1,52,.13,1.95)
            box('#ed955e',52,210.81,4.81,52,.16,.64)
            box('#ec995f',75.65,210.81,9.56,.42,.22,18.85)
            building(76,166,19,14,15.9,4)
            plane('brick',66,193,.022,77,74)
            start('NorthStair_East')
            stairwell(92-13/2,219-16/2,-1,photo=True)
        else:
            # The west bar has no perpendicular return in the satellite crop.
            lobby(-62,211)
    for i,y in enumerate([121,225]):
        start('Dining_'+str(i+1))
        building(187,y,58,44,13.68,3,'wing')
        front('gym',187,y-22.16,.3,40,11.5,2,3)
        lobby(187,y-22.18)
        plane('tile',187,y,.014,82,68)
    lecture()
    north()
