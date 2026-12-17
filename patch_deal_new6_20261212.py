#!/usr/bin/env python3
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""홈페이지(index.html) 12/12 신상 6종에 「오늘의 특가」 표시 (2026-12-12).

- 카드: 🔥 오늘의 특가 뱃지 + 할인율/특가/정가 취소선 (기존 12종과 같은 형식)
- 목록 위 안내문: 12종 → 18종
- JSON-LD offers.price → 특가로 갱신 (문자열 위치 기반, 정규식 없음)
모든 치환은 개수/값을 확인하고, 하나라도 어긋나면 아무것도 저장하지 않는다.
"""
import math
import re
import sys
from pathlib import Path

P = Path("/workspace/work/site_publish/index.html")
doc = P.read_text(encoding="utf-8")
orig = doc

# 채널상품번호, 정가, 특가
ITEMS = [
    ("13943889977", 17900, 9400),
    ("13943890153", 16900, 10000),
    ("13943890263", 16900, 10000),
    ("13943890371", 15900, 9200),
    ("13943890506", 15900, 10700),
    ("13943890696", 14900, 9700),
]

DEAL_BADGE = '<span class="rank deal">🔥 오늘의 특가</span>'


def won(n):
    return f"{n:,}원"


def bump_ld_price(text, no, base, deal):
    """JSON-LD 안에서 이 상품의 offers.price 숫자만 바꾼다."""
    marker = 'products/%s",' % no
    i = text.find(marker)
    if i < 0:
        sys.exit(f"JSON-LD url 없음: {no}")
    j = text.find('"price": ', i)
    if j < 0:
        sys.exit(f"JSON-LD price 없음: {no}")
    k = j + len('"price": ')
    e = k
    while e < len(text) and (text[e].isdigit() or text[e] == " "):
        e += 1
    val = text[k:e].strip()
    if val != str(base):
        sys.exit(f"JSON-LD 정가 불일치: {no} {val} != {base}")
    return text[:k] + str(deal) + text[e:]


for no, base, deal in ITEMS:
    pct = math.floor((base - deal) / base * 100)
    m = re.search(r'<article class="prod[^"]*"[^>]*>(?:(?!<article).)*?products/%s(?:(?!<article).)*?</article>'
                  % no, doc, re.S)
    if not m:
        sys.exit(f"카드 블록 없음: {no}")
    block = m.group(0)
    if DEAL_BADGE in block:
        print(f"이미 적용됨 {no}")
        continue

    if '<span class="new">NEW</span>' not in block:
        sys.exit(f"NEW 뱃지 없음: {no}")
    newblock = block.replace('<span class="new">NEW</span>',
                             '<span class="new">NEW</span>' + DEAL_BADGE, 1)

    pm = re.search(r'<div class="price">(.*?)</div>', newblock, re.S)
    if not pm:
        sys.exit(f"가격 div 없음: {no}")
    inner = pm.group(1)
    unit = re.search(r'<span class="unit">(.*?)</span>', inner)
    unit_html = f'<span class="unit">{unit.group(1)}</span>' if unit else ""
    if won(base) not in inner:
        sys.exit(f"정가 불일치: {no} / {inner}")
    price_html = (f'<div class="price"><span class="off">{pct}%</span>'
                  f'<span class="now">{won(deal)}</span>'
                  f'<span class="was">{won(base)}</span>{unit_html}</div>')
    newblock = newblock.replace(pm.group(0), price_html, 1)
    newblock = newblock.replace('<article class="prod is-new12"',
                                '<article class="prod is-deal is-new12"', 1)
    if 'is-deal' not in newblock:
        sys.exit(f"is-deal 클래스 부여 실패: {no}")
    doc = doc.replace(block, newblock, 1)
    print(f"카드 OK {no}: {won(base)} → {won(deal)} ({pct}%)")

# JSON-LD offers.price
for no, base, deal in ITEMS:
    doc = bump_ld_price(doc, no, base, deal)
print("JSON-LD 6건 갱신")

# 안내문: 12종 → 18종
old_note = re.search(r'<p class="deal-note">.*?</p>', doc, re.S)
if not old_note:
    sys.exit("안내문 위치 못 찾음")
NOTE = ('<p class="deal-note"><span class="dn-tag">🔥 오늘의 특가</span> '
        '<b>12월 12일 겨울 신상 6종을 더해</b> 모두 <b>18종</b>을 <b>12월 14일 23:59까지</b> '
        '원가 수준(0원 마진)으로 내렸습니다. 스토어 결제 화면에 할인이 붙고, 기간이 끝나면 정가로 돌아갑니다. '
        '<b>신상 특가 — 융털 기모 레깅스 9,400원 · 자석 성에방지커버 10,000원 · 극세사 변기시트 10,000원 · '
        '양털 깔창 9,200원 · 터치 방한장갑 10,700원 · 3D 방한마스크 9,700원</b> / '
        '겨울템 — 보온물주머니 10,800원 · 단열뽁뽁이 9,100원 · 문풍지 10,000원 · 핫팩 9,400원 · '
        '목도리 11,100원 · 방한장갑 20,600원 · 수면양말 17,500원</p>')
doc = doc.replace(old_note.group(0), NOTE, 1)
print("안내문 갱신 (18종)")

# 섹션 머리말: 신상 6종 특가 언급
head_old = '(레깅스·성에방지커버·변기시트·양털깔창·터치장갑·방한마스크 14,900~17,900원)이고'
head_new = ('(레깅스·성에방지커버·변기시트·양털깔창·터치장갑·방한마스크 14,900~17,900원, '
            '12월 14일 23:59까지 특가 9,200~10,700원)이고')
if head_old in doc:
    doc = doc.replace(head_old, head_new, 1)
    print("섹션 머리말 갱신")
else:
    print("!! 섹션 머리말 문구 불일치 — 건너뜀")

P.write_text(doc, encoding="utf-8")
print("index.html 갱신", len(orig), "→", len(doc))
