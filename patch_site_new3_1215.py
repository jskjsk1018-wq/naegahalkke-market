#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""2026-12-15 신상 3종 → 홈페이지 index.html 반영 (No.86~88)."""
import json
import os
import re

BASE = "/workspace/work/naegahalkke-market"
P = f"{BASE}/index.html"
WD = "/workspace/work/naegahalkke_market/new_items_1215"
pack = {p["rank"]: p for p in json.load(open(f"{WD}/registration_ready_1215.json"))["products"]}
reg = {r["rank"]: r for r in json.load(open(f"{WD}/registered.json"))}
cache = json.load(open(f"{WD}/upload_cache.json"))

CAT = {1: ("패션잡화", "1개"), 2: ("겨울 보온", "2개 세트"), 3: ("방한·단열", "10M 세트")}
N = len(pack)
FIRST_NO = 86

html = open(P, encoding="utf-8").read()
assert 'data-new15' not in html, "이미 반영된 파일"


def card(rank):
    p = pack[rank]
    v = reg[rank]["verify"]
    cat, unit = CAT[rank]
    img = cache[f"rep/{p['slug']}.jpg"][0]
    name = p["name"].replace('"', "&quot;")
    return f'''        <article class="prod is-new15" data-cat="{cat}" data-hot="0" data-winter="1" data-new15="1">
          <div class="thumb"><span class="pno">No.{FIRST_NO + rank - 1}</span>
            <img src="{img}?type=f750_750" alt="{name}" loading="lazy"><span class="rank hot">🆕 12/15 신상</span><span class="new">NEW</span>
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
html = html.replace(grid_tag, grid_tag + "\n" + "".join(card(r) for r in range(1, N + 1)), 1)

# 칩
old_chip = '        <button type="button" data-cat="new14" aria-pressed="false">🆕 12/14 신상 <span class="n">8</span></button>\n'
assert old_chip in html
html = html.replace(
    old_chip,
    f'        <button type="button" data-cat="new15" aria-pressed="false">🆕 12/15 신상 <span class="n">{N}</span></button>\n' + old_chip,
    1,
)

chip_reps = [
    ('data-cat="all" aria-pressed="true">전체 85<', 'data-cat="all" aria-pressed="true">전체 88<'),
    ('data-cat="패션잡화" aria-pressed="false">패션잡화 <span class="n">9</span>',
     'data-cat="패션잡화" aria-pressed="false">패션잡화 <span class="n">10</span>'),
    ('data-cat="겨울 보온" aria-pressed="false">겨울 보온 <span class="n">21</span>',
     'data-cat="겨울 보온" aria-pressed="false">겨울 보온 <span class="n">22</span>'),
    ('data-cat="방한·단열" aria-pressed="false">방한·단열 <span class="n">7</span>',
     'data-cat="방한·단열" aria-pressed="false">방한·단열 <span class="n">8</span>'),
]
for a, b in chip_reps:
    assert a in html, a
    html = html.replace(a, b, 1)

# 리드 문장
body_reps = [
    ('<p>맨 앞 8종은 <b>12월 14일 새로 등록한 차별화 신상</b>',
     '<p>맨 앞 3종은 <b>12월 15일 새로 등록한 겨울 신상</b>(트루퍼햇 방한모자·극세사 털방석 2개 세트·10T 배관 보온재 10M, 18,900~22,900원, 정가 판매)이고, 이어서 12월 14일 새로 등록한 차별화 신상'),
]
for a, b in body_reps:
    if a not in html:
        print("SKIP(없음):", a[:70])
        continue
    html = html.replace(a, b, 1)

html = html.replace("생활 핫템 85종", "생활 핫템 88종")

# 필터 JS
old_js = """            : cat === 'new14' ? c.dataset.new14 === '1'"""
assert old_js in html
html = html.replace(old_js, """            : cat === 'new15' ? c.dataset.new15 === '1'
            : cat === 'new14' ? c.dataset.new14 === '1'""", 1)

old_note = """          : cat === 'new14' ? '🆕 12/14 신상 <b>' + shown + '종</b>'"""
assert old_note in html
html = html.replace(old_note, """          : cat === 'new15' ? '🆕 12/15 신상 <b>' + shown + '종</b>'
          : cat === 'new14' ? '🆕 12/14 신상 <b>' + shown + '종</b>'""", 1)

html = re.sub(
    r"/\* 카테고리 필터 — [^*]*\*/",
    "/* 카테고리 필터 — 88종(12/15 신상 3 · 12/14 신상 8 · 12/13 신상 6 · 12/12 2차 신상 6 · 12/12 신상 6 · 12/10 신상 10 · 낱개 양말 5 · 겨울 핫템 18 · 양말 세트 5 · 핫한 오늘템 16) */",
    html,
    count=1,
)


# JSON-LD ItemList
def jsonld_item(rank):
    p = pack[rank]
    v = reg[rank]["verify"]
    img = cache[f"rep/{p['slug']}.jpg"][0]
    name = p["name"].replace('"', '\\"')
    return ('    {\n'
            '     "@type": "ListItem",\n'
            f'     "position": {FIRST_NO + rank - 1},\n'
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
block = ",\n".join(jsonld_item(r) for r in range(1, N + 1))
html = html[:j] + ",\n" + block + html[j:]

open(P, "w", encoding="utf-8").write(html)
print("patched index.html", len(html))
