#!/usr/bin/env python3
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""'❄️ 겨울 핫템' 홈페이지 배너 v3 — 18종(한파 8 + 양말 세트 5 + 1켤레 낱개 5) 반영
- PC 1920x400 / 모바일 750x600
- v2(build_winter_hot_banner_13.py)의 배경·카드·눈송이 로직 그대로, 문구와 3번째 타일만 교체
- 3번째 타일: 귀마개 → 1켤레 낱개 양말(스트라이프) 대표이미지
"""
import os
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = "/workspace"
F = os.path.join(BASE, ".fonts", "Jua-Regular.ttf")
SRC = os.path.join(BASE, "work/naegahalkke_market/scratch_winter/banner_src")
SRC2 = os.path.join(BASE, "work/naegahalkke_market/scratch_socks/banner_src")
OUT = os.path.join(BASE, "work/naegahalkke_market/assets")

CREAM = (246, 251, 255)
NAVY = (16, 38, 72)
ICE = (32, 122, 194)
SKY = (128, 186, 230)
DEEP = (66, 94, 128)

BADGE = "겨울 한파 핫템"
HEAD = "겨울 핫템 18종"
SUB = "핫팩 | 문풍지 | 겨울양말 | 낱개 1,500원~"
TAGS = "무료배송 13종  |  낱개 1,500원부터"


def fnt(size):
    return ImageFont.truetype(F, size)


def tracked_w(d, s, f, tr=0):
    return sum(d.textlength(c, font=f) for c in s) + tr * max(0, len(s) - 1)


def draw_tracked(d, xy, s, f, fill, tr=0):
    x, y = xy
    for c in s:
        d.text((x, y), c, font=f, fill=fill)
        x += d.textlength(c, font=f) + tr
    return x


def snowflake(d, cx, cy, r, color, width=6, branches=True, rot=0):
    for k in range(6):
        a = math.radians(rot + k * 60)
        x2 = cx + r * math.cos(a)
        y2 = cy + r * math.sin(a)
        d.line([(cx, cy), (x2, y2)], fill=color, width=width)
        if branches:
            for t, bl in ((0.55, 0.34), (0.78, 0.24)):
                bx, by = cx + r * t * math.cos(a), cy + r * t * math.sin(a)
                for sgn in (-1, 1):
                    ba = a + sgn * math.radians(38)
                    d.line([(bx, by), (bx + r * bl * math.cos(ba), by + r * bl * math.sin(ba))],
                           fill=color, width=max(2, width - 2))


def card(path, h, radius=26, box=(60, 46, 950, 812)):
    im = Image.open(path).convert("RGB")
    im = im.crop(box)
    w = int(h * im.width / im.height)
    im = im.resize((w, h), Image.LANCZOS)
    mask = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), radius=radius * 2, fill=255)
    mask = mask.resize((w, h), Image.LANCZOS)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    border = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(border).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius,
                                             outline=(255, 255, 255, 255), width=6)
    return Image.alpha_composite(out, border)


def drop_shadow(base, tile, xy, blur=18, alpha=62, dy=10, color=(60, 100, 140, 255)):
    m = Image.new("L", (tile.width + 80, tile.height + 80), 0)
    ImageDraw.Draw(m).rounded_rectangle((40, 40, 40 + tile.width, 40 + tile.height), radius=28, fill=alpha)
    m = m.filter(ImageFilter.GaussianBlur(blur))
    base.paste(color, (xy[0] - 40, xy[1] - 40 + dy), m)
    base.paste(tile, xy, tile)


def bg(W, H, glow_x=(1290, -140), flakes=None, small_flake=True):
    im = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)],
               fill=(int(246 - 12 * t), int(251 - 8 * t), int(255 - 6 * t)))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    gd.ellipse((glow_x[0], glow_x[1], glow_x[0] + 940, glow_x[1] + 940), fill=(150, 200, 238, 110))
    gd.ellipse((glow_x[0] + 330, glow_x[1] + 300, glow_x[0] + 1030, glow_x[1] + 1000),
               fill=(210, 235, 250, 120))
    g = g.filter(ImageFilter.GaussianBlur(64))
    out = Image.alpha_composite(im.convert("RGBA"), g)

    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    snowflake(ld, W - 210, 60, 150, (110, 170, 215, 46), width=9, rot=12)
    if small_flake:
        snowflake(ld, W - 470, H - 40, 78, (110, 170, 215, 38), width=7, rot=30)
    for (x, y, r) in (flakes or []):
        ld.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 210))
    return Image.alpha_composite(out, lay).convert("RGB")


# (경로, 크롭박스) — 양말 원본은 사방 여백이 넓어 별도 크롭
TILES = [
    (os.path.join(SRC, "13934375142.jpg"), (60, 46, 950, 812)),    # 대용량 핫팩
    (os.path.join(SRC, "13934376363.jpg"), (60, 46, 950, 812)),    # 실리콘 문풍지
    (os.path.join(SRC, "13935701130.jpg"), (62, 30, 948, 916)),    # 1켤레 낱개 양말(스트라이프)
    (os.path.join(SRC2, "13934577211.jpg"), (62, 30, 948, 916)),   # 여성 털덧신 부엉이(양말 세트)
]

# ---------------- PC 1920x400 ----------------
W, H = 1920, 400
im = bg(W, H, flakes=[(150, 52, 3), (300, 96, 2), (520, 40, 2.5), (760, 120, 2), (980, 300, 3),
                      (1180, 60, 2), (1420, 330, 2.5), (1660, 90, 2), (1810, 300, 3), (640, 350, 2)])
d = ImageDraw.Draw(im)

X0 = 340
f_badge = fnt(34)
tw = tracked_w(d, BADGE, f_badge, 1)
d.rounded_rectangle((X0, 52, X0 + tw + 104, 110), radius=29, fill=ICE)
snowflake(d, X0 + 40, 81, 15, (255, 255, 255), width=5, rot=0)
draw_tracked(d, (X0 + 68, 62), BADGE, f_badge, (255, 255, 255), 1)

f_head = fnt(84)
draw_tracked(d, (X0 - 2, 120), HEAD, f_head, NAVY, -2)

f_sub = fnt(34)
draw_tracked(d, (X0 + 2, 226), SUB, f_sub, DEEP, 0)

f_tag = fnt(30)
d.rounded_rectangle((X0, 286, X0 + tracked_w(d, TAGS, f_tag, 0) + 52, 342), radius=28, fill=(255, 255, 255))
draw_tracked(d, (X0 + 26, 298), TAGS, f_tag, ICE, 0)

overlap = 46
tiles = []
for i, (path, box) in enumerate(TILES):
    ang = [-5, 3, -3, 4][i]
    t = card(path, 196, box=box)
    tiles.append(t.rotate(ang, resample=Image.BICUBIC, expand=True))
total_w = sum(t.width for t in tiles) - overlap * (len(tiles) - 1)
x = W - 46 - total_w
x0_tiles = x
for t in tiles:
    drop_shadow(im, t, (x, 100))
    x += t.width - overlap

# 텍스트가 타일과 겹치지 않는지 검증
text_right = max(X0 + tracked_w(d, HEAD, f_head, -2), X0 + tracked_w(d, SUB, f_sub, 0),
                 X0 + tracked_w(d, TAGS, f_tag, 0) + 52)
assert text_right < x0_tiles - 20, (text_right, x0_tiles)
print("pc text_right", round(text_right), "tiles start", round(x0_tiles))

d = ImageDraw.Draw(im)
d.text((1300, 352), "내가할게 마켓 | 온잇픽", font=fnt(26), fill=(146, 158, 172))
pc = os.path.join(OUT, "winter_hot_1920x400.jpg")
im.save(pc, quality=95)
print("pc", im.size, pc)

# ---------------- 모바일 750x600 ----------------
W, H = 750, 600
im = bg(W, H, glow_x=(360, -180), small_flake=False, flakes=[(96, 150, 3), (640, 120, 2.5), (180, 300, 2),
                                          (600, 330, 2), (300, 90, 2)])
d = ImageDraw.Draw(im)

f_badge = fnt(30)
tw = tracked_w(d, BADGE, f_badge, 1)
bx = (W - (tw + 96)) // 2
d.rounded_rectangle((bx, 42, bx + tw + 96, 96), radius=27, fill=ICE)
snowflake(d, bx + 38, 69, 14, (255, 255, 255), width=5, rot=0)
draw_tracked(d, (bx + 64, 51), BADGE, f_badge, (255, 255, 255), 1)

f_head = fnt(62)
w1 = tracked_w(d, HEAD, f_head, -1)
assert w1 < W - 60, w1
d.text(((W - w1) // 2, 116), HEAD, font=f_head, fill=NAVY)

f_sub = fnt(25)
ws = tracked_w(d, SUB, f_sub, 0)
assert ws < W - 40, ws
d.text(((W - ws) // 2, 196), SUB, font=f_sub, fill=ICE)

hw = 128
gap = 12
cells = [card(path, hw, box=box) for path, box in TILES]
total = sum(c.width for c in cells) + gap * (len(cells) - 1)
cx = (W - total) // 2
for t in cells:
    drop_shadow(im, t, (cx, 254), blur=14, alpha=54, dy=8)
    cx += t.width + gap

d = ImageDraw.Draw(im)
f_tag = fnt(26)
for ln, y in (("무료배송 13종 | 낱개 1,500원부터", 452), ("낱개 배송비 3,000원 | 묶음은 무료배송", 508)):
    wl = tracked_w(d, ln, f_tag, 0)
    assert wl < W - 30, (ln, wl)
    d.text(((W - wl) // 2, y), ln, font=f_tag, fill=(120, 132, 146))
mob = os.path.join(OUT, "winter_hot_750x600.jpg")
im.save(mob, quality=95)
print("mob", im.size, mob)
