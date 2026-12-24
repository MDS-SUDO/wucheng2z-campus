"""Assemble review boards from existing references and Godot renders, outside Web."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
base=Path(__file__).resolve().parents[1]
assets=base/'research/assets'
docs=base/'docs'
keys=assets/'recent/keyframes'
def board(rows,file):
    board=Image.new('RGB',(1500,72+len(rows)*341),'#f2efe9')
    draw=ImageDraw.Draw(board)
    for col,text in enumerate(['公开影像与图纸','第一轮','交付版']):
        draw.text((20+495*col,16),text,'#26464f',font=font(25))
    for i,(title,shot,src) in enumerate(rows):
        y=70+i*341
        draw.text((20,y),title,'#4f636b',font=font(19))
        for col,f in enumerate([src,docs/'round1'/(shot+'.png'),docs/'current'/(shot+'.png')]):
            im=Image.open(f).convert('RGB')
            im.thumbnail((476,268),Image.LANCZOS)
            board.paste(im,(20+495*col+(476-im.width)//2,y+40+(268-im.height)//2))
    board.save(docs/file,quality=92)
def font(size):
    return ImageFont.truetype(str(base/'assets/fonts/NotoSansCJK-Regular.ttc'),size,index=2)
board([
 ('01    南门  ·  2025 年正面照','gate',keys/'web_20250607_south_gate_main.jpg'),
 ('02    品字雕塑  ·  2025 年门内局部','gate_in',keys/'zoom_gate_center.jpg'),
 ('03    主轴  ·  2024 年开放日航拍','axis',keys/'dy_20240125_openday_aerial_axis.jpg'),
 ('04    主楼  ·  2021 年毕业短片','plaza',base/'research/video_refs/bili2021_06.jpg'),
 ('05    教学楼  ·  2026 年玻璃楼梯间','teach',keys/'bili_20260807_teaching_glass_f031.jpg')],'comparison.jpg')
board([
 ('06    看台  ·  2025 年武城融媒航拍','track',keys/'bili_20250831_stadium_wide_f034.jpg'),
 ('07    报告厅  ·  2024 年开放日','hall',keys/'dy_20240125_openday_lecture_hall_2.jpg'),
 ('08    4 号教学楼  ·  2026 年批后效果图','north',assets/'plans/official_2026-07-08_xiaoguotu_crop.jpg'),
 ('09    7 号宿舍楼  ·  2026 年批后总图','seven',assets/'plans/official_2026-07-08_zongpingtu_clean.jpg'),
 ('10    全校鸟瞰  ·  高德校园底图','aerial',assets/'sat_probe/amap_campus_master.jpg')],'comparison_site.jpg')

# Match the approach in the user's screenshot, then look into the courtyard.
corners=docs/'corners'
comparison=Image.new('RGB',(1536,1464),'#eff1ef')
d=ImageDraw.Draw(comparison)
for i,caption in enumerate(['修正前','修正后']):
    d.text((24+i*756,20),caption,font=font(25),fill='#224051')
for j,(pose,caption) in enumerate([('corner_path','01   从主轴向东看'),('corner_plan','02   北翼与东翼交点'),('corner','03   站在院内看入口')]):
    y=66+462*j
    d.text((24,y),caption,font=font(18),fill='#3a6063')
    for i,folder in enumerate([corners/'before',docs/'current']):
        im=Image.open(folder/(pose+'.png')).convert('RGB').resize((736,414),Image.LANCZOS)
        comparison.paste(im,(24+756*i,y+32))
comparison.save(corners/'comparison.jpg',quality=93)
