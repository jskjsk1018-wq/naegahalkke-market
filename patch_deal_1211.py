#!/usr/bin/env python3
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""홈페이지(index.html)에 대표 5종 '오늘의 특가' 표시 반영.

- 카드: 🔥 오늘의 특가 뱃지 + 할인율/특가/정가 취소선
- 목록 위 안내문 1개
- JSON-LD offers.price → 특가로 갱신
모든 치환은 개수 확인 후 실패 시 중단(부분 적용 방지).
"""
import re
import sys
from pathlib import Path

P = Path("/workspace/work/site_publish/index.html")
doc = P.read_text(encoding="utf-8")
orig = doc

# 상품 URL 끝번호, 정가, 특가, 할인율(내림), 단위표기
ITEMS = [
    ("13940101292", 29900, 20100, 32),
    ("13940103012", 19900, 12800, 35),
    ("13940102248", 21900, 11000, 49),
    ("13940104790", 21900, 10600, 51),
    ("13934379583", 12900, 9100, 29),
]

DEAL_BADGE = '<span class="rank deal">🔥 오늘의 특가</span>'


def won(n):
    return f"{n:,}원"


for no, base, deal, pct in ITEMS:
    # ---- 1) 카드 블록 찾기 ----
    m = re.search(r'<article class="prod[^"]*"[^>]*>(?:(?!<article).)*?products/%s(?:(?!<article).)*?</article>'
                  % no, doc, re.S)
    if not m:
        sys.exit(f"카드 블록 없음: {no}")
    block = m.group(0)
    if block.count(DEAL_BADGE):
        print(f"이미 적용됨 {no}")
        continue

    # 뱃지: NEW 뒤에 삽입
    if '<span class="new">NEW</span>' in block:
        newblock = block.replace('<span class="new">NEW</span>',
                                 '<span class="new">NEW</span>' + DEAL_BADGE, 1)
    elif "</div>\n          <div class=\"prod-body\">" in block:
        newblock = block.replace('</div>\n          <div class="prod-body">',
                                 DEAL_BADGE + '</div>\n          <div class="prod-body">', 1)
    else:
        sys.exit(f"뱃지 위치 못 찾음: {no}")

    # 가격
    pm = re.search(r'<div class="price">(.*?)</div>', newblock, re.S)
    if not pm:
        sys.exit(f"가격 div 없음: {no}")
    inner = pm.group(1)
    unit = re.search(r'<span class="unit">(.*?)</span>', inner)
    unit_html = f'<span class="unit">{unit.group(1)}</span>' if unit else ""
    price_html = (f'<div class="price"><span class="off">{pct}%</span>'
                  f'<span class="now">{won(deal)}</span>'
                  f'<span class="was">{won(base)}</span>{unit_html}</div>')
    if won(base) not in inner:
        sys.exit(f"정가 불일치: {no} / {inner}")
    newblock = newblock.replace(pm.group(0), price_html, 1)

    # 카드 클래스 표시
    newblock = newblock.replace('<article class="prod ', '<article class="prod is-deal ', 1)
    doc = doc.replace(block, newblock, 1)
    print(f"카드 OK {no}: {won(base)} → {won(deal)} ({pct}%)")

# ---- 2) JSON-LD offers.price ----
for no, base, deal, pct in ITEMS:
    pat = re.compile(r'("url": "https://smartstore\.naver\.com/petttman/products/%s",\s*"offers": \{\s*"@type": "Offer",\s*"price": )(\d+)' % no)
    m = pat.search(doc)
    if not m:
        sys.exit(f"JSON-LD 없음: {no}")
    if m.group(2) != str(base):
        sys.exit(f"JSON-LD 정가 불일치: {no} {m.group(2)} != {base}")
    doc = doc[:m.start(2)] + str(deal) + doc[m.end(2):]
print("JSON-LD 5건 갱신")

# ---- 3) 안내문 ----
NOTE = ('<p class="deal-note"><span class="dn-tag">🔥 오늘의 특가</span> '
        '대표 5종을 <b>12월 14일 23:59까지</b> 원가 수준(0원 마진)으로 내렸습니다. '
        '스토어 결제 화면에 할인이 붙고, 기간이 끝나면 정가로 돌아갑니다. '
        '<b>거꾸로캡 10,600원 · 바지걸이 11,000원 · 변기발판 20,100원 · 만능지렛대 12,800원 · 동파커버 9,100원</b></p>')
anchor = '<p class="filter-note" aria-live="polite"><b>59종</b> 전체 표시 중</p>'
if anchor not in doc:
    sys.exit("안내문 위치 못 찾음")
if 'class="deal-note"' not in doc:
    doc = doc.replace(anchor, anchor + "\n" + NOTE, 1)
    print("안내문 삽입")

# ---- 4) CSS ----
CSS = """  /* ── 오늘의 특가 (2026-12-11) ───────────── */
  .rank.deal{top:auto; bottom:14px; left:14px; background:#E4572E; color:#fff;
    box-shadow:0 6px 16px rgba(228,87,46,.34); font-size:11.5px}
  .prod.is-deal{border-color:#F6C9B8}
  .prod.is-deal:hover{border-color:#EB9F81}
  .deal-note{margin:0 0 26px; padding:15px 20px; border-radius:16px; background:#FFF6F1;
    border:1px solid #F6CDBB; color:#5A4034; font-size:14px; line-height:1.75; font-weight:600}
  .deal-note .dn-tag{display:inline-block; background:#E4572E; color:#fff; font-size:12px;
    font-weight:800; padding:4px 10px; border-radius:999px; margin-right:8px; vertical-align:1px}
  .deal-note b{color:#B33A16}
</style>"""
if "오늘의 특가 (2026-12-11)" not in doc:
    if "</style>" not in doc:
        sys.exit("스타일 블록 못 찾음")
    doc = doc.replace("</style>", CSS, 1)
    print("CSS 삽입")

P.write_text(doc, encoding="utf-8")
print("index.html 갱신", len(orig), "→", len(doc))
