# 武城二中校园漫游 · 网页版

山东省德州市武城县北方街 13 号。项目根据公开影像与批后总图近似复原室外校园，供第一人称漫游使用。楼栋用途、入口和局部尺寸有推测成分，不可用于测绘、导航或工程施工。

## 仓库范围

本仓库包含 Godot 4.8 工程、Blender 5.3.1 建模脚本、模型与纹理等运行资源，以及渲染截图和验收记录。不包含第三方公开视频/照片的原始抓取素材、构建产物、浏览器缓存与本地配置文件。

## 打开网页

`tools/build_web.sh` 会把 Web 导出写入 `build/web/`（构建产物不入库）。浏览器需支持 WebAssembly 和 WebGL 2。在工程根目录运行以下命令，再用桌面 Chrome 打开 <http://127.0.0.1:8099/>。请通过 HTTP 加载，双击 index.html 无法正常读取资源包。

```bash
python3 -m http.server 8099 --bind 127.0.0.1 --directory build/web
```

点击进入校园。WASD 或方向键移动，鼠标转向，Shift 奔跑，Space 跳跃，Ctrl 或 C 蹲下。Esc 释放鼠标，点击重新锁定。H 收起提示，F11 切换全屏。沿南门向北，从雕塑两侧绕过，顺着中轴走到综合楼。向西穿过球场带可到双田径场，北侧新楼位于报告厅以北和东北。

![网页开始界面](docs/web/start.png)

## 教学楼二楼 · 2018 级 9 至 14 班

[从教学楼前出发](http://127.0.0.1:8099/?class=9) · [从二楼楼梯口出发](http://127.0.0.1:8099/?floor=2) · [到 14 班后门](http://127.0.0.1:8099/?class=14)

面向蓝色弧面，沿黄线推开入口中间双门，进楼走到右侧楼梯，上到半层靠窗平台向左折返。到二楼右转，沿走廊向西，左手依次为 9 至 14 班。每班前后门都可推开，也可以靠近按 E 或点左键开门，退开一步可关门。网址参数 `?class=10` 至 `?class=14` 分别从对应教室后门外开始。默认地址仍从南门出发。

[走廊](docs/floor2/hallway.png) · [西端](docs/floor2/end.png) · [9 班全景](docs/floor2/room.png) · [14 班全景](docs/floor2/fourteen.png) · [讲台](docs/floor2/lectern.png) · [课桌](docs/floor2/desk.png) · [窗边](docs/floor2/room_side.png) · [图书角](docs/floor2/reading.png) · [各班板书对照](docs/floor2/boards.jpg)

按实拍参考照片复原。保留原楼体，从楼梯间到西山墙的 47.5 米等分为六间，每间开间约 7.92 米、进深 9 米，含墙体。楼梯方向、尺寸和座位数均为估计。六间共用三组窗、双门、讲台、吊扇及 7 排 × 8 座的布局。细化了窗锁、暖气管阀、灯具吊杆、椅背、桌边挂袋、笔袋、书本和黑板滑轨。课表、作业及班级装饰为场景创作，板面不贴纸，前后黑板均不标班号，前门有班牌，后门无班牌。见[10 班双门](docs/floor2/ten_doors.png)。

| 班级 | 前黑板两栏共八项作业 | 后板主题 |
| --- | --- | --- |
| [9 班](docs/floor2/board.png) | 语文早读《琵琶行》、通假字、试卷整理 | 元旦 |
| [10 班](docs/floor2/board10.png) | 英语早读 Unit 3 | 书香满室 |
| [11 班](docs/floor2/board11.png) | 英语早读 Unit 4 | 仰望星空 |
| [12 班](docs/floor2/board12.png) | 语文早读《归园田居》其一 | 四季诗笺 |
| [13 班](docs/floor2/board13.png) | 语文早读《师说》 | 山高路远 |
| [14 班](docs/floor2/board14.png) | 英语早读 Unit 5 | 扬帆远航 |

## 室外与触屏版

参考 [Lumio 公开页面的校园预览](https://lumiogames.cn/g/wcez3dgame) 观察屋面色调、道路标线和树阵分布。继续使用本项目照片贴图和 Blender 几何，未导入第三方游戏资源。南门增设双黄线、过街标线、抬杆和停车挡，校园增加深灰屋面、红白腰线、树池、步道、长椅和宿舍区支路。局部道路和绿化布置为估计。

[南门](docs/exterior/gate.png) · [院落](docs/exterior/garden.png) · [楼顶和庭院](docs/exterior/roofline.png) · [入口](docs/exterior/corner.png) · [手机模拟](docs/exterior/mobile/landing.png)

触屏设备直接进入漫游。左侧拖动行走，右侧拖动转向，轻触右侧开关门。顶部可切换南门、楼前、二楼。发布包由 `python3 tools/package_site.py` 从 Web 导出及南门渲染图生成，输出到 `build/site-campus/dist`，只同步该站点子工程。分块版本需要支持 WebGL 2、WebAssembly 和 DecompressionStream 的浏览器。触控验证命令为 `node tools/check_web.js docs/exterior/mobile 390 844 --gl --site --mobile`。

## 教学楼转角

东侧北院按实拍正面参考照片细化。左翼五层，右翼四层，弧面金字从上至下的中心高度估计为 15.72、12.22、8.53 米。入口增设双柱和五级台阶，碰撞采用斜坡。下列图像记录前一轮位置修正，早于本次立面细化。

[同机位修正对照](docs/corners/comparison.jpg) · [近景](docs/current/corner_walk.png) · [俯视](docs/current/corner_plan.png)

2026 年考试入校视频约 02:01–02:04 与 2024 年开放日教学楼镜头可见雨棚、弧面与两翼交接的关系。按卫星图 detail_central_south、detail_east_south 和影像夹角修正。东侧北院由原来靠中轴的楼端移至北翼与东翼交点。南侧两座院落也按各自内角定位。西侧北排是直楼，取消无转角依据的重复塔楼。三处入口共用轮廓生成脚本，弧面半径、字高及间距按影像估计。tools/build_photo_textures.py 同时输出 scripts/blender/teaching_letters.json。浏览器验证可用 --corner 附加一段从南门到东侧教学楼的键鼠路线，受机器运行速度影响，终点请查看 court.png。

## 工程与尺度

- 用 Blender 5.3.1 建立独立的 Wucheng Campus 场景。建模源为 [scripts/blender](scripts/blender/) 下的 build_campus.py、axis.py、districts.py、classroom.py、sports.py、landscape.py、exterior.py。后台运行同一脚本保存 [campus_core.blend](assets/blender/campus_core.blend) 和 [campus.glb](assets/models/campus.glb)。母版引用相对路径，请保留 assets/textures。GLB 内嵌贴图，Godot 导入时会在 assets/models 下解出 campus_* 纹理。
- 南门中心为原点，1 单位等于 1 米。Blender 的 X 向东，Y 沿主轴向北，Z 向上。glTF 转成 Godot 的 X 向东、Y 向上、Z 向南。[碰撞数据](data/collisions.json) 每行依次为对象名、Godot 世界中心 x/y/z 和完整长宽高 x/y/z。斜置入口另附绕 Y 轴和局部 X 轴的弧度值。门扇碰撞由 Godot 在运行时另外生成。
- 总体用高德校园底图定位，参考旧图 0.4757 米/像素，扶正倾斜的主轴后重描。北区按 2026-07-08 批后图 zongpingtu_clean 的 40 米比例尺约 309 像素、办公楼投影锚点 (932,1948)、约 4.5° 转角配准。调查素材与原始图纸未随仓库提供，来源索引见 [规划依据](research/notes/plans.md)。4 号楼两个主体的图上中心约为 (1020,650)、(1208,848)，7 号楼西北角约为 (2187,332)。批后图已包含南移变更。7 号东端在裁图外，按进深约 16.2 米、8878 平方米和 6 层推估长度。4 号楼 5 层、20.10 米，7 号楼 6 层、23.20 米。实测对象包围盒可查验收日志。
- 两个八道跑道首道内缘半径取 36.5 米，计量线外移 0.3 米，直段取 (400 − 2π × 36.8) / 2 米。八道、看台宽度及球场数量为影像估计。西侧体育区为保证双场与南端体育馆的净距，按影像作过位置微调。
- [scripts/model_campus.gd](scripts/model_campus.gd) 加载 GLB、处理玻璃和树叶、生成碰撞并控制门扇和室内灯光。[scripts/main.gd](scripts/main.gd) 管理天空、光照、界面和固定机位。旧 campus_builder.gd 与 campus_layout.json 保留作历史参照，未参与 Web 场景。docs、research、tools、Blender 源工程均不进入网页包。

## 贴图和依据

[照片脚本](tools/build_photo_textures.py) 中的四边形按左上、右上、右下、左下排列。OpenCV 透视校正后分别制作墙、窗、玻璃、标牌及场地纹理，再用 Blender UV 映射。照片处理结果共 20 张 JPG，最长边 2048 像素。游戏使用局部裁片，未将整幅视频、活动横幅、学生人脸或平台界面贴进场景。包含第三方来源帧的公开影像对照图未随仓库提供，仅用于本地复核。

| 公开资料 | 在工程中的用途 |
| --- | --- |
| [2025-06-07 南门照片](https://www.douyin.com/note/7513038774445067577) | 横梁实拍书法、塔身灰板、沥青和综合楼现状色。移除考试横幅，门洞留空，门卫室与滑轨另建 |
| [2024 校园开放日](https://www.douyin.com/video/7327685069492014387) | 航拍轴线、白墙窗带、空调和护栏、报告厅竖窗 |
| [2026 年 3 月拍摄的校园视频](https://www.bilibili.com/video/BV1Jvu46iEdm) | 弧形教学楼楼梯间、广场砖。玻璃去除低清字影，按字形轮廓独立建模，竖排在夹角平分线上 |
| [2025 武城融媒军训视频](https://www.bilibili.com/video/BV1F4acziEVE) 与 [2024 足球赛](https://www.douyin.com/video/7432911091723685135) | 看台、白顶、幕墙、红跑道。幕墙所对应建筑未能独立确认 |
| 2018 搜狐清晨 00、09、10、12，2020 搜狐军训 02、14、18，2021 毕业短片 | 铺装和云层、屋顶标语、雕塑、彩座、草皮、主楼翼楼及中厅。中厅竖字受旗杆遮挡，按原文重绘 |
| [武城县 2026 批后公示](https://dzwczwfw.sd.gov.cn/wc/icity/publishdetail?id=06c0239e01394a31ad375560e4b8dbf3) 与高德底图 | 建筑布局与北部新增楼，原始图纸未随仓库提供，来源见素材笔记 |

详细索引见 [近期素材](research/notes/recent_media.md) 和 [规划依据](research/notes/plans.md)。沿用工程内的屋顶、混凝土、草地、水面和国旗底图。树叶和绿篱用 tools/foliage.py 绘制。门牌为便于识别添加，未核实现场样式。字体为工程 Noto Sans CJK SC 子集，附 OFL。校名和建筑文字只作为场景标识。

## 重现

建模脚本供 Blender 5.3.1 使用。在 Blender 中执行 `runpy.run_path('scripts/blender/build_campus.py')`（或使用下面的命令行方式）可重建独立场景；重复运行会替换标有 campus_part 的生成对象。

完整重建需 Python 3、Pillow、NumPy、OpenCV、fontTools，以及 Blender 5.3.1 和 Godot 4.8（含 Web 导出模板）。竖排文字优先使用本机 AR PL UKai，无此字体时回退到工程的 Noto Serif。照片纹理脚本需要自备公开来源原始图像（未随仓库提供，见 `research/notes`）；已有 `assets/textures` 时可直接跳过。

```bash
python3 tools/site_graphics.py
python3 tools/class_graphics.py
python3 tools/foliage.py
cat scripts/main.gd scripts/model_campus.gd scripts/touch_walk.gd > build/ui-characters.txt
python3 -m fontTools.subset assets/fonts/NotoSansCJK-Regular.ttc --font-number=2 --text-file=build/ui-characters.txt --unicodes=U+0020-007E --output-file=assets/fonts/CampusUI.otf
blender --background --python scripts/blender/build_campus.py
GODOT_BIN=/path/to/godot tools/build_web.sh
godot --headless --rendering-method gl_compatibility --path . --script tools/check_campus.gd
godot --headless --rendering-method gl_compatibility --path . --fixed-fps 60 --script tools/check_nine.gd
node tools/check_web.js docs/nine/web 1280 720 --gl --nine
node tools/check_web.js docs/floor2/web 1280 720 --gl --fourteen
node tools/check_web.js docs/web 1920 1080 --gl --corner
(cd build/web && zip -q -9 ../wucheng2z-web.zip *)
```

构建脚本先导入模型，再按 Web 预设使用 Compatibility 导出，退出后恢复工程设置。浏览器脚本需 Node 20+、Chrome 和本机图形环境，自动新建回环 HTTP 服务和临时配置，退出后清理。复拍命令如下，机位还包括 gate_in、axis、plaza、main、teach、teach_west、corner_path、corner_plan、corner、corner_walk、track、gym、aerial、map、north、seven、hall。两个目录齐全后执行 python3 tools/compare_campus.py 更新对照图。

```bash
godot --rendering-method gl_compatibility --path . --resolution 1280x720 -- --shot="$PWD/docs/current/gate.png" --pose=gate
```

## 验收与局限

[迭代记录](docs/iteration.md) · [验收日志](docs/validation.log) · [网页实测](docs/web/) · [固定机位](docs/current/)

当前 GLB 有 209 个网格实例，复用 154 份网格数据，合计 1,176,715 个三角面、87 张内嵌纹理。866 个静态碰撞盒，另有 12 扇教室门和外门双扇的动态碰撞盒。Godot 检查包含等尺寸和相对位置、墙体、门窗与中间通道。角色从楼外经半层折返，逐班后门进、前门出，走到 14 班后原路下楼。共 83 项场景检查、52 个实走点通过，详见[二楼验收日志](docs/floor2/validation.log)。Chrome 157 在本机 RTX 5060 Laptop、1280×720 下通过 WebGL 2 打开 14 班，实测[门外](docs/floor2/web/entry.png)和[室内](docs/floor2/web/inside.png)。

中轴五层楼沿用照片上的“综合楼”铭文，北侧含报告厅的三层建筑按规划资料另建，未推断二者行政名称完全一致。其余楼层、楼号、侧背立面、雕像人物与街景存在估算和重复，近看窗墙清晰度受源视频限制。除东侧北院教学楼二楼 9 至 14 班及其通道外，其余室内未开放。树冠为多面片，远处标线会变细。碰撞为简化外壳，低矮绿化和细杆未逐一设碰撞。Ctrl 降低视点和速度，碰撞胶囊高度不变。已用 Chrome 模拟手机触控，未在微信真机上验证。
