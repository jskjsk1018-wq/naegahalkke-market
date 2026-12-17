#!/usr/bin/env python3
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""index.html 49종 반영 검증 — 카드/카운트/링크/태그 밸런스/칩/문구 + 대표이미지 HTTP 200"""
import re
import sys
import time
from collections import Counter
from html.parser import HTMLParser

import requests

P = "/workspace/work/naegahalkke_market/index.html"
html = open(P).read()
ok = True


def chk(cond, msg):
    global ok
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        ok = False


# 1) 태그 밸런스
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "param", "source", "track", "wbr"}


class Bal(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.errs = []

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack:
            self.errs.append(f"extra </{tag}>")
            return
        if self.stack[-1] == tag:
            self.stack.pop()
        else:
            self.errs.append(f"mismatch </{tag}> vs <{self.stack[-1]}>")
            if tag in self.stack:
                while self.stack and self.stack[-1] != tag:
                    self.stack.pop()
                if self.stack:
                    self.stack.pop()


b = Bal()
b.feed(html)
chk(not b.errs and not b.stack, f"HTML 태그 밸런스 (errs={b.errs[:3]}, open={b.stack[:5]})")

# 2) 카드
gs = html.index('<div class="grid" id="storeGrid">')
ge = html.index('      </div>\n    </div>\n  </section>', gs)
block = html[gs:ge]
arts = re.findall(r'<article class="prod([^"]*)"((?: data-[a-z]+="[^"]*")*)>', block)


def attr(attrs, name):
    m = re.search(rf'data-{name}="([^"]*)"', attrs)
    return m.group(1) if m else ""


links = re.findall(r'smartstore\.naver\.com/petttman/products/(\d+)', block)
chk(len(arts) == 49, f"카드 {len(arts)}장")
chk(len(links) == 49, f"구매 링크 {len(links)}개")
chk(len(set(links)) == 49, f"구매 링크 중복 0 (중복제거 {len(set(links))})")
cats = Counter(attr(a, "cat") for _, a in arts)
chk(sum(attr(a, "hot") == "1" for _, a in arts) == 16, "data-hot=1 16장")
chk(sum(attr(a, "winter") == "1" for _, a in arts) == 18, "data-winter=1 18장")
chk(sum(attr(a, "socks") == "1" for _, a in arts) == 5, "data-socks=1 5장")
chk(sum(attr(a, "bait") == "1" for _, a in arts) == 5, "data-bait=1 5장")
chk(cats["겨울 보온"] == 18, f"겨울 보온 {cats['겨울 보온']}개")
chk(sum(cats.values()) == 49, "카테고리 합계 49")

# 3) 칩 숫자 = 실제 카드 수
chips = re.findall(r'<button type="button"[^>]*data-cat="([^"]+)"[^>]*>(.*?)</button>', html)
chk(len(chips) == 15, f"칩 {len(chips)}개 (특수 4 + 카테고리 10 + 전체 1)")
want = {"all": 49, "hot": 16, "winter": 18, "bait": 5, "socks": 5}
for cat, label in chips:
    text = " ".join(re.sub(r"<[^>]+>", " ", label).split())
    if cat in want:
        chk(str(want[cat]) in text, f"칩 [{text}] = {want[cat]}")
    else:
        chk(f" {cats[cat]}" in text, f"칩 [{text}] = {cats[cat]}")

# 4) 잔여 옛 숫자
for old in ("39종", "31종"):
    chk(old not in html, f"옛 문구 '{old}' 0건")
chk(html.count("44종") == 1 and "나머지 44종은 무료배송" in html,
    f"'44종' 문구는 무료배송 44종 설명 1건만 ({html.count('44종')}건)")
chk(html.count("49종") >= 6, f"'49종' 문구 {html.count('49종')}건")
chk("13종" in html, "'13종'(무료배송 13종) 표기 유지")
chk("겨울 핫템 13종" not in html, "옛 '겨울 핫템 13종' 0건")

# 5) 배너 파일 참조
for a in ("assets/winter_hot_1920x400.jpg", "assets/winter_hot_750x600.jpg",
          "assets/hot_today_1920x400.jpg", "assets/hot_today_750x600.jpg"):
    chk(a in html, "참조 " + a)

# 6) 맨 앞 5장 = 낱개 양말
first5 = [int(x) for x in re.findall(r'products/(\d+)"', block)[:5]]
chk(first5 == [13935701130, 13935701395, 13935701569, 13935701814, 13935702139],
    f"맨 앞 5장이 낱개 양말: {first5}")
chk("products/13935701130" in block and "products/13935702139" in block, "낱개 5종 링크 존재")

# 7) JS 셀렉터
chk("dataset.bait" in html and "js-bait-jump" in html, "필터 JS 낱개 지원")

# 8) 대표이미지 HTTP 200 (CDN만 — 49장 전수)
srcs = re.findall(r'<img src="(https://shop-phinf\.pstatic\.net/[^"]+)"', block)
chk(len(srcs) == 49, f"CDN 대표이미지 {len(srcs)}개")
bad = []
s = requests.Session()
for u in srcs:
    for attempt in range(3):
        try:
            r = s.get(u, stream=True, timeout=20)
            code = r.status_code
            r.close()
            break
        except Exception as e:  # noqa: BLE001
            code = f"ERR {e}"
            time.sleep(1.5)
    if code != 200:
        bad.append((u, code))
    time.sleep(0.15)
chk(not bad, f"대표이미지 HTTP 200 {len(srcs) - len(bad)}/{len(srcs)}" + (f" — 실패 {bad}" if bad else ""))

print("RESULT", "OK" if ok else "NG")
sys.exit(0 if ok else 1)
