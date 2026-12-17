# -*- coding: utf-8 -*-
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""2026-12-13 글2(SNS 라이브 커머스) 인포그래픽 2장"""
import os
from PIL import Image, ImageDraw, ImageFont

F = "/workspace/.fonts"
OUT = "assets/blog"
WARN = (226, 74, 58)
WARN_L = (255, 138, 122)
AMBER = (245, 179, 46)
WHITE = (255, 255, 255)
CREAM = (247, 249, 252)
LINE = (225, 232, 240)
GREY = (120, 136, 156)
DARK = (28, 41, 59)
TEAL = (23, 154, 168)


def f(size, weight="Bold"):
    names = {"Black": "Pretendard-Black.otf", "ExtraBold": "Pretendard-ExtraBold.otf",
             "Bold": "Pretendard-Bold.otf", "SemiBold": "Pretendard-SemiBold.otf",
             "Medium": "Pretendard-Medium.otf", "Regular": "Pretendard-Regular.otf"}
    return ImageFont.truetype(os.path.join(F, names[weight]), size)


HERO = (WARN, WARN_L)


def card_hero():
    W, H = 1280, 800
    im = Image.new("RGB", (W, H), (24, 18, 20))
    d = ImageDraw.Draw(im)
    for i in range(0, W + H, 46):
        d.line([(i, 0), (i - H, H)], fill=(36, 26, 28), width=2)
    d.rectangle([0, 0, W, 8], fill=WARN)
    d.text((80, 70), "논란과 황당 사이  ·  소비자원 실태조사", font=f(26, "SemiBold"), fill=WARN_L)
    d.text((80, 126), "SNS 라이브 판매 10곳 중 6곳", font=f(50, "Bold"), fill=WHITE)
    d.text((78, 196), "62.5%", font=f(150, "Black"), fill=WARN_L)
    d.text((86, 370), "판매자 신원을 어디에서도 확인할 수 없었습니다", font=f(32, "Medium"), fill=(226, 214, 216))
    items = [("계좌이체 선입금", "99.2%"), ("'단순 변심 환불 불가'", "87.0%"), ("방송 다시보기 없음", "76.7%")]
    x, y0, bw, gap = 80, 470, 360, 26
    for i, (name, val) in enumerate(items):
        xx = x + i * (bw + gap)
        d.rounded_rectangle([xx, y0, xx + bw, y0 + 150], radius=16, fill=(44, 30, 32), outline=(92, 58, 58), width=2)
        d.text((xx + 22, y0 + 24), name, font=f(25, "SemiBold"), fill=(240, 200, 194))
        d.text((xx + 22, y0 + 70), val, font=f(52, "Black"), fill=WHITE)
    d.text((80, y0 + 186), "라이브 판매방송 120건 조사 · 2026년 12월 4일 발표", font=f(26, "Medium"), fill=(160, 148, 150))
    im.save(f"{OUT}/live_shopping_hero.jpg", quality=92)


def card_law():
    W, H = 1280, 880
    im = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 10], fill=TEAL)
    d.text((70, 62), "\"환불 불가\"보다 센 것 — 법이 정한 기한", font=f(42, "Bold"), fill=DARK)
    d.text((70, 126), "전자상거래법이 소비자에게 준 시간입니다", font=f(25, "Regular"), fill=GREY)

    rows = [
        ("7일", "단순 변심 청약철회", "제17조 제1항 · 서면(계약내용) 받은 날부터", TEAL),
        ("3개월 · 30일", "표시·광고와 다른 물건일 때", "제17조 제3항 · 받은 날 3개월, 안 날 30일", TEAL),
        ("3영업일", "환급 기한", "제18조 제2항 · 늦으면 지연배상금", AMBER),
        ("1,000만원", "신원정보 거짓 표시 벌금", "제43조 · 미표시는 과태료", WARN),
    ]
    y = 190
    for big, title, sub, col in rows:
        d.rounded_rectangle([70, y, W - 70, y + 128], radius=16, fill=WHITE, outline=LINE)
        d.rectangle([70, y, 78, y + 128], fill=col)
        d.text((104, y + 26), big, font=f(44, "Black"), fill=col)
        d.text((420, y + 30), title, font=f(31, "Bold"), fill=DARK)
        d.text((420, y + 76), sub, font=f(23, "Medium"), fill=GREY)
        y += 146

    d.rounded_rectangle([70, y + 6, W - 70, y + 6 + 96], radius=14, fill=(232, 245, 246), outline=(178, 216, 220))
    d.text((94, y + 28), "플랫폼은 판매자 신원을 청약 전에 제공해야 하고(제20조 제2항),", font=f(24, "SemiBold"), fill=(18, 88, 98))
    d.text((94, y + 62), "못 했을 때 손해가 나면 판매자와 연대해 배상합니다(제20조의2 제2항).", font=f(24, "SemiBold"), fill=(18, 88, 98))
    im.save(f"{OUT}/live_shopping_law.jpg", quality=92)


card_hero()
card_law()
print("done")
