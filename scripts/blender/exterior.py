"""Street and courtyard details, in the same metre grid as the indoor stairs."""
def approach_road():
    start('SouthRoad')
    paint='#eee9d7'
    # Split the entrance carriageways, leaving the central gate open.
    for s in (-1,1):
        plane('#6c7274',s*11.72,-28,.022,.36,50)
        plane('#f3c343',s*.146,-27,.04,.133,50)
        plane(paint,s*10.57,-27,.04,.14,50)
        for j in range(8):
            plane(paint,s*5.29,-49+j*6,.045,.135,3.05)
        for j in range(7):
            plane(paint,s*(1.18+1.42*j),-9.42,.046,.68,3.5)
        plane(paint,s*5.3,-12.02,.045,10.2,.28)
        # Dark granite curb, pausing at the pedestrian crossing.
        for y,length in [(-32.4,40.6),(-5.4,4.25)]:
            box('#b8b3a7',s*11.74,y,.088,.36,length,.14)
            box('#747673',s*11.74,y,.151,.37,length,.026)
        for i in range(11):
            x=s*(13.88+3.0*i)
            box('#d8d3bd',x,-16.15,.078,1.71,.2,.146)
            for u in (-.49,.49): box('#3b4347',x+u,-16.15,.149,.32,.205,.028)
        # Reflective guide posts, barrier pedestal and raised gate arm.
        for j in range(4):
            x,y=s*(5.61+j*.87),-2.13
            post('#505258',x,y,.012,.128,.13,10,.098)
            post('#c29332',x,y,.14,.088,.66,10)
            for h in (.41,.64): post('#393735',x,y,h,.09,.103,10)
            post('#ebe5c9',x,y,.8,.088,.045,10)
        x=s*4.72
        box('#e4a535',x,-.14,.61,.45,.51,1.19,True)
        box('#37434a',x,-.14,1.13,.46,.54,.24)
        box('#ece8de',x,-.423,1.02,.24,.08,.21)
        for j in range(8):
            box('#bc453a' if j%2 else '#f6eede',x,-.481,1.32+j*.456,.112,.092,.458)
        for k in (-1,1):
            box('#3f4b51',x+.13*k,-.406,.5,.025,.018,.62)
        # Weather hood, continuous glass returns and masonry joints on guard rooms.
        for z in (1.24,3.58,4.57):
            box('#757d7d',s*20.4,-1.47,z,6.66,.22,.092)
        box('#364e54',s*20.4,-1.67,3.77,6.93,1.09,.148)
        for z in (2,4,6,8,10,12):
            box('#858c8e',s*14.6,-2.715,z,4.79,.025,.021)
        for z in (.92,1.53,8.36,13.9):
            box('#838888',s*14.6,-2.73,z,4.82,.073,.066)
        for z in (3.44,4.79,6.14,7.49):
            box('#586569',s*14.6,-2.79,z,.84,.064,.044)
        for j in range(3):
            box('#919690',s*(17.48+j*3.44),-2.1,6.81-j*1.79,.93,3.7,.073)
        # Tree-lined edge of the forecourt, beyond the parking aisle.
        for j in range(8):
            x=s*(18+6.6*j)
            box('#a7a294',x,-38,.085,4.58,3.6,.152)
            box('hedgerow',x,-38,.315,4.36,3.36,.44)
            plane_tree(x,-38,7.7+1.4*cos(j*4),True)
    for x in range(-11,12,2):
        box('#656968',x,-1.865,8.79,1.994,.062,.049)

def park_seat(x,y,side):
    for i in (-1,1):
        box('#535b5b',x,y+i*.795,.225,.46,.073,.44)
        rod('#505853',(x+side*.19,y+i*.795,.26),(x+side*.285,y+i*.795,.88),.032,6)
    for j in range(5):
        box('#a45f3a',x+(j-2)*.109,y,.466,.096,2.02,.051)
    for j in range(3):
        box('#9a5935',x+side*(.221+.018*j),y,.61+.111*j,.045,2,.099)
    hit(x,y,.37,.59,2.02,.74)

def planting_bed(x,y,w,d):
    # A pale stone edge, clipped hedge and uneven evergreen crowns.
    box('#b0a797',x,y,.147,w,d,.28)
    box('#ddd3bb',x,y,.289,w+.038,d+.038,.061)
    box('hedgerow',x,y,.489,w-.16,d-.16,.353)
    hit(x,y,.32,w,d,.64)
    for j in range(max(2,int(w/1.22))):
        u=x+(j+.5)*(w/int(w/1.22))-w/2
        for k in range(max(1,int(d/1.35))):
            v=y+(k+.5)*d/max(1,int(d/1.35))-d/2
            ellipse('hedgerow',(u,v,.638),(.69,.68,.36+.127*cos(j+k+x)),7,4)

def exterior():
    # Keep landscape generation deterministic, even when details are edited.
    state=random.getstate()
    random.seed(243)
    approach_road()
    for s in (-1,1):
        start('GardenEdge%d'%s)
        for j in range(5):
            y=21+7.07*j
            plane_tree(s*16.38,y,8.4+1.2*sin(j*2.4),True)
        for y in (34,87,111,135,158,181,217,230):
            park_seat(s*14.44,y,s)
        # The long centre planters now have coping and low rounded bushes.
        for i in range(13):
            y=71+12.4*i
            if abs(y-201)<6: continue
            box('#b9b1a6',2.38*s,y,.232,.127,6.89,.19)
            box('#dcd1bc',0,y+s*3.37,.253,4.87,.12,.149)
            for j in range(4):
                ellipse('hedgerow',(s*(.96+.27*cos(i+j)),y-2.31+j*1.54,.797),(.97,.9,.49+.13*sin(i+j)),8,4)
        # Courtyard quadrants around the original orchard.
        start('CourtBeds%d'%s)
        for x in (22,34,46,57):
            for y in (79,91,103):
                if x==57 and y==103: continue
                planting_bed(s*x,y,7.65,6.37)
        for y in (76,89,102,115):
            plane_tree(s*73,y,8.5+1.26*sin(y),True)
            planting_bed(s*73,y,3.83,5.9)
        for j in range(6):
            x=s*(23+7.82*j)
            planting_bed(x,125,5.13,2.94)
            if j!=2: plane_tree(x,125,6.18+1.7*cos(j),True)
        for i in range(4):
            x=s*(20.5+7.9*i)
            planting_bed(x,239,5.5,3.24)
            plane_tree(x,239,6.0+1.3*sin(i),True)
        for i in range(4):
            planting_bed(s*(20.7+i*8.1),163,6.34,3.14)
        for x in (18,26,34,42):
            plane_tree(s*x,174,7.7+1.2*sin(x),True)
        # Paved transverse paths and contrasting stone facing around garden beds.
        for y in (72.94,85,97,109):
            plane('tile',s*41,y,.054,49,2.41,3.6)
        for x in (28,40,52):
            plane('tile',s*x,90.97,.058,2.41,38.43,3.6)
    start('PlazaGardens')
    for s in (-1,1):
        for j in range(4):
            y=246+j*9.4
            planting_bed(s*48,y,4.23,8.6)
            plane_tree(s*48,y,7.49+1.38*sin(j),True)
            park_seat(s*44.6,y,s)
        for j in range(4):
            x=s*(18.7+j*8.3)
            planting_bed(x,276.95,6.72,2.26)
            if j>0: plane_tree(x,276.95,5.3+.39*j,True)
        for x in (7.36,14.53,21.69,28.88,36.08):
            for y in (233.67,255.3,269.7):
                box('#7b5c52',s*x,y,.093,.69,.69,.009)
                box('#e0c8a3',s*x,y,.103,.44,.44,.009)
    start('EastCourtPaving')
    # Keep the diagonal approach and the field of view onto the glazed portal open.
    for k in range(7):
        plane('#ac7969',52,164.4+k*7.2,.048,60,.18)
    for k in range(8):
        plane('#ac7969',27+k*7.2,185,.049,.18,47)
    for x in (32.7,41.2,49.7,58.2):
        planting_bed(x,206.35,5.43,2.33)
    for y in (172,180,188,196):
        planting_bed(82.91,y,2.74,5.72)
    start('ResidenceWalks')
    for i,y in enumerate([365,414,464,504]):
        plane('asphalt',151,y,.048,173,6.6)
        for s in (-1,1):
            plane('tile',151,y+s*4.7,.054,173,2.5,3.6)
            for j in range(15):
                plane('#eee4cc',80+10*j,y+s*2.89,.066,4.04,.094)
        for j in range(18):
            x=71+j*9.32
            if abs(x-129)<8: continue
            plane_tree(x,y+6.94,6.34+1.4*sin(j),True)
    random.setstate(state)
