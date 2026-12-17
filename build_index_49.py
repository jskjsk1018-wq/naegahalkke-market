#!/usr/bin/env python3
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""index.html 44종 → 49종 (샵엔샵몰 낱개 양말 1켤레 5종 추가)
- 낱개 5종: 카드 맨 앞 · data-winter=1 · data-bait=1 · 배지 `🧦 낱개 N원`
- ❄️ 겨울 핫템 필터 13 → 18, 🧦 낱개 양말 칩 신설, 🧦 양말 세트(기존 10켤레) 유지
- 히어로 CTA · 공지 · 겨울 섹션 · 스토어 헤드 문구를 49종 기준으로 갱신
"""
import json
import re
from collections import Counter

BASE = "/workspace/work/naegahalkke_market"
P = f"{BASE}/index.html"
rows = json.load(open(f"{BASE}/.api/products49_20261208.json"))
by_id = {r["id"]: r for r in rows}
assert len(rows) == 49

BAIT = [13935701130, 13935701395, 13935701569, 13935701814, 13935702139]  # 1,500 → 2,700
BAIT_CAT = "겨울 보온"
for i in BAIT:
    p = by_id[i]
    assert p["status"] == "SALE" and p["disp"] == "ON", p
    assert p["deliveryFee"] == 3000, p
    assert p["price"] in (1500, 2500, 2700), p
    assert p["name"].endswith("양말"), p["name"]
assert [by_id[i]["price"] for i in BAIT] == [1500, 1500, 2500, 2700, 2700]

html = open(P).read()


def card_html(pid):
    p = by_id[pid]
    img = p["img"] + "?type=f750_750"
    return f'''        <article class="prod is-winter is-bait" data-cat="{BAIT_CAT}" data-hot="0" data-winter="1" data-bait="1">
          <div class="thumb">
            <img src="{img}" alt="{p["name"]}" loading="lazy"><span class="rank bait">🧦 낱개 {p["price"]:,}원</span><span class="new">NEW</span>
          </div>
          <div class="prod-body">
            <span class="brandline">내가할게 마켓 <i>낱개 체험</i></span>
            <h3>{p["name"]}</h3>
            <div class="price"><span class="now">{p["price"]:,}원</span><span class="unit">1켤레</span></div>
            <p class="ship">배송비 3,000원 · 묶음 10켤레는 무료배송 · 반품 6,000원</p>
            <div class="prod-actions">
              <a class="btn-buy" href="https://smartstore.naver.com/petttman/products/{pid}" target="_blank" rel="noopener nofollow">스토어에서 구매하기</a>
            </div>
          </div>
        </article>
'''


# ── 1) 카드 삽입(맨 앞) ──────────────────────────────
anchor = '<div class="grid" id="storeGrid">\n'
assert html.count(anchor) == 1
html = html.replace(anchor, anchor + "".join(card_html(i) for i in BAIT), 1)

# ── 2) 카드 집계 ─────────────────────────────────────
gs = html.index('<div class="grid" id="storeGrid">')
ge = html.index('      </div>\n    </div>\n  </section>', gs)
block = html[gs:ge]
arts = re.findall(r'<article class="prod([^"]*)"((?: data-[a-z]+="[^"]*")*)>', block)
assert len(arts) == 49, len(arts)


def attr(attrs, name):
    m = re.search(rf'data-{name}="([^"]*)"', attrs)
    return m.group(1) if m else ""


cats = Counter(attr(a, "cat") for _, a in arts)
hot_n = sum(attr(a, "hot") == "1" for _, a in arts)
winter_n = sum(attr(a, "winter") == "1" for _, a in arts)
socks_n = sum(attr(a, "socks") == "1" for _, a in arts)
bait_n = sum(attr(a, "bait") == "1" for _, a in arts)
assert hot_n == 16 and winter_n == 18 and socks_n == 5 and bait_n == 5, (hot_n, winter_n, socks_n, bait_n)
assert cats[BAIT_CAT] == 18, cats
print("cats", dict(cats), "sum", sum(cats.values()), "hot", hot_n, "winter", winter_n,
      "socks", socks_n, "bait", bait_n)

# ── 3) 카테고리 칩 재작성 ────────────────────────────
chip_cats = ["수납·정리", "주방·생활", "데스크·소품", "겨울 보온", "뷰티소품",
             "세탁·건조", "패션잡화", "방한·단열", "차량·수납", "문구·다이어리"]
chip_lines = [
    '        <button type="button" class="is-hotbtn" data-cat="hot" aria-pressed="false">🔥 핫한 오늘템 <em>16</em></button>',
    '        <button type="button" class="is-coldbtn" data-cat="winter" aria-pressed="false">❄️ 겨울 핫템 <em>18</em></button>',
    '        <button type="button" class="is-baitbtn" data-cat="bait" aria-pressed="false">🧦 낱개 1,500원~ <em>5</em></button>',
    '        <button type="button" class="is-sockbtn" data-cat="socks" aria-pressed="false">🧦 양말 세트 <em>5</em></button>',
    '        <button type="button" class="is-on" data-cat="all" aria-pressed="true">전체 49</button>',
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
    ('평점·리뷰까지 확인한 생활 핫템 44종. 오늘 뜨는 신상 16종과 겨울 핫템 13종(겨울 양말 5종 포함)을 맨 앞에 모았습니다.',
     '평점·리뷰까지 확인한 생활 핫템 49종. 오늘 뜨는 신상 16종과 겨울 핫템 18종(1,500원부터 1켤레 낱개 양말 5종 포함)을 맨 앞에 모았습니다.'),
    # nav
    ('<a href="#store">내 스토어 44종</a>', '<a href="#store">내 스토어 49종</a>'),
    # 히어로 sub
    ('<p class="sub">매일 1~2만 원대 생활 꿀템을 직접 비교하고,',
     '<p class="sub">매일 1,500원 낱개 양말부터 2만 원대 생활 꿀템까지 직접 비교하고,'),
    # 히어로 CTA
    ('<a class="btn btn-cold" href="#winter">❄️ 겨울 핫템 13종 →</a>',
     '<a class="btn btn-cold" href="#winter">❄️ 겨울 핫템 18종 →</a>\n          <a class="btn btn-bait js-bait-jump" href="#storeGrid">🧦 낱개 양말 1,500원부터 →</a>'),
    # notice
    ('<b>『내가할게 마켓』 스마트스토어 44종 오픈!</b> — 오늘 뜨는 <em>신상 16종</em>과 <em>❄️ 겨울 핫템 13종(양말 5종 포함)</em>부터 바로 결제할 수 있습니다.',
     '<b>『내가할게 마켓』 스마트스토어 49종 오픈!</b> — 오늘 뜨는 <em>신상 16종</em>과 <em>❄️ 겨울 핫템 18종(낱개 양말 5종 포함)</em>부터 바로 결제할 수 있습니다. 1켤레 <em>1,500원</em>부터.'),
    # hot 섹션 안내문
    ('겨울 핫템 13종(양말 5종 포함)은 아래 ❄️ 배너에서 따로 모아 볼 수 있습니다.',
     '겨울 핫템 18종(낱개 양말 5종 포함)은 아래 ❄️ 배너에서 따로 모아 볼 수 있습니다.'),
    # 겨울 섹션 헤드
    ('<h2>❄️ 겨울 핫템 — 한파 대비 8종 + 겨울 양말 5종 = 13종</h2>',
     '<h2>❄️ 겨울 핫템 — 한파 8종 + 양말 세트 5종 + 1켤레 낱개 5종 = 18종</h2>'),
    ('<p>핫팩·문풍지·뽁뽁이·수도 동파 커버 8종에, 오늘 새로 올린 겨울 양말 5종까지 13종을 모았습니다. 9,900~28,900원대 전부 무료배송입니다.</p>',
     '<p>핫팩·문풍지·뽁뽁이·수도 동파 커버 8종 + 양말 10켤레 세트 5종 = 13종(9,900~28,900원·무료배송). 여기에 오늘 올린 <b>1켤레 낱개 양말 5종</b>(1,500~2,700원·배송비 3,000원)을 더해 18종입니다. 낱개로 신어보고 묶음으로 가는 게 제일 쌉니다.</p>'),
    # 겨울 배너 alt
    ('alt="겨울 핫템 — 13종 · 핫팩·문풍지·뽁뽁이·방한용품·겨울양말 · 무료배송 · 오늘 출고 · 9,900원부터"',
     'alt="겨울 핫템 — 18종 · 핫팩·문풍지·뽁뽁이·겨울양말·낱개 1,500원부터 · 무료배송 13종 · 오늘 출고"'),
    # 겨울 링크
    ('''          <a class="js-winter-jump" href="#storeGrid">겨울 핫템 13종 바로 보기 →</a>
          <a class="js-sock-jump sock-link" href="#storeGrid">🧦 겨울 양말 5종만 보기 →</a>
        </div>
        <span>9,900원부터 · 전 상품 무료배송 · 반품 6,000원 · 교환 10,000원</span>''',
     '''          <a class="js-winter-jump" href="#storeGrid">겨울 핫템 18종 바로 보기 →</a>
          <a class="js-bait-jump bait-link" href="#storeGrid">🧦 낱개 양말 1,500원부터 →</a>
          <a class="js-sock-jump sock-link" href="#storeGrid">🧦 양말 10켤레 세트 5종 →</a>
        </div>
        <span>무료배송 13종 9,900원부터 · 낱개 5종 1,500원부터(배송비 3,000원) · 반품 6,000원 · 교환 10,000원</span>'''),
    # 스토어 섹션
    ('<h2>내 스마트스토어 44종</h2>', '<h2>내 스마트스토어 49종</h2>'),
    ('<p>오늘 등록한 겨울 양말 5종과 겨울 핫템 8종, 신상 16종을 맨 앞에 놓았습니다. 상품명·판매가는 스토어와 같고, 44종 모두 무료배송(제주 +3,000원 / 도서산간 +5,000원)입니다.</p>',
     '<p>맨 앞 5종은 오늘 등록한 <b>1켤레 낱개 양말</b>(1,500원부터)입니다. 이어서 양말 10켤레 세트 5종·겨울 핫템 8종·신상 16종을 놓았습니다. 상품명·판매가는 스토어와 같고, 낱개 5종만 배송비 3,000원이며 나머지 44종은 무료배송(제주 +3,000원 / 도서산간 +5,000원)입니다.</p>'),
    ('<p class="filter-note" aria-live="polite"><b>44종</b> 전체 표시 중</p>',
     '<p class="filter-note" aria-live="polite"><b>49종</b> 전체 표시 중</p>'),
]
for a, b in reps:
    assert a in html, "missing: " + a[:80]
    html = html.replace(a, b, 1)

# ── 5) CSS 추가 ──────────────────────────────────────
css_anchor = "  /* ── 반응형 ─────────────────────────── */"
css_add = """  /* ── 낱개 체험(1켤레 미끼) ───────────── */
  .btn-bait{background:#E4572E; color:#fff; border-color:#E4572E; box-shadow:0 10px 24px rgba(228,87,46,.24)}
  .btn-bait:hover{background:#C8431F; border-color:#C8431F}
  .cats button.is-baitbtn{
    background:#FFF1EB; border-color:#F4C3B1; color:#B33A16;
    box-shadow:0 6px 16px rgba(228,87,46,.10);
  }
  .cats button.is-baitbtn em{font-style:normal; font-size:10px; font-weight:800; letter-spacing:.06em; color:#D2755A}
  .cats button.is-baitbtn:hover{background:#FFE4D9; border-color:#EFA98F; transform:translateY(-2px)}
  .cats button.is-baitbtn.is-on{background:#E4572E; border-color:#E4572E; color:#fff}
  .cats button.is-baitbtn.is-on em{color:#FFE0D3}
  .prod.is-bait{border-color:#F4C3B1; background:#FFFDFB}
  .prod.is-bait:hover{border-color:#EBA98E}
  .prod.is-bait .rank.bait{background:#E4572E; color:#fff; box-shadow:0 4px 12px rgba(228,87,46,.30)}
  .prod-body .price .unit{font-size:12.5px; font-weight:700; color:#A7AFBC}
  .prod.is-bait .ship{color:#8A6A52}
  .winter-links a.bait-link{background:#E4572E; color:#fff}
  .winter-links a.bait-link:hover{background:#C8431F; color:#fff}

"""
assert css_anchor in html
html = html.replace(css_anchor, css_add + css_anchor, 1)

# ── 6) 필터 JS 교체 ──────────────────────────────────
js_start = html.index("<script>\n  /* 카테고리 필터")
js_end = html.index("</script>", js_start) + len("</script>")
new_js = """<script>
  /* 카테고리 필터 — 49종(낱개 양말 5 · 겨울 핫템 18 · 양말 세트 5 · 핫한 오늘템 16) */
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
            : cat === 'bait' ? c.dataset.bait === '1'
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
          : cat === 'bait' ? '🧦 낱개 양말 <b>' + shown + '종</b>'
          : cat === 'socks' ? '🧦 양말 세트 <b>' + shown + '종</b>'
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
    document.querySelectorAll('.js-bait-jump').forEach(function (a) {
      a.addEventListener('click', function () { apply('bait'); });
    });
    document.querySelectorAll('.js-sock-jump').forEach(function (a) {
      a.addEventListener('click', function () { apply('socks'); });
    });

    function fromHash() {
      if (location.hash === '#winter') apply('winter');
      else if (location.hash === '#bait') apply('bait');
      else if (location.hash === '#socks') apply('socks');
    }
    apply('all');
    window.addEventListener('hashchange', fromHash);
    fromHash();
  })();
</script>"""
html = html[:js_start] + new_js + html[js_end:]

open(P, "w").write(html)
print("written", len(html), "chars")
