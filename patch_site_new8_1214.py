#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""홈페이지(index.html)에 2026-12-14 차별화 신상 8종(No.78~85) 반영.
- 그리드 맨 앞에 8장 추가 · 배지 `🆕 12/14 신상` (특가 아님, 정가 판매)
- 칩 `🆕 12/14 신상 8` + 필터(new14) · 전체 77→85
- 무료배송 72→80종 · JSON-LD ItemList 77→85
"""
import json
import os
import re

BASE = "/workspace/work/naegahalkke-market"
P = f"{BASE}/index.html"
WD = "/workspace/work/naegahalkke_market/new_items_1214"
pack = {p["rank"]: p for p in json.load(open(f"{WD}/registration_ready_1214.json"))["products"]}
reg = {r["rank"]: r for r in json.load(open(f"{WD}/registered.json"))}
cache = json.load(open(f"{WD}/upload_cache.json"))

# 상품별 홈페이지 카테고리 칩과 단위 표기
CAT = {1: ("수납·정리", "2개 세트"), 2: ("주방·생활", "3개 세트"), 3: ("욕실·정리", "1개"),
       4: ("문구·다이어리", "2권 세트"), 5: ("데스크·소품", "1개"), 6: ("욕실·정리", "2개 세트"),
       7: ("욕실·정리", "3개 세트"), 8: ("데스크·소품", "1개")}

html = open(P, encoding="utf-8").read()
assert 'data-new14' not in html, "이미 반영된 파일"


# ── 1) 카드 8장 ──────────────────────────────────────────
def card(rank):
    p = pack[rank]
    v = reg[rank]["verify"]
    cat, unit = CAT[rank]
    img = cache[f"rep/{p['slug']}.jpg"][0]
    name = p["name"].replace('"', "&quot;")
    return f'''        <article class="prod is-new14" data-cat="{cat}" data-hot="0" data-winter="0" data-new14="1">
          <div class="thumb"><span class="pno">No.{77 + rank}</span>
            <img src="{img}?type=f750_750" alt="{name}" loading="lazy"><span class="rank hot">🆕 12/14 신상</span><span class="new">NEW</span>
          </div>
          <div class="prod-body">
            <span class="brandline">내가할게 마켓 <i>{cat}</i></span>
            <h3>{name}</h3>
            <div class="price"><span class="now">{p['price']:,}원</span><span class="unit">{unit}</span></div>
            <p class="ship">무료배송 · 반품 6,000원</p>
            <div class="prod-actions">
              <a class="btn-buy" href="https://smartstore.naver.com/petttman/products/{v['channelProductNo']}" target="_blank" rel="noopener nofollow">스토어에서 구매하기</a>
            </div>
          </div>
        </article>
'''


grid_tag = '<div class="grid" id="storeGrid">'
assert html.count(grid_tag) == 1
html = html.replace(grid_tag, grid_tag + "\n" + "".join(card(r) for r in range(1, 9)), 1)

# ── 2) 칩 ───────────────────────────────────────────────
old_chip = '        <button type="button" data-cat="new13" aria-pressed="false">🆕 12/13 신상 <span class="n">6</span></button>\n'
assert old_chip in html
html = html.replace(
    old_chip,
    '        <button type="button" data-cat="new14" aria-pressed="false">🆕 12/14 신상 <span class="n">8</span></button>\n' + old_chip,
    1,
)

chip_reps = [
    ('data-cat="all" aria-pressed="true">전체 77<', 'data-cat="all" aria-pressed="true">전체 85<'),
    ('data-cat="수납·정리" aria-pressed="false">수납·정리 <span class="n">9</span>',
     'data-cat="수납·정리" aria-pressed="false">수납·정리 <span class="n">10</span>'),
    ('data-cat="주방·생활" aria-pressed="false">주방·생활 <span class="n">10</span>',
     'data-cat="주방·생활" aria-pressed="false">주방·생활 <span class="n">11</span>'),
    ('data-cat="욕실·정리" aria-pressed="false">욕실·정리 <span class="n">3</span>',
     'data-cat="욕실·정리" aria-pressed="false">욕실·정리 <span class="n">6</span>'),
    ('data-cat="데스크·소품" aria-pressed="false">데스크·소품 <span class="n">7</span>',
     'data-cat="데스크·소품" aria-pressed="false">데스크·소품 <span class="n">9</span>'),
    ('data-cat="문구·다이어리" aria-pressed="false">문구·다이어리 <span class="n">1</span>',
     'data-cat="문구·다이어리" aria-pressed="false">문구·다이어리 <span class="n">2</span>'),
]
for a, b in chip_reps:
    assert a in html, a
    html = html.replace(a, b, 1)

# ── 3) 숫자·문구 ────────────────────────────────────────
body_reps = [
    ('<meta property="og:image:alt" content="내가할게 마켓 — 온잇픽이 고른 생활 핫템 77종">',
     '<meta property="og:image:alt" content="내가할게 마켓 — 온잇픽이 고른 생활 핫템 85종">'),
    ('<meta property="twitter:title" content="내가할게 마켓 — 온잇픽이 고른 생활 핫템 77종">',
     '<meta property="twitter:title" content="내가할게 마켓 — 온잇픽이 고른 생활 핫템 85종">'),
    ('content="72종 무료배송 · 1,500원부터 · 반품 6,000원 · 교환 10,000원"',
     'content="80종 무료배송 · 1,500원부터 · 반품 6,000원 · 교환 10,000원"'),
    ('생활 핫템 77종을 모아 스마트스토어로 연결하는 셀렉트숍입니다.', '생활 핫템 85종을 모아 스마트스토어로 연결하는 셀렉트숍입니다.'),
    ('"name": "내가할게 마켓 | 온잇픽이 고른 생활 핫템 77종 · 무료배송"', '"name": "내가할게 마켓 | 온잇픽이 고른 생활 핫템 85종 · 무료배송"'),
    ('고른 생활 핫템 77종. 핫팩·겨울양말·수납·주방템 1,500원부터, 72종 무료배송.',
     '고른 생활 핫템 85종. 핫팩·겨울양말·수납·주방템 1,500원부터, 80종 무료배송.'),
    ('"name": "내가할게 마켓 판매 상품 77종",\n   "numberOfItems": 77,', '"name": "내가할게 마켓 판매 상품 85종",\n   "numberOfItems": 85,'),
    ('"text": "77종 중 72종은 무료배송입니다.', '"text": "85종 중 80종은 무료배송입니다.'),
    ('<a href="#store">내 스토어 77종</a>', '<a href="#store">내 스토어 85종</a>'),
    ('생활 핫템 <b>77종</b>을 모아 스마트스토어로 연결하는 셀렉트숍입니다.', '생활 핫템 <b>85종</b>을 모아 스마트스토어로 연결하는 셀렉트숍입니다.'),
    ('<td>77종 — new13 6 · new12b 6 · new12 6 · new10 10', '<td>85종 — new14 8 · new13 6 · new12b 6 · new12 6 · new10 10'),
    ('<td>72종 무료배송 · 낱개 양말 5종만 3,000원 (제주 +3,000원 / 도서산간 +5,000원)</td>',
     '<td>80종 무료배송 · 낱개 양말 5종만 3,000원 (제주 +3,000원 / 도서산간 +5,000원)</td>'),
    ('<h2>내 스마트스토어 77종</h2>', '<h2>내 스마트스토어 85종</h2>'),
    ('<p class="filter-note" aria-live="polite"><b>77종</b> 전체 표시 중</p>',
     '<p class="filter-note" aria-live="polite"><b>85종</b> 전체 표시 중</p>'),
    ('<b>위 「내 스토어」 77종은 스마트스토어에서 바로 결제할 수 있습니다.</b>',
     '<b>위 「내 스토어」 85종은 스마트스토어에서 바로 결제할 수 있습니다.</b>'),
    ('<summary>배송비는 얼마인가요?</summary><p>77종 중 72종은 무료배송입니다.',
     '<summary>배송비는 얼마인가요?</summary><p>85종 중 80종은 무료배송입니다.'),
    # 스토어 섹션 리드 — 맨 앞 8종을 12/14 신상으로
    ('<p>맨 앞 6종은 <b>12월 13일 새로 등록한 겨울·연말 핫템</b>',
     '<p>맨 앞 8종은 <b>12월 14일 새로 등록한 차별화 신상</b>(72L 접이식 분리수거함·4in1 만능 채칼·접이식 족욕통·무지출 챌린지 다이어리·원목 독서대·무타공 변기 선반·무타공 코너 선반·크리스마스 리스 15,900~24,900원, 정가 판매)이고, 이어서 12월 13일 새로 등록한 겨울·연말 핫템'),
]

for a, b in body_reps:
    if a not in html:
        print("SKIP(없음):", a[:80])
        continue
    html = html.replace(a, b, 1)

# 상품 설명 문장 안의 '77종' 전체 정리 (남은 것)
html = html.replace("생활 핫템 77종", "생활 핫템 85종")

# ── 4) 필터 JS ─────────────────────────────────────────
old_js = """            : cat === 'new13' ? c.dataset.new13 === '1'"""
assert old_js in html
html = html.replace(old_js, """            : cat === 'new14' ? c.dataset.new14 === '1'
            : cat === 'new13' ? c.dataset.new13 === '1'""", 1)

old_note = """          : cat === 'new13' ? '🆕 12/13 신상 <b>' + shown + '종</b>'"""
assert old_note in html
html = html.replace(old_note, """          : cat === 'new14' ? '🆕 12/14 신상 <b>' + shown + '종</b>'
          : cat === 'new13' ? '🆕 12/13 신상 <b>' + shown + '종</b>'""", 1)

html = re.sub(
    r"/\* 카테고리 필터 — [^*]*\*/",
    "/* 카테고리 필터 — 85종(12/14 신상 8 · 12/13 신상 6 · 12/12 2차 신상 6 · 12/12 신상 6 · 12/10 신상 10 · 낱개 양말 5 · 겨울 핫템 18 · 양말 세트 5 · 핫한 오늘템 16) */",
    html,
    count=1,
)

# ── 5) JSON-LD ItemList 78~85 ──────────────────────────
def jsonld_item(rank):
    p = pack[rank]
    v = reg[rank]["verify"]
    img = cache[f"rep/{p['slug']}.jpg"][0]
    name = p["name"].replace('"', '\\"')
    return ('    {\n'
            '     "@type": "ListItem",\n'
            f'     "position": {77 + rank},\n'
            '     "item": {\n'
            '      "@type": "Product",\n'
            f'      "name": "{name}",\n'
            f'      "image": "{img}?type=f750_750",\n'
            f'      "url": "https://smartstore.naver.com/petttman/products/{v["channelProductNo"]}",\n'
            '      "offers": {\n'
            '       "@type": "Offer",\n'
            f'       "price": {p["price"]},\n'
            '       "priceCurrency": "KRW",\n'
            '       "availability": "https://schema.org/InStock"\n'
            '      }\n'
            '     }\n'
            '    }')


marker = '"itemListOrder": "https://schema.org/ItemListOrderDescending",'
i = html.find(marker)
assert i > 0, "ItemList 없음"
j = html.find("\n   ]\n", i)
assert j > 0, "ItemList 끝 없음"
block = ",\n".join(jsonld_item(r) for r in range(1, 9))
html = html[:j] + ",\n" + block + html[j:]

open(P, "w", encoding="utf-8").write(html)
print("patched index.html", len(html))
