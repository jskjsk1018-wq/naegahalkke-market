#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""매거진 「겨울 특가」 글 24종 → 30종 (12/13 신상 6종 추가)."""
import json

P = "/workspace/work/site_publish/magazine/winter-deal-12.html"
WD = "/workspace/work/naegahalkke_market/new_items_1213"
pack = {p["rank"]: p for p in json.load(open(f"{WD}/registration_ready_1213.json"))["products"]}
deals = {r["originProductNo"]: r for r in json.load(open(f"{WD}/nomargin_1213_log.json"))["rows"]}
reg = {r["rank"]: r for r in json.load(open(f"{WD}/registered.json"))}

SHORT = {1: "보온 도시락 가방 2단 런치백", 2: "LED 테이블 미니트리 20cm 2개 세트",
         3: "원터치 난방텐트 1인", 4: "경량 패딩조끼 브이넥 200g",
         5: "도시형 아이젠 4P", 6: "겨울 기모 핸들커버 38cm"}

html = open(P, encoding="utf-8").read()
assert "30종" not in html

rows = []
for r in range(1, 7):
    p = pack[r]
    d = deals[reg[r]["verify"]["originProductNo"]]
    off = p["price"] - d["breakeven"]
    rows.append(f'<tr><th>{SHORT[r]} (12/13 신상)</th><td>{p["price"]:,} → <b>{d["breakeven"]:,}원</b> · {off:,}원 할인</td></tr>')

anchor = '<div class="fact"><table><tbody>'
assert anchor in html
html = html.replace(anchor, anchor + "".join(rows), 1)

html = html.replace("24종", "30종")
html = html.replace("12월 12일 겨울·생활 신상 12종이 추가되어 30종입니다.",
                    "12월 13일 신상 6종과 12월 12일 겨울·생활 신상 12종이 추가되어 30종입니다.")
html = html.replace("(12월 12일 신상 12종 포함)", "(12월 13일 신상 6종·12월 12일 신상 12종 포함)")
html = html.replace("(12월 12일 1·2차 신상 12종 포함)", "(12월 13일 신상 6종, 12월 12일 1·2차 신상 12종 포함)")
html = html.replace("<li>정가 대비 할인액이 3,500원에서 11,300원입니다(신상 12종은 4,500~8,500원)</li>",
                    "<li>정가 대비 할인액이 3,500원에서 11,300원입니다(12/13 신상 6종은 4,700~9,000원, 12/12 신상 12종은 4,500~8,300원)</li>")
html = html.replace("12/12 2차 신상 6종은 할인액이 4,500~8,300원입니다.",
                    "12/13 신상 6종은 할인액이 4,700~9,000원입니다. 난방텐트(9,000원)·보온 도시락 가방(6,600원)·기모 핸들커버(6,100원)처럼 겨울에 바로 쓰는 물건부터 보셔도 좋습니다.")
html = html.replace('"dateModified": "2026-12-12"', '"dateModified": "2026-12-13"')

open(P, "w", encoding="utf-8").write(html)
print("patched magazine", len(html))
