#!/usr/bin/env python3
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""도매매(도매꾹) 공개 검색 + 상품 상세 파서.

사용:
  python3 domeggook_probe.py search 키워드1 키워드2 ...
      -> .probe/search_<n>.json  (키워드별 상품목록)
  python3 domeggook_probe.py detail 52254008 69516882 ...
      -> .probe/detail_<no>.json (재고/배송/원산지/이미지사용여부/사업자구분/출고지)

로그인 없이 볼 수 있는 공개 페이지만 사용한다. 요청 간 2~4초 대기.
"""
import sys, os, re, json, time, random, gzip, urllib.request, urllib.parse, http.cookiejar

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")
CJ = http.cookiejar.CookieJar()
OP = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CJ))
ROOT = os.path.dirname(os.path.abspath(__file__))
PROBE = os.path.join(ROOT, ".probe")
os.makedirs(PROBE, exist_ok=True)


def fetch(url, ref="https://www.domeggook.com/"):
    for i in range(4):
        req = urllib.request.Request(url, headers={
            "User-Agent": UA, "Accept-Language": "ko-KR,ko;q=0.9", "Referer": ref})
        try:
            with OP.open(req, timeout=30) as r:
                raw = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    raw = gzip.decompress(raw)
                return raw.decode("euc-kr", "replace")
        except Exception as e:
            print(f"  retry {i+1}: {e}", file=sys.stderr)
            time.sleep(2 + random.random() * 3)
    return ""


def text_of(html):
    h = re.sub(r"<script.*?</script>", " ", html, flags=re.S)
    h = re.sub(r"<style.*?</style>", " ", h, flags=re.S)
    h = re.sub(r"<[^>]+>", " ", h)
    return re.sub(r"\s+", " ", h).strip()


def search(kw):
    q = urllib.parse.quote(kw.encode("euc-kr"))
    h = fetch(f"https://www.domeggook.com/main/item/itemList.php?sfc=ttl&sf=ttl&sw={q}",
              ref="https://www.domeggook.com/main/")
    total = re.search(r"총\s*(?:<[^>]+>\s*)*([\d,]+)\s*(?:<[^>]+>\s*)*개", h)
    items = []
    for m in re.finditer(r'<li id="li(\d+)"[^>]*>(.*?)</li>', h, flags=re.S):
        no, blob = m.group(1), m.group(2)
        tm = re.search(r'class="title">([^<]+)</a>', blob)
        if not tm:
            continue
        pm = re.search(r'class="amt">\s*<b>([\d,]+)</b>', blob)
        qty = re.search(r"최소\s*<b>(\d+)</b>", blob)
        deli = re.search(r'class="infoDeli">([^<]*)<b>([\d,]+)</b>', blob)
        nick = re.search(r'class="id">\(([^)]+)\)', blob)
        subs = re.findall(r"<li>([^<]+)</li>", re.sub(r'<ul class="subinfo">|</ul>', "", blob))
        items.append({
            "no": no,
            "title": re.sub(r"\s+", " ", tm.group(1)).strip(),
            "price": int(pm.group(1).replace(",", "")) if pm else None,
            "minqty": int(qty.group(1)) if qty else 1,
            "delivery": (int(deli.group(2).replace(",", "")) if deli else None),
            "deli_text": (deli.group(1).strip() if deli else None),
            "seller": nick.group(1) if nick else None,
            "tags": subs,
        })
    print(f"### {kw}: total={total.group(1) if total else '?'} parsed={len(items)}")
    for it in items[:12]:
        p = f"{it['price']:,}" if it["price"] else "?"
        print(f"  {it['no']} | {it['title'][:56]} | {p} | 최소{it['minqty']} | 배송{it['delivery']}")
    return {"keyword": kw, "total": total.group(1) if total else None, "items": items}


def detail(no):
    h = fetch(f"https://www.domeggook.com/{no}", ref="https://www.domeggook.com/")
    t = text_of(h)
    with open(os.path.join(PROBE, f"view_{no}.html"), "w") as f:
        f.write(h)
    d = {"no": no, "len": len(h)}
    m = re.search(r"상품명\s*:\s*(\d+)|상품번호\s*:\s*(\d+)", t)
    title = re.search(r"<title>([^<|]+)", h)

    def grab(pat, cast=str):
        mm = re.search(pat, t)
        return cast(mm.group(1).replace(",", "")) if mm else None

    d["title"] = (title.group(1).strip() if title else None)
    body_title = re.search(r"/ (\d{6,})", t)
    d["item_no"] = body_title.group(1) if body_title else None
    d["price"] = grab(r"최소구매수량\s*(\d+)\s*개") and None  # placeholder
    # 상품 요약 영역: "상품명 ... 2,700 원"
    m = re.search(r"총 수량 \d+ 개 적용단가 원.*?수량 단가 \d+ ~ ([\d,]+)", t)
    if m:
        d["price"] = int(m.group(1).replace(",", ""))
    if d["price"] is None:
        m = re.search(r"최소구매수량 (\d+) 개.*?([\d,]+) 원 쿠폰받기", t)
        if m:
            d["price"] = int(m.group(2).replace(",", ""))
    d["minqty"] = grab(r"최소구매수량\s*(\d+)\s*개", int)
    d["stock"] = grab(r"재고수량\s*([\d,]+)\s*개?", int)
    d["origin"] = (re.search(r"원산지\s*(\S+(?:\s*/\s*\S+)*?)\s*(?:옵션선택|총 상품금액)", t).group(1)
                   if re.search(r"원산지\s*(\S+(?:\s*/\s*\S+)*?)\s*(?:옵션선택|총 상품금액)", t) else None)
    d["delivery"] = (re.search(r"배송금액\s*([^재]+?)(?:재고수량|추가배송비)", t).group(1).strip()
                     if re.search(r"배송금액\s*([^재]+?)(?:재고수량|추가배송비)", t) else None)
    d["ship_from"] = (re.search(r"출고지\s*([^\s]+(?:\s+[^\s]+){0,4})", t).group(1)
                      if re.search(r"출고지\s*([^\s]+(?:\s+[^\s]+){0,4})", t) else None)
    d["image_use"] = (re.search(r"상세설명 이미지 사용여부\s*(사용허용|사용불가|사용제한)", t).group(1)
                      if re.search(r"상세설명 이미지 사용여부\s*(사용허용|사용불가|사용제한)", t) else None)
    d["tax"] = (re.search(r"사업자구분\s*(일반과세자|간이과세자|면세)[^)]*", t).group(0)
                if re.search(r"사업자구분\s*(일반과세자|간이과세자|면세)[^)]*", t) else None)
    d["seller"] = (re.search(r"공급사명\s*(\S+(?:\s\S+)?)\s*\(([^)]+)\)", t).groups()
                   if re.search(r"공급사명\s*(\S+(?:\s\S+)?)\s*\(([^)]+)\)", t) else None)
    d["ships"] = (re.search(r"배송정보\s*(\S+(?:\s+\S+)?)\s*\(?평균출고일\s*([\d.]+)", t).groups()
                  if re.search(r"배송정보\s*(\S+(?:\s+\S+)?)\s*\(?평균출고일\s*([\d.]+)", t) else None)
    d["consign"] = ("위탁" in t)
    print(json.dumps(d, ensure_ascii=False))
    return d


if __name__ == "__main__":
    mode = sys.argv[1]
    outs = {}
    if mode == "search":
        for kw in sys.argv[2:]:
            outs[kw] = search(kw)
            time.sleep(2 + random.random() * 2)
        path = os.path.join(PROBE, f"search_{int(time.time())}.json")
        json.dump(outs, open(path, "w"), ensure_ascii=False, indent=1)
        print("saved", path)
    elif mode == "detail":
        for no in sys.argv[2:]:
            outs[no] = detail(no)
            time.sleep(2 + random.random() * 2)
        path = os.path.join(PROBE, f"detail_{int(time.time())}.json")
        json.dump(outs, open(path, "w"), ensure_ascii=False, indent=1)
        print("saved", path)
