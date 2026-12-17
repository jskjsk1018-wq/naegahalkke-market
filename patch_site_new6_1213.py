#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""홈페이지(index.html)에 2026-12-13 신상 6종(No.72~77) 반영.
- 그리드 맨 앞에 6장 추가 · 배지 `🆕 12/13 신상` · is-deal(특가)
- 칩 `🆕 12/13 신상 6` + 필터(new13) · 전체 71→77
- 무료배송 66→72 · 특가 24→30종 · JSON-LD ItemList 77
"""
import json

BASE = "/workspace/work/site_publish"
P = f"{BASE}/index.html"
WD = "/workspace/work/naegahalkke_market/new_items_1213"
pack = {p["rank"]: p for p in json.load(open(f"{WD}/registration_ready_1213.json"))["products"]}
reg = {r["rank"]: r for r in json.load(open(f"{WD}/registered.json"))}
cache = json.load(open(f"{WD}/upload_cache.json"))
deals = {r["originProductNo"]: r for r in json.load(open(f"{WD}/nomargin_1213_log.json"))["rows"]}

CAT = {1: ("주방·생활", "1개"), 2: ("데스크·소품", "2개 세트"), 3: ("겨울 보온", "1개"),
       4: ("패션잡화", "1개"), 5: ("방한·단열", "1켤레"), 6: ("차량·수납", "1개")}

html = open(P, encoding="utf-8").read()
assert 'data-new13' not in html, "이미 반영된 파일"

# ── 1) 카드 6장 ──────────────────────────────────────────
def card(rank):
    p = pack[rank]
    r = reg[rank]
    v = r["verify"]
    cat, unit = CAT[rank]
    img = cache[f"rep/{p['slug']}.jpg"][0]
    d = deals[v["originProductNo"]]
    off = round((p["price"] - d["breakeven"]) / p["price"] * 100)
    name = p["name"].replace('"', "&quot;")
    return f'''        <article class="prod is-deal is-new13" data-cat="{cat}" data-hot="0" data-winter="0" data-new13="1">
          <div class="thumb"><span class="pno">No.{71 + rank}</span>
            <img src="{img}?type=f750_750" alt="{name}" loading="lazy"><span class="rank hot">🆕 12/13 신상</span><span class="new">NEW</span><span class="rank deal">🔥 오늘의 특가</span>
          </div>
          <div class="prod-body">
            <span class="brandline">내가할게 마켓 <i>{cat}</i></span>
            <h3>{name}</h3>
            <div class="price"><span class="off">{off}%</span><span class="now">{d['breakeven']:,}원</span><span class="was">{p['price']:,}원</span><span class="unit">{unit}</span></div>
            <p class="ship">무료배송 · 반품 6,000원</p>
            <div class="prod-actions">
              <a class="btn-buy" href="https://smartstore.naver.com/petttman/products/{v['channelProductNo']}" target="_blank" rel="noopener nofollow">스토어에서 구매하기</a>
            </div>
          </div>
        </article>
'''

grid_tag = '<div class="grid" id="storeGrid">'
assert html.count(grid_tag) == 1
html = html.replace(grid_tag, grid_tag + "\n" + "".join(card(r) for r in range(1, 7)), 1)

# ── 2) 칩 ───────────────────────────────────────────────
old_chip = '        <button type="button" data-cat="new12" aria-pressed="false">🆕 12/12 신상 <span class="n">6</span></button>\n'
assert old_chip in html
html = html.replace(old_chip, '        <button type="button" data-cat="new13" aria-pressed="false">🆕 12/13 신상 <span class="n">6</span></button>\n' + old_chip, 1)

# 칩 카운트
chip_reps = [
    ('data-cat="all" aria-pressed="true">전체 71<', 'data-cat="all" aria-pressed="true">전체 77<'),
    ('data-cat="주방·생활" aria-pressed="false">주방·생활 <span class="n">9</span>',
     'data-cat="주방·생활" aria-pressed="false">주방·생활 <span class="n">10</span>'),
    ('data-cat="데스크·소품" aria-pressed="false">데스크·소품 <span class="n">6</span>',
     'data-cat="데스크·소품" aria-pressed="false">데스크·소품 <span class="n">7</span>'),
    ('data-cat="겨울 보온" aria-pressed="false">겨울 보온 <span class="n">20</span>',
     'data-cat="겨울 보온" aria-pressed="false">겨울 보온 <span class="n">21</span>'),
    ('data-cat="패션잡화" aria-pressed="false">패션잡화 <span class="n">8</span>',
     'data-cat="패션잡화" aria-pressed="false">패션잡화 <span class="n">9</span>'),
    ('data-cat="방한·단열" aria-pressed="false">방한·단열 <span class="n">6</span>',
     'data-cat="방한·단열" aria-pressed="false">방한·단열 <span class="n">7</span>'),
    ('data-cat="차량·수납" aria-pressed="false">차량·수납 <span class="n">4</span>',
     'data-cat="차량·수납" aria-pressed="false">차량·수납 <span class="n">5</span>'),
]
for a, b in chip_reps:
    assert a in html, a
    html = html.replace(a, b, 1)

# ── 3) 숫자 전역 치환 ────────────────────────────────────
for a, b in [("24종", "30종"), ("71종", "77종"), ("66종", "72종"),
             ('"numberOfItems": 71', '"numberOfItems": 77')]:
    html = html.replace(a, b)

# ── 4) 문구 ─────────────────────────────────────────────
body_reps = [
    # 히어로/밴드
    ('<span class="db-meta"><em>최대 51%</em> · <em>6,400원</em>부터 · 전 상품 무료배송</span>',
     '<span class="db-meta"><em>최대 51%</em> · <em>6,400원</em>부터 · 전 상품 무료배송</span>'),
    ('12/12 신상 12종(패딩 슬리퍼 8,600원·똑딱이 무릎담요 12,700원·기모 코듀로이 팬츠 14,600원·눈성에 스크래퍼 6,400원·결로 테이프 9,600원·밍크 수면잠옷 10,800원, 1차 6종 9,200~10,700원)까지',
     '12/13 신상 6종(보온 도시락 가방 23,300원·미니트리 9,800원·난방텐트 23,900원·경량 패딩조끼 11,000원·도시형 아이젠 9,200원·기모 핸들커버 18,800원)과 12/12 신상 12종(패딩 슬리퍼 8,600원·똑딱이 무릎담요 12,700원·기모 코듀로이 팬츠 14,600원·눈성에 스크래퍼 6,400원·결로 테이프 9,600원·밍크 수면잠옷 10,800원, 1차 6종 9,200~10,700원)까지'),
    ('12/12 겨울·생활 신상 12종(패딩 슬리퍼·무릎담요·기모 코듀로이 팬츠·눈성에 스크래퍼·결로 테이프·수면잠옷 + 1차 6종)에 겨울 핫템 7종과 대표 5종을 더해 <b>30종</b>을',
     '12/13 신상 6종(도시락 가방·미니트리·난방텐트·경량 패딩조끼·아이젠·기모 핸들커버)과 12/12 신상 12종(패딩 슬리퍼·무릎담요·기모 코듀로이 팬츠·눈성에 스크래퍼·결로 테이프·수면잠옷 + 1차 6종)에 겨울 핫템 7종과 대표 5종을 더해 <b>30종</b>을'),
    ('무료배송 19종, 낱개 양말 5종만 배송비 3,000원입니다.', '무료배송 25종, 낱개 양말 5종만 배송비 3,000원입니다.'),
    ('<b>12월 12일 겨울·생활 신상 12종을 모아</b> 모두 <b>30종</b>을',
     '<b>12월 13일 신상 6종과 12월 12일 겨울·생활 신상 12종을 모아</b> 모두 <b>30종</b>을'),
    ('<b>2차 신상 — 패딩 슬리퍼 8,600원', '<b>12/13 신상 — 보온 도시락 가방 23,300원 · 미니트리 9,800원 · 난방텐트 23,900원 · 경량 패딩조끼 11,000원 · 도시형 아이젠 9,200원 · 기모 핸들커버 18,800원</b> / <b>2차 신상 — 패딩 슬리퍼 8,600원'),
    ('내가할게 마켓의 겨울·생활 30종(12월 12일 1·2차 신상 12종 포함)을',
     '내가할게 마켓의 겨울·생활 30종(12월 13일 신상 6종, 12월 12일 1·2차 신상 12종 포함)을'),
    # 스토어 섹션 리드
    ('맨 앞 6종은 <b>12월 12일 저녁 새로 등록한 겨울·생활 꿀템</b>(패딩 털슬리퍼·똑딱이 무릎담요·기모 코듀로이 팬츠·눈성에 스크래퍼·결로방지 테이프·밍크 수면잠옷 10,900~22,900원, 12월 31일 23:59까지 특가 6,400~14,600원)이고, 이어서 12월 12일 1차 신상 6종',
     '맨 앞 6종은 <b>12월 13일 새로 등록한 겨울·연말 핫템</b>(보온 도시락 가방·LED 미니트리·원터치 난방텐트·경량 패딩조끼·도시형 아이젠·기모 핸들커버 13,900~32,900원, 12월 31일 23:59까지 특가 9,200~23,900원)이고, 이어서 12월 12일 2차 신상 6종(패딩 털슬리퍼·똑딱이 무릎담요·기모 코듀로이 팬츠·눈성에 스크래퍼·결로방지 테이프·밍크 수면잠옷, 특가 6,400~14,600원)과 12월 12일 1차 신상 6종'),
    ('판매 상품</th><td>77종 — new12b 6 · new12 6 · new10 10',
     '판매 상품</th><td>77종 — new13 6 · new12b 6 · new12 6 · new10 10'),
    ('77종(12/12 2차 신상 6', '77종(12/13 신상 6 · 12/12 2차 신상 6'),
    # FAQ
    ('77종 중 72종은 무료배송입니다', '77종 중 72종은 무료배송입니다'),
]
for a, b in body_reps:
    if a not in html:
        print("SKIP(없음):", a[:70])
        continue
    html = html.replace(a, b, 1)

# ── 5) 필터 JS ─────────────────────────────────────────
old_js = """            : cat === 'new12' ? c.dataset.new12 === '1'"""
assert old_js in html
html = html.replace(old_js, """            : cat === 'new13' ? c.dataset.new13 === '1'
            : cat === 'new12' ? c.dataset.new12 === '1'""", 1)
old_note = """          : cat === 'new12' ? '🆕 12/12 신상 <b>' + shown + '종</b>'"""
assert old_note in html
html = html.replace(old_note, """          : cat === 'new13' ? '🆕 12/13 신상 <b>' + shown + '종</b>'
          : cat === 'new12' ? '🆕 12/12 신상 <b>' + shown + '종</b>'""", 1)
if "/* 카테고리 필터" in html:
    import re as _re
    html = _re.sub(r"/\* 카테고리 필터 — [^*]*\*/",
                   "/* 카테고리 필터 — 77종(12/13 신상 6 · 12/12 2차 신상 6 · 12/12 신상 6 · 12/10 신상 10 · 낱개 양말 5 · 겨울 핫템 18 · 양말 세트 5 · 핫한 오늘템 16) */",
                   html, count=1)

# ── 6) JSON-LD ItemList 72~77 추가 ─────────────────────
def jsonld_item(rank):
    p = pack[rank]; v = reg[rank]["verify"]
    img = cache[f"rep/{p['slug']}.jpg"][0]
    d = deals[v["originProductNo"]]
    name = p["name"].replace('"', '\\"')
    return ('    {\n'
            '     "@type": "ListItem",\n'
            f'     "position": {71 + rank},\n'
            '     "item": {\n'
            '      "@type": "Product",\n'
            f'      "name": "{name}",\n'
            f'      "image": "{img}?type=f750_750",\n'
            f'      "url": "https://smartstore.naver.com/petttman/products/{v["channelProductNo"]}",\n'
            '      "offers": {\n'
            '       "@type": "Offer",\n'
            f'       "price": {d["breakeven"]},\n'
            '       "priceCurrency": "KRW",\n'
            '       "availability": "https://schema.org/InStock"\n'
            '      }\n'
            '     }\n'
            '    }')

marker = '"itemListOrder": "https://schema.org/ItemListOrderDescending",'
i = html.find(marker)
assert i > 0, "ItemList 없음"
j = html.find('\n   ]\n', i)
assert j > 0, "ItemList 끝 없음"
block = ",\n".join(jsonld_item(r) for r in range(1, 7))
html = html[:j] + ",\n" + block + html[j:]

open(P, "w", encoding="utf-8").write(html)
print("patched index.html", len(html))
