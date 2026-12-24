"""Print surfaces for the second floor. No source photographs are packed."""
from pathlib import Path
import random, math
from PIL import Image, ImageFont, ImageDraw
root=Path(__file__).resolve().parents[1]
out=root/'assets/textures'
rng=random.Random(918)
def page(w,h,color):
    global im,d
    im=Image.new('RGB',(w,h),color)
    d=ImageDraw.Draw(im)
def text(x,y,s,size,c='white',kai=False):
    path=Path('/usr/share/fonts/truetype/arphic/ukai.ttc')
    if not kai or not path.exists(): path=root/'assets/fonts'/('NotoSerifCJK-Bold.ttc' if kai else 'NotoSansCJK-Regular.ttc')
    f=ImageFont.truetype(str(path),size,index=2 if 'Noto' in str(path) else 0)
    d.text((x,y),s,font=f,fill=c,anchor='mm')
def save(key):
    im.save(out/(key+'.png'),optimize=True)
def room_key(key,n):
    return key if n==9 else key+str(n)

titles=['九班风采','十班书屋','十一班星空','十二班诗苑','十三班足迹','十四班远航']
colors=['#234774','#236b63','#3b487c','#863948','#97602c','#215678']
for n in range(9,15):
    page(768,320,'#fdf9ed')
    d.rectangle((0,0,768,84),'#152f63')
    d.rectangle((536,0,768,84),'#bf2231')
    text(265,39,'武 城 县 第 二 中 学',43)
    text(652,38,'教学楼',41)
    text(384,187,f'2018级{n}班',135,'#ac0c20')
    d.rectangle((4,4,763,315),outline='#878687',width=6)
    save(room_key('nine',n))
page(512,512,'#fbfbf4')
for i in range(4):
    for j in range(4):
        d.rectangle((128*i,128*j,128*i+127,128*j+127),fill=rng.choice(['#d8cab5','#dacdbb','#d7c9b6','#dbcdba']),outline='#988f85')
save('linoleum')
for n in range(9,15):
    page(1024,768,['#90bf80','#80b9ac','#9fb1d1','#edb297','#cebe86','#8ec1cf'][n-9])
    d.rectangle((0,0,1024,105),colors[n-9])
    text(512,52,titles[n-9]+'    ·    心愿墙',54)
    for i,s in enumerate(['读书分享','青春寄语','奋斗目标','班级荣誉']):
        x=i*250+33
        d.rectangle((x,130,x+205,187),'#c43727')
        text(x+102,157,s,34)
        for j in range(8):
            a=x+110*(j%2)+rng.randint(-8,8)
            b=208+j//2*136+rng.randint(-6,6)
            d.rectangle((a+5,b+6,a+102,b+122),'#4a7754')
            d.rectangle((a,b,a+97,b+116),rng.choice(['#ffe486','#fff8ee','#ecaf98','#b1dbf2','#ffc168']))
            d.ellipse((a+42,b,a+53,b+11),'#c42f22')
            text(a+48,b+33,rng.choice(['梦想','加油',f'{n}班','青春','不负韶华','一起努力']),19,'#633833',True)
            for k in range(4):
                d.line((a+11,b+57+k*12,a+rng.randint(45,88),b+57+k*12),'#94776b',2)
    save(room_key('wishes',n))
    page(896,1200,'#f8f6ed')
    d.rectangle((0,0,896,142),'#367299')
    text(448,66,f'{n}班   课 程 表',72)
    week=[]
    for extra in ('班会','体育','音乐','体育','美术'):
        day='语文 数学 英语 物理 生物 化学 自习'.split()+[extra]
        rng.shuffle(day)
        week.append(day+['自习'])
    for j in range(10):
        for i in range(6):
            x,y=36+137*i,184+94*j
            d.rectangle((x,y,x+137,y+94),'#d7eaf1' if not i or not j else '#fffdfa','#94aab6',3)
            v=['节次','周一','周二','周三','周四','周五'][i] if j==0 else str(j) if not i else week[i-1][j-1]
            text(x+68,y+45,v,38,'#223855')
    save(room_key('schedule',n))
for name,colour,label in [('push','#b21f26','推    PUSH'),('exitway','#126243','安全出口    ↓'),('quiet','#b52e25','入班即静    入座即学')]:
    page(896,176,colour)
    d.rectangle((6,6,889,169),outline='white',width=4)
    text(448,83,label,76)
    save(name)
# The handheld placard beside the teacher's chair uses a different header.
for n in range(9,15):
    page(768,524,'#fcfaf4')
    d.rectangle((23,23,745,191),'#a41b26')
    d.rectangle((7,7,761,517),outline='#baa99e',width=9)
    text(389,100,'武城县第二中学',81)
    text(384,340,f'2018级{n}班',133,'#a31520')
    save(room_key('class_std',n))
import numpy as np
noise=np.random.default_rng(9)
def grain(w,h,scale):
    return np.array(Image.fromarray(noise.integers(0,255,(h//scale,w//scale),dtype=np.uint8)).resize((w,h),getattr(Image,"Resampling",Image).BILINEAR),dtype=float)/255-.5
# Chalk panels. Keep the writing inside the two sliding leaves.
assignments={
    9: ('语文早读作业','古诗文','长诗背诵','通假字与试卷整理',
        ['朗读《琵琶行》全诗两遍','分段背诵，注意诗句衔接','熟背全诗，标出易错字','默写诗中描写琵琶声的句子',
         '找出《劝学》中的通假字','写出本字、读音和句中义','按日期整理本月语文试卷','摘录文言文错题，补写译文']),
    10: ('英语早读作业','Unit 3','词汇积累','课文背诵',
        ['朗读单词表前三列两遍','标出重音，读准多音节词','背诵动词的过去式和过去分词','默写学案上的六组固定搭配',
         '朗读课文，划出主题句','摘录文中三个定语从句','背诵课文第二段','整理周测中的易错单词']),
    11: ('英语早读作业','Unit 4','单词与短语','课文与默写',
        ['跟读本单元单词两遍','按音节拼读前十五个单词','背诵学案上的八个短语','遮住释义，默写短语',
         '朗读课文第1—3段两遍','标出长句的停顿和重音','背诵末段，默写两个长句','默写十个单词，订正拼写']),
    12: ('语文早读作业','田园诗','诵读与默写','诗句赏析',
        ['朗读《归园田居》其一','标出停顿，注意节奏','背诵全诗，默写前八句','圈出易错字，订正两遍',
         '梳理陶渊明的生平与作品','找出写田园景物的诗句','赏析“羁鸟”和“池鱼”','整理古诗鉴赏错题']),
    13: ('语文早读作业','《师说》','诵读与积累','翻译与默写',
        ['自由朗读，标出句读','齐背第一段，注意停顿','整理“师、道”的不同含义','找出三处古今异义词',
         '逐句翻译第三段','找出第二段中的三组对比','默写文中择师标准的句子','对照原文，错字各写三遍']),
    14: ('英语早读作业','Unit 5','听读与跟读','复述与写作',
        ['听课文录音，标出停顿','逐句跟读，注意连读和弱读','朗读最后两段，划出关键词','背诵本课五个重点句型',
         '用关键词复述课文大意','摘录描写人物的短语','朗读上次作文的范文','整理作文中写错的句子'])
}
def board(n):
    global im,d
    h,w=512,1792
    yy,xx=np.indices((h,w))
    light=np.exp(-xx/800)*(18+yy*.035)+grain(w,h,70)*10+grain(w,h,13)*5+grain(w,h,1)*12
    light+=3*np.sin(.062*yy+2*np.sin(.018*xx+n))
    im=Image.fromarray(np.clip(light[:,:,None]+[18,52,47],0,255).astype('uint8'))
    d=ImageDraw.Draw(im)
def chalk(x,y,words,size,color='#e1e9d9'):
    for c in words:
        text(x,y+rng.randint(-3,3),c,size+rng.randint(-2,2),color,True)
        x+=round(size*(.56 if c.isascii() else 1.01))
def finish_board(key,n):
    global im
    a=np.array(im)
    grain_mask=noise.uniform(.82,1.12,a.shape[:2])
    a=np.where((a[:,:,0]>80)[:,:,None],a*grain_mask[:,:,None],a)
    im=Image.fromarray(np.clip(a,0,255).astype('uint8'))
    save(room_key(key,n))
for n,(title,unit,left,right,tasks) in assignments.items():
    assert len(tasks)==8 and title in ('语文早读作业','英语早读作业')
    assert not any(t in ''.join([title,unit,left,right,*tasks]) for t in ('班','年级','互查','抽查','同桌','数学','物理'))
    board(n)
    chalk(88,58,title,61,'#ffdf97')
    chalk(553,62,unit,46,'#98ded8')
    chalk(965,56,'晨读安排',43,'#ffd68e')
    chalk(1392,58,'6:20 — 7:00',42,'#dfebc4')
    for col,label in enumerate((left,right)):
        x=88+col*885
        d.line([(x-20,103),(x+309,101),(x+682,104),(x+717,102)],'#eacf91',3)
        chalk(x,148,label,49,'#ffc7b9' if not col else '#a9e8e8')
        for row in range(4):
            i=col*4+row
            y=220+row*79
            chalk(x,y,str(i+1)+'.',45,'#ffe2a1')
            chalk(x+65,y,tasks[i],46)
    finish_board('lesson',n)
page(768,1088,'#f7f4ed')
text(384,68,'班 级 值 日 表',49,'#343c41')
for j in range(22):
    for i in range(6):
        a,b=27+i*119,140+j*40
        d.rectangle((a,b,a+119,b+40),outline='#858781',width=2)
        if not j: text(a+57,b+20,['序号','周一','周二','周三','周四','周五'][i],22,'#303537')
        elif i==0: text(a+57,b+18,str(j),19,'#3b3a38')
        else:
            for k in range(3):
                d.line((a+17,b+11+k*7,a+rng.randint(64,107),b+11+k*7),'#898b8b',3)
save('duty')
# Printed exercise sheets, book covers and ruled exercise books on desks.
page(640,880,'#fffdf6')
text(320,65,'数 学    ·    随 堂 练 习',39,'#3a4145')
text(320,123,'班级   __________     姓名   __________',23,'#4d5354')
for i,label in enumerate(['一、填空题','二、画出函数的图象','三、写出解题步骤']):
    y=182+i*219
    text(170,y,label,24,'#353433')
    text(272,y+47,['1.  若 f(x) = 2x + 1，则 f(3) = ______ 。','2.  y = x² − 4x + 3','3.  求函数 y = (x − 1)² + 2 的最小值。'][i],22,'#4f5257')
    for k in range(3): d.line((54,y+90+k*35,583,y+90+k*35),'#afb1ac',2)
save('worksheet')
page(448,608,'#f7efdc')
d.rectangle((17,18,431,591),outline='#8dbaa7',width=3)
text(224,51,'课堂笔记',24,'#527971')
for j in range(17):
    d.line((34,85+j*30,414,85+j*30),'#9fbfb8',2)
    if j<6: text(221,99+j*30,['复习   ·   古诗文','一、整理课内词句','二、熟读，注意语气','三、对照原文默写','四、圈出易错的字','课后：积累名句'][j],19,'#364960',True)
save('exercise')
page(448,608,'#c6dad3')
d.rectangle((0,388,448,608),'#365e71')
for j in range(4):
    pts=[(x,315+j*31+29*math.sin(x*.019+j)+13*math.sin(x*.042)) for x in range(449)]
    d.polygon(pts+[(448,490),(0,490)],fill=['#91b5b1','#72a1a4','#487888','#365e71'][j])
text(224,71,'普 通 高 中 教 科 书',22,'#284d55')
text(224,177,'语 文',85,'#234557',True)
text(224,248,'必修  ·  上册',21,'#305261')
d.rectangle((0,0,13,608),'#577f85')
save('textbook')
# Shadow along the lockers and a continuous ceramic grid down the corridor.
h,w=648,960
y,x=np.mgrid[3.24:0:complex(h),0:4.8:complex(w)]
edge=np.minimum(abs(x/.6-np.rint(x/.6)),abs(y/.6-np.rint(y/.6)))
L=1-.33*np.exp(-np.abs(y-2.69)*6)-.29*np.exp(-y*6)
L+=.09*np.exp(-((y-2.2)/.65)**2)+grain(w,h,2)*.025+grain(w,h,10)*.03
L*=1-.27*np.clip((.013-edge)*120,0,1)
im=Image.fromarray(np.clip(np.array([226,206,182])*L[:,:,None],0,255).astype('uint8'))
save('hall_tiles')
page(512,512,'#b78781')
for j in range(0,512,13):
    d.line((0,j,511,j),'#c19190',4)
    d.line((j,0,j,511),'#ad7778',2)
for j in range(108):
    x,y=rng.randrange(512),rng.randrange(512)
    d.ellipse((x-11,y-7,x+11,y+7),fill='#823e49' if j%2 else '#efccc1')
save('cushion')
# The two floor surfaces share a continuous tile grid and contact shadows.
def tiled_room(name,l,r,a,b,w,h):
    y,x=np.mgrid[b:a:complex(h),l:r:complex(w)]
    u,v=(x-66.23)/.6,(y-211.22)/.6
    grout=np.minimum(abs(u-np.rint(u)),abs(v-np.rint(v)))
    variation=grain(w,h,6)*4+grain(w,h,44)*4+grain(w,h,1)*4
    L=0.96+.13*np.exp(-(y-211.2)*.72)+variation*.005
    L*=1-.15*np.exp(-np.maximum(0,np.minimum.reduce([x-66.23,75.81-x,y-211.22,219.9-y]))*5)
    L*=1-.29*np.clip((.011-grout)*130,0,1)
    def shadow(x0,y0,sx,sy,d):
        j=np.where(abs(x[0]-x0)<sx*3)[0]
        i=np.where(abs(y[:,0]-y0)<sy*3)[0]
        if not j.size or not i.size: return
        sl=np.s_[i[0]:i[-1]+1,j[0]:j[-1]+1]
        L[sl]*=1-d*np.exp(-((x[sl]-x0)/sx)**2-((y[sl]-y0)/sy)**2)
    if name=='schoolfloor':
        for row in range(7):
            for yc in (212,212.63,214.05,214.68,216.28,216.91,218.34,218.97):
                xc=68.86+.838*row
                shadow(xc+.15,yc,.57,.353,.41)
                for xx in (xc,xc+.4):
                    for side in (-1,1):
                        shadow(xx,yc+side*.22,.221,.066,.49)
        shadow(67.68,215,.133,5,.24)
    else:
        shadow(67.28,215.45,.63,1.01,.32)
        for xc in (67.16,67.60):
            for yc in (214.75,216.17): shadow(xc,yc,.085,.08,.56)
        for yc in (215.25,215.65): shadow(66.79,yc,.33,.084,.6)
        shadow(66.71,214.88,.151,.147,.44)
    # Diffuse daylight by the windows, with the thin mullion shadows.
    edge=np.minimum.reduce([y-211.96,214.26-y,x-66.42,67.87-x])
    pane=((x-.18*(y-212))% .49)
    L+=.39*np.clip(.5+edge*15,0,1)*np.clip((pane-.025)*32,0,1)*np.clip((.49-pane)*32,0,1)
    pix=np.clip(np.array([211,191,170])*L[:,:,None],0,255).astype('uint8')
    Image.fromarray(pix).save(out/(name+'.png'))
tiled_room('schoolfloor',66,76,211,220,1536,1408)
tiled_room('platform',66.23,67.75,211.56,218.42,384,1536)
light=grain(1536,448,55)*16+grain(1536,448,1)*12+np.linspace(0,25,1536)
im=Image.fromarray(np.clip(light[:,:,None]+np.array([20,58,51]),0,255).astype('uint8'))
d=ImageDraw.Draw(im)
for x,y in [(170,195),(790,292),(1330,101),(1080,346),(412,359)]:
    for j in range(26):
        t=math.pi*j/13
        r=rng.randrange(33,91)
        d.line((x+14*math.cos(t),y+14*math.sin(t),x+r*math.cos(t),y+r*math.sin(t)),rng.choice(['#fff3b3','#f79e97','#97ddd7']),3)
# Raised gilded letters and chalk notes on the rear board.
for i,words in enumerate(['愿我们都能遇见更好的自己','新的一年，继续并肩前行','所愿皆所得，所行皆坦途']):
    text(1120,79+i*42,words,32,'#c2cfc0',True)
text(374,286,'元 旦 快 乐',78,'#b1c9c6',True)
text(381,363,'青春有你   一路同行',40,'#bdccc3',True)
for word,x,y in [('HAPPY',139,130),('NEW YEAR',681,301)]:
    for j,c in enumerate(word):
        a=x+107*j
        b=y+int(10*math.sin(j*5))
        for offset,hue in [(12,'#11201e'),(6,'#8d5009'),(0,'#ffc94a'),(-3,'#ffdf89')]:
            text(a,b+offset,c,124,hue)
        text(a+1,b-2,c,117,'#eda62b')
save('newyear')
# Illustrated back boards, with a separate motif and poem in each room.
for n,(title,verse,caption) in enumerate([
        ('书香满室','读书破万卷，下笔如有神。','每周共读   ·   留一页给自己的思考'),
        ('仰望星空','星垂平野阔，月涌大江流。','冬日夜空   ·   观星笔记'),
        ('四季诗笺','竹外桃花三两枝，春江水暖鸭先知。','诗中春色   ·   古诗词赏读'),
        ('山高路远','会当凌绝顶，一览众山小。','与同伴一起登高'),
        ('扬帆远航','长风破浪会有时，直挂云帆济沧海。','向着明天出发')],10):
    board(n)
    gold,sea,pink,white='#ffdd91','#94e0d4','#ffb7b5','#ebefdf'
    def stroke(points,c=sea,w=4):
        d.line(points,fill=c,width=w,joint='curve')
    for j in range(40):
        x,y=rng.randrange(55,1737),rng.randrange(25,480)
        if x<600 or y<70 or y>450:
            stroke([(x-5,y),(x+5,y)],gold,2)
            stroke([(x,y-6),(x,y+6)],gold,2)
    if n==10:
        for side in (-1,1):
            for j in (0,12,25):
                stroke([(321,349+j),(321+side*92,312+j),(321+side*236,324+j),(321+side*213,136+j),(321+side*87,122+j),(321,164+j),(321,349+j)],gold)
            for y in range(173,290,26):
                stroke([(321+side*38,y),(321+side*85,y-15),(321+side*180,y-9)],white,3)
    elif n==11:
        d.ellipse((201,110,476,385),outline=gold,width=7)
        for r in [48,64,77]:
            stroke([(338+268*math.cos(i/60)-.45*r*math.sin(i/60),248-107*math.cos(i/60)-r*math.sin(i/60)) for i in range(-225,37)],sea,4)
        stroke([(100,123),(172,70),(208,85),(267,41)],white,3)
    elif n==12:
        stroke([(49,444),(129,348),(247,247),(340,204),(461,94),(550,68)],gold,8)
        for x,y in [(154,320),(210,223),(337,204),(401,121),(457,95),(530,63),(384,265),(268,338),(495,193)]:
            stroke([(247,247),(x,y)],gold,3)
            for j in range(5):
                a,b=x+18*math.cos(j*1.257),y+18*math.sin(j*1.257)
                d.ellipse((a-14,b-14,a+14,b+14),outline=pink,width=5)
            d.ellipse((x-6,y-6,x+6,y+6),fill=gold)
    elif n==13:
        d.ellipse((388,65,508,185),outline=pink,width=6)
        for x,y,r in [(324,90,235),(183,221,124),(462,242,109)]:
            stroke([(x-r,376),(x,y),(x+r,376)],sea,6)
            stroke([(x-r*.28,y+(376-y)*.28),(x-16,y+41),(x+8,y+63),(x+25,y+44),(x+r*.28,y+(376-y)*.28)],white,5)
    else:
        stroke([(128,339),(536,339),(473,388),(183,388),(128,339)],gold,6)
        stroke([(317,324),(317,53),(151,313),(305,313)],white,6)
        stroke([(351,104),(488,313),(351,313),(351,104)],pink,6)
        for y in [413,441]:
            stroke([(x,y+6*math.sin(x/20)) for x in range(72,595)],sea)
    text(1145,153,title,120,gold,True)
    text(1145,283,verse,55,white,True)
    text(1145,389,caption,40,sea,True)
    finish_board('back',n)
page(1024,384,'#1f4374')
text(512,97,'2018 级    ·    二楼',91)
text(512,254,'9 班   —   14 班',114,'#fff2ce')
save('floor_guide')
page(1024,512,'#f9f6ed')
text(512,176,'只争朝夕',152,'#922329',True)
text(512,377,'一群人    一条心    一件事',53,'#302d2b',True)
save('mural')
page(2048,352,'#b51c20')
for i,s in enumerate(['每一个学习阶段，都应该给自己树立一个目标','只要找到适合自己的方法，学习就会有进步','努力就会有希望，坚持就会有收获','超越自我，向梦想挑战，向未来出发！']):
    text(1024,42+88*i,s,60,'#ffdf89',True)
save('riser')

# Botanical print, bands and woven threads, continuous across the folded cloth.
w,h=384,1024
yy,xx=np.indices((h,w))
weave=grain(w,h,1)*12+grain(w,h,10)*6+np.cos(xx*1.57)*3
light=weave+14*np.sin(yy*.0031)-13*np.cos(xx*6*math.pi/w)
im=Image.fromarray(np.clip(light[:,:,None]+np.array([229,218,201]),0,255).astype('uint8'))
d=ImageDraw.Draw(im)
for y in [75,865,990]:
    for dy in [0,4,10]:
        d.line((0,y+dy,w,y+dy),'#ac9481',2)
for y in [206,548,799,931]:
    for x in [59,186,313]:
        d.arc((x-103,y-71,x+4,y+32),-32,26,fill='#b3a58e',width=2)
        for i in range(5):
            a=x+(-1)**i*8
            b=y-i*8
            d.ellipse((a-7,b-3,a+7,b+3),fill='#c0ae9a')
        for i in range(5):
            a=x+9*math.cos(i*1.257)
            b=y-39+9*math.sin(i*1.257)
            d.ellipse((a-6,b-6,a+6,b+6),fill='#be9b93')
save('drape')
# Aged limewash, darkening gently at skirting, corners and ceiling.
w,h=1536,640
y,x=np.indices((h,w))
shadow=np.minimum.reduce([x,y,w-x,h-y])
light=grain(w,h,80)*9+grain(w,h,14)*5+grain(w,h,1)*8-42*np.exp(-shadow/38)-17*(y/h)**3
im=Image.fromarray(np.clip(light[:,:,None]+np.array([243,241,236]),0,255).astype('uint8'))
save('limewash')
