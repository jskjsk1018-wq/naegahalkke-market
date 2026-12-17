#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""index.html 49종 → 59종 (2026-12-10 신상 10종 반영).

- 신상 10종 카드: 그리드 맨 앞 · data-new10=1 · 배지 `🆕 12/10 신상`
- 칩: 🆕 신상 10 / 욕실·정리 2 신설, 카테고리 숫자 갱신, 전체 49 → 59
- 필터 JS: new10 분기 추가
- 문구: 49종 → 59종, 매장 섹션 설명·공지·푸터 갱신
"""
import json
import re
from collections import Counter

BASE = "/workspace/work/naegahalkke-market"
P = f"{BASE}/index.html"
rows = json.load(open("/workspace/work/naegahalkke_market/.api/products_new10_20261210.json"))
assert len(rows) == 10, len(rows)

CAT = {
    13940101292: ("욕실·정리", "2개 세트"),
    13940103012: ("수납·정리", "2세트"),
    13940102248: ("수납·정리", "3개 세트"),
    13940104790: ("주방·생활", "18개"),
    13940105060: ("주방·생활", "1개"),
    13940105493: ("주방·생활", "2개 세트"),
    13940105856: ("욕실·정리", "2개 세트"),
    13940106215: ("차량·수납", "2개 세트"),
    13940106490: ("주방·생활", "1개"),
    13940106765: ("데스크·소품", "6개 세트"),
}

html = open(P, encoding="utf-8").read()
assert 'data-new10=' not in html, "이미 반영된 파일"

grid_tag = '<div class="grid" id="storeGrid">'
assert html.count(grid_tag) == 1


def card(r):
    cat, unit = CAT[r["id"]]
    img = r["img"] + "?type=f750_750"
    name = r["name"].replace('"', "&quot;")
    return f'''        <article class="prod is-new10" data-cat="{cat}" data-hot="0" data-winter="0" data-new10="1">
          <div class="thumb">
            <img src="{img}" alt="{name}" loading="lazy"><span class="rank hot">🆕 12/10 신상</span><span class="new">NEW</span>
          </div>
          <div class="prod-body">
            <span class="brandline">내가할게 마켓 <i>{cat}</i></span>
            <h3>{r["name"]}</h3>
            <div class="price"><span class="now">{r["price"]:,}원</span><span class="unit">{unit}</span></div>
            <p class="ship">무료배송 · 반품 6,000원</p>
            <div class="prod-actions">
              <a class="btn-buy" href="https://smartstore.naver.com/petttman/products/{r["id"]}" target="_blank" rel="noopener nofollow">스토어에서 구매하기</a>
            </div>
          </div>
        </article>
'''

cards = "".join(card(r) for r in rows)
html = html.replace(grid_tag, grid_tag + "\n" + cards.rstrip("\n"), 1)

# ── 칩 ──────────────────────────────────────────────────────────────
html = html.replace(
    '        <button type="button" class="is-hotbtn" data-cat="hot" aria-pressed="false">🔥 핫한 오늘템 <em>16</em></button>',
    '        <button type="button" data-cat="new10" aria-pressed="false">🆕 12/10 신상 <span class="n">10</span></button>\n'
    '        <button type="button" class="is-hotbtn" data-cat="hot" aria-pressed="false">🔥 핫한 오늘템 <em>16</em></button>', 1)
html = html.replace('<button type="button" class="is-on" data-cat="all" aria-pressed="true">전체 49</button>',
                    '<button type="button" class="is-on" data-cat="all" aria-pressed="true">전체 59</button>', 1)
html = html.replace('data-cat="수납·정리" aria-pressed="false">수납·정리 <span class="n">7</span>',
                    'data-cat="수납·정리" aria-pressed="false">수납·정리 <span class="n">9</span>', 1)
html = html.replace('data-cat="주방·생활" aria-pressed="false">주방·생활 <span class="n">5</span>',
                    'data-cat="주방·생활" aria-pressed="false">주방·생활 <span class="n">9</span>', 1)
html = html.replace('data-cat="데스크·소품" aria-pressed="false">데스크·소품 <span class="n">5</span>',
                    'data-cat="데스크·소품" aria-pressed="false">데스크·소품 <span class="n">6</span>', 1)
html = html.replace('data-cat="차량·수납" aria-pressed="false">차량·수납 <span class="n">1</span>',
                    'data-cat="차량·수납" aria-pressed="false">차량·수납 <span class="n">2</span>', 1)
# 욕실·정리 칩은 주방·생활 뒤에
html = html.replace(
    '        <button type="button" data-cat="데스크·소품" aria-pressed="false">데스크·소품 <span class="n">6</span></button>',
    '        <button type="button" data-cat="욕실·정리" aria-pressed="false">욕실·정리 <span class="n">2</span></button>\n'
    '        <button type="button" data-cat="데스크·소품" aria-pressed="false">데스크·소품 <span class="n">6</span></button>', 1)

# ── 필터 JS에 new10 분기 ─────────────────────────────────────────────
html = html.replace(": cat === 'socks' ? c.dataset.socks === '1'",
                    ": cat === 'socks' ? c.dataset.socks === '1'\n            : cat === 'new10' ? c.dataset.new10 === '1'", 1)
html = html.replace(": cat === 'hot' ? '🔥 핫한 오늘템 <b>' + shown + '종</b>'",
                    ": cat === 'new10' ? '🆕 12/10 신상 <b>' + shown + '종</b>'\n          : cat === 'hot' ? '🔥 핫한 오늘템 <b>' + shown + '종</b>'", 1)

# ── 문구 ────────────────────────────────────────────────────────────
html = html.replace("내 스토어 49종", "내 스토어 59종")
html = html.replace("스마트스토어 49종 오픈!", "스마트스토어 59종 오픈!")
html = html.replace("<h2>내 스마트스토어 49종</h2>", "<h2>내 스마트스토어 59종</h2>")
html = html.replace("위 「내 스토어」 49종은", "위 「내 스토어」 59종은")
html = html.replace("<b>49종</b> 전체 표시 중", "<b>59종</b> 전체 표시 중")
html = html.replace("/* 카테고리 필터 — 49종(낱개 양말 5 · 겨울 핫템 18 · 양말 세트 5 · 핫한 오늘템 16) */",
                    "/* 카테고리 필터 — 59종(12/10 신상 10 · 낱개 양말 5 · 겨울 핫템 18 · 양말 세트 5 · 핫한 오늘템 16) */")
html = html.replace(
    "<h2>🔥 핫한 오늘템 — 오늘 뜨는 신상 16종</h2>",
    "<h2>🔥 핫한 오늘템 — 12월 8일 신상 16종</h2>")

# 매장 섹션 설명
old_p = re.search(r"<p>맨 앞 5종은 오늘 등록한 <b>1켤레 낱개 양말</b>.*?</p>", html, re.S).group(0)
new_p = ("<p>맨 앞 10종은 <b>12월 10일 새로 등록한 신상</b>(수납·주방·욕실·차량 15,900~29,900원)입니다. "
          "이어서 1켤레 낱개 양말 5종·양말 10켤레 세트 5종·겨울 핫템 8종·12월 8일 신상 16종을 놓았습니다. "
          "상품명·판매가는 스토어와 같고, 낱개 5종만 배송비 3,000원이며 나머지 54종은 무료배송"
          "(제주 +3,000원 / 도서산간 +5,000원)입니다.</p>")
html = html.replace(old_p, new_p, 1)

# 공지 줄
html = html.replace(
    "오늘 뜨는 <em>신상 16종</em>과 <em>❄️ 겨울 핫템 18종(낱개 양말 5종 포함)</em>부터",
    "오늘 새로 올린 <em>신상 10종</em>과 <em>❄️ 겨울 핫템 18종(낱개 양말 5종 포함)</em>, <em>12월 8일 신상 16종</em>까지")

# 나머지 49종 표기(헤드/FAQ 는 seo_enhance 가 다시 만든다)
html = html.replace("생활 핫템 49종", "생활 핫템 59종")
html = html.replace("44종 무료배송", "54종 무료배송")
html = html.replace("나머지 44종은 무료배송", "나머지 54종은 무료배송")
html = html.replace("49종 중 44종은 무료배송", "59종 중 54종은 무료배송")

open(P, "w", encoding="utf-8").write(html)

# ── 검증 ────────────────────────────────────────────────────────────
h = open(P, encoding="utf-8").read()
grid = h[h.index(grid_tag):h.index("</section>", h.index(grid_tag))]
arts = re.findall(r'<article class="prod[^"]*"[^>]*>', grid)
print("카드", len(arts), "신상", sum('data-new10="1"' in a for a in arts))
print("카테고리", Counter(re.search(r'data-cat="([^"]+)"', a).group(1) for a in arts))
print("data-hot", sum('data-hot="1"' in a for a in arts),
      "winter", sum('data-winter="1"' in a for a in arts),
      "bait", sum('data-bait="1"' in a for a in arts),
      "socks", sum('data-socks="1"' in a for a in arts))
print("남은 49종:", len(re.findall(r"49종", h)), "| 44종:", len(re.findall(r"44종", h)))
