# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
import urllib.request, urllib.parse, re, http.cookiejar, gzip, sys, time, json
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
CJ=http.cookiejar.CookieJar(); OP=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CJ))
def fetch(url):
    req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept-Language":"ko-KR,ko;q=0.9","Referer":"https://www.domeggook.com/"})
    with OP.open(req,timeout=30) as r:
        raw=r.read()
        if r.headers.get("Content-Encoding")=="gzip": raw=gzip.decompress(raw)
        return raw.decode("euc-kr","replace")
fetch("https://www.domeggook.com/main/")
res={}
for kw in sys.argv[1:]:
    q=urllib.parse.quote(kw.encode('euc-kr'))
    h=fetch(f"https://www.domeggook.com/main/item/itemList.php?sfc=ttl&sf=ttl&sw={q}")
    total=re.search(r'총\s*(?:<[^>]+>\s*)*([\d,]+)\s*(?:<[^>]+>\s*)*개', h)
    items=[]
    for m in re.finditer(r'<li id="li(\d+)" class="col\d[^"]*">(.*?)</li>', h, flags=re.S):
        no, blob = m.group(1), m.group(2)
        tm=re.search(r'class="title[^"]*">([^<]+)</a>', blob)
        pm=re.search(r'class="amt">\s*<b>([\d,]+)</b>', blob)
        qty=re.search(r'class="unitQty">([^<]+)<', blob)
        deli=re.search(r'class="infoDeli">([^<]*)<b>([\d,]+)</b>', blob)
        if tm: items.append({"no":no,"title":tm.group(1).strip(),
                             "price": pm.group(1) if pm else None,
                             "minqty": qty.group(1) if qty else None,
                             "delivery": (deli.group(1).strip()+deli.group(2)+"원") if deli else None})
    res[kw]={"total": total.group(1) if total else None,"parsed":len(items),"items":items}
    print(f"### {kw}: total={res[kw]['total']} parsed={len(items)}")
    for it in items[:8]:
        print(f"  {it['no']} | {it['title'][:58]} | {it['price']} | {it['minqty']} | {it['delivery']}")
    time.sleep(3)
json.dump(res,open('.probe/dg_res.json','w'),ensure_ascii=False,indent=1)
