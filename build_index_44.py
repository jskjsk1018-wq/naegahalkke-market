#!/usr/bin/env python3
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""index.html 39종 → 44종 (겨울 양말 5종 추가)
- 양말 5종: 카드 맨 앞 · 카테고리 '겨울 보온' · data-winter=1 · data-socks=1
- ❄️ 겨울 핫템 필터 8 → 13, 🧦 겨울 양말 5 전용 칩 추가
- 배너 문구도 '겨울 핫템 13종'으로 재생성한 이미지에 맞춤
"""
import json
import re
from collections import Counter

P = "/workspace/work/naegahalkke_market/index.html"
rows = json.load(open("/workspace/work/naegahalkke_market/.api/products44_20261208.json"))
by_id = {r["id"]: r for r in rows}
assert len(rows) == 44

SOCKS = [13934577583, 13934577211, 13934576593, 13934576232, 13934575330]  # 최신 등록 순
SOCKS_CAT = "겨울 보온"
for i in SOCKS:
    p = by_id[i]
    assert p["status"] == "SALE" and p["disp"] == "ON", p
    assert p["name"].find("양말") >= 0 or p["name"].find("덧신") >= 0, p["name"]

html = open(P).read()


def card_html(pid):
    p = by_id[pid]
    img = p["img"] + "?type=f750_750"
    return f'''        <article class="prod is-winter is-socks" data-cat="{SOCKS_CAT}" data-hot="0" data-winter="1" data-socks="1">
          <div class="thumb">
            <img src="{img}" alt="{p["name"]}" loading="lazy"><span class="rank socks">🧦 겨울 양말</span><span class="new">NEW</span>
          </div>
          <div class="prod-body">
            <span class="brandline">내가할게 마켓 <i>{SOCKS_CAT}</i></span>
            <h3>{p["name"]}</h3>
            <div class="price"><span class="now">{p["price"]:,}원</span></div>
            <p class="ship">무료배송 · 반품 6,000원</p>
            <div class="prod-actions">
              <a class="btn-buy" href="https://smartstore.naver.com/petttman/products/{pid}" target="_blank" rel="noopener nofollow">스토어에서 구매하기</a>
            </div>
          </div>
        </article>
'''

# ── 1) 카드 삽입(맨 앞) ──────────────────────────────
anchor = '<div class="grid" id="storeGrid">\n'
assert html.count(anchor) == 1
html = html.replace(anchor, anchor + "".join(card_html(i) for i in SOCKS), 1)

# ── 2) 카드 집계 ─────────────────────────────────────
gs = html.index('<div class="grid" id="storeGrid">')
ge = html.index('      </div>\n    </div>\n  </section>', gs)
block = html[gs:ge]
arts = re.findall(
    r'<article class="prod([^"]*)" data-cat="([^"]+)" data-hot="(\d)" data-winter="(\d)"(?: data-socks="(\d)")?>.*?products/(\d+)"',
    block, re.S)
assert len(arts) == 44, len(arts)
cats = Counter(a[1] for a in arts)
hot_n = sum(a[2] == "1" for a in arts)
winter_n = sum(a[3] == "1" for a in arts)
socks_n = sum(a[4] == "1" for a in arts)
assert hot_n == 16 and winter_n == 13 and socks_n == 5, (hot_n, winter_n, socks_n)
assert cats[SOCKS_CAT] == 13, cats
print("cats", dict(cats), "sum", sum(cats.values()), "hot", hot_n, "winter", winter_n, "socks", socks_n)

# ── 3) 카테고리 칩 재작성 ────────────────────────────
chip_cats = ["수납·정리", "주방·생활", "데스크·소품", "겨울 보온", "뷰티소품",
             "세탁·건조", "패션잡화", "방한·단열", "차량·수납", "문구·다이어리"]
chip_lines = [
    '        <button type="button" class="is-hotbtn" data-cat="hot" aria-pressed="false">🔥 핫한 오늘템 <em>16</em></button>',
    '        <button type="button" class="is-coldbtn" data-cat="winter" aria-pressed="false">❄️ 겨울 핫템 <em>13</em></button>',
    '        <button type="button" class="is-sockbtn" data-cat="socks" aria-pressed="false">🧦 겨울 양말 <em>5</em></button>',
    '        <button type="button" class="is-on" data-cat="all" aria-pressed="true">전체 44</button>',
]
for c in chip_cats:
    assert cats[c] > 0, c
    chip_lines.append(f'        <button type="button" data-cat="{c}" aria-pressed="false">{c} <span class="n">{cats[c]}</span></button>')
chip_lines.append('        <a class="store-all" href="https://smartstore.naver.com/petttman/category/2sWE16UFqsit0xbu9XStl_ALL_PRODUCT?cp=1" target="_blank" rel="noopener nofollow">스마트스토어에서 전체 보기 →</a>')
new_chips = '<div class="cats" role="group" aria-label="상품 카테고리 필터">\n' + "\n".join(chip_lines) + "\n      </div>"
cs = html.index('<div class="cats" role="group" aria-label="상품 카테고리 필터">')
ce = html.index('</div>', cs) + len('</div>')
html = html[:cs] + new_chips + html[ce:]

# ── 4) 문구 갱신 ─────────────────────────────────────
reps = [
    # meta
    ('평점·리뷰까지 확인한 생활 핫템 39종. 오늘 뜨는 신상 16종과 겨울 한파 핫템 8종을 맨 앞에 모았습니다.',
     '평점·리뷰까지 확인한 생활 핫템 44종. 오늘 뜨는 신상 16종과 겨울 핫템 13종(겨울 양말 5종 포함)을 맨 앞에 모았습니다.'),
    # nav
    ('<a href="#store">내 스토어 39종</a>', '<a href="#store">내 스토어 44종</a>'),
    # hero CTA
    ('<a class="btn btn-cold" href="#winter">❄️ 겨울 한파 핫템 8종 →</a>',
     '<a class="btn btn-cold" href="#winter">❄️ 겨울 핫템 13종 →</a>'),
    # notice
    ('<b>『내가할게 마켓』 스마트스토어 39종 오픈!</b> — 오늘 뜨는 <em>신상 16종</em>과 <em>❄️ 겨울 한파 핫템 8종</em>부터 바로 결제할 수 있습니다.',
     '<b>『내가할게 마켓』 스마트스토어 44종 오픈!</b> — 오늘 뜨는 <em>신상 16종</em>과 <em>❄️ 겨울 핫템 13종(양말 5종 포함)</em>부터 바로 결제할 수 있습니다.'),
    # hot 섹션 안내문
    ('겨울 한파 8종은 아래 ❄️ 배너에서 따로 모아 볼 수 있습니다.',
     '겨울 핫템 13종(양말 5종 포함)은 아래 ❄️ 배너에서 따로 모아 볼 수 있습니다.'),
    # 겨울 섹션 헤드
    ('<h2>❄️ 겨울 한파 핫템 — 한파 대비 8종</h2>',
     '<h2>❄️ 겨울 핫템 — 한파 대비 8종 + 겨울 양말 5종 = 13종</h2>'),
    ('<p>오늘 새로 올린 겨울 8종만 모았습니다. 핫팩·문풍지·뽁뽁이·수도 동파 커버까지, 9,900~19,900원대 전부 무료배송입니다.</p>',
     '<p>핫팩·문풍지·뽁뽁이·수도 동파 커버 8종에, 오늘 새로 올린 겨울 양말 5종까지 13종을 모았습니다. 9,900~28,900원대 전부 무료배송입니다.</p>'),
    # 겨울 배너 alt
    ('alt="겨울 한파 핫템 — 한파 대비 8종 · 핫팩·문풍지·뽁뽁이·방한용품 · 무료배송 · 오늘 출고 · 9,900원부터"',
     'alt="겨울 핫템 — 13종 · 핫팩·문풍지·뽁뽁이·방한용품·겨울양말 · 무료배송 · 오늘 출고 · 9,900원부터"'),
    # 겨울 링크
    ('''        <a class="js-winter-jump" href="#storeGrid">겨울 핫템 8종 바로 보기 →</a>
        <span>9,900원부터 · 전 상품 무료배송 · 반품 6,000원 · 교환 10,000원</span>''',
     '''        <div class="winter-cta">
          <a class="js-winter-jump" href="#storeGrid">겨울 핫템 13종 바로 보기 →</a>
          <a class="js-sock-jump sock-link" href="#storeGrid">🧦 겨울 양말 5종만 보기 →</a>
        </div>
        <span>9,900원부터 · 전 상품 무료배송 · 반품 6,000원 · 교환 10,000원</span>'''),
    # 스토어 섹션
    ('<h2>내 스마트스토어 39종</h2>', '<h2>내 스마트스토어 44종</h2>'),
    ('<p>오늘 등록한 겨울 한파 핫템 8종과 신상 16종을 맨 앞에 놓았습니다. 상품명·판매가는 스토어와 같고, 39종 모두 무료배송(제주 +3,000원 / 도서산간 +5,000원)입니다.</p>',
     '<p>오늘 등록한 겨울 양말 5종과 겨울 핫템 8종, 신상 16종을 맨 앞에 놓았습니다. 상품명·판매가는 스토어와 같고, 44종 모두 무료배송(제주 +3,000원 / 도서산간 +5,000원)입니다.</p>'),
    ('<p class="filter-note" aria-live="polite"><b>39종</b> 전체 표시 중</p>',
     '<p class="filter-note" aria-live="polite"><b>44종</b> 전체 표시 중</p>'),
]
for a, b in reps:
    assert a in html, "missing: " + a[:80]
    html = html.replace(a, b, 1)

# ── 5) CSS 추가 ──────────────────────────────────────
css_anchor = "  /* ── 반응형 ─────────────────────────── */"
css_add = """  /* ── 겨울 양말 ───────────────────────── */
  .cats button.is-sockbtn{
    background:#EAF4FD; border-color:#A9CEEA; color:#155C93;
    box-shadow:0 6px 16px rgba(32,122,194,.12);
  }
  .cats button.is-sockbtn em{font-style:normal; font-size:10px; font-weight:800; letter-spacing:.06em; color:#5E9AC9}
  .cats button.is-sockbtn:hover{background:#DCEDFA; border-color:#8FBFE2; transform:translateY(-2px)}
  .cats button.is-sockbtn.is-on{background:#207AC2; border-color:#207AC2; color:#fff}
  .cats button.is-sockbtn.is-on em{color:#D6ECFB}
  .prod.is-socks .rank.socks{background:#207AC2; color:#fff; box-shadow:0 4px 12px rgba(32,122,194,.26)}
  .winter-cta{display:flex; flex-wrap:wrap; gap:10px}
  .winter-links a.sock-link{
    background:#fff; color:#155C93; border:1.5px solid #A9CEEA; box-shadow:none;
  }
  .winter-links a.sock-link:hover{background:#EAF4FD; color:#155C93}

"""
assert css_anchor in html
html = html.replace(css_anchor, css_add + css_anchor, 1)

# ── 6) 필터 JS 교체 ──────────────────────────────────
js_start = html.index("<script>\n  /* 카테고리 필터")
js_end = html.index("</script>", js_start) + len("</script>")
new_js = """<script>
  /* 카테고리 필터 — 44종(겨울 핫템 13 · 겨울 양말 5 · 핫한 오늘템 16) */
  (function () {
    var chips = document.querySelectorAll('.cats [data-cat]');
    var cards = document.querySelectorAll('#storeGrid .prod');
    var note  = document.querySelector('.filter-note');
    var total = cards.length;

    function apply(cat) {
      var shown = 0;
      cards.forEach(function (c) {
        var ok = cat === 'all'
          || (cat === 'hot' ? c.dataset.hot === '1'
            : cat === 'winter' ? c.dataset.winter === '1'
            : cat === 'socks' ? c.dataset.socks === '1'
            : c.dataset.cat === cat);
        c.hidden = !ok;
        if (ok) shown++;
      });
      chips.forEach(function (b) {
        var on = b.dataset.cat === cat;
        b.classList.toggle('is-on', on);
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
      if (note) {
        var lead = cat === 'winter' ? '❄️ 겨울 핫템 <b>' + shown + '종</b>'
          : cat === 'socks' ? '🧦 겨울 양말 <b>' + shown + '종</b>'
          : cat === 'hot' ? '🔥 핫한 오늘템 <b>' + shown + '종</b>'
          : cat === 'all' ? '<b>' + shown + '종</b> 전체'
          : '<b>' + shown + '종</b>';
        note.innerHTML = cat === 'all'
          ? '<b>' + shown + '종</b> 전체 표시 중'
          : lead + ' 표시 중 · 전체 ' + total + '종';
      }
    }

    chips.forEach(function (b) {
      b.addEventListener('click', function (e) {
        e.preventDefault();
        apply(b.dataset.cat);
      });
    });

    document.querySelectorAll('.js-hot-jump').forEach(function (a) {
      a.addEventListener('click', function () { apply('hot'); });
    });
    document.querySelectorAll('.js-winter-jump').forEach(function (a) {
      a.addEventListener('click', function () { apply('winter'); });
    });
    document.querySelectorAll('.js-sock-jump').forEach(function (a) {
      a.addEventListener('click', function () { apply('socks'); });
    });

    function fromHash() {
      if (location.hash === '#winter') apply('winter');
      else if (location.hash === '#socks') apply('socks');
    }
    apply('all');
    window.addEventListener('hashchange', fromHash);
    fromHash();
  })();
</script>"""
html = html[:js_start] + new_js + html[js_end:]

open(P, "w").write(html)
print("written", len(html))
