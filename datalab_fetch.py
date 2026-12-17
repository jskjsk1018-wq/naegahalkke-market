#!/usr/bin/env python3
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
# 네이버 데이터랩 쇼핑인사이트 분야별 인기검색어 수집 (429 재시도 포함)
import json, sys, time, random, urllib.request, urllib.parse, http.cookiejar

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")
BASE = "https://datalab.naver.com/shoppingInsight/"
API = BASE + "getCategoryKeywordRank.naver"
CJ = http.cookiejar.CookieJar()
OPENER = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CJ))


def get(url, tries=12):
    for i in range(tries):
        req = urllib.request.Request(url, headers={
            "User-Agent": UA,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8",
            "Referer": BASE + "sCategory.naver",
        })
        try:
            with OPENER.open(req, timeout=25) as r:
                body = r.read().decode("utf-8", "replace")
                if r.status == 200:
                    return body
                print(f"  [{i+1}] HTTP {r.status}", file=sys.stderr)
        except urllib.error.HTTPError as e:
            print(f"  [{i+1}] HTTP {e.code}", file=sys.stderr)
        except Exception as e:
            print(f"  [{i+1}] {e}", file=sys.stderr)
        time.sleep(3 + random.random() * 3)
    return None


def post(data, tries=15):
    body = urllib.parse.urlencode(data).encode()
    for i in range(tries):
        req = urllib.request.Request(API, data=body, headers={
            "User-Agent": UA,
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "X-Requested-With": "XMLHttpRequest",
            "Accept": "application/json, text/javascript, */*; q=0.01",
            "Origin": "https://datalab.naver.com",
            "Referer": BASE + "sCategory.naver",
            "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8",
        })
        try:
            with OPENER.open(req, timeout=25) as r:
                txt = r.read().decode("utf-8", "replace")
                if r.status == 200 and txt.strip().startswith(("{", "[")):
                    return txt
                print(f"  [{i+1}] HTTP {r.status} {txt[:80]!r}", file=sys.stderr)
        except urllib.error.HTTPError as e:
            print(f"  [{i+1}] HTTP {e.code}", file=sys.stderr)
        except Exception as e:
            print(f"  [{i+1}] {e}", file=sys.stderr)
        time.sleep(3 + random.random() * 4)
    return None


CATS = [
    ("50000006", "식품"),
    ("50000008", "생활/건강"),
    ("50000003", "디지털/가전"),
    ("50000000", "패션의류"),
    ("50000001", "패션잡화"),
]

out = {}
print("GET page for cookies:", file=sys.stderr)
get(BASE + "sCategory.naver")
time.sleep(2)

for cid, name in CATS:
    print(f"POST {name}({cid})", file=sys.stderr)
    txt = post({"cid": cid, "timeUnit": "date",
                "startDate": "2026-11-07", "endDate": "2026-12-06",
                "page": "1", "count": "20"})
    out[cid] = {"name": name, "raw": txt}
    if txt:
        try:
            j = json.loads(txt)
            ranks = j.get("ranks") or []
            print(f"  ok: {len(ranks)} rows", file=sys.stderr)
            for r in ranks[:3]:
                print(f"    {r.get('rank')}. {r.get('keyword')}", file=sys.stderr)
        except Exception as e:
            print(f"  parse error {e}", file=sys.stderr)
    time.sleep(5)

with open(sys.argv[1] if len(sys.argv) > 1 else "/tmp/datalab_raw.json", "w") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("saved", file=sys.stderr)
