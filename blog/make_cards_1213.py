# -*- coding: utf-8 -*-
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""2026-12-13 블로그 인포그래픽 4장 (0원, PIL)"""
import os
from PIL import Image, ImageDraw, ImageFont

F = "/workspace/.fonts"
OUT = "assets/blog"
os.makedirs(OUT, exist_ok=True)

INK = (15, 27, 45)
INK2 = (20, 36, 58)
WHITE = (255, 255, 255)
MINT = (23, 184, 144)
MINT_L = (94, 234, 197)
AMBER = (245, 179, 46)
CREAM = (247, 249, 252)
LINE = (225, 232, 240)
GREY = (120, 136, 156)
DARKTXT = (28, 41, 59)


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


# ---------------------------------------------------------------- A1 hero
def card_a1():
    W, H = 1280, 790
    im = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(im)
    # subtle diagonal accent
    for i in range(0, W + H, 46):
        d.line([(i, 0), (i - H, H)], fill=(22, 38, 60), width=2)
    d.rectangle([0, 0, W, 8], fill=MINT)
    d.text((80, 74), "생활혜택 노트  ·  2026.12", font=f(26, "SemiBold"), fill=MINT_L)
    d.text((80, 132), "내 이름으로 잠든 돈", font=f(58, "Bold"), fill=WHITE)
    d.text((80, 218), "15조 5,300억", font=f(126, "Black"), fill=MINT_L)
    d.text((84, 372), "12월에 확인할 네 곳", font=f(38, "Medium"), fill=(206, 218, 232))

    items = [
        ("① 숨은 보험금", "10조 3,000억"),
        ("② 휴면예금", "3조 438억"),
        ("③ 국세환급금", "889억"),
        ("④ 카드포인트", "2조 1,000억"),
    ]
    x0, y0, bw, gap = 80, 460, 268, 24
    for i, (name, amt) in enumerate(items):
        x = x0 + i * (bw + gap)
        d.rounded_rectangle([x, y0, x + bw, y0 + 168], radius=18, fill=(26, 44, 70), outline=(46, 68, 96), width=2)
        d.text((x + 22, y0 + 26), name, font=f(26, "SemiBold"), fill=MINT_L)
        d.text((x + 22, y0 + 76), amt, font=f(34, "Black"), fill=WHITE)
    d.text((80, y0 + 206), "조회 · 청구 · 계좌입금 모두 수수료 0원   |   본인인증만 있으면 됩니다",
           font=f(28, "Medium"), fill=(170, 188, 206))
    im.save(f"{OUT}/hidden_money_hero.jpg", quality=92)


# ---------------------------------------------------------------- A2 table
def card_a2():
    W, H = 1280, 900
    im = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 10], fill=MINT)
    d.text((70, 62), "어디서 찾나 — 4곳 조회 지도", font=f(44, "Bold"), fill=DARKTXT)
    d.text((70, 126), "왼쪽부터 순서대로 보면 됩니다. 사라지는 곳이 먼저입니다.", font=f(25, "Regular"), fill=GREY)

    cols = [70, 330, 700, 1000]
    head_y = 196
    d.rounded_rectangle([70, head_y, W - 70, head_y + 58], radius=10, fill=(228, 240, 236))
    heads = ["구분", "규모", "조회 창구", "시효가 지나면"]
    for x, h in zip(cols, heads):
        d.text((x + 16, head_y + 14), h, font=f(25, "Bold"), fill=(18, 92, 74))

    rows = [
        ("숨은 보험금", "10조 3,000억", "내보험찾아줌", "이자 0% (3년 뒤)"),
        ("휴면예금", "3조 438억", "휴면예금 찾아줌", "보관 · 언제든 청구"),
        ("국세환급금", "889억", "홈택스", "5년 뒤 국고 귀속"),
        ("카드포인트", "2조 1,000억", "카드포인트 통합조회", "소멸 · 사라짐"),
    ]
    y = head_y + 58
    for i, r in enumerate(rows):
        h = 118
        d.rectangle([70, y, W - 70, y + h], fill=WHITE if i % 2 == 0 else (250, 252, 254))
        d.line([(70, y + h), (W - 70, y + h)], fill=LINE, width=2)
        d.ellipse([cols[0] + 16, y + 40, cols[0] + 58, y + 82], fill=MINT if i < 2 else AMBER)
        d.text((cols[0] + 18, y + 44), str(i + 1), font=f(24, "Black"), fill=WHITE)
        d.text((cols[0] + 72, y + 40), r[0], font=f(30, "Bold"), fill=DARKTXT)
        d.text((cols[1] + 16, y + 42), r[1], font=f(30, "Black"), fill=(18, 92, 74))
        d.text((cols[2] + 16, y + 44), r[2], font=f(26, "SemiBold"), fill=DARKTXT)
        d.text((cols[3] + 16, y + 44), r[3], font=f(25, "Medium"), fill=GREY)
        y += h

    d.rounded_rectangle([70, y + 40, W - 70, y + 40 + 92], radius=14, fill=(255, 248, 230), outline=(240, 214, 150))
    d.text((94, y + 62), "먼저 볼 곳  →  국세환급금 · 카드포인트     나중에 봐도 되는 곳  →  휴면예금 · 숨은 보험금",
           font=f(26, "Bold"), fill=(122, 88, 18))
    im.save(f"{OUT}/hidden_money_gate.jpg", quality=92)


# ---------------------------------------------------------------- B1 hero
def card_b1():
    W, H = 1280, 820
    im = Image.new("RGB", (W, H), (18, 20, 30))
    d = ImageDraw.Draw(im)
    for i in range(0, W + H, 44):
        d.line([(i, 0), (i - H, H)], fill=(27, 30, 42), width=2)
    d.rectangle([0, 0, W, 8], fill=AMBER)
    d.text((80, 70), "논란과 황당 사이  ·  법과 통계로 보기", font=f(26, "SemiBold"), fill=(240, 200, 120))
    d.text((80, 126), "형사미성년자 기준", font=f(54, "Bold"), fill=(228, 232, 240))

    d.text((78, 196), "14", font=f(250, "Black"), fill=WHITE)
    ax = 80 + tw(d, "14", f(250, "Black")) + 24
    d.text((ax, 236), "→", font=f(150, "Bold"), fill=(120, 130, 146))
    bx = ax + tw(d, "→", f(150, "Bold")) + 24
    d.text((bx, 196), "13", font=f(250, "Black"), fill=AMBER)
    d.text((80, 500), "1953년 형법 제정 이후 73년 만의 변경", font=f(38, "SemiBold"), fill=(200, 208, 222))
    d.text((80, 566), "13세 살인 등 흉악·반복범죄는 형사책임, 대부분은 그대로 보호처분",
           font=f(28, "Regular"), fill=(150, 162, 180))
    d.rounded_rectangle([80, 650, 1200, 650 + 96], radius=14, fill=(34, 30, 18), outline=(120, 92, 30))
    d.text((104, 672), "정부 추진안입니다 · 국회 통과 필요 · 2026.12.13 현재 시행법은 여전히 14세",
           font=f(28, "Bold"), fill=(245, 200, 110))
    im.save(f"{OUT}/culpa_age_hero.jpg", quality=92)


# ---------------------------------------------------------------- B2 stats
def card_b2():
    W, H = 1280, 920
    im = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 10], fill=AMBER)
    d.text((70, 60), "숫자로 본 촉법소년", font=f(44, "Bold"), fill=DARKTXT)
    d.text((70, 124), "정부가 근거로 든 통계와, 그 숫자가 말해주지 않는 것", font=f(25, "Regular"), fill=GREY)

    # KPI 3
    kpis = [
        ("65.6%", "2025년 보호처분 중\n13세 비중", MINT),
        ("80.8%", "처벌연령 하향\n찬성 여론(2026.8)", (52, 111, 214)),
        ("0~2건", "10~12세\n소년원 송치", (214, 96, 60)),
    ]
    x = 70
    for val, lab, col in kpis:
        d.rounded_rectangle([x, 190, x + 356, 190 + 176], radius=16, fill=WHITE, outline=LINE)
        d.text((x + 26, 210), val, font=f(64, "Black"), fill=col)
        for j, line in enumerate(lab.split("\n")):
            d.text((x + 28, 292 + j * 30), line, font=f(23, "Medium"), fill=GREY)
        x += 380

    # bar chart
    cy = 420
    d.text((70, cy - 46), "10~14세 미만 범죄혐의 검거 인원(명)", font=f(28, "Bold"), fill=DARKTXT)
    data = [("2021", 11000, "1만 1천"), ("2022", 16000, "1만 6천"), ("2023", 19000, "1만 9천"),
            ("2024", 20814, "2만 814"), ("2025", 21095, "2만 1,095")]
    base_y = cy + 330
    maxv = 22000
    bw = 130
    for i, (yr, v, lab) in enumerate(data):
        x = 110 + i * 220
        h = int(v / maxv * 300)
        d.rounded_rectangle([x, base_y - h, x + bw, base_y], radius=8, fill=MINT if yr != "2025" else AMBER)
        d.text((x + 6, base_y - h - 46), lab, font=f(25, "Bold"), fill=DARKTXT)
        d.text((x + 26, base_y + 14), yr, font=f(24, "Medium"), fill=GREY)
    d.line([(90, base_y), (W - 70, base_y)], fill=(200, 210, 222), width=3)
    d.text((70, base_y + 54), "검거가 늘었다는 사실은 확인됩니다.", font=f(24, "Bold"), fill=(70, 84, 102))
    d.text((70, base_y + 90), "처벌을 낮추면 범죄가 줄어드는지는 아직 확인되지 않았습니다.", font=f(24, "Medium"), fill=(110, 124, 142))
    d.text((980, base_y + 92), "※ 경찰청·법무부 인용 수치", font=f(19, "Regular"), fill=GREY)
    im.save(f"{OUT}/culpa_age_stats.jpg", quality=92)


card_a1(); card_a2(); card_b1(); card_b2()
print("done")
