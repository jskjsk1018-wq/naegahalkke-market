#!/usr/bin/env python3
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""index.html → 39종(기존 31 + 겨울 핫템 8) 반영
- 카드 그리드 재생성(API 실측 데이터 기준)
- ❄️ 겨울 핫템 8 필터 칩 · 전용 배너 섹션 · 필터 JS 추가
"""
import json
import re

P = "/workspace/work/naegahalkke_market/index.html"
rows = json.load(open("/workspace/work/naegahalkke_market/.api/products39_20261208.json"))
by_id = {r["id"]: r for r in rows}
assert len(rows) == 39

html = open(P).read()

# ── 기존 31종 순서·분류 추출 ─────────────────────────────
grid_start = html.index('<div class="grid" id="storeGrid">')
grid_end = html.index('      </div>\n    </div>\n  </section>', grid_start)
grid_block = html[grid_start:grid_end]
existing = re.findall(
    r'<article class="prod([^"]*)" data-cat="([^"]+)" data-hot="(\d)">.*?products/(\d+)"',
    grid_block, re.S)
assert len(existing) == 31, len(existing)

order31 = [(int(i), cat, hot == "1") for cls, cat, hot, i in existing]

# ── 겨울 8종: 진열 순서·분류 ─────────────────────────────
WINTER = [
    (13934375142, "겨울 보온"),
    (13934375836, "겨울 보온"),
    (13934378256, "겨울 보온"),
    (13934378924, "패션잡화"),
    (13934376363, "방한·단열"),
    (13934376866, "방한·단열"),
    (13934377604, "방한·단열"),
    (13934379583, "방한·단열"),
]
WINTER_IDS = {i for i, _ in WINTER}
assert WINTER_IDS <= set(by_id)


def card_html(pid, cat, badge, winter=False):
    p = by_id[pid]
    cls = "prod"
    if badge == "hot":
        cls += " is-hot"
    if winter:
        cls += " is-winter"
    badge_html = ""
    if badge == "hot":
        badge_html = '<span class="rank hot">🔥 핫한 오늘템</span>'
    elif badge == "winter":
        badge_html = '<span class="rank winter">❄️ 겨울 핫템</span>'
    if badge in ("hot", "winter"):
        badge_html += '<span class="new">NEW</span>'
    img = p["img"] + "?type=f750_750"
    return f'''        <article class="{cls}" data-cat="{cat}" data-hot="{1 if badge == "hot" else 0}" data-winter="{1 if winter else 0}">
          <div class="thumb">
            <img src="{img}" alt="{p["name"]}" loading="lazy">{badge_html}
          </div>
          <div class="prod-body">
            <span class="brandline">내가할게 마켓 <i>{cat}</i></span>
            <h3>{p["name"]}</h3>
            <div class="price"><span class="now">{p["price"]:,}원</span></div>
            <p class="ship">무료배송 · 반품 6,000원</p>
            <div class="prod-actions">
              <a class="btn-buy" href="https://smartstore.naver.com/petttman/products/{pid}" target="_blank" rel="noopener nofollow">스토어에서 구매하기</a>
            </div>
          </div>
        </article>
'''

cards = []
for pid, cat in WINTER:
    cards.append(card_html(pid, cat, "winter", winter=True))
for pid, cat, hot in order31:
    cards.append(card_html(pid, cat, "hot" if hot else ""))
assert len(cards) == 39

new_grid = '<div class="grid" id="storeGrid">\n' + "".join(cards)
html = html[:grid_start] + new_grid + html[grid_end:]

# ── 카운트 집계 ────────────────────────────────────────
from collections import Counter
cats = Counter([c for _, c in WINTER] + [c for _, c, _ in order31])
print(cats, sum(cats.values()))

# ── 카테고리 칩 ────────────────────────────────────────
chip_cats = ["수납·정리", "주방·생활", "데스크·소품", "겨울 보온", "뷰티소품",
             "세탁·건조", "패션잡화", "방한·단열", "차량·수납", "문구·다이어리"]
chip_lines = [
    '        <button type="button" class="is-hotbtn" data-cat="hot" aria-pressed="false">🔥 핫한 오늘템 <em>16</em></button>',
    '        <button type="button" class="is-coldbtn" data-cat="winter" aria-pressed="false">❄️ 겨울 핫템 <em>8</em></button>',
    '        <button type="button" class="is-on" data-cat="all" aria-pressed="true">전체 39</button>',
]
for c in chip_cats:
    chip_lines.append(f'        <button type="button" data-cat="{c}" aria-pressed="false">{c} <span class="n">{cats[c]}</span></button>')
chip_lines.append('        <a class="store-all" href="https://smartstore.naver.com/petttman/category/2sWE16UFqsit0xbu9XStl_ALL_PRODUCT?cp=1" target="_blank" rel="noopener nofollow">스마트스토어에서 전체 보기 →</a>')
new_chips = '<div class="cats" role="group" aria-label="상품 카테고리 필터">\n' + "\n".join(chip_lines) + "\n      </div>"
cs = html.index('<div class="cats" role="group" aria-label="상품 카테고리 필터">')
ce = html.index('</div>', cs) + len('</div>')
html = html[:cs] + new_chips + html[ce:]

# ── 문구·카운트 갱신 ────────────────────────────────────
reps = [
    ('평점·리뷰까지 확인한 생활 핫템 31종. 오늘 뜨는 신상 16종을 맨 앞에 모았습니다.',
     '평점·리뷰까지 확인한 생활 핫템 39종. 오늘 뜨는 신상 16종과 겨울 한파 핫템 8종을 맨 앞에 모았습니다.'),
    ('<a href="#store">내 스토어 31종</a>', '<a href="#store">내 스토어 39종</a>'),
    ('<b>『내가할게 마켓』 스마트스토어 31종 오픈!</b> — 오늘 뜨는 <em>신상 16종</em>부터 바로 결제할 수 있습니다.',
     '<b>『내가할게 마켓』 스마트스토어 39종 오픈!</b> — 오늘 뜨는 <em>신상 16종</em>과 <em>❄️ 겨울 한파 핫템 8종</em>부터 바로 결제할 수 있습니다.'),
    ('<a class="btn btn-primary" href="#hot">🔥 핫한 오늘템 16종 보기 →</a>',
     '<a class="btn btn-primary" href="#hot">🔥 핫한 오늘템 16종 보기 →</a>\n          <a class="btn btn-cold" href="#winter">❄️ 겨울 한파 핫템 8종 →</a>'),
    ('<h2>내 스마트스토어 31종</h2>', '<h2>내 스마트스토어 39종</h2>'),
    ('<p>오늘 등록한 신상 16종을 맨 앞에 놓았습니다. 상품명·판매가는 스토어와 같고, 31종 모두 무료배송(제주 +3,000원 / 도서산간 +5,000원)입니다.</p>',
     '<p>오늘 등록한 겨울 한파 핫템 8종과 신상 16종을 맨 앞에 놓았습니다. 상품명·판매가는 스토어와 같고, 39종 모두 무료배송(제주 +3,000원 / 도서산간 +5,000원)입니다.</p>'),
    ('수납·주방·뷰티·데스크·세탁·겨울 보온, 15,900~26,900원대 전부 무료배송입니다.',
     '수납·주방·뷰티·데스크·세탁·겨울 보온, 15,900~26,900원대 전부 무료배송입니다. 겨울 한파 8종은 아래 ❄️ 배너에서 따로 모아 볼 수 있습니다.'),
    ('<b>위 「내 스토어」 31종은 스마트스토어에서 바로 결제할 수 있습니다.</b>',
     '<b>위 「내 스토어」 39종은 스마트스토어에서 바로 결제할 수 있습니다.</b>'),
    ('<p class="filter-note" aria-live="polite"><b>31종</b> 표시 중</p>',
     '<p class="filter-note" aria-live="polite"><b>39종</b> 전체 표시 중</p>'),
]
for a, b in reps:
    if a not in html:
        raise SystemExit("missing: " + a[:70])
    html = html.replace(a, b)

# ── CSS 추가 ───────────────────────────────────────────
css_anchor = "  /* ── 반응형 ─────────────────────────── */"
css_add = """  /* ── 겨울 한파 핫템 ─────────────────── */
  .btn-cold{
    background:#207AC2; color:#fff; border-color:#207AC2;
    box-shadow:0 10px 24px rgba(32,122,194,.22);
  }
  .btn-cold:hover{background:#1A6AA8; border-color:#1A6AA8; box-shadow:0 16px 30px rgba(32,122,194,.28)}
  .cats button.is-coldbtn{
    background:#207AC2; border-color:#207AC2; color:#fff;
    box-shadow:0 6px 16px rgba(32,122,194,.22);
  }
  .cats button.is-coldbtn em{font-style:normal; font-size:10px; font-weight:800; letter-spacing:.06em; color:#D6ECFB}
  .cats button.is-coldbtn:hover{background:#1A6AA8; border-color:#1A6AA8; transform:translateY(-2px)}
  .cats button.is-coldbtn.is-on{background:#155C93; border-color:#155C93}
  .prod.is-winter{border-color:#C7E1F4}
  .prod.is-winter:hover{border-color:#9EC8E8}
  .rank.winter{background:#207AC2; color:#fff; box-shadow:0 4px 12px rgba(32,122,194,.26)}
  .winter-sec{padding:56px 0 0; background:var(--paper)}
  .winter-banner{
    display:block; border-radius:24px; overflow:hidden;
    border:1px solid #CFE4F5; box-shadow:var(--shadow); background:#EAF4FD;
    transition:transform .2s ease, box-shadow .2s ease;
  }
  .winter-banner:hover{transform:translateY(-3px); box-shadow:0 24px 54px rgba(20,33,61,.16)}
  .winter-banner img{width:100%; height:auto; display:block}
  .winter-links{
    display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between;
    gap:10px; margin-top:16px; font-size:13.5px; color:var(--muted); font-weight:600;
  }
  .winter-links a{
    display:inline-flex; align-items:center; gap:6px;
    background:#207AC2; color:#fff; font-weight:700;
    padding:10px 18px; border-radius:999px;
  }
  .winter-links a:hover{background:#1A6AA8}

"""
html = html.replace(css_anchor, css_add + css_anchor, 1)

# ── 겨울 섹션 삽입 (핫한 오늘템 섹션 뒤) ─────────────────
hot_end_marker = """      <div class="hot-links">
        <a class="js-hot-jump" href="#storeGrid">신상 16종 바로 보기 →</a>
        <span>전 상품 무료배송 · 반품 6,000원 · 교환 10,000원</span>
      </div>
    </div>
  </section>
"""
assert hot_end_marker in html
winter_section = """
  <!-- ❄️ 겨울 한파 핫템 -->
  <section id="winter" class="winter-sec">
    <div class="wrap">
      <div class="sec-head hot-head">
        <span class="sec-tag">Winter Hot</span>
        <h2>❄️ 겨울 한파 핫템 — 한파 대비 8종</h2>
        <p>오늘 새로 올린 겨울 8종만 모았습니다. 핫팩·문풍지·뽁뽁이·수도 동파 커버까지, 9,900~19,900원대 전부 무료배송입니다.</p>
      </div>
      <a class="winter-banner js-winter-jump" href="#storeGrid">
        <picture>
          <source media="(max-width: 700px)" srcset="assets/winter_hot_750x600.jpg">
          <img src="assets/winter_hot_1920x400.jpg" alt="겨울 한파 핫템 — 한파 대비 8종 · 핫팩·문풍지·뽁뽁이·방한용품 · 무료배송 · 오늘 출고 · 12,900원부터">
        </picture>
      </a>
      <div class="winter-links">
        <a class="js-winter-jump" href="#storeGrid">겨울 핫템 8종 바로 보기 →</a>
        <span>9,900원부터 · 전 상품 무료배송 · 반품 6,000원 · 교환 10,000원</span>
      </div>
    </div>
  </section>
"""
html = html.replace(hot_end_marker, hot_end_marker + winter_section, 1)

# ── 필터 JS 교체 ──────────────────────────────────────
js_start = html.index("<script>\n  /* 카테고리 필터")
js_end = html.index("</script>", js_start) + len("</script>")
new_js = """<script>
  /* 카테고리 필터 — 39종(겨울 핫템 8 · 핫한 오늘템 16) */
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

    function fromHash() { if (location.hash === '#winter') apply('winter'); }
    apply('all');
    window.addEventListener('hashchange', fromHash);
    fromHash();
  })();
</script>"""
html = html[:js_start] + new_js + html[js_end:]

open(P, "w").write(html)
print("written", len(html))
