#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""홈페이지(index.html)에 2026-12-12 2차 신상 6종(No.66~71) 반영.
- 그리드 맨 앞에 6장 추가 · 배지 `🆕 12/12 2차` · is-deal(특가)
- 칩 `🆕 12/12 2차 6` + 필터(new12b) · 전체 65→71
- 무료배송 60→66 · 특가 18→24종 · JSON-LD ItemList 71
"""
import json
import re

BASE = "/workspace/work/site_publish"
P = f"{BASE}/index.html"
WD = "/workspace/work/naegahalkke_market/new_items_1212b"
pack = {p["rank"]: p for p in json.load(open(f"{WD}/registration_ready_6b_20261212.json"))["products"]}
reg = {r["rank"]: r for r in json.load(open(f"{WD}/registered.json"))}
cache = json.load(open(f"{WD}/upload_cache.json"))
deals = {r["originProductNo"]: r for r in json.load(open(f"{WD}/nomargin_6b_20261212_log.json"))["rows"]}

CAT = {1: ("패션잡화", "2켤레 세트"), 2: ("겨울 보온", "2장 세트"), 3: ("패션잡화", "2벌 세트"),
       4: ("차량·수납", "1개"), 5: ("방한·단열", "5롤 세트"), 6: ("겨울 보온", "상하세트")}

html = open(P, encoding="utf-8").read()
assert 'data-new12b' not in html, "이미 반영된 파일"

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
    return f'''        <article class="prod is-deal is-new12b" data-cat="{cat}" data-hot="0" data-winter="0" data-new12b="1">
          <div class="thumb"><span class="pno">No.{65 + rank}</span>
            <img src="{img}?type=f750_750" alt="{name}" loading="lazy"><span class="rank hot">🆕 12/12 2차</span><span class="new">NEW</span><span class="rank deal">🔥 오늘의 특가</span>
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
html = html.replace(old_chip, old_chip + '        <button type="button" data-cat="new12b" aria-pressed="false">🆕 12/12 2차 <span class="n">6</span></button>\n', 1)

# ── 3) 숫자·문구 ─────────────────────────────────────────
reps = [
    # 칩 카운트
    ('data-cat="all" aria-pressed="true">전체 65<', 'data-cat="all" aria-pressed="true">전체 71<'),
    ('data-cat="패션잡화" aria-pressed="false">패션잡화 <span class="n">6</span>', 'data-cat="패션잡화" aria-pressed="false">패션잡화 <span class="n">8</span>'),
    ('data-cat="겨울 보온" aria-pressed="false">겨울 보온 <span class="n">18</span>', 'data-cat="겨울 보온" aria-pressed="false">겨울 보온 <span class="n">20</span>'),
    ('data-cat="차량·수납" aria-pressed="false">차량·수납 <span class="n">3</span>', 'data-cat="차량·수납" aria-pressed="false">차량·수납 <span class="n">4</span>'),
    ('data-cat="방한·단열" aria-pressed="false">방한·단열 <span class="n">5</span>', 'data-cat="방한·단열" aria-pressed="false">방한·단열 <span class="n">6</span>'),
    ('<p class="filter-note" aria-live="polite"><b>65종</b> 전체 표시 중</p>', '<p class="filter-note" aria-live="polite"><b>71종</b> 전체 표시 중</p>'),
    # 제목·리드
    ('<h2>내 스마트스토어 65종</h2>', '<h2>내 스마트스토어 71종</h2>'),
    ('<a href="#store">내 스토어 65종</a>', '<a href="#store">내 스토어 71종</a>'),
    ('생활 핫템 <b>65종</b>을 모아', '생활 핫템 <b>71종</b>을 모아'),
    ('생활 핫템 65종, 결제는', '생활 핫템 71종, 결제는'),
    ('생활 핫템 65종 · 무료배송', '생활 핫템 71종 · 무료배송'),
    ('생활 핫템 65종. 핫팩', '생활 핫템 71종. 핫팩'),
    ('판매 상품 65종', '판매 상품 71종'),
    ('"numberOfItems": 65', '"numberOfItems": 71'),
    # 배송 안내
    ('65종 중 60종은 무료배송입니다', '71종 중 66종은 무료배송입니다'),
    ('<td>60종 무료배송 · 낱개 양말 5종만 3,000원', '<td>66종 무료배송 · 낱개 양말 5종만 3,000원'),
    ('<td>65종 — new12 6 · new10 10 · 수납·정리 9 · 주방·생활 9 · 욕실·정리 2 · 데스크·소품 6 · 겨울 보온 18 · 뷰티소품 3 · 세탁·건조 2 · 패션잡화 3 · 방한·단열 4 · 차량·수납 2 · 문구·다이어리 1</td>',
     '<td>71종 — new12b 6 · new12 6 · new10 10 · 수납·정리 9 · 주방·생활 9 · 욕실·정리 3 · 데스크·소품 6 · 겨울 보온 20 · 뷰티소품 3 · 세탁·건조 2 · 패션잡화 8 · 방한·단열 6 · 차량·수납 4 · 문구·다이어리 1</td>'),
    # JSON-LD 설명
    ('생활 핫템 65종을 모아 스마트스토어로', '생활 핫템 71종을 모아 스마트스토어로'),
    ('1,500원부터, 60종 무료배송', '1,500원부터, 66종 무료배송'),
    ('온잇픽이 고른 생활 핫템 65종"', '온잇픽이 고른 생활 핫템 71종"'),
    ('60종 무료배송 · 1,500원부터 · 반품 6,000원 · 교환 10,000원', '66종 무료배송 · 1,500원부터 · 반품 6,000원 · 교환 10,000원'),
    ('<p>맨 앞 6종은 <b>12월 12일 새로 등록한 겨울 신상</b>(레깅스·성에방지커버·변기시트·양털깔창·터치장갑·방한마스크 14,900~17,900원, 12월 31일 23:59까지 특가 9,200~10,700원)이고, 이어서 12월 10일 신상 10종(수납·주방·욕실·차량 15,900~29,900원)입니다. 이어서 1켤레 낱개 양말 5종·양말 10켤레 세트 5종·겨울 핫템 8종·12월 8일 신상 16종을 놓았습니다. 상품명·판매가는 스토어와 같고, 낱개 5종만 배송비 3,000원이며 나머지 60종은 무료배송(제주 +3,000원 / 도서산간 +5,000원)입니다.</p>',
     '<p>맨 앞 6종은 <b>12월 12일 저녁 새로 등록한 겨울·생활 꿀템</b>(패딩 털슬리퍼·똑딱이 무릎담요·기모 코듀로이 팬츠·눈성에 스크래퍼·결로방지 테이프·밍크 수면잠옷 10,900~22,900원, 12월 31일 23:59까지 특가 6,400~14,600원)이고, 이어서 12월 12일 1차 신상 6종(레깅스·성에방지커버·변기시트·양털깔창·터치장갑·방한마스크 14,900~17,900원, 특가 9,200~10,700원)과 12월 10일 신상 10종(수납·주방·욕실·차량 15,900~29,900원)이 이어집니다. 그 뒤로 1켤레 낱개 양말 5종·양말 10켤레 세트 5종·겨울 핫템 8종·12월 8일 신상 16종을 놓았습니다. 상품명·판매가는 스토어와 같고, 낱개 5종만 배송비 3,000원이며 나머지 66종은 무료배송(제주 +3,000원 / 도서산간 +5,000원)입니다.</p>'),
    # 스토어 카운트 문구
    ('스토어 65종 중 <em>60종 무료배송</em>', '스토어 71종 중 <em>66종 무료배송</em>'),
    ('65종(12/12 신상 6 · 12/10 신상 10', '71종(12/12 2차 신상 6 · 12/12 신상 6 · 12/10 신상 10'),
    ('<span><b>위 「내 스토어」 65종은', '<span><b>위 「내 스토어」 71종은'),
]
for a, b in reps:
    if a not in html:
        raise SystemExit(f"없음: {a[:60]}")
    html = html.replace(a, b)


# ── 4) 필터 JS ─────────────────────────────────────────
old_js = """            : cat === 'new12' ? c.dataset.new12 === '1'
: cat === 'new10' ? c.dataset.new10 === '1'"""
assert old_js in html
html = html.replace(old_js, """            : cat === 'new12' ? c.dataset.new12 === '1'
            : cat === 'new12b' ? c.dataset.new12b === '1'
            : cat === 'new10' ? c.dataset.new10 === '1'""", 1)
old_note = """          : cat === 'new12' ? '🆕 12/12 신상 <b>' + shown + '종</b>'"""
assert old_note in html
html = html.replace(old_note, old_note + """
          : cat === 'new12b' ? '🆕 12/12 2차 신상 <b>' + shown + '종</b>'""", 1)


# ── 3-2) 특가 문구·배너 숫자(18종 → 24종, 9,200원 → 6,400원) ─────
more = [
    ('<title>내가할게 마켓 | 12/31까지 겨울 신상 18종 노마진 특가 · 최대 51%</title>',
     '<title>내가할게 마켓 | 12/31까지 겨울·생활 신상 24종 노마진 특가 · 최대 51%</title>'),
    ('12월 31일 23:59까지 겨울 신상 18종을 원가 수준(0원 마진)으로 — 최대 51%, 9,200원부터. 기모 레깅스 9,400원·자석 성에커버 10,000원·전 상품 무료배송.',
     '12월 31일 23:59까지 겨울·생활 신상 24종을 원가 수준(0원 마진)으로 — 최대 51%, 6,400원부터. 패딩 슬리퍼 8,600원·똑딱이 무릎담요 12,700원·결로 테이프 9,600원·전 상품 무료배송.'),
    ('<meta property="og:title" content="12/31까지 겨울 신상 18종 노마진 특가 · 최대 51% | 내가할게 마켓">',
     '<meta property="og:title" content="12/31까지 겨울·생활 신상 24종 노마진 특가 · 최대 51% | 내가할게 마켓">'),
    ('aria-label="12월 31일 23시 59분까지 겨울 신상 18종 노마진 특가 — 최대 51%, 9,200원부터, 전 상품 무료배송"',
     'aria-label="12월 31일 23시 59분까지 겨울·생활 신상 24종 노마진 특가 — 최대 51%, 6,400원부터, 전 상품 무료배송"'),
    ('<span class="db-title">겨울 신상 18종 <b>노마진 특가</b></span>',
     '<span class="db-title">겨울·생활 신상 24종 <b>노마진 특가</b></span>'),
    ('<span class="db-meta"><em>최대 51%</em> · <em>9,200원</em>부터 · 전 상품 무료배송</span>',
     '<span class="db-meta"><em>최대 51%</em> · <em>6,400원</em>부터 · 전 상품 무료배송</span>'),
    ('<span class="db-go">18종 특가 보기 →</span>', '<span class="db-go">24종 특가 보기 →</span>'),
    ('<p class="lead">겨울 신상 18종 <b>노마진 특가</b> · 최대 51% · 9,200원부터</p>',
     '<p class="lead">겨울·생활 신상 24종 <b>노마진 특가</b> · 최대 51% · 6,400원부터</p>'),
    ('❄️ 겨울 특가 18종 보기 →', '❄️ 겨울·생활 특가 24종 보기 →'),
    ('<h2>❄️ 12/31까지 겨울 특가 18종 — 최대 51%</h2>', '<h2>❄️ 12/31까지 겨울·생활 특가 24종 — 최대 51%</h2>'),
    ('겨울 특가 18종 바로 보기 →', '겨울·생활 특가 24종 바로 보기 →'),
    ('<h3>겨울 특가 18종 총정리</h3>', '<h3>겨울·생활 특가 24종 총정리</h3>'),
    ('내가할게 마켓의 겨울·생활 18종(12월 12일 신상 6종 포함)을', '내가할게 마켓의 겨울·생활 24종(12월 12일 1·2차 신상 12종 포함)을'),
    ('<b>❄️ 12/31(목) 23:59까지 — 겨울 신상 18종 노마진 특가</b>', '<b>❄️ 12/31(목) 23:59까지 — 겨울·생활 신상 24종 노마진 특가</b>'),
    ('12/12 신상 6종(기모 레깅스 9,400원·자석 성에커버 10,000원·극세사 변기시트 10,000원·양털깔창 9,200원·터치 방한장갑 10,700원·3D 방한마스크 9,700원)까지 <em>최대 51%</em> 내렸습니다.',
     '12/12 신상 12종(패딩 슬리퍼 8,600원·똑딱이 무릎담요 12,700원·기모 코듀로이 팬츠 14,600원·눈성에 스크래퍼 6,400원·결로 테이프 9,600원·밍크 수면잠옷 10,800원, 1차 6종 9,200~10,700원)까지 <em>최대 51%</em> 내렸습니다.'),
    ('<b>12월 12일 겨울 신상 6종을 더해</b> 모두 <b>18종</b>을', '<b>12월 12일 겨울·생활 신상 12종을 모아</b> 모두 <b>24종</b>을'),
    ('<b>신상 특가 — 융털 기모 레깅스 9,400원', '<b>2차 신상 — 패딩 슬리퍼 8,600원 · 똑딱이 무릎담요 12,700원 · 기모 코듀로이 팬츠 14,600원 · 눈성에 스크래퍼 6,400원 · 결로 테이프 9,600원 · 밍크 수면잠옷 10,800원</b> / <b>1차 신상 — 융털 기모 레깅스 9,400원'),
    ('<p>12/12 겨울 신상 6종(기모 레깅스·자석 성에커버·극세사 변기시트·양털깔창·터치 방한장갑·3D 방한마스크)에 겨울 핫템 7종과 대표 5종을 더해 <b>18종</b>을',
     '<p>12/12 겨울·생활 신상 12종(패딩 슬리퍼·무릎담요·기모 코듀로이 팬츠·눈성에 스크래퍼·결로 테이프·수면잠옷 + 1차 6종)에 겨울 핫템 7종과 대표 5종을 더해 <b>24종</b>을'),
    ('신상은 <b>9,200~10,700원</b>,', '신상은 <b>6,400~14,600원</b>,'),
    ('겨울 양말 세트·낱개 5종까지 18종 모두 할인이 붙습니다. 무료배송 13종', '겨울 양말 세트·낱개 5종까지 24종 모두 할인이 붙습니다. 무료배송 19종'),
    ('alt="12월 31일까지 겨울 신상 18종 노마진 특가 — 최대 51% · 9,200원부터 · 전 상품 무료배송 · 기모 레깅스 9,400원 · 자석 성에커버 10,000원"',
     'alt="12월 31일까지 겨울·생활 신상 24종 노마진 특가 — 최대 51% · 6,400원부터 · 전 상품 무료배송 · 패딩 슬리퍼 8,600원 · 똑딱이 무릎담요 12,700원 · 결로 테이프 9,600원"'),
]
for a, b in more:
    if a not in html:
        raise SystemExit(f"없음(2): {a[:70]}")
    html = html.replace(a, b)


# ── 5) JSON-LD ItemList 66~71 추가 ─────────────────────
def jsonld_item(rank):
    p = pack[rank]; r = reg[rank]; v = r["verify"]
    img = cache[f"rep/{p['slug']}.jpg"][0]
    d = deals[v["originProductNo"]]
    name = p["name"].replace('"', '\\"')
    return ('    {\n'
            '     "@type": "ListItem",\n'
            f'     "position": {65 + rank},\n'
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
