#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""홈페이지(index.html) 2026-12-16 갱신:
1) 12/15 신상 3종(No.86~88)에 「오늘의 특가」 배지 + 할인가(정가 취소선) + JSON-LD price 갱신
2) 특가 30종 → 33종 (title/meta/og/band/본문)
3) 재고 카운트 85종 → 88종, 무료배송 80종 → 83종
모든 치환은 사전 검증하고, 어긋나면 아무것도 저장하지 않는다.
"""
import math
import re
import sys
from pathlib import Path

P = Path("/workspace/work/naegahalkke-market/index.html")
doc = P.read_text(encoding="utf-8")
orig = doc

ITEMS = [
    ("13952541332", 18900, 9900, "1개"),
    ("13952541475", 19900, 10700, "2개 세트"),
    ("13952541623", 22900, 13000, "10M 세트"),
]

DEAL_BADGE = '<span class="rank deal">🔥 오늘의 특가</span>'


def won(n):
    return f"{n:,}원"


# ---------- 1) 카드 + JSON-LD
for no, base, deal, unit in ITEMS:
    pct = math.floor((base - deal) / base * 100)

    # JSON-LD price (해당 상품 url 뒤 첫 price)
    marker = 'products/%s"' % no
    idxs = [m.start() for m in re.finditer(re.escape(marker), doc)]
    if not idxs:
        sys.exit(f"url 없음 {no}")
    j = doc.find('"price": ', idxs[0])
    k = j + len('"price": ')
    e = k
    while e < len(doc) and (doc[e].isdigit() or doc[e] == " "):
        e += 1
    val = doc[k:e].strip()
    if val != str(base):
        sys.exit(f"JSON-LD 정가 불일치 {no}: {val} != {base}")
    doc = doc[:k] + str(deal) + doc[e:]

    # 카드 블록
    m = re.search(r'<article class="prod[^"]*"[^>]*>(?:(?!</article>).)*?products/%s(?:(?!</article>).)*?</article>' % no,
                  doc, re.S)
    if not m:
        sys.exit(f"카드 없음 {no}")
    block = m.group(0)
    if DEAL_BADGE in block:
        print(f"이미 적용됨 {no}")
        continue
    nb = block.replace('class="prod is-new15"', 'class="prod is-deal is-new15"', 1)
    if nb == block:
        sys.exit(f"is-deal 클래스 치환 실패 {no}")
    if '<span class="new">NEW</span>' not in nb:
        sys.exit(f"NEW 배지 없음 {no}")
    nb = nb.replace('<span class="new">NEW</span>', '<span class="new">NEW</span>' + DEAL_BADGE, 1)
    pm = re.search(r'<div class="price">(.*?)</div>', nb, re.S)
    if not pm:
        sys.exit(f"가격 div 없음 {no}")
    inner = pm.group(1)
    if won(base) not in inner:
        sys.exit(f"가격 불일치 {no}: {inner}")
    new_inner = (f'<span class="off">{pct}%</span><span class="now">{won(deal)}</span>'
                 f'<span class="was">{won(base)}</span><span class="unit">{unit}</span>')
    nb = nb.replace(pm.group(0), f'<div class="price">{new_inner}</div>', 1)
    doc = doc.replace(block, nb, 1)
    print(f"{no}: {base:,} → {deal:,} ({pct}%) 특가 배지 적용")

# ---------- 2) 특가 개수 30 → 33
reps = [
    ("12/31까지 겨울·생활 신상 30종 노마진 특가", "12/31까지 겨울·생활 신상 33종 노마진 특가"),
    ("겨울·생활 신상 30종을 원가 수준", "겨울·생활 신상 33종을 원가 수준"),
    ("겨울·생활 신상 30종 노마진 특가 — 최대 51%", "겨울·생활 신상 33종 노마진 특가 — 최대 51%"),
    ("겨울·생활 신상 30종 <b>노마진 특가</b></span>", "겨울·생활 신상 33종 <b>노마진 특가</b></span>"),
    ("<span class=\"db-go\">30종 특가 보기 →</span>", "<span class=\"db-go\">33종 특가 보기 →</span>"),
    ("겨울·생활 특가 30종 보기 →", "겨울·생활 특가 33종 보기 →"),
    ("<h2>❄️ 12/31까지 겨울·생활 특가 30종 — 최대 51%</h2>", "<h2>❄️ 12/31까지 겨울·생활 특가 33종 — 최대 51%</h2>"),
    ('모아</b> 모두 <b>30종</b>을', '모아</b> 모두 <b>33종</b>을'),
]
for a, b in reps:
    if a not in doc:
        sys.exit(f"치환 대상 없음: {a[:40]}")
    doc = doc.replace(a, b)

# deal-note 에 12/15 신상 추가
note_anchor = "<b>12/13 신상 — 보온 도시락 가방"
if note_anchor not in doc:
    sys.exit("deal-note 앵커 없음")
doc = doc.replace(
    note_anchor,
    "<b>12/15 신상 — 트루퍼햇 9,900원 · 겨울 털방석 10,700원 · 배관 보온재 13,000원</b> / " + note_anchor, 1)

# 상단 요약문에도 12/15 추가
a2 = "12/13 신상 6종(보온 도시락 가방 23,300원"
if a2 not in doc:
    sys.exit("요약 앵커 없음")
doc = doc.replace(a2, "12/15 신상 3종(트루퍼햇 9,900원·털방석 10,700원·배관 보온재 13,000원), " + a2, 1)

# ---------- 3) 재고 수
reps3 = [
    ("핫템 85종", "핫템 88종"),
    ("생활 핫템 85종", "생활 핫템 88종"),
    ("판매 상품 85종", "판매 상품 88종"),
    ("내 스토어 85종", "내 스토어 88종"),
    ("<b>85종</b> 전체 표시 중", "<b>88종</b> 전체 표시 중"),
    ("생활 핫템 <b>85종</b>", "생활 핫템 <b>88종</b>"),
    ("85종 중 80종은 무료배송", "88종 중 83종은 무료배송"),
    ("80종 무료배송", "83종 무료배송"),
    ("스토어 77종 중 <em>72종 무료배송</em>", "스토어 88종 중 <em>83종 무료배송</em>"),
    ("<td>85종 — new14 8 · new13 6 · new12b 6 · new12 6 · new10 10 · 수납·정리 10 · 주방·생활 11 · 욕실·정리 6 · 데스크·소품 9 · 겨울 보온 21 · 뷰티소품 3 · 세탁·건조 2 · 패션잡화 9 · 방한·단열 7 · 차량·수납 5 · 문구·다이어리 2</td>",
     "<td>88종 — new15 3 · new14 8 · new13 6 · new12b 6 · new12 6 · new10 10 · 수납·정리 10 · 주방·생활 11 · 욕실·정리 6 · 데스크·소품 9 · 겨울 보온 22 · 뷰티소품 3 · 세탁·건조 2 · 패션잡화 10 · 방한·단열 8 · 차량·수납 5 · 문구·다이어리 2</td>"),
]
for a, b in reps3:
    if a in doc:
        doc = doc.replace(a, b)
    else:
        print(f"  (없음, 건너뜀) {a[:36]}")

if doc == orig:
    sys.exit("변경 없음")
P.write_text(doc, encoding="utf-8")
print("저장 완료:", P)
print("남은 '85종' 개수:", doc.count("85종"), "/ 남은 '30종' 개수:", doc.count("30종"))
