# -*- coding: utf-8 -*-
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""2026-12-15 생활혜택 노트 인포그래픽 4장 (0원, PIL)."""
import os
from PIL import Image, ImageDraw, ImageFont

F = "/workspace/.fonts"
OUT = "/workspace/work/naegahalkke-market/assets/blog"
os.makedirs(OUT, exist_ok=True)

INK = (15, 27, 45)
WHITE = (255, 255, 255)
MINT = (23, 184, 144)
MINT_L = (94, 234, 197)
AMBER = (245, 179, 46)
LINE = (225, 232, 240)
GREY = (150, 166, 184)


def f(size, weight="Bold"):
    names = {
        "Black": "Pretendard-Black.otf",
        "ExtraBold": "Pretendard-ExtraBold.otf",
        "Bold": "Pretendard-Bold.otf",
        "SemiBold": "Pretendard-SemiBold.otf",
        "Medium": "Pretendard-Medium.otf",
        "Regular": "Pretendard-Regular.otf",
    }
    return ImageFont.truetype(os.path.join(F, names[weight]), size)


def tw(d, text, font):
    b = d.textbbox((0, 0), text, font=font)
    return b[2] - b[0]


def center(d, y, text, font, fill, W):
    d.text(((W - tw(d, text, font)) // 2, y), text, font=font, fill=fill)


def bg(W, H):
    im = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(im)
    for i in range(0, W + H, 46):
        d.line([(i, 0), (i - H, H)], fill=(22, 38, 60), width=2)
    d.rectangle([0, 0, W, 8], fill=MINT)
    return im, d


# ---------------------------------------------------------- A1 hero (전기요금)
def card_a1():
    W, H = 1280, 790
    im, d = bg(W, H)
    d.text((80, 70), "생활혜택 노트  ·  2026.12", font=f(26, "SemiBold"), fill=MINT_L)
    d.text((80, 126), "같은 1시간, 다른 요금", font=f(56, "Bold"), fill=WHITE)
    d.text((80, 212), "543원", font=f(140, "Black"), fill=AMBER)
    d.text((80, 380), "1,500W 온풍기 · 1시간", font=f(38, "Medium"), fill=(206, 218, 232))
    d.text((700, 212), "36원", font=f(140, "Black"), fill=MINT_L)
    d.text((700, 380), "100W 전기요 · 1시간", font=f(38, "Medium"), fill=(206, 218, 232))
    d.line([(80, 470), (W - 80, 470)], fill=(48, 68, 94), width=3)
    d.text((80, 512), "주택용 저압 3구간(400kWh 초과) 기준", font=f(30, "Medium"), fill=GREY)
    d.text((80, 566), "1kWh = 321.3원 × 부가세·기반기금 1.127 = 약 362원", font=f(34, "SemiBold"), fill=WHITE)
    d.text((80, 646), "히터 1시간 = 전기요 15시간", font=f(52, "ExtraBold"), fill=MINT_L)
    d.text((80, 726), "12월~2월은 1,000kWh 초과분에 736.2원/kWh", font=f(28, "Regular"), fill=GREY)
    im.save(os.path.join(OUT, "electric_cost_hero.jpg"), "JPEG", quality=92, optimize=True)


# ------------------------------------------------------- A2 표 (기기별 1시간)
def card_a2():
    W, H = 1280, 1120
    im = Image.new("RGB", (W, H), (247, 249, 252))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 8], fill=MINT)
    d.text((72, 56), "겨울 난방기기 1시간 요금", font=f(50, "Bold"), fill=INK)
    d.text((72, 126), "주택용 저압 3구간 · 1kWh 362원(부가세·기반기금 포함) 기준", font=f(26, "Medium"), fill=GREY)

    rows = [
        ("전기요 (1인용 100W)", "0.1kWh", "36원", "290원"),
        ("전기요 (2인용 200W)", "0.2kWh", "72원", "579원"),
        ("전기장판 (300W)", "0.3kWh", "109원", "869원"),
        ("가열식 가습기 (300W)", "0.3kWh", "109원", "869원"),
        ("라디에이터 (1,000W)", "1.0kWh", "362원", "2,897원"),
        ("온풍기 (1,500W)", "1.5kWh", "543원", "4,344원"),
        ("전기히터 (2,000W)", "2.0kWh", "724원", "5,793원"),
    ]
    top, rh = 200, 92
    d.rectangle([72, top, W - 72, top + 64], fill=(233, 240, 245))
    heads = ["기기(표기 소비전력)", "1시간 사용량", "1시간 요금", "8시간 요금"]
    xs = [104, 560, 800, 1010]
    for x, t in zip(xs, heads):
        d.text((x, top + 18), t, font=f(28, "Bold"), fill=(40, 58, 78))
    for i, r in enumerate(rows):
        y = top + 64 + i * rh
        if i % 2 == 1:
            d.rectangle([72, y, W - 72, y + rh], fill=WHITE)
        col = AMBER if "1,000W" in r[0] or "1,500W" in r[0] or "2,000W" in r[0] else INK
        d.text((xs[0], y + 24), r[0], font=f(30, "SemiBold"), fill=INK)
        d.text((xs[1], y + 24), r[1], font=f(30, "Regular"), fill=(60, 78, 98))
        d.text((xs[2], y + 24), r[2], font=f(30, "Bold"), fill=col)
        d.text((xs[3], y + 24), r[3], font=f(30, "Bold"), fill=col)
    y = top + 64 + len(rows) * rh + 26
    d.text((104, y), "※ 표기 소비전력이 계속 최대로 들어갈 때의 값입니다.", font=f(26, "Regular"), fill=GREY)
    d.text((104, y + 42), "※ 온도 조절형 제품은 실제 사용량이 더 적습니다.", font=f(26, "Regular"), fill=GREY)
    d.text((104, y + 96), "그래서 순서는 옷 → 물주머니·핫팩 → 방석 → 난방기기", font=f(34, "Bold"), fill=MINT)
    im.save(os.path.join(OUT, "electric_cost_table.jpg"), "JPEG", quality=92, optimize=True)


# ------------------------------------------------------------ B1 hero (현금바인더)
def card_b1():
    W, H = 1280, 790
    im, d = bg(W, H)
    d.text((80, 70), "생활혜택 노트  ·  2026.12", font=f(26, "SemiBold"), fill=MINT_L)
    d.text((80, 126), "남은 돈이 아니라", font=f(56, "Bold"), fill=WHITE)
    d.text((80, 208), "남은 날을 본다", font=f(56, "Bold"), fill=WHITE)
    d.text((80, 320), "봉투 6개", font=f(120, "Black"), fill=MINT_L)
    d.text((580, 352), "현금바인더 예산법", font=f(46, "ExtraBold"), fill=WHITE)
    d.text((84, 480), "식비 · 교통 · 생활용품 · 아이 · 경조·비상 · 여유", font=f(32, "Medium"), fill=(206, 218, 232))
    d.line([(80, 560), (W - 80, 560)], fill=(48, 68, 94), width=3)
    d.text((80, 600), "이번 주 쓸 수 있는 돈 = 봉투에 남은 현금", font=f(36, "Bold"), fill=AMBER)
    d.text((80, 668), "카드·간편결제는 잔고가 보이지 않습니다. 현금은 눈에 보입니다.", font=f(28, "Regular"), fill=GREY)
    d.text((80, 726), "연말 모임·선물은 따로 한 봉투", font=f(30, "SemiBold"), fill=MINT_L)
    im.save(os.path.join(OUT, "cashbinder_hero.jpg"), "JPEG", quality=92, optimize=True)


# ------------------------------------------------------ B2 표 (봉투 배분 예시)
def card_b2():
    W, H = 1280, 1070
    im = Image.new("RGB", (W, H), (247, 249, 252))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 8], fill=AMBER)
    d.text((72, 56), "봉투 배분 예시", font=f(50, "Bold"), fill=INK)
    d.text((72, 126), "월 실수령 250만 원 · 고정지출 120만 원 · 변동지출 90만 원 가정", font=f(26, "Medium"), fill=GREY)

    rows = [
        ("식비(장보기+외식)", "38만 원", "주 8만 8천 원"),
        ("교통·주유", "12만 원", "주 2만 8천 원"),
        ("생활용품·공과", "10만 원", "월 1회 정리"),
        ("아이(학용품·간식)", "15만 원", "주 3만 5천 원"),
        ("경조·비상", "8만 원", "쓸 때만 꺼냄"),
        ("여유(내 것)", "7만 원", "남기면 이월"),
    ]
    top, rh = 200, 92
    d.rectangle([72, top, W - 72, top + 64], fill=(245, 238, 224))
    heads = ["봉투", "한 달", "나누는 방법"]
    xs = [104, 640, 880]
    for x, t in zip(xs, heads):
        d.text((x, top + 18), t, font=f(28, "Bold"), fill=(60, 50, 30))
    for i, r in enumerate(rows):
        y = top + 64 + i * rh
        if i % 2 == 1:
            d.rectangle([72, y, W - 72, y + rh], fill=WHITE)
        d.text((xs[0], y + 24), r[0], font=f(30, "SemiBold"), fill=INK)
        d.text((xs[1], y + 24), r[1], font=f(30, "Bold"), fill=AMBER)
        d.text((xs[2], y + 24), r[2], font=f(28, "Regular"), fill=(60, 78, 98))
    y = top + 64 + len(rows) * rh + 26
    d.text((104, y), "합계 90만 원 = 변동지출. 고정지출은 자동이체로 먼저 빼 둡니다.", font=f(30, "Bold"), fill=INK)
    d.text((104, y + 52), "한 달을 4.3주로 나누면 주 단위 봉투가 됩니다(예: 38만 ÷ 4.3 = 약 8.8만).", font=f(26, "Regular"), fill=GREY)
    d.text((104, y + 100), "※ 위 숫자는 계산 방법을 보여 주기 위한 예시입니다.", font=f(24, "Regular"), fill=GREY)
    d.text((104, y + 154), "봉투 뒤에 날짜·쓴 곳·남은 돈 세 칸만 적으면 됩니다.", font=f(32, "Bold"), fill=MINT)
    im.save(os.path.join(OUT, "cashbinder_table.jpg"), "JPEG", quality=92, optimize=True)


for fn in (card_a1, card_a2, card_b1, card_b2):
    fn()
    print("ok", fn.__name__)
