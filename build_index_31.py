#!/usr/bin/env python3
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""index.html 31종 + '핫한 오늘템' 반영 빌더.

- 상품명·가격·대표이미지: 커머스 API 조회 결과 `products31_20261208.json`
  (2026-12-08 14:4x 조회, 31건 전부 SALE·전시ON)
- 카테고리 필터: 스토어 진열 카테고리 기준(핫한 오늘템 16 + 기존 15)
- 실행: python3 build_index_31.py  (index.html 원본을 덮어씀)
"""
import html
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
INDEX = os.path.join(HERE, "index.html")
DATA = os.path.join(HERE, "products31_20261208.json")
STORE = "https://smartstore.naver.com/petttman"
ALL_CAT_URL = f"{STORE}/category/2sWE16UFqsit0xbu9XStl_ALL_PRODUCT?cp=1"

# (상품번호, 카테고리) — 신상 16종은 배너에 실린 4종을 앞세우고 카테고리끼리 묶음
HOT = [
    (13934189509, "뷰티소품"),      # 볼륨 헤어브러쉬 3종 세트
    (13934190903, "주방·생활"),     # 360도 회전 트레이
    (13934191168, "데스크·소품"),   # 흔들 발받침대
    (13934191452, "겨울 보온"),     # 보온 물주머니
    (13934189005, "데스크·소품"),
    (13934190788, "데스크·소품"),
    (13934189974, "뷰티소품"),
    (13934189757, "수납·정리"),
    (13934189875, "수납·정리"),
    (13934190506, "수납·정리"),
    (13934190608, "수납·정리"),
    (13934190244, "수납·정리"),
    (13934190124, "주방·생활"),
    (13934190392, "주방·생활"),
    (13934191018, "세탁·건조"),
    (13934191292, "세탁·건조"),
]

# 기존 15종 — 스토어 진열(인기) 순서 유지
OLD = [
    (13932547019, "수납·정리"),
    (13932511542, "패션잡화"),
    (13932499914, "패션잡화"),
    (13932484782, "차량·수납"),
    (13932285877, "데스크·소품"),
    (13932274419, "데스크·소품"),
    (13932243883, "주방·생활"),
    (13932234080, "뷰티소품"),
    (13932210475, "수납·정리"),
    (13932057638, "겨울 보온"),
    (13932015792, "겨울 보온"),
    (13931980970, "겨울 보온"),
    (13931972679, "주방·생활"),
    (13931964588, "겨울 보온"),
    (13931953222, "문구·다이어리"),
]

CHIP_ORDER = ["수납·정리", "주방·생활", "데스크·소품", "겨울 보온",
              "뷰티소품", "세탁·건조", "패션잡화", "차량·수납", "문구·다이어리"]


def load_products():
    with open(DATA, encoding="utf-8") as f:
        rows = json.load(f)
    return {int(r["id"]): r for r in rows}


def card(p, cat, hot):
    name = html.escape(p["name"])
    price = f"{int(p['price']):,}원"
    img = html.escape(p["img"] + "?type=f750_750")
    cat_e = html.escape(cat)
    url = f"{STORE}/products/{p['id']}"
    badge = ('<span class="rank hot">🔥 핫한 오늘템</span><span class="new">NEW</span>'
             if hot else "")
    cls = "prod is-hot" if hot else "prod"
    return f"""        <article class="{cls}" data-cat="{cat_e}" data-hot="{1 if hot else 0}">
          <div class="thumb">
            <img src="{img}" alt="{name}" loading="lazy">{badge}
          </div>
          <div class="prod-body">
            <span class="brandline">내가할게 마켓 <i>{cat_e}</i></span>
            <h3>{name}</h3>
            <div class="price"><span class="now">{price}</span></div>
            <p class="ship">무료배송 · 반품 6,000원</p>
            <div class="prod-actions">
              <a class="btn-buy" href="{url}" target="_blank" rel="noopener nofollow">스토어에서 구매하기</a>
            </div>
          </div>
        </article>"""


def build_store_section(prods):
    used = [i for i, _ in HOT] + [i for i, _ in OLD]
    missing = [i for i in used if i not in prods]
    if missing:
        raise SystemExit(f"상품 데이터 없음: {missing}")
    extra = [i for i in prods if i not in set(used)]
    if extra:
        raise SystemExit(f"목록에 없는 상품: {extra}")

    counts = {}
    for _, cat in HOT + OLD:
        counts[cat] = counts.get(cat, 0) + 1

    chips = [
        '<button type="button" class="is-hotbtn" data-cat="hot" aria-pressed="false">'
        '🔥 핫한 오늘템 <em>16</em></button>',
        '<button type="button" class="is-on" data-cat="all" aria-pressed="true">전체 31</button>',
    ]
    for cat in CHIP_ORDER:
        chips.append(
            f'<button type="button" data-cat="{html.escape(cat)}" aria-pressed="false">'
            f'{html.escape(cat)} <span class="n">{counts[cat]}</span></button>'
        )
    chips.append(
        f'<a class="store-all" href="{ALL_CAT_URL}" target="_blank" rel="noopener nofollow">'
        '스마트스토어에서 전체 보기 →</a>'
    )

    cards = [card(prods[i], cat, True) for i, cat in HOT]
    cards += [card(prods[i], cat, False) for i, cat in OLD]

    return f"""  <!-- 🔥 핫한 오늘템 -->
  <section id="hot" class="hot-sec">
    <div class="wrap">
      <div class="sec-head hot-head">
        <span class="sec-tag">Hot Today</span>
        <h2>🔥 핫한 오늘템 — 오늘 뜨는 신상 16종</h2>
        <p>오늘 스마트스토어에 새로 올린 16종만 모았습니다. 수납·주방·뷰티·데스크·세탁·겨울 보온, 15,900~26,900원대 전부 무료배송입니다.</p>
      </div>
      <a class="hot-banner js-hot-jump" href="#storeGrid">
        <picture>
          <source media="(max-width: 700px)" srcset="assets/hot_today_750x600.jpg">
          <img src="assets/hot_today_1920x400.jpg" alt="핫한 오늘템 — 오늘 뜨는 신상 16종 · 수납·주방·뷰티·겨울 보온 · 무료배송 · 오늘 출고 · 알림받기 5% 쿠폰">
        </picture>
      </a>
      <div class="hot-links">
        <a class="js-hot-jump" href="#storeGrid">신상 16종 바로 보기 →</a>
        <span>전 상품 무료배송 · 반품 6,000원 · 교환 10,000원</span>
      </div>
    </div>
  </section>

  <!-- 내 스마트스토어 -->
  <section id="store">
    <div class="wrap">
      <div class="sec-head">
        <span class="sec-tag">My Store</span>
        <h2>내 스마트스토어 31종</h2>
        <p>오늘 등록한 신상 16종을 맨 앞에 놓았습니다. 상품명·판매가는 스토어와 같고, 31종 모두 무료배송(제주 +3,000원 / 도서산간 +5,000원)입니다.</p>
      </div>

      <div class="cats" role="group" aria-label="상품 카테고리 필터">
        {(chr(10) + '        ').join(chips)}
      </div>
      <p class="filter-note" aria-live="polite"><b>31종</b> 표시 중</p>

      <div class="grid" id="storeGrid">
{chr(10).join(cards)}
      </div>
    </div>
  </section>

"""


CSS = r"""
  /* ── 핫한 오늘템 배너 ───────────────── */
  section[id]{scroll-margin-top:84px}
  #storeGrid{scroll-margin-top:90px}
  .hot-sec{padding:64px 0 0; background:var(--paper)}
  .hot-head h2{display:flex; flex-wrap:wrap; align-items:center; gap:8px}
  .hot-banner{
    display:block; border-radius:24px; overflow:hidden;
    border:1px solid #F5DDB4; box-shadow:var(--shadow); background:#FFF3DC;
    transition:transform .2s ease, box-shadow .2s ease;
  }
  .hot-banner:hover{transform:translateY(-3px); box-shadow:0 24px 54px rgba(20,33,61,.16)}
  .hot-banner img{width:100%; height:auto; display:block}
  .hot-links{
    display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between;
    gap:10px; margin-top:16px; font-size:13.5px; color:var(--muted); font-weight:600;
  }
  .hot-links a{
    display:inline-flex; align-items:center; gap:6px;
    background:var(--navy); color:#fff; font-weight:700;
    padding:10px 18px; border-radius:999px;
  }
  .hot-links a:hover{background:var(--navy-2)}

  /* 카테고리 필터(버튼) */
  .cats button{
    display:inline-flex; align-items:center; gap:4px;
    background:#fff; border:1px solid var(--line); color:var(--navy-2);
    font-family:inherit; font-size:13px; font-weight:700;
    padding:8px 14px; border-radius:999px; cursor:pointer;
    transition:transform .16s ease, border-color .16s, background .16s, color .16s;
  }
  .cats button:hover{transform:translateY(-2px); border-color:var(--yellow-deep); background:var(--yellow-soft)}
  .cats button .n{font-size:11px; font-weight:800; color:#B39B63}
  .cats button.is-on{background:var(--yellow); border-color:var(--yellow-deep); color:var(--navy)}
  .cats button.is-on .n{color:#7A6528}
  .cats button.is-hotbtn{
    background:#E4572E; border-color:#E4572E; color:#fff;
    box-shadow:0 6px 16px rgba(228,87,46,.22);
  }
  .cats button.is-hotbtn em{font-style:normal; font-size:10px; font-weight:800; letter-spacing:.06em; color:#FFE6DA}
  .cats button.is-hotbtn:hover{background:#D14A22; border-color:#D14A22; transform:translateY(-2px)}
  .cats button.is-hotbtn.is-on{background:#C8431F; border-color:#C8431F}
  .cats a.store-all{background:var(--yellow-soft); border-color:#F4DFA8; color:#6B5A2E}
  .filter-note{margin:-12px 0 26px; font-size:13px; color:var(--muted); font-weight:600}
  .filter-note b{color:var(--navy)}

  /* 핫한 오늘템 상품 카드 */
  .prod.is-hot{border-color:#F4CDBC}
  .prod.is-hot:hover{border-color:#EBA98E}
  .rank.hot{background:#E4572E; color:#fff; box-shadow:0 4px 12px rgba(228,87,46,.28)}
  #storeGrid .prod[hidden]{display:none}
"""


JS = r"""
<script>
  /* 카테고리 필터 — 31종 정리 */
  (function () {
    var chips = document.querySelectorAll('.cats [data-cat]');
    var cards = document.querySelectorAll('#storeGrid .prod');
    var note  = document.querySelector('.filter-note');
    var total = cards.length;

    function apply(cat) {
      var shown = 0;
      cards.forEach(function (c) {
        var ok = cat === 'all'
          || (cat === 'hot' ? c.dataset.hot === '1' : c.dataset.cat === cat);
        c.hidden = !ok;
        if (ok) shown++;
      });
      chips.forEach(function (b) {
        var on = b.dataset.cat === cat;
        b.classList.toggle('is-on', on);
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
      if (note) {
        note.innerHTML = cat === 'all'
          ? '<b>' + shown + '종</b> 전체 표시 중'
          : '<b>' + shown + '종</b> 표시 중 · 전체 ' + total + '종';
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

    apply('all');
  })();
</script>
"""


def main():
    prods = load_products()
    with open(INDEX, encoding="utf-8") as f:
        doc = f.read()

    original = doc

    # 1) 상단 메뉴
    doc = doc.replace(
        '      <a href="#store">내 스토어 15종</a>\n'
        '      <a href="#products">오늘의 핫템</a>\n',
        '      <a href="#store">내 스토어 31종</a>\n'
        '      <a href="#hot">🔥 핫한 오늘템</a>\n'
        '      <a href="#products">브랜드 비교 픽</a>\n',
    )

    # 2) 히어로 CTA
    doc = doc.replace(
        '<a class="btn btn-primary" href="#products">오늘의 핫템 보기 →</a>',
        '<a class="btn btn-primary" href="#hot">🔥 핫한 오늘템 16종 보기 →</a>',
    )

    # 3) 공지 바
    doc = doc.replace(
        '    <b>『내가할게 마켓』 스마트스토어 오픈!</b> — 아래 <em>내 스토어 상품</em>은 지금 바로 결제할 수 있습니다.',
        '    <b>『내가할게 마켓』 스마트스토어 31종 오픈!</b> — 오늘 뜨는 <em>신상 16종</em>부터 바로 결제할 수 있습니다.',
    )

    # 4) 매장 섹션 교체 (핫한 오늘템 배너 + 31종 그리드)
    start = doc.index('  <!-- 내 스마트스토어 -->')
    end = doc.index('  <!-- 상품 -->')
    doc = doc[:start] + build_store_section(prods) + doc[end:]

    # 5) 브랜드 비교 섹션 제목(구 '오늘의 추천 핫템')
    doc = doc.replace(
        '        <span class="sec-tag">Today\'s Picks</span>\n'
        '        <h2>오늘의 추천 핫템</h2>',
        '        <span class="sec-tag">Brand Picks</span>\n'
        '        <h2>브랜드 핫템 비교</h2>',
    )
    doc = doc.replace(
        '<b>위 「내 스토어」 15종은 스마트스토어에서 바로 결제할 수 있습니다.</b>',
        '<b>위 「내 스토어」 31종은 스마트스토어에서 바로 결제할 수 있습니다.</b>',
    )

    # 5-1) 헤더 스토어 버튼·푸터 링크 문구
    doc = doc.replace(
        '<a class="pill js-store-cta" href="#products">스마트스토어 준비 중</a>',
        '<a class="pill js-store-cta" href="https://smartstore.naver.com/petttman" '
        'target="_blank" rel="noopener nofollow">스마트스토어 가기</a>',
    )
    doc = doc.replace(
        '<a href="#products">오늘의 핫템</a>',
        '<a href="#products">브랜드 비교 픽</a>',
    )

    # 6) 메타 설명
    doc = doc.replace(
        'content="내가할게 마켓 — 온잇픽(I\'m on it)이 직접 비교하고 평점·리뷰까지 확인한 1~2만 원대 생활 핫템만 모았습니다."',
        'content="내가할게 마켓 — 온잇픽(I\'m on it)이 직접 비교하고 평점·리뷰까지 확인한 생활 핫템 31종. 오늘 뜨는 신상 16종을 맨 앞에 모았습니다."',
    )

    # 7) CSS / JS 삽입
    marker = '  /* ── 반응형 ─────────────────────────── */'
    assert marker in doc, 'CSS 삽입 지점 없음'
    doc = doc.replace(marker, CSS + '\n' + marker, 1)

    assert '\n</body>' in doc
    doc = doc.replace('\n</body>', JS + '</body>', 1)

    if doc == original:
        raise SystemExit('변경 사항 없음 — 앵커 확인 필요')

    with open(INDEX, 'w', encoding="utf-8") as f:
        f.write(doc)
    print('index.html 갱신 완료: 카드', doc.count('<article class="prod'), '개')
    print('핫카드', doc.count('class="prod is-hot"'), '개')


if __name__ == '__main__':
    main()
