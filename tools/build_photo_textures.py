#!/usr/bin/env python3
"""Rectify public Wucheng #2 reference photos for the Blender exterior materials.

Run from any directory with Python 3, OpenCV, NumPy and Pillow. Coordinates are
pixel locations in the repository's originals, in TL, TR, BR, BL order. Never
use whole frames as textures. In particular keep event signs, students, platform
graphics, cars and background outside all source quadrangles.
"""
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
REFS = ROOT / 'research' / 'assets'
KEY = REFS / 'recent' / 'keyframes'
OUT = ROOT / 'assets' / 'textures' / 'photo'
OUT.mkdir(parents=True, exist_ok=True)
RNG = np.random.default_rng(825)
cv2.setNumThreads(1)


def read(name):
    path = name if isinstance(name, Path) else KEY / (name + '.jpg')
    return np.asarray(Image.open(path).convert('RGB'), np.float32)


def rectify(source, corners, w, h):
    dst = np.float32([(0, 0), (w-1, 0), (w-1, h-1), (0, h-1)])
    transform = cv2.getPerspectiveTransform(np.float32(corners), dst)
    return cv2.warpPerspective(source, transform, (w, h), flags=cv2.INTER_CUBIC)


def blur(a, sigma):
    return cv2.GaussianBlur(a, (0, 0), sigma)


def save(name, a, sharpen=.38, grain=1.8):
    # Unsharp mask limited to avoid halos along window rails.
    b = a + np.clip((a-blur(a, 2))*sharpen, -17, 17)
    b += RNG.normal(0, grain, (*b.shape[:2], 1))
    im = Image.fromarray(np.clip(b, 0, 255).astype('uint8'))
    im.save(OUT / (name+'.jpg'), quality=93, optimize=True, subsampling=0)
    print(name, *im.size)


def tint(a, rgb, contrast=1):
    return (a-a.mean((0, 1))) * contrast + np.float32(rgb)


def mix(a, b, mask):
    return a + np.clip(mask, 0, 1)[..., None]*(b-a)


def gild(a, glyphs, depth, shadow=0.68):
    # Bake bevel and cast shadow only onto the glyph pixels, preserving
    # photographic strokes, including the distinctive calligraphy on the gate.
    alpha = blur(np.clip(glyphs, 0, 1).astype(np.float32), .6)
    shadow_map = blur(np.roll(alpha, (2*depth, depth), (0, 1)), depth*.84)
    a = mix(a, a*.26, shadow_map*shadow)
    for d in range(depth, 0, -1):
        a = mix(a, np.float32((72, 45, 20)), np.roll(alpha, (d, d//2), (0, 1)))
    y = np.arange(len(a))[:, None]
    shine = np.sin(y/8)*14 + np.sin(y/24)*16
    shine = shine + 130 * sum(np.gradient(blur(alpha, 1))) * depth
    gold = np.float32((220, 164, 74)) + np.clip(shine, -76, 96)[..., None]
    return mix(a, gold, alpha)


def gate(front):
    # 2025 entrance photo. Replace the exam banner with a sample taken
    # directly below it. Reconstruct missing panel grooves from the seams.
    beam = rectify(front, [(206,367), (907,362), (907,451), (206,455)], 2048, 256)
    strip = beam[78:84].mean(axis=(0,2))
    # Remove the red chroma bleeding from the banner in the source JPEG.
    grooves = np.clip(strip - 163, -52, 0)
    beam[:77] = np.float32((175,178,180)) + grooves[:,None]
    beam[73:76] *= .84
    beam[77:80] += 8
    lum = beam.mean(2)
    # Separate lettering from the original dark shadows and cladding joints.
    mask = np.zeros_like(lum)
    mask[84:174, 464:1588] = 1
    alpha = np.clip((114-lum)/50, 0, 1) * mask
    # Reinstate grey panel between strokes, keeping a slim dark contour.
    beam = mix(beam, beam*.62 + np.float32((62, 60, 58)), blur(alpha, 3))
    save('gate', gild(beam, alpha, 4, .98), .28, 1.2)
    panel = rectify(front, [(90,347),(200,347),(200,426),(90,426)], 512, 512)
    save('panel', tint(panel, (181, 185, 189), 1.22))


def inscription(a, text, size, first, step, depth):
    letters = Image.new('L', (a.shape[1], a.shape[0]))
    draw = ImageDraw.Draw(letters)
    font = Path('/usr/share/fonts/truetype/arphic/ukai.ttc')
    if not font.exists():
        font = ROOT / 'assets/fonts/NotoSerifCJK-Bold.ttc'
    face = ImageFont.truetype(str(font), size)
    for i, glyph in enumerate(text):
        draw.text((a.shape[1]//2, first+step*i), glyph, font=face, fill=255,
                  anchor='mm', stroke_width=1)
    return gild(a, np.asarray(letters)/255, depth)


def teaching_glyphs():
    """Millimetre outlines, Y upwards. Keep counters and islands for Blender."""
    import json
    path = Path('/usr/share/fonts/truetype/arphic/ukai.ttc')
    if not path.is_file():
        path = ROOT / 'assets/fonts/NotoSerifCJK-Bold.ttc'
    font = ImageFont.truetype(str(path), 512)
    outlines = {}
    for glyph in '教学楼':
        mask = Image.new('L', (640, 640))
        ImageDraw.Draw(mask).text((320,320), glyph, font=font, fill=255, anchor='mm', stroke_width=3)
        l,t,r,b = mask.getbbox()
        contours, _ = cv2.findContours(np.asarray(mask), cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
        outlines[glyph] = [
            [[(int(x)*2-l-r)*2, (t+b-int(y)*2)*2] for x,y in ring[:,0,:]]
            for c in contours if cv2.contourArea(c)>12
            for ring in [cv2.approxPolyDP(c, 1.6, True)] if len(ring) >= 3]
    target = ROOT / 'scripts/blender/teaching_letters.json'
    target.write_text(json.dumps(outlines, ensure_ascii=False, separators=(',',':'))+'\n')


def facade(front):
    old = read(ROOT / 'research/video_refs/bili2021_06.jpg')
    # Historic central wing and 2025 paint sample in the gap behind the gate.
    # Keep white frames, air-conditioning and dark windows ungraded.
    coral = np.median(front[522:527,390:405], axis=(0, 1))
    for name, frame, w in [
        ('main', [(548,248),(598,248),(598,299),(548,299)],256),
        ('wing', [(234,297),(339,296),(339,345),(234,346)],512)
    ]:
        a = rectify(old, frame, w, 256)
        strength = np.clip((a[:,:,0] - a[:,:,1] - 15)/45, 0, 1)
        paint = a + coral - np.median(a[strength > .85], axis=0)
        a = mix(a, paint, strength)
        a = (a - 138)*1.1 + 149
        save(name, a, .65)

    # 2021 atrium has a flagpole across the central inscription. Replace the
    # middle two pane columns from their neighbours and re-letter in Kai.
    wall = rectify(old, [(606,172),(814,170),(814,391),(606,393)],768,768)
    wall[:,294:468] = wall[:,469:643][:,::-1]
    glass = tint(wall, (59,101,111), 1.13)
    save('blue', glass, .42)
    save('atrium', inscription(glass, '综合楼', 155, 174, 195, 6), .25)

    # 2024 open day. Isolate the intact bay between two AC columns on the
    # upper floor, ending just above the lighter spandrel of the next floor.
    school = read('dy_20240125_openday_teaching_facade')
    bay = rectify(school, [(185,301),(423,315),(423,407),(185,404)], 576,256)
    bay = (bay-175)*1.03 + np.float32((174,169,164))
    save('teach', bay, .5)
    # 2026 stairwell: restrict the four corners to interior glass and keep
    # the reflected building on the right hand side. The 360p letters are too
    # blurred. Restore the blank panes here. Blender adds raised lettering.
    stair = read('bili_20260807_teaching_glass_f031')
    stair = rectify(stair, [(99,132),(199,178),(201,347),(92,342)], 384,640)
    y, x = np.indices(stair.shape[:2])
    clone = cv2.resize(stair[:,14:85][:,::-1], (122,640))
    feather = np.minimum((598-y)/65, (208-x)/17)
    stair[:,85:207] = mix(stair[:,85:207], clone, feather[:,85:207])
    stair = (stair - 110)*1.1 + np.float32((89,104,108))
    save('glass', stair, .30)
    teaching_glyphs()

    # 2024 open day, lecture hall, and 2025 Wucheng Media glass structure.
    hall = read('dy_20240125_openday_lecture_hall_2')
    strip = rectify(hall, [(1065,84),(1165,80),(1091,527),(1001,557)], 192,864)
    save('hall', strip, .3)
    gym = read('bili_20250831_gym_glass_f004')
    panes = rectify(gym, [(80,30),(650,30),(650,141),(80,141)], 1280,256)
    save('gym', tint(panes, (106,147,160), 1.35), .44)


def seamless(a):
    # Crossfade a periodically shifted copy into the outer edges for
    # continuous, repeatable turf/stone rather than a visible grid of photos.
    for axis in [0, 1]:
        n = a.shape[axis]
        ramp = np.minimum(np.arange(n), np.arange(n)[::-1])/(n*.21)
        alpha = np.clip(1-ramp, 0, 1)[:,None]
        a = mix(a, np.roll(a, n//2, axis), alpha if axis == 0 else alpha.T)
    return a


def athletics():
    # Unoccupied sections only, avoiding the 2020 group and all captions.
    stand = read('bili_20250831_stadium_wide_f034')
    roof = rectify(stand, [(401,113),(575,112),(588,118),(395,120)], 256,128)
    save('stand', tint(seamless(roof),(229,229,220)))
    seats = read(REFS / 'sohu_military/02.jpg')
    end = read(REFS / 'sohu_military/14.jpg')
    for name, src, points, rgb in [
        ('seatblue', seats, [(210,287),(329,287),(318,322),(175,319)], (50,119,165)),
        ('seatorange', seats, [(929,287),(1030,286),(1030,327),(960,326)], (222,118,57)),
        ('seatgreen', end, [(661,352),(727,356),(776,389),(726,387)], (57,143,104))
    ]:
        patch = rectify(src, points, 256,64)
        save(name, tint(seamless(patch), rgb), .35)
    field = read(REFS / 'sohu_military/18.jpg')
    # Midday colour cast reduced using the 2024 football / 2025 aerial views.
    for name, points, rgb in [
        ('turf', [(734,337),(984,337),(1003,595),(593,595)], (147,179,72)),
        ('turf2', [(128,431),(511,431),(395,661),(49,661)], (76,135,65)),
    ]:
        patch = rectify(field, points, 512,512)
        save(name, tint(seamless(patch), rgb, 1.45), .55, 5)
    race = read('dy_20241103_football_t00')
    patch = rectify(race, [(153,951),(517,1011),(556,1199),(70,1155)], 512,512)
    save('track', tint(seamless(patch), (172,71,59), 1.3), .36, 6)


def paving(front):
    road = rectify(front, [(496,719),(585,719),(646,797),(460,797)],512,512)
    save('asphalt', tint(seamless(road),(93,92,94),1.6), .4, 8)
    # Use 2018 courtyard perspective to recover the interlocking brick
    # pattern and 2026 to regrade it to the warmer contemporary pavement.
    old = read(REFS / 'sohu_morning/00.jpg')
    brick = rectify(old, [(145,435),(240,433),(223,533),(8,540)], 640,640)
    recent = read('bili_20260807_plaza_red_f030')
    target = np.mean(recent[394:434,43:92], axis=(0,1))
    # The last eight courses are in focus. Refine the corners on the mortar
    # lines to tile cleanly, then pick out the worn joints under grazing light.
    brick = tint(brick - blur(brick,30), target, 1.13)
    section = rectify(brick, [(9,548),(608,525),(605,607),(7,631)], 672,224)
    brick = np.vstack((section, section[::-1], section))
    brick[:,::48] *= .67
    brick[:,1::48] += 10
    brick[::28] *= .81
    brick[1::28] += 5
    save('brick', brick, .42, 6)
    # 2026 plaza floor at the lower left of the teaching facade frame.
    photo = read('bili_20260807_teaching_facade_f028')
    single = rectify(photo, [(5,411),(56,409),(68,468),(4,472)], 128,128)
    stone = np.tile(seamless(single), (6,6,1))
    stone = tint(stone,(188,182,172),1.24)
    for y in range(0, 768, 128):
        for x in range(0,768,128):
            block = stone[y:y+128,x:x+128]
            block[:] = np.rot90(block, RNG.integers(4)) + RNG.normal(0,4)
            block[0] *= .68
            block[:,0] *= .68
            block[1] += 8
            block[:,1] += 8
    save('tile', stone, .22, 6)


if __name__ == '__main__':
    south = read('web_20250607_south_gate_main')
    gate(south)
    facade(south)
    athletics()
    paving(south)
