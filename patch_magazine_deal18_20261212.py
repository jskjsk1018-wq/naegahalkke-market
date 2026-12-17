#!/usr/bin/env python3
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""매거진 「겨울 특가」 글을 12종 → 18종(12/12 신상 6종 추가)으로 갱신.

posts.json 만 고치고 build_magazine.py 로 다시 그린다. 실패 시 아무것도 저장하지 않는다.
"""
import json
import sys
from pathlib import Path

P = Path("/workspace/work/site_publish/magazine/posts.json")
raw = P.read_text(encoding="utf-8")
data = json.loads(raw)

post = next((x for x in data["posts"] if x["slug"] == "winter-deal-12"), None)
if post is None:
    sys.exit("winter-deal-12 글 없음")

NEW_ROWS = [
    ["융털 기모 레깅스 2개 세트 (12/12 신상)", "17,900 → <b>9,400원</b> · 8,500원 할인"],
    ["극세사 변기시트 커버 6개 세트 (12/12 신상)", "16,900 → <b>10,000원</b> · 6,900원 할인"],
    ["자석 성에방지커버 2개 세트 (12/12 신상)", "16,900 → <b>10,000원</b> · 6,900원 할인"],
    ["스마트폰 터치 방한장갑 3켤레 세트 (12/12 신상)", "15,900 → <b>10,700원</b> · 5,200원 할인"],
    ["3D 입체 방한마스크 3개 세트 (12/12 신상)", "14,900 → <b>9,700원</b> · 5,200원 할인"],
    ["양털 깔창 7켤레 세트 (12/12 신상)", "15,900 → <b>9,200원</b> · 6,700원 할인"],
]

# 1) 머리말·요약
post["title"] = "겨울 특가 18종 총정리 | 12월 14일까지 원가 수준 가격표 (물주머니·핫팩·문풍지·신상 6종)"
post["seoTitle"] = "겨울 특가 18종 가격표 | 12월 14일까지 원가 수준 (2026)"
post["excerpt"] = ("12월 11일부터 14일 23:59까지 내가할게 마켓의 겨울·생활 18종(12월 12일 신상 6종 포함)을 "
                   "원가 수준으로 내렸습니다. 정가와 특가, 할인액을 한 표에 정리하고 무엇부터 담으면 좋은지 순서대로 적었습니다.")
post["date"] = "2026-12-12"

# 2) 본문 카운트·문장
s0 = post["sections"][0]
s0["paras"][0] = s0["paras"][0].replace("겨울·생활용품 12종", "겨울·생활용품 18종")
s0["paras"][1] = s0["paras"][1].replace("12종 모두 정가로", "18종 모두 정가로")
s0["paras"].insert(1, "12월 12일 겨울 신상 6종(융털 기모 레깅스·자석 성에방지커버·극세사 변기시트·양털 깔창·"
                        "터치 방한장갑·3D 방한마스크)을 같은 조건으로 더했습니다. 신상 6종 특가는 9,200~10,700원입니다.")

# 3) 가격표
tbl = next(s for s in post["sections"] if s.get("h") == "12종 가격표")
tbl["h"] = "18종 가격표"
tbl["rows"].extend(NEW_ROWS)
tbl["note"] = ("표의 특가는 12월 14일 23:59까지 적용됩니다. 12월 12일 겨울 신상 6종이 추가되어 18종입니다. "
               "결제 화면에 표시되는 금액이 최종 금액입니다.")

# 4) 장단점·맺음말·FAQ
pc = next(s for s in post["sections"] if "pros" in s)
pc["pros"][0] = "18종 모두 무료배송입니다"
pc["pros"][2] = "정가 대비 할인액이 3,500원에서 11,300원입니다(신상 6종은 5,200~8,500원)"
more = post["sections"][-1]
more["paras"][0] = more["paras"][0].replace("12종 가운데", "18종 가운데")
more["paras"][1] = "정가와 특가, 배송·반품 조건은 12월 12일 갱신 기준입니다. 결제 전에 스토어 상품 페이지에서 한 번 더 확인하십시오."
for f in post["faq"]:
    f["a"] = f["a"].replace("12종 모두 정가로", "18종 모두 정가로").replace("12종을 한 번에", "18종을 한 번에")
post["tags"] = list(dict.fromkeys(post["tags"] + ["겨울신상", "성에방지커버", "기모레깅스"]))

# 5) 남은 '12종' 점검
left = json.dumps(post, ensure_ascii=False).count("12종")
print("남은 '12종' 표기:", left)

data["posts"] = [p for p in data["posts"] if p["slug"] != "winter-deal-12"] + [post]
P.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
print("posts.json 갱신 완료:", post["title"])
