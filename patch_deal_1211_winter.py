#!/usr/bin/env python3
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""홈페이지(index.html)에 겨울 추가 7종 '오늘의 특가' 표시 반영 (2026-12-11 2차).

- 카드: 🔥 오늘의 특가 뱃지 + 할인율/특가/정가 취소선
- 목록 위 안내문: 12종으로 확장
- JSON-LD offers.price → 특가로 갱신
모든 치환은 개수/값 확인 후 실패 시 중단(부분 적용 방지).
"""
import math
import re
import sys
from pathlib import Path

P = Path("/workspace/work/site_publish/index.html")
doc = P.read_text(encoding="utf-8")
orig = doc

# 상품 URL 끝번호, 정가, 특가
ITEMS = [
    ("13934191452", 19900, 10800),
    ("13934377604", 15900, 9100),
    ("13934376363", 14900, 10000),
    ("13934375142", 12900, 9400),
    ("13932511542", 19900, 11100),
    ("13931980970", 29900, 20600),
    ("13934576232", 21900, 17500),
]

DEAL_BADGE = '<span class="rank deal">🔥 오늘의 특가</span>'


def won(n):
    return f"{n:,}원"


for no, base, deal in ITEMS:
    pct = math.floor((base - deal) / base * 100)
    m = re.search(r'<article class="prod[^"]*"[^>]*>(?:(?!<article).)*?products/%s(?:(?!<article).)*?</article>'
                  % no, doc, re.S)
    if not m:
        sys.exit(f"카드 블록 없음: {no}")
    block = m.group(0)
    if block.count(DEAL_BADGE):
        print(f"이미 적용됨 {no}")
        continue

    if '<span class="new">NEW</span>' in block:
        newblock = block.replace('<span class="new">NEW</span>',
                                 '<span class="new">NEW</span>' + DEAL_BADGE, 1)
    elif '</div>\n          <div class="prod-body">' in block:
        newblock = block.replace('</div>\n          <div class="prod-body">',
                                 DEAL_BADGE + '</div>\n          <div class="prod-body">', 1)
    else:
        sys.exit(f"뱃지 위치 못 찾음: {no}")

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
    newblock = newblock.replace('<article class="prod ', '<article class="prod is-deal ', 1)
    doc = doc.replace(block, newblock, 1)
    print(f"카드 OK {no}: {won(base)} → {won(deal)} ({pct}%)")

# JSON-LD offers.price
for no, base, deal in ITEMS:
    pat = re.compile(r'("url": "https://smartstore\.naver\.com/petttman/products/%s",\s*"offers": \{\s*"@type": "Offer",\s*"price": )(\d+)' % no)
    m = pat.search(doc)
    if not m:
        sys.exit(f"JSON-LD 없음: {no}")
    if m.group(2) != str(base):
        sys.exit(f"JSON-LD 정가 불일치: {no} {m.group(2)} != {base}")
    doc = doc[:m.start(2)] + str(deal) + doc[m.end(2):]
print("JSON-LD 7건 갱신")

# 안내문 갱신 (12종)
old_note = re.search(r'<p class="deal-note">.*?</p>', doc, re.S)
if not old_note:
    sys.exit("안내문 위치 못 찾음")
NOTE = ('<p class="deal-note"><span class="dn-tag">🔥 오늘의 특가</span> '
        '<b>겨울템 7종을 추가</b>해 모두 <b>12종</b>을 <b>12월 14일 23:59까지</b> 원가 수준(0원 마진)으로 내렸습니다. '
        '스토어 결제 화면에 할인이 붙고, 기간이 끝나면 정가로 돌아갑니다. '
        '<b>보온물주머니 10,800원 · 단열뽁뽁이 9,100원 · 문풍지 10,000원 · 핫팩 9,400원 · '
        '목도리 11,100원 · 방한장갑 20,600원 · 수면양말 17,500원</b></p>')
doc = doc.replace(old_note.group(0), NOTE, 1)
print("안내문 갱신")

P.write_text(doc, encoding="utf-8")
print("index.html 갱신", len(orig), "→", len(doc))
