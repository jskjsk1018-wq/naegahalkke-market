#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""홈페이지(index.html) 2026-12-16 오후 갱신: 12/16 신상 3종(No.89~91) 카드 + JSON-LD + 카운트."""
import re
import sys
from pathlib import Path

P = Path("/workspace/work/naegahalkke-market/index.html")
doc = P.read_text(encoding="utf-8")
orig = doc

ITEMS = [
    dict(
        no=89, cat="겨울 보온",
        name="국산 인견사 황토 찜질팩 2개 세트 온열팩 전자레인지 허리 어깨 무릎 온찜질 냉찜질",
        price=19900, unit="2개 세트", url="13953619675",
        img="https://shop-phinf.pstatic.net/20261216_55/1797375563649VUTAj_JPEG/128709981168865518_1025589655.jpg?type=f750_750",
    ),
    dict(
        no=90, cat="방한·단열",
        name="현관 방풍 자동자석 방한커튼 우풍차단 출입문 커튼 90x210 95x220 100x210 110x220 120x230",
        price=24900, unit="1개", url="13953619955",
        img="https://shop-phinf.pstatic.net/20261216_78/1797375574078MSJdI_JPEG/103888001734057698_1748123378.jpg?type=f750_750",
    ),
    dict(
        no=91, cat="데스크·소품",
        name="미니 디지털 온습도계 시계 2개 세트 백라이트 탁상 온도 습도계 실내 결로 관리",
        price=24900, unit="2개 세트", url="13953620200",
        img="https://shop-phinf.pstatic.net/20261216_253/1797375581179UyyLv_JPEG/103888008836643357_1139259312.jpg?type=f750_750",
    ),
]


def won(n):
    return f"{n:,}원"


CARDS = "".join(f'''        <article class="prod is-new16" data-cat="{it['cat']}" data-hot="0" data-winter="1" data-new16="1">
          <div class="thumb"><span class="pno">No.{it['no']}</span>
            <img src="{it['img']}" alt="{it['name']}" loading="lazy"><span class="rank hot">🆕 12/16 신상</span><span class="new">NEW</span>
          </div>
          <div class="prod-body">
            <span class="brandline">내가할게 마켓 <i>{it['cat']}</i></span>
            <h3>{it['name']}</h3>
            <div class="price"><span class="now">{won(it['price'])}</span><span class="unit">{it['unit']}</span></div>
            <p class="ship">무료배송 · 반품 6,000원</p>
            <div class="prod-actions">
              <a class="btn-buy" href="https://smartstore.naver.com/petttman/products/{it['url']}" target="_blank" rel="noopener nofollow">스토어에서 구매하기</a>
            </div>
          </div>
        </article>

''' for it in ITEMS)

# 1) 그리드 마지막 카드(No.88 article) 뒤에 삽입
anchor = '''<a class="btn-buy" href="https://smartstore.naver.com/petttman/products/13952541623" target="_blank" rel="noopener nofollow">스토어에서 구매하기</a>
            </div>
          </div>
        </article>
'''
if anchor not in doc:
    sys.exit("No.88 카드 앵커 없음")
doc = doc.replace(anchor, anchor + "\n" + CARDS, 1)

# 2) JSON-LD ItemList 마지막(position 88) 뒤에 89~91 추가
tail_anchor = '''     "position": 88,
     "item": {
      "@type": "Product",
      "name": "배관 보온재 10T 2M 5개 세트 수도관 동파방지 단열재 창틀 보온",
      "image": "https://shop-phinf.pstatic.net/20261215_234/1797336849477z6526_JPEG/111189715357785720_467652192.jpg?type=f750_750",
      "url": "https://smartstore.naver.com/petttman/products/13952541623",
      "offers": {
       "@type": "Offer",
       "price": 13000,
       "priceCurrency": "KRW",
       "availability": "https://schema.org/InStock"
      }
     }
    }
'''
if tail_anchor not in doc:
    sys.exit("JSON-LD 88 앵커 없음")

ld_items = ""
for it in ITEMS:
    ld_items += f''',
    {{
     "@type": "ListItem",
     "position": {it['no']},
     "item": {{
      "@type": "Product",
      "name": "{it['name']}",
      "image": "{it['img']}",
      "url": "https://smartstore.naver.com/petttman/products/{it['url']}",
      "offers": {{
       "@type": "Offer",
       "price": {it['price']},
       "priceCurrency": "KRW",
       "availability": "https://schema.org/InStock"
      }}
     }}
    }}'''
doc = doc.replace(tail_anchor, tail_anchor.rstrip("\n") + ld_items + "\n", 1)

# 3) 카운트 88 → 91, 무료배송 83 → 86
doc = doc.replace("전체 88</button>", "전체 91</button>")
doc = doc.replace("<b>88종</b> 전체 표시 중", "<b>91종</b> 전체 표시 중")
doc = doc.replace("핫템 88종", "핫템 91종")
doc = doc.replace("내 스토어 88종", "내 스토어 91종")
doc = doc.replace("판매 상품 88종", "판매 상품 91종")
doc = doc.replace("생활 핫템 88종", "생활 핫템 91종")
doc = doc.replace("생활 핫템 <b>88종</b>", "생활 핫템 <b>91종</b>")
doc = doc.replace("위 「내 스토어」 88종은", "위 「내 스토어」 91종은")
doc = doc.replace("스토어 88종 중 <em>83종 무료배송</em>", "스토어 91종 중 <em>86종 무료배송</em>")
doc = doc.replace("88종 중 83종은 무료배송", "91종 중 86종은 무료배송")
doc = doc.replace("83종 무료배송", "86종 무료배송")

# 4) 카테고리 카운트 보정 (겨울 보온 22→23, 방한·단열 8→9, 데스크·소품 9→10, 겨울 핫템 18→21)
reps = [
    ('data-cat="겨울 보온" aria-pressed="false">겨울 보온 <span class="n">22</span>',
     'data-cat="겨울 보온" aria-pressed="false">겨울 보온 <span class="n">23</span>'),
    ('data-cat="방한·단열" aria-pressed="false">방한·단열 <span class="n">8</span>',
     'data-cat="방한·단열" aria-pressed="false">방한·단열 <span class="n">9</span>'),
    ('data-cat="데스크·소품" aria-pressed="false">데스크·소품 <span class="n">9</span>',
     'data-cat="데스크·소품" aria-pressed="false">데스크·소품 <span class="n">10</span>'),
    ('data-cat="winter" aria-pressed="false">❄️ 겨울 핫템 <em>18</em>',
     'data-cat="winter" aria-pressed="false">❄️ 겨울 핫템 <em>21</em>'),
    ("<td>88종 — new15 3 · new14 8",
     "<td>91종 — new16 3 · new15 3 · new14 8"),
]
for a, b in reps:
    if a not in doc:
        print("  (건너뜀)", a[:50])
    else:
        doc = doc.replace(a, b, 1)

# 5) 새 신상 3종 안내 문구 (소개 lead 아래)
lead_anchor = "<p class=\"about-lead\">"
if lead_anchor in doc:
    doc = doc.replace(
        lead_anchor,
        "<p class=\"new-note\" style=\"margin:0 0 14px;color:#B4743C;font-weight:700;\">"
        "12/16 신상 — 국산 황토 찜질팩 2개 19,900원 · 현관 방풍 자동자석 커튼 24,900원 · "
        "디지털 온습도계 시계 2개 24,900원</p>\n        " + lead_anchor, 1)

P.write_text(doc, encoding="utf-8")
print("저장 완료 · 카드", doc.count('is-new16'), "개 · 길이", len(doc) - len(orig))
print("남은 88종:", doc.count("88종"), "| 남은 83종:", doc.count("83종"))
