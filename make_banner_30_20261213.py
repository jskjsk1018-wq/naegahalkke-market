#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""겨울·연말 특가 배너 재생성 (30종) — PC 1920x400 / 모바일 750x600."""
import json
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

B = "/workspace/work/naegahalkke_market/new_items_1213"
A = "/workspace/work/site_publish/assets"
F_BLACK = "/workspace/.fonts/Pretendard-Black.otf"
F_BOLD = "/workspace/.fonts/Pretendard-Bold.otf"
F_SEMI = "/workspace/.fonts/Pretendard-SemiBold.otf"
F_MED = "/workspace/.fonts/Pretendard-Medium.otf"

NAVY = (22, 40, 74)
ORANGE = (232, 82, 52)
CREAM = (253, 244, 233)
CREAM2 = (255, 249, 243)


def bg(w, h):
    im = Image.new("RGB", (w, h), CREAM)
    d = ImageDraw.Draw(im)
    for x in range(w):
        t = x / max(1, w - 1)
        c = (int(253 + (255 - 253) * t), int(246 + (249 - 246) * t), int(236 + (243 - 236) * t))
        d.line([(x, 0), (x, h)], fill=c)
    return im


def rounded(im, r=18):
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], r, 255)
    out = Image.new("RGB", im.size, (255, 255, 255))
    out.paste(im, (0, 0), mask)
    return out


def photo(path, size):
    im = Image.open(path).convert("RGB")
    s = min(size)
    im = im.resize((s, s), Image.LANCZOS)
    # 정사각 크롭
    w, h = im.size
    side = min(w, h)
    im = im.crop(((w - side) // 2, (h - side) // 2, (w + side) // 2, (h + side) // 2))
    return rounded(im.resize(size, Image.LANCZOS), 16)


def badge(d, xy, text, font, fill, fg, pad=(22, 12), radius=26):
    x, y = xy
    box = d.textbbox((0, 0), text, font=font)
    w, h = box[2] - box[0] + pad[0] * 2, box[3] - box[1] + pad[1] * 2
    d.rounded_rectangle([x, y, x + w, y + h], radius, fill=fill)
    d.text((x + pad[0], y + pad[1] - box[1]), text, font=font, fill=fg)
    return w, h


def build_pc():
    W, H = 1920, 400
    im = bg(W, H)
    d = ImageDraw.Draw(im)
    f_badge = ImageFont.truetype(F_SEMI, 28)
    f_title = ImageFont.truetype(F_BLACK, 68)
    f_red = ImageFont.truetype(F_BLACK, 50)
    f_sub = ImageFont.truetype(F_SEMI, 29)
    f_small = ImageFont.truetype(F_MED, 24)

    badge(d, (70, 30), "12/31(목) 23:59까지", f_badge, NAVY, (255, 255, 255))
    badge(d, (400, 30), "최대 51%", f_badge, (255, 255, 255), ORANGE)

    d.text((68, 86), "겨울·연말", font=f_title, fill=NAVY)
    d.text((68, 154), "신상 30종", font=f_title, fill=NAVY)
    d.rounded_rectangle([70, 232, 400, 296], 12, fill=ORANGE)
    d.text((96, 240), "노마진 특가", font=f_red, fill=(255, 255, 255))
    d.text((70, 312), "6,400원부터 · 전 상품 무료배송", font=f_sub, fill=ORANGE)
    d.text((70, 352), "보온 도시락 23,300 · 난방텐트 23,900 · 기모 핸들커버 18,800", font=f_small, fill=(110, 96, 84))

    tiles = ["lunch_bag", "heating_tent", "padding_vest", "mini_tree"]
    src = [os.path.join(B, "rep", f"{t}.jpg") for t in tiles]
    size = 268
    x0 = W - 4 * size - 3 * 12 - 36
    y0 = (H - size) // 2
    for i, p in enumerate(src):
        im.paste(photo(p, (size, size)), (x0 + i * (size + 12), y0))
    im.save(os.path.join(A, "winter_deal_1920x400.jpg"), "JPEG", quality=92, optimize=True)
    print("pc", im.size)


def build_mob():
    W, H = 750, 600
    im = bg(W, H)
    d = ImageDraw.Draw(im)
    f_badge = ImageFont.truetype(F_SEMI, 24)
    f_title = ImageFont.truetype(F_BLACK, 58)
    f_red = ImageFont.truetype(F_BLACK, 40)
    f_sub = ImageFont.truetype(F_SEMI, 24)
    f_small = ImageFont.truetype(F_MED, 21)

    badge(d, (36, 34), "12/31(목) 23:59까지", f_badge, NAVY, (255, 255, 255))
    badge(d, (370, 34), "최대 51%", f_badge, (255, 255, 255), ORANGE)
    d.text((34, 92), "겨울·연말", font=f_title, fill=NAVY)
    d.text((34, 156), "신상 30종", font=f_title, fill=NAVY)
    d.rounded_rectangle([36, 234, 330, 292], 12, fill=ORANGE)
    d.text((58, 240), "노마진 특가", font=f_red, fill=(255, 255, 255))
    d.text((36, 310), "6,400원부터 · 전 상품 무료배송", font=f_sub, fill=ORANGE)
    d.text((36, 346), "보온 도시락 23,300 · 난방텐트 23,900", font=f_small, fill=(110, 96, 84))
    d.text((36, 376), "기모 핸들커버 18,800 · 미니트리 9,800", font=f_small, fill=(110, 96, 84))

    tiles = ["lunch_bag", "heating_tent", "padding_vest", "mini_tree"]
    size = 160
    gap = 12
    x0 = (W - (4 * size + 3 * gap)) // 2
    y0 = 424
    for i, t in enumerate(tiles):
        im.paste(photo(os.path.join(B, "rep", f"{t}.jpg"), (size, size)), (x0 + i * (size + gap), y0))
    im.save(os.path.join(A, "winter_deal_750x600.jpg"), "JPEG", quality=92, optimize=True)
    print("mobile", im.size)


if __name__ == "__main__":
    build_pc()
    build_mob()
