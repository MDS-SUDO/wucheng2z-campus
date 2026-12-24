"""Roof slogans transcribed from sohu_morning/09; campus identification plates."""
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
root=Path(__file__).resolve().parents[1]
for name,label in [('mottoL','为学生一生奠基'),('mottoR','对民族未来负责')]:
    im=Image.new('RGBA',(2048,160),(143,34,40,0))
    font=ImageFont.truetype(str(root/'assets/fonts/NotoSerifCJK-Bold.ttc'),137,index=2)
    for i,c in enumerate(label):
        ImageDraw.Draw(im).text((int((i+.5)*2048/len(label)),80),c,(143,34,40,255),anchor='mm',font=font)
    im.save(root/('assets/textures/'+name+'.png'))
for name,label in [('four','4 号教学楼'),('seven','7 号宿舍楼'),('auditorium','报告厅')]:
    im=Image.new('RGB',(768,192),(39,58,69))
    d=ImageDraw.Draw(im)
    d.rectangle((6,6,761,185),outline='#dbbb7f',width=3)
    font=ImageFont.truetype(str(root/'assets/fonts/NotoSerifCJK-Bold.ttc'),107,index=2)
    d.text((384,96),label,'#e7c78a',anchor='mm',font=font)
    im.save(root/('assets/textures/'+name+'.png'))

# A continuous strip of reflecting glazing. Preserve the scale of the
# photographic mullions across a narrow vertical band of the curtain wall.
import numpy as np
src=np.array(Image.open(root/'assets/textures/photo/blue.jpg')).astype(float)
field=src[:335,92:310]
strip=np.vstack([field,field[::-1],field,field[::-1]])
strip*=np.linspace(.66,1.05,len(strip))[:,None,None]
Image.fromarray(strip.clip(0,255).astype('uint8')).save(root/'assets/textures/reflect.png')

# Sky detail from the upper edge of the 2018 morning photo, blended with
# a summer sky gradient to avoid repeating the sunrise along the horizon.
from PIL import ImageFilter
sky=Image.open(root/'research/assets/sohu_morning/00.jpg').crop((0,0,965,69)).resize((2048,248))
detail=np.asarray(sky,dtype=float).mean(2)-np.asarray(sky.filter(ImageFilter.GaussianBlur(36)),dtype=float).mean(2)
Y=np.arange(1024)
sky=np.repeat(np.array([np.interp(Y,[0,235,420,509,525,1023],k) for k in [
    [38,64,129,217,166,134],[99,133,175,219,174,137],[161,190,218,223,176,119]]]).T[:,None,:],2048,1)
sky[236:484]+=np.maximum(-4,detail*1.6)[:,:,None]*np.sin(np.linspace(0,3.14159,248))[:,None,None]*np.sin(np.linspace(0,3.14159,2048))[None,:,None]**.25
Image.fromarray(sky.clip(0,255).astype('uint8')).save(root/'assets/textures/summer.jpg',quality=95)
