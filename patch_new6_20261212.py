#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""홈페이지(index.html)에 2026-12-12 신상 6종 반영.

- 신상 6종 카드: 그리드 맨 앞 · is-new12 · 배지 `🆕 12/12 신상`
- 전 상품 카드에 표시 번호(No.1~65) 부여 → 쇼츠 '프로필 링크 → N번' 연결용
- 칩: 🆕 12/12 신상 6 · 카테고리 숫자·전체 65 갱신
- JSON-LD ItemList 65종 갱신
- 문구 59종 → 65종, 54종 무료배송 → 60종
"""
import json
import re

BASE = "/workspace/work/site_publish"
P = f"{BASE}/index.html"
REG = "/workspace/work/naegahalkke_market/new_items_20261212/registered.json"

done = {r["rank"]: r for r in json.load(open(REG))}
rows = {r["id"]: r for r in json.load(open("/workspace/work/naegahalkke_market/.api/products_now_20261212.json"))}
for r in done.values():
    r["img"] = rows[r["verify"]["channelProductNo"]]["img"]
CAT = {
    1: ("패션잡화", "2장 세트"),
    2: ("차량·수납", "2개 세트"),
    3: ("욕실·정리", "6장 세트"),
    4: ("패션잡화", "7켤레"),
    5: ("패션잡화", "3켤레"),
    6: ("방한·단열", "3개"),
}

html = open(P, encoding="utf-8").read()
assert 'data-new12=' not in html, "이미 반영된 파일"

# ── 1) 신상 카드 ────────────────────────────────────────────
grid_tag = '<div class="grid" id="storeGrid">'
assert html.count(grid_tag) == 1


def card(rank):
    r = done[rank]
    v = r["verify"]
    cat, unit = CAT[rank]
    name = r["name"].replace('"', "&quot;")
    return f'''        <article class="prod is-new12" data-cat="{cat}" data-hot="0" data-winter="0" data-new12="1">
          <div class="thumb">
            <img src="{r['img']}?type=f750_750" alt="{name}" loading="lazy"><span class="rank hot">🆕 12/12 신상</span><span class="new">NEW</span>
          </div>
          <div class="prod-body">
            <span class="brandline">내가할게 마켓 <i>{cat}</i></span>
            <h3>{name}</h3>
            <div class="price"><span class="now">{r['price']:,}원</span><span class="unit">{unit}</span></div>
            <p class="ship">무료배송 · 반품 6,000원</p>
            <div class="prod-actions">
              <a class="btn-buy" href="https://smartstore.naver.com/petttman/products/{v['channelProductNo']}" target="_blank" rel="noopener nofollow">스토어에서 구매하기</a>
            </div>
          </div>
        </article>
'''


cards = "".join(card(r) for r in range(1, 7))
html = html.replace(grid_tag, grid_tag + "\n" + cards.rstrip("\n"), 1)

# ── 2) 번호 배지 CSS ───────────────────────────────────────
css_anchor = ".thumb{position:relative; background:#F7F5F0}"
assert css_anchor in html
html = html.replace(
    css_anchor,
    css_anchor + "   .pno{position:absolute; bottom:12px; left:12px; background:rgba(20,33,61,.82);"
    " color:#fff; font-size:12px; font-weight:800; letter-spacing:.04em;"
    " padding:5px 11px; border-radius:999px; backdrop-filter:blur(2px)}", 1)

# ── 3) 전 상품 번호 부여 (스토어 상품만) ───────────────────
counter = {"n": 0}


def add_no(m):
    block = m.group(0)
    if "petttman/products/" not in block:
        return block
    counter["n"] += 1
    return block.replace('<div class="thumb">',
                         f'<div class="thumb"><span class="pno">No.{counter["n"]}</span>', 1)


html = re.sub(r'<article class="prod.*?</article>', add_no, html, flags=re.S)
assert counter["n"] == 65, counter["n"]

# ── 4) 칩 ──────────────────────────────────────────────────
html = html.replace(
    '        <button type="button" data-cat="new10" aria-pressed="false">🆕 12/10 신상 <span class="n">10</span></button>',
    '        <button type="button" data-cat="new12" aria-pressed="false">🆕 12/12 신상 <span class="n">6</span></button>\n'
    '        <button type="button" data-cat="new10" aria-pressed="false">🆕 12/10 신상 <span class="n">10</span></button>', 1)
html = html.replace('<button type="button" class="is-on" data-cat="all" aria-pressed="true">전체 59</button>',
                    '<button type="button" class="is-on" data-cat="all" aria-pressed="true">전체 65</button>', 1)
for cat, old, new in [("패션잡화", 3, 6), ("욕실·정리", 2, 3), ("차량·수납", 2, 3), ("방한·단열", 4, 5)]:
    old_s = f'data-cat="{cat}" aria-pressed="false">{cat} <span class="n">{old}</span>'
    new_s = f'data-cat="{cat}" aria-pressed="false">{cat} <span class="n">{new}</span>'
    assert old_s in html, cat
    html = html.replace(old_s, new_s, 1)
assert 'data-cat="new12"' in html

# ── 5) 필터 JS ─────────────────────────────────────────────
old_js = ": cat === 'new10' ? c.dataset.new10 === '1'"
assert old_js in html
html = html.replace(old_js, ": cat === 'new12' ? c.dataset.new12 === '1'\n" + old_js, 1)
old_lbl = ": cat === 'new10' ? '🆕 12/10 신상 <b>' + shown + '종</b>'"
assert old_lbl in html
html = html.replace(old_lbl, ": cat === 'new12' ? '🆕 12/12 신상 <b>' + shown + '종</b>'\n          " + old_lbl, 1)
html = html.replace(
    "/* 카테고리 필터 — 59종(12/10 신상 10 · 낱개 양말 5 · 겨울 핫템 18 · 양말 세트 5 · 핫한 오늘템 16) */",
    "/* 카테고리 필터 — 65종(12/12 신상 6 · 12/10 신상 10 · 낱개 양말 5 · 겨울 핫템 18 · 양말 세트 5 · 핫한 오늘템 16) */", 1)

# ── 6) 문구·수치 ───────────────────────────────────────────
reps = [
    ("생활 핫템 59종", "생활 핫템 65종"),
    ("생활 핫템 <b>59종</b>", "생활 핫템 <b>65종</b>"),
    ("내 스토어 59종", "내 스토어 65종"),
    ("스마트스토어 59종 오픈", "스마트스토어 65종 오픈"),
    ("내 스마트스토어 59종", "내 스마트스토어 65종"),
    ("판매 상품 59종", "판매 상품 65종"),
    ("59종 중 54종은 무료배송", "65종 중 60종은 무료배송"),
    ("54종 무료배송", "60종 무료배송"),
    ("나머지 54종은 무료배송", "나머지 60종은 무료배송"),
    ("<b>59종</b> 전체 표시 중", "<b>65종</b> 전체 표시 중"),
]
for a, b in reps:
    html = html.replace(a, b, 1)

html = html.replace(
    "<b>『내가할게 마켓』 스마트스토어 65종 오픈!</b> — 오늘 새로 올린 <em>신상 10종</em>과",
    "<b>『내가할게 마켓』 스마트스토어 65종 오픈!</b> — 오늘 새로 올린 <em>12/12 신상 6종</em>(겨울 레깅스·성에방지커버·변기시트·양털깔창·터치장갑·방한마스크)과 <em>신상 10종</em>,", 1)

html = html.replace(
    "<p>맨 앞 10종은 <b>12월 10일 새로 등록한 신상</b>(수납·주방·욕실·차량 15,900~29,900원)입니다.",
    "<p>맨 앞 6종은 <b>12월 12일 새로 등록한 겨울 신상</b>(레깅스·성에방지커버·변기시트·양털깔창·터치장갑·방한마스크 14,900~17,900원)이고, "
    "이어서 12월 10일 신상 10종(수납·주방·욕실·차량 15,900~29,900원)입니다.", 1)

html = html.replace(
    "<tr><th scope=\"row\">판매 상품</th><td>65종 — new10 10 · 수납·정리 9 · 주방·생활 9 · 욕실·정리 2 · 데스크·소품 6 · 겨울 보온 18 · 뷰티소품 3 · 세탁·건조 2 · 패션잡화 3 · 방한·단열 4 · 차량·수납 2 · 문구·다이어리 1</td></tr>",
    "<tr><th scope=\"row\">판매 상품</th><td>65종 — new12 6 · new10 10 · 수납·정리 9 · 주방·생활 9 · 욕실·정리 3 · 데스크·소품 6 · 겨울 보온 18 · 뷰티소품 3 · 세탁·건조 2 · 패션잡화 6 · 방한·단열 5 · 차량·수납 3 · 문구·다이어리 1</td></tr>", 1)

# ── 7) JSON-LD ItemList 65종 ───────────────────────────────
start = html.find('"@type": "ItemList"')
assert start > 0
arr_start = html.find('"itemListElement": [', start) + len('"itemListElement": [')
depth, i = 1, arr_start
while depth:
    if html[i] == "[":
        depth += 1
    elif html[i] == "]":
        depth -= 1
    i += 1
arr_end = i - 1  # 위치: 닫는 ]
block = html[arr_start:arr_end]
assert block.count('"position":') == 59, block.count('"position":')


def bump(m):
    return f'"position": {int(m.group(1)) + 6},'


block = re.sub(r'"position": (\d+),', bump, block)

NEW = []
for rank in range(1, 7):
    r = done[rank]
    NEW.append(f'''    {{
     "@type": "ListItem",
     "position": {rank},
     "item": {{
      "@type": "Product",
      "name": "{r['name']}",
      "image": "{r['img']}?type=f750_750",
      "url": "https://smartstore.naver.com/petttman/products/{r['verify']['channelProductNo']}",
      "offers": {{
       "@type": "Offer",
       "price": {r['price']},
       "priceCurrency": "KRW",
       "availability": "https://schema.org/InStock"
      }}
     }}
    }},''')
block = "\n" + "\n".join(NEW) + block
html = html[:arr_start] + block + html[arr_end:]
html = html.replace('"name": "내가할게 마켓 판매 상품 65종",\n   "numberOfItems": 59,',
                    '"name": "내가할게 마켓 판매 상품 65종",\n   "numberOfItems": 65,', 1)
assert '"numberOfItems": 65,' in html

open(P, "w", encoding="utf-8").write(html)
print("patched", P, "cards", counter["n"], "len", len(html))
