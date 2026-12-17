# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
import json, sys, time, random, urllib.request, urllib.parse, http.cookiejar
UA=("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")
BASE="https://datalab.naver.com/shoppingInsight/"; API=BASE+"getCategoryKeywordRank.naver"
CJ=http.cookiejar.CookieJar(); OP=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CJ))
def get(url,tries=10):
    for i in range(tries):
        req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept-Language":"ko-KR,ko;q=0.9"})
        try:
            with OP.open(req,timeout=25) as r:
                if r.status==200: return r.read().decode("utf-8","replace")
        except urllib.error.HTTPError as e: print(f"  g{i+1} {e.code}",file=sys.stderr)
        except Exception as e: print(f"  g{i+1} {e}",file=sys.stderr)
        time.sleep(3+random.random()*3)
    return None
def post(data,tries=15):
    body=urllib.parse.urlencode(data).encode()
    for i in range(tries):
        req=urllib.request.Request(API,data=body,headers={"User-Agent":UA,"Content-Type":"application/x-www-form-urlencoded; charset=UTF-8","X-Requested-With":"XMLHttpRequest","Accept":"application/json, text/javascript, */*; q=0.01","Origin":"https://datalab.naver.com","Referer":BASE+"sCategory.naver","Accept-Language":"ko-KR,ko;q=0.9"})
        try:
            with OP.open(req,timeout=25) as r:
                t=r.read().decode("utf-8","replace")
                if r.status==200 and t.strip().startswith("{"): return t
                print(f"  p{i+1} {r.status}",file=sys.stderr)
        except urllib.error.HTTPError as e: print(f"  p{i+1} {e.code}",file=sys.stderr)
        except Exception as e: print(f"  p{i+1} {e}",file=sys.stderr)
        time.sleep(3+random.random()*4)
    return None
start,end,outp=sys.argv[1],sys.argv[2],sys.argv[3]
CATS=[("50000006","식품"),("50000008","생활/건강"),("50000003","디지털/가전"),("50000000","패션의류"),("50000001","패션잡화")]
get(BASE+"sCategory.naver"); time.sleep(2)
out={}
for cid,name in CATS:
    print("POST",name,file=sys.stderr)
    t=post({"cid":cid,"timeUnit":"date","startDate":start,"endDate":end,"page":"1","count":"20"})
    out[cid]={"name":name,"start":start,"end":end,"raw":t}
    if t:
        j=json.loads(t); print("  ",j.get("range"),len(j.get("ranks") or []),"rows",file=sys.stderr)
    time.sleep(4)
json.dump(out,open(outp,"w"),ensure_ascii=False,indent=1); print("saved",outp,file=sys.stderr)
