"""West sports precinct in metres. Build with build_campus.py inside Blender.

Footprints and court arrangement: research/assets/sat_probe/zone_sports.jpg.
Main stand and floodlights: bili_20250831_stadium_wide_f034 and _city_f010.
Track, goal frames, turf, seats: dy_20241103_football_t00/t42/t54 and
dy_20240125_openday_aerial_stadium2. Dimensions other than the standard
sports markings are estimates, including seat count, lamp count and roof.
"""


def sports():
    WHITE, STONE, STEEL = '#f4f1e5', '#b9b5af', '#bbc5cc'
    METAL, DARK, GLASS = '#546270', '#343840', '#426271'
    TEAL, BLUE, RED, PINK = '#548289', '#226286', '#d64b34', '#c78a78'
    ROSE, RUBY = '#ac3e50', '#d86469'
    PV, PV2 = '#315b91', '#345e98'

    def tier(x, y, z, w, d, rise, mat, cap=False):
        # Use the photo sample on both the seat and the coloured riser.
        l, r = x-w/2, x+w/2
        bottom, top = y-d/2, y+d/2
        uv = [(0,0), (d/4,0), (d/4,1), (0,1)]
        face(mat, [(r,bottom,z-rise), (r,top,z-rise), (r,top,z), (r,bottom,z)], uv)
        face(mat, [(r,bottom,z), (r,top,z), (l,top,z), (l,bottom,z)], uv)
        face(STONE, [(l,bottom,0), (r,bottom,0), (r,bottom,z), (l,bottom,z)])
        face(STONE, [(r,top,0), (l,top,0), (l,top,z), (r,top,z)])
        if cap:
            face(mat, [(l,top,z-rise), (l,bottom,z-rise), (l,bottom,z), (l,top,z)], uv)

    R = 36.50
    HALF = (400 - 2*pi*(R + .30))/4  # two straights, measured 30 cm from the kerb
    LANE = 1.22
    CLAY, LAWN, PAINT = .055, .073, .092

    def arc(x, y, radius, width, z=PAINT, a=0, b=2*pi, segments=36, mat=None):
        """Continuous painted ribbon. No tubes sunk into the track."""
        edge = None
        for i in range(segments + 1):
            u = a + (b - a)*i/segments
            pair = [(x+r*cos(u), y+r*sin(u), z)
                    for r in (radius-width/2, radius+width/2)]
            if edge:
                q=[edge[0], edge[1], pair[1], pair[0]]
                face(mat or WHITE,q,[(a/4,b/4) for a,b,_ in q] if mat=='track' else None)
            edge = pair

    def border(x, y, w, d, thickness, z=PAINT):
        for s in (-1, 1):
            plane(WHITE, x+s*w/2, y, z, thickness, d)
            plane(WHITE, x, y+s*d/2, z, w+thickness, thickness)

    def pitch(x, y):
        # 105 x 68 m plus run-off around the chalk. The corners fit inside the bend.
        for i in range(28):
            plane('turf' if i%2 else 'turf2', x, y + (i-13.5)*3.84, LAWN, 68.8, 3.84, 4)
        border(x, y, 68, 105, .12)
        plane(WHITE, x, y, PAINT, 68, .12)
        arc(x, y, 9.15, .12, segments=64)
        for s in (-1, 1):
            end = y + s*52.5
            for d, w in [(5.5, 18.32), (16.5, 40.32)]:
                for k in (-1, 1):
                    plane(WHITE, x+k*w/2, end-s*d/2, PAINT, .12, d)
                plane(WHITE, x, end-s*d, PAINT, w+.12, .12)
            alpha = acos(5.5/9.15)
            arc(x, end-s*11, 9.15, .12, a=-s*pi/2-alpha, b=-s*pi/2+alpha, segments=24)
            for k in (-1, 1):
                ang = (k+1)*pi/2 - (s+1)*pi/4
                arc(x+34*k, end, 1, .12, a=ang,
                    b=ang+pi/2, segments=10)
            goal(x, end, s)
        for off in (-41.5, 0, 41.5):
            arc(x, y+off, .09, .16, segments=12)

    def lanes(x, y):
        # Differentiate the rubber racing surface from its runoff area.
        for s in (-1,1):
            plane('track',x+s*(R+4*LANE),y,.064,8*LANE,HALF*2)
            begin=0 if s>0 else pi
            arc(x,y+s*HALF,R+4*LANE,8*LANE,.064,begin,begin+pi,64,'track')
        for i in range(9):
            radius = R + LANE*i
            width = .084 if 0<i<8 else .21
            for s in (-1, 1):
                plane(WHITE, x+s*radius, y, LAWN, width, HALF*2)
                begin = 0 if s > 0 else pi
                arc(x, y+s*HALF, radius, width, LAWN, begin, begin+pi, 64)
        # Finish and 400 m stagger, 20 cm measuring offset in outer lanes.
        plane(WHITE, x-R-4*LANE, y-HALF+1, LAWN, 8*LANE, .10)
        for i in range(1,8):
            r = R + LANE*i + .20
            theta = pi + (2*pi*(r-R-.30)-1)/r
            arc(x, y-HALF, R+(i+.5)*LANE, LANE, LAWN, theta, theta+.10/r, 1)

    def goal(x, end, s):
        # Thin crossed quads keep the knotted net cheap enough for WebGL.
        floor = LAWN
        rear = end+s*2
        top = floor+2.44
        for k in (-1, 1):
            post = x+k*3.66
            hit(post, end, 1.25, .12, .12, 2.5)
            rod(WHITE, (post, end, floor), (post, end, top), .062)
            rod(WHITE, (post, end, top), (post, rear, floor), .03)
            rod(WHITE, (post, end, floor), (post, rear, floor), .03)
            for j in range(1, 10):
                u = j/10
                a, b = end+s*2*u, floor+(1-u)*2.44
                twine((post, a, floor), (post, a, b), (0, .009, 0))
                twine((post, end, b), (post, a, b), (0, 0, .009))
        rod(WHITE, (x-3.72, end, top), (x+3.72, end, top), .062)
        rod(WHITE, (x-3.66, rear, floor), (x+3.66, rear, floor), .028)
        for i in range(1, 35):
            xx = x-3.66+i*7.32/35
            twine((xx, end, top), (xx, rear, floor), (.009, 0, 0))
        for i in range(1, 16):
            yy, zz = end+s*i/8, top-2.44*i/16
            twine((x-3.66, yy, zz), (x+3.66, yy, zz), (0, .008*s, -.01))

    def twine(a, b, v):
        c, d = [tuple(t[i]+v[i] for i in range(3)) for t in (b, a)]
        face(WHITE, [a, b, c, d])
        face(WHITE, [d, c, b, a])

    def hoops(x, y):
        """Blue PU 28 x 15 m courts, south and middle of the eastern strip."""
        plane(TEAL, x, y, LAWN, 15.6, 28.6)
        border(x, y, 15, 28, .07)
        plane(WHITE, x, y, PAINT, 15, .07)
        arc(x, y, 1.8, .07, segments=20)
        for s in (-1, 1):
            ey = y + 14*s
            cy = ey - 1.575*s
            # Contrasting free throw lane, arc and three-point mark.
            plane(PINK, x, ey-s*2.9, .082, 4.9, 5.8)
            for side in (-1, 1):
                plane(WHITE, x+side*2.45, ey-2.9*s, PAINT, .07, 5.8)
                plane(WHITE, x+side*6.6, ey-1.495*s, PAINT, .07, 2.99)
            plane(WHITE, x, ey-s*5.8, PAINT, 4.9, .07)
            arc(x, ey-s*5.8, 1.8, .07, segments=20)
            angle = acos(6.6/6.75)
            arc(x, cy, 6.75, .07, a=-s*pi/2-pi/2+angle,
                b=-s*pi/2+pi/2-angle, segments=24)
            # A steel cantilever carries a small backboard and an orange rim.
            py = ey+s*1.02
            box(BLUE, x, py, .29, .65, .65, .50)
            box(BLUE, x, py, 1.48, .17, .17, 2.85)
            rod(BLUE, (x, py, 2.62), (x, ey-1.18*s, 3.48), .095)
            box(WHITE, x, ey-1.20*s, 3.56, 1.8, .09, 1.05)
            box(RED, x, ey-1.26*s, 3.41, .62, .025, .48)
            box(WHITE, x, ey-1.28*s, 3.41, .53, .025, .40)
            box(RED, x, ey-1.345*s, 3.12, .16, .22, .045)
            for k in range(12):
                a, b = (pi*i/6 for i in (k, k+1))
                c, d = cos(a), sin(a)
                post = (x+.225*c, cy+.225*d, 3.12)
                face(RED, [post, (x+.225*cos(b), cy+.225*sin(b), 3.12),
                           (x+.225*cos(b), cy+.225*sin(b), 3.07),
                           (post[0], post[1], 3.07)][::-1])
                twine(post, (x+.14*c, cy+.14*d, 2.74), (-.013*d,.013*c,0))
            arc(x, cy, .225, .042, 3.12, segments=12, mat=RED)
            hit(x, py, 1.50, .58, .58, 3)

    def racket(x, y, w, d):
        # The northern court cluster contains different sizes. Net games are
        # inferred from their proportions and the markings visible from above.
        plane(TEAL, x, y, LAWN, w+.6, d+.6)
        border(x, y, w, d, .065)
        plane(WHITE, x, y, PAINT, .065, d*.56)
        for s in (-1, 1):
            plane(WHITE, x, y+s*d*.28, PAINT, w, .065)
            box(STEEL, x+s*(w/2+.15), y, .74, .06, .06, 1.45)
        box(WHITE, x, y, 1.39, w+.30, .035, .06)
        for i in range(7):
            box(DARK, x, y, .67+.1*i, w+.30, .016, .016)
        hit(x, y, .70, w+.30, .08, 1.4)

    def floods(x, y):
        for side in (-1, 1):
            for end in (-1, 1):
                px, py = x+side*43, y+end*70
                box(STONE, px, py, .58, 1.05, 1.05, 1.10)
                hit(px, py, 1.5, .96, .96, 3)
                rod(STEEL, (px, py, 1.10), (px, py, 23.8), .24, 10, .105)
                for dz in (21.9, 23.6):
                    box(DARK, px, py, dz, .18, 3.45, .12)
                for k in (-1, 1):
                    box(DARK, px, py+k*1.05, 22.75, .14, .10, 2.20)
                    rod(STEEL, (px, py, 20.9), (px, py+k, 21.9), .055)
                for row in range(3):
                    for col in range(4):
                        fy = py+(col-1.5)*.83
                        fz = 22.0+row*.79
                        box(DARK, px-side*.28, fy, fz, .42, .7, .6)
                        # A downward-aimed reflector framed by a dark housing.
                        u = px-side*.62
                        yz = [(u+side*.12, fy-.30, fz-.24),
                              (u+side*.12, fy+.30, fz-.24),
                              (u-side*.12, fy+.30, fz+.24),
                              (u-side*.12, fy-.30, fz+.24)]
                        face(WHITE, yz if side<0 else yz[::-1])

    def balustrade(x, y0, y1, z, count):
        for i in range(count+1):
            box(STEEL, x, y0+(y1-y0)*i/count, z+.50, .037, .037, 1.0)
        for rise in (.20, 1):
            box(WHITE, x, (y0+y1)/2, z+rise, .055, y1-y0, .057)

    def stand(x, y):
        # Sohu 2020, frames 02/14: solid coloured terraces, no loose bleacher
        # chairs. The pink central stair ends below the level of the outer rows.
        x -= 50.5
        run = .85
        rise = .4
        floor = CLAY
        for s in (-1, 1):
            for bay, material in enumerate(('seatblue', 'seatorange', 'seatgreen')):
                yy = y+s*(21+18*bay)
                for i in range(13):
                    xx = x-run*(i+.5)
                    z = floor+(i+1)*rise
                    tier(xx, yy, z, run, 18, rise, material)
                    # A narrow, two-riser aisle for each seating bay.
                    xx += run*.25
                    box(STONE, xx, yy+s*8.45, z+.101, run*.50, 1.05, .204)
                    box(STONE, xx-run*.5, yy+s*8.45, z+.201, run*.50, 1.05, .404)
                box(STONE, x-11.85, yy, 2.64, 1.6, 18, 5.28)
                tier(x-12.36, yy, 6.1, .50, 18, .83, material, cap=True)
                balustrade(x-12.35, yy-9, yy+9, 6.1, 6)
            for row in range(13):
                h = (row+1)*rise + floor
                hit(x-run*(row+.5), y+s*39, h/2, run, 54, h)
            hit(x-11.85, y+s*39, 3, 1.6, 54, 6)

        # Broad central ceremonial stair and a railed landing.
        for i in range(8):
            h = floor+(i+1)*rise
            xx = x-run*(i+.5)
            box(ROSE, xx, y, h/2, run, 24, h)
            box(RUBY, xx+.408, y, h-.035, .055, 24, .07)
            hit(xx, y, h/2, run, 24, h)
        box(ROSE, x-9.725, y, 1.83, 5.85, 24, 3.66)
        hit(x-9.725, y, 1.83, 5.85, 24, 3.66)
        balustrade(x-6.92, y-12, y+12, 3.66, 135)
        for s in (-1, 1):
            yy = y+s*11.89
            for i in range(35):
                t = i/34
                box(WHITE, x-6.9*t, yy, .91+3.25*t, .036, .036, 1)
            for h in (.60, 1.43):
                rod(STEEL, (x, yy, h), (x-6.9, yy, h+3.25), .048, 6)
        # Purlins, four crimson rear pylons, open-front cantilever and LED fascia.
        for off in (-11.56, -3.85, 3.85, 11.56):
            box(ROSE, x-11.8, y+off, 6.3, .60, .62, 5.36)
            box(DARK, x-9.2, y+off, 8.92, 8.2, .24, .51)
            rod(DARK, (x-11.8, y+off, 6.8), (x-7, y+off, 8.86), .16)
        for i in range(7):
            box(STEEL, x-12.5+i*1.25, y, 9.07, .16, 24.8, .2)
        box(WHITE, x-8.9, y, 9.31, 8.45, 25.2, .24)
        # Map the white roof across its broad side.
        face("stand", [(x-4.675, y-12.60, 9.45), (x-4.675, y+12.60, 9.45),
                       (x-13.125, y+12.60, 9.45), (x-13.125, y-12.60, 9.45)],
             [(0, 0), (1.5, 0), (1.5, 1), (0, 1)])
        box(ROSE, x-4.7, y, 8.95, .32, 25.2, .80)
        box(DARK, x-4.52, y, 8.92, .058, 24.9, .62)
        for s in (-1, 1):
            box(ROSE, x-8.9, y+s*12.57, 9.16, 8.58, .15, .57)

    def platform(x, y):
        # A much smaller structure sits west of the northern track on the satellite.
        x -= 54.0
        box(STONE, x, y, 1.4, 7.4, 19.8, 2.8)
        hit(x, y, 1.4, 7.4, 19.8, 2.8)
        box(RUBY, x, y, 2.91, 7.8, 20.2, .22)
        for i in range(8):
            xx = x+3.7+(7.5-i)*.44
            h = (i+1)*.37
            box(ROSE, xx, y, h*.5, .44, 16, h)
            hit(xx, y, h*.5, .44, 16, h)
        balustrade(x-3.6, y-9.8, y+9.8, 3.02, 25)

    def gym(x, y):
        # The glass module is measured on bili_20250831_gym_glass_f004.
        # The location of the entrance and curtain wall extent are inferred.
        a, b = 44.95, 15.50
        box(DARK, x, y, 6.38, a*2, b*2, 12.76)
        hit(x, y, 6.4, a*2, b*2, 12.8)
        box(STONE, x, y, .22, a*2+.42, b*2+.42, .44)
        for nx, ny in ((-1,0), (1,0), (0,1), (0,-1)):
            half = b if nx else a
            bays = 20 if nx else 58

            def facade_point(t, z, depth):
                return (x+nx*(a+depth)-ny*t, y+ny*(b+depth)+nx*t, z)

            def trim(t, z, depth, w, d, h, mat):
                xx, yy, _ = facade_point(t, z, depth)
                box(mat, xx, yy, z, d if nx else w, w if nx else d, h)

            vertices = [facade_point(t, h, .05) for t, h in
                        ((-half,.40), (half,.40), (half,12.80), (-half,12.80))]
            face('gym', vertices, [(0,0), (bays/10,0), (bays/10,4), (0,4)])
            for i in range(1, bays):
                t = 1.55*i-half
                trim(t, 6.6, .10, .058, .085, 12.4, METAL)
            for i in range(1, 8):
                trim(0, .4+1.55*i, .087, 2*half, .055, .075, METAL)
            for s in (-1, 1):
                trim(s*half, 6.7, .12, .52, .64, 13.4, WHITE)
            # Structural frames, accent spandrel band and folded perimeter parapet.
            if ny:
                for k in (-24,-16,-8,0,8,16,24):
                    trim(k*1.55, 6.6, .32, .31, .55, 12.75, WHITE)
                trim(0, 3.5, .17, 2*half, .17, .29, METAL)
            trim(0, 12.98, .26, 2*half+.68, .94, .71, WHITE)
            trim(0, 12.64, .32, 2*half+.68, .92, .10, METAL)
            trim(0, 13.4, .26, 2*half+.7, 1.01, .12, STEEL)

        # Low-profile entrance facing the courts, recessed steel-framed doors.
        for s in (-1, 1):
            box(WHITE, x+a+.52, y+s*6.45, 2.22, 1.12, .46, 4.44)
            box(STEEL, x+a+3.54, y+s*6.45, 2.22, .22, .22, 4.44)
            hit(x+a+3.54, y+s*6.45, 2.22, .22, .22, 4.44)
        box(WHITE, x+a+2.25, y, 4.40, 4.5, 14.5, .4)
        box(METAL, x+a+2.25, y, 4.14, 4.25, 14.25, .17)
        box(DARK, x+a+.28, y, 2.17, .36, 12.4, 3.85)
        hit(x+a+.36, y, 2, .7, 13.5, 4)
        for k in range(10):
            yy = y+(k-4.5)*1.20
            box(GLASS, x+a+.51, yy, 1.83, .16, 1.11, 2.97)
            box(GLASS, x+a+.54, yy, 3.63, .19, 1.11, .48)
            box(WHITE, x+a+.63, yy+(.45 if not k%2 else -.45), 1.55, .07, .035, .78)
        for i in range(3):
            box(STONE, x+a+1.34-i*.40, y, .06+i*.11, .80, 13.6, .12+i*.22)

        # West ~3/4 roof area appears blue in the satellite. Thin sloping PV
        # modules imply the support pattern without modelling individual cells.
        box(STONE, x, y, 12.78, 2*a, 2*b, .12)
        for col in range(10):
            xx = x-a+4.6+col*6.78
            for row in range(13):
                yy = y + (row-6)*2.22
                box(STEEL, xx, yy, 13.01, 6.37, 2.1, .34)
                for k in range(6):
                    px = xx + (k-2.5)*1.056
                    l, r = px-.50, px+.50
                    face(PV if k%2 else PV2,
                         [(l, yy-1, 13.21), (r, yy-1, 13.21),
                          (r, yy+1, 13.48), (l, yy+1, 13.48)])
        for yy in (y-8.7, y, y+8.7):
            xx = x+34
            box(STEEL, xx, yy, 13.5, 7.5, 4.6, 1.35)
            for s in (-1, 1):
                for i in range(6):
                    box(METAL, xx+s*3.76, yy, 13.1+i*.17, .08, 4.12, .066)
                fx = xx+s*1.77
                rod(METAL, (fx, yy, 14.17), (fx, yy, 14.30), 1.42, 20)
                rod(WHITE, (fx, yy, 14.27), (fx, yy, 14.41), .31, 10)
                for k in range(3):
                    dx, dy = 1.34*cos(pi*k/3), 1.34*sin(pi*k/3)
                    rod(STEEL, (fx-dx, yy-dy, 14.32), (fx+dx, yy+dy, 14.32), .05)

    def courts():
        start("CourtApron")
        plane('track', -170.5, 202.5, CLAY, 53, 397, 4)
        for sector in range(2):
            start("Basketball" + ("South" if sector == 0 else "North"))
            for row in range(4):
                for col in range(3):
                    hoops(-170.5+(col-1)*17.25, 21.5+row*33+sector*138)
        start("SmallCourts")
        for col in range(4):
            for row in range(4):
                racket(-170.5+(col-1.5)*12.75, 286+row*20, 9, 18)
        for col in range(6):
            for row in range(2):
                racket(-170.5+(col-2.5)*8.5, 369+row*19, 6.1, 13.4)
        # Leave several broad access gates between the ball courts and tracks.
        start("CourtRail")
        for ya, yb in ((8, 115), (121, 214), (226, 307), (313, 394)):
            x = -197.7
            hit(x, (ya+yb)/2, 1.56, .12, yb-ya, 3.12)
            n = round((yb-ya)/4)
            for i in range(n+1):
                box(METAL, x, ya+(yb-ya)*i/n, 1.58, .09, .09, 3.16)
            for h in (.18, 1.03, 2.13, 3.10):
                box(METAL, x, (ya+yb)/2, h, .062, yb-ya, .062)

    for name, y in [('South',131), ('North',312)]:
        start("Track"+name)
        plane('#8a4e43', -256.5, y, CLAY, 117, 181, 4)
        lanes(-250, y)
        pitch(-250, y)
        start("Floodlights"+name)
        floods(-250, y)
    start("GrandstandSouth")
    stand(-250, 131)
    start("PlatformNorth")
    platform(-250, 312)
    courts()
    start("Gymnasium")
    gym(-255, 20)
