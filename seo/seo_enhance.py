#!/usr/bin/env python3
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""index.html 에 SEO·GEO 보강 블록을 넣는다 (반복 실행해도 중복되지 않는다).

넣는 것
1) <head> 메타: title·description·canonical·robots·OG(사이트명·로케일·이미지 alt)·twitter·theme-color·preconnect
2) JSON-LD(@graph): Organization(OnlineStore) · WebSite · WebPage · ItemList(전 상품) · FAQPage
3) 본문: 「한눈에 보기」 사실 표 + 「자주 묻는 질문」 + 「더 읽어보기」
4) 상품 카드의 href="#" 링크를 실제 스토어 링크로 교체
상품이 늘어난 뒤에도 `python3 seo/seo_enhance.py` 한 번이면 표·JSON-LD가 현재 index.html 기준으로 다시 만들어진다.
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
P = BASE / "index.html"
SITE = "https://jskjsk1018-wq.github.io/naegahalkke-market/"
STORE = "https://smartstore.naver.com/petttman"
ORG_NAME = "내가할게 마켓"
TODAY = date.today().isoformat()

HEAD_START = "<!-- SEO:GEO head (seo/seo_enhance.py 가 생성) -->"
HEAD_END = "<!-- /SEO:GEO head -->"
LD_START = "<!-- SEO:GEO json-ld -->"
LD_END = "<!-- /SEO:GEO json-ld -->"
CSS_START = "/* SEO:GEO css (seo/seo_enhance.py) */"
CSS_END = "/* /SEO:GEO css */"
ABOUT_START = "<!-- SEO:GEO about (seo/seo_enhance.py) -->"
ABOUT_END = "<!-- /SEO:GEO about -->"
FAQ_START = "<!-- SEO:GEO faq -->"
FAQ_END = "<!-- /SEO:GEO faq -->"

html = P.read_text(encoding="utf-8")


def txt(s: str) -> str:
    s = re.sub(r"<[^>]+>", " ", s)
    s = s.replace("&amp;", "&").replace("&#8212;", "—")
    return re.sub(r"\s+", " ", s).strip()


# ── 1) 상품 카드 파싱 ────────────────────────────────────────────────
grid_start = html.index('<div class="grid" id="storeGrid">')
grid_end = html.index("</section>", grid_start)
cards = re.findall(r"<article class=\"prod[^\"]*\"[^>]*>(.*?)</article>", html[grid_start:grid_end], re.S)
products = []
for c in cards:
    href = re.search(r'class="btn-buy" href="([^"]+)"', c)
    if not href or "/products/" not in href.group(1):
        continue  # 브랜드 비교 픽(외부 브랜드 페이지)은 ItemList 에서 제외
    name = re.search(r"<h3>(.*?)</h3>", c, re.S)
    price = re.search(r'class="now">([\d,]+)원', c)
    img = re.search(r'<img src="([^"]+)"', c)
    if not (name and price):
        continue
    products.append({
        "name": txt(name.group(1)),
        "price": int(price.group(1).replace(",", "")),
        "url": href.group(1),
        "image": img.group(1) if img else "",
    })

assert len(products) >= 40, f"상품 파싱 실패: {len(products)}"
prices = sorted(p["price"] for p in products)
pmin, pmax = prices[0], prices[-1]
cat_counts = re.findall(r'data-cat="([^"]+)" aria-pressed="false">([^<]+) <span class="n">(\d+)</span>', html)
catsum = " · ".join(f"{txt(c)} {n}" for c, _, n in cat_counts)

n_total = len(cards)
n_store = len(products)
free_ship = n_store - 5  # 낱개 양말 5종만 배송비 3,000원

TITLE = f"{ORG_NAME} | 온잇픽이 고른 생활 핫템 {n_store}종 · 무료배송"
DESC = (
    f"온잇픽(I'm on it)이 같은 가격대 후보를 3개 이상 비교하고 평점·리뷰·단점까지 확인해 고른 "
    f"생활 핫템 {n_store}종. 핫팩·겨울양말·수납·주방템 {pmin:,}원부터, {free_ship}종 무료배송. "
    f"반품 6,000원·교환 10,000원, 결제는 스마트스토어에서."
)

# ── 2) head 블록 ────────────────────────────────────────────────────
head_block = f"""{HEAD_START}
<title>{TITLE}</title>
<meta name="description" content="{DESC}">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<link rel="canonical" href="{SITE}">
<link rel="sitemap" type="application/xml" title="sitemap" href="sitemap.xml">
<meta name="theme-color" content="#FFCD4A">
<meta name="author" content="온잇픽 (I'm on it)">
<meta property="og:site_name" content="{ORG_NAME}">
<meta property="og:locale" content="ko_KR">
<meta property="og:title" content="{ORG_NAME} — 온잇픽이 고른 생활 핫템 {n_store}종">
<meta property="og:description" content="{free_ship}종 무료배송 · {pmin:,}원부터 · 반품 6,000원 · 교환 10,000원. 온잇픽이 직접 비교하고 단점까지 확인한 생활 핫템만 모았습니다.">
<meta property="og:image" content="{SITE}assets/og_1200x630.jpg">
<meta property="og:image:secure_url" content="{SITE}assets/og_1200x630.jpg">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{ORG_NAME} — 온잇픽이 고른 생활 핫템 {n_store}종">
<meta property="og:url" content="{SITE}">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{ORG_NAME} — 온잇픽이 고른 생활 핫템 {n_store}종">
<meta name="twitter:description" content="{free_ship}종 무료배송 · {pmin:,}원부터 · 반품 6,000원 · 교환 10,000원">
<meta name="twitter:image" content="{SITE}assets/og_1200x630.jpg">
<link rel="preconnect" href="https://shop-phinf.pstatic.net" crossorigin>
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
{HEAD_END}"""

if HEAD_START in html:
    html = re.sub(re.escape(HEAD_START) + r".*?" + re.escape(HEAD_END), head_block, html, flags=re.S)
else:
    old = re.search(r"<title>.*?<meta name=\"twitter:card\"[^>]*>", html, re.S)
    assert old, "head 원본 블록을 찾지 못했습니다"
    html = html[:old.start()] + head_block + html[old.end():]

# ── 3) JSON-LD ──────────────────────────────────────────────────────
faq = [
    ("배송비는 얼마인가요?",
     f"{n_store}종 중 {free_ship}종은 무료배송입니다. 1켤레 낱개 양말 5종만 배송비 3,000원이고, "
     "제주는 3,000원, 도서산간은 5,000원이 더 붙습니다. 10켤레 세트는 무료배송이라 낱개로 신어보고 세트로 가는 편이 개당 가격이 가장 쌉니다."),
    ("반품·교환 비용은 얼마인가요?",
     "반품은 6,000원, 교환은 10,000원입니다. 전 상품에 같은 기준을 적용하고 있습니다."),
    ("어디에서 결제하나요?",
     "이 홈페이지는 상품을 골라 보여주는 목록이고, 실제 결제는 스마트스토어 '내가할게 마켓'에서 합니다. "
     "각 상품의 '스토어에서 구매하기' 버튼이 그 상품 결제 페이지로 연결됩니다."),
    ("상품은 어떻게 고르나요?",
     "같은 가격대 후보를 3개 이상 놓고 스펙·구성·배송비를 비교하고, 평점과 리뷰 수, 4점 이상 비율을 함께 확인한 뒤 하나만 남깁니다. "
     "전기요금·짧은 전원선·비침 같은 단점도 먼저 적습니다."),
    ("광고나 제휴 링크가 있나요?",
     "없습니다. 대가성 광고와 제휴 링크는 넣지 않았고, 브랜드 비교 픽은 각 브랜드 공식 판매 페이지로만 연결합니다."),
    ("홈페이지 가격과 스마트스토어 가격이 같은가요?",
     "상품명과 판매가는 스토어와 같게 적고 있습니다. 다만 쿠폰·이벤트·재고에 따라 실제 결제 금액은 달라질 수 있어 "
     "최종 조건은 스토어 상품 페이지를 기준으로 합니다."),
    ("1켤레 1,500원 양말은 왜 배송비가 붙나요?",
     "낱개 양말은 1켤레 단위로 보내서 배송비 3,000원이 붙습니다. 1켤레만 사면 4,500원이지만, "
     "같은 양말 10켤레 세트(18,900~28,900원)는 무료배송이라 개당 1,890~2,890원꼴입니다."),
    ("문의는 어디로 하나요?",
     "스마트스토어 '내가할게 마켓'의 톡톡 상담, 또는 온잇픽 유튜브·블로그 댓글로 남겨주시면 확인하는 대로 답변드립니다."),
]

graph = [
    {
        "@type": ["Organization", "OnlineStore"],
        "@id": SITE + "#organization",
        "name": ORG_NAME,
        "alternateName": ["내가할게마켓", "온잇픽", "I'm on it", "IMONIT"],
        "url": SITE,
        "logo": {"@type": "ImageObject", "url": SITE + "assets/mark.png", "width": 512, "height": 512},
        "image": SITE + "assets/og_1200x630.jpg",
        "description": f"온잇픽(I'm on it)이 직접 비교하고 평점·리뷰·단점까지 확인한 생활 핫템 {n_store}종을 모아 스마트스토어로 연결하는 셀렉트숍입니다.",
        "sameAs": [
            "https://www.youtube.com/@onitpick",
            "https://clip.naver.com/@13gtjzaj2m",
            "https://blog.naver.com/jskjsk1018",
            "https://smart-life-pick.blogspot.com",
            STORE,
        ],
        "contactPoint": {
            "@type": "ContactPoint",
            "contactType": "고객 지원",
            "url": STORE,
            "availableLanguage": ["ko"],
        },
    },
    {
        "@type": "WebSite",
        "@id": SITE + "#website",
        "url": SITE,
        "name": ORG_NAME,
        "alternateName": "내가할게 마켓 · 온잇픽",
        "inLanguage": "ko-KR",
        "publisher": {"@id": SITE + "#organization"},
    },
    {
        "@type": "WebPage",
        "@id": SITE + "#webpage",
        "url": SITE,
        "name": TITLE,
        "description": DESC,
        "inLanguage": "ko-KR",
        "datePublished": "2026-12-07",
        "dateModified": TODAY,
        "isPartOf": {"@id": SITE + "#website"},
        "publisher": {"@id": SITE + "#organization"},
        "primaryImageOfPage": {"@type": "ImageObject", "url": SITE + "assets/og_1200x630.jpg"},
    },
    {
        "@type": "ItemList",
        "@id": SITE + "#productlist",
        "name": f"{ORG_NAME} 판매 상품 {n_store}종",
        "numberOfItems": n_store,
        "itemListOrder": "https://schema.org/ItemListOrderDescending",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": i,
                "item": {
                    "@type": "Product",
                    "name": p["name"],
                    "image": p["image"],
                    "url": p["url"],
                    "offers": {
                        "@type": "Offer",
                        "price": p["price"],
                        "priceCurrency": "KRW",
                        "availability": "https://schema.org/InStock",
                    },
                },
            }
            for i, p in enumerate(products, 1)
        ],
    },
    {
        "@type": "FAQPage",
        "@id": SITE + "#faq",
        "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in faq
        ],
    },
]

ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)
ld_block = f"{LD_START}\n<script type=\"application/ld+json\">\n{ld}\n</script>\n{LD_END}"

if LD_START in html:
    html = re.sub(re.escape(LD_START) + r".*?" + re.escape(LD_END), ld_block, html, flags=re.S)
else:
    html = html.replace("</head>", ld_block + "\n</head>", 1)

# ── 4) CSS ──────────────────────────────────────────────────────────
css_block = f"""{CSS_START}
  .about-sec{{padding:6px 0 2px}}
  .about-card{{background:var(--paper);border:1px solid var(--line);border-radius:var(--radius);
    box-shadow:var(--shadow-sm);padding:30px 30px 24px;margin-top:26px}}
  .about-card .sec-tag{{display:inline-block;margin-bottom:10px}}
  .about-card h2{{margin:0 0 10px;font-size:clamp(20px,2.4vw,26px);letter-spacing:-.02em;color:var(--navy)}}
  .about-lead{{margin:0 0 6px;font-size:15.5px;color:var(--ink)}}
  .about-lead b{{color:var(--navy)}}
  .facts{{width:100%;border-collapse:collapse;margin:16px 0 12px;font-size:14.5px}}
  .facts th{{width:104px;text-align:left;vertical-align:top;white-space:nowrap;font-weight:800;
    color:var(--navy);background:var(--cream);padding:11px 12px;border-bottom:1px solid var(--line)}}
  .facts td{{padding:11px 12px;border-bottom:1px solid var(--line);color:var(--ink)}}
  .facts tr:last-child th,.facts tr:last-child td{{border-bottom:0}}
  .about-note{{margin:4px 0 0;font-size:13.5px;color:var(--muted)}}
  .faq-wrap{{margin-top:22px;display:grid;gap:10px}}
  .faq-wrap details{{background:var(--paper);border:1px solid var(--line);border-radius:16px;
    box-shadow:var(--shadow-sm);padding:0 18px}}
  .faq-wrap summary{{cursor:pointer;list-style:none;position:relative;padding:15px 28px 15px 0;
    font-weight:700;color:var(--navy);font-size:15px}}
  .faq-wrap summary::-webkit-details-marker{{display:none}}
  .faq-wrap summary::after{{content:"+";position:absolute;right:2px;top:13px;font-weight:800;color:var(--yellow-deep)}}
  .faq-wrap details[open] summary::after{{content:"\\2013"}}
  .faq-wrap p{{margin:0 0 15px;font-size:14.5px;color:var(--ink)}}
  .readmore{{margin-top:22px;padding-top:18px;border-top:1px dashed var(--line)}}
  .readmore b{{display:block;margin-bottom:8px;font-size:14px;color:var(--navy)}}
  .readmore ul{{margin:0;padding-left:0;list-style:none;display:grid;gap:7px;font-size:14px}}
  .readmore a{{color:var(--navy-2);text-decoration:underline;text-decoration-color:var(--yellow);
    text-decoration-thickness:2px;text-underline-offset:3px}}
  .readmore a:hover{{color:var(--navy)}}
  @media (max-width:640px){{
    .about-card{{padding:22px 18px 18px;border-radius:18px}}
    .facts th{{display:block;width:auto;background:none;padding:10px 0 0;border-bottom:0;font-size:13px}}
    .facts td{{display:block;padding:2px 0 10px;border-bottom:1px solid var(--line);font-size:14px}}
    .facts tr:last-child td{{border-bottom:0}}
  }}
  {CSS_END}"""

if CSS_START in html:
    html = re.sub(re.escape(CSS_START) + r".*?" + re.escape(CSS_END), css_block, html, flags=re.S)
else:
    html = html.replace("</style>", css_block + "\n</style>", 1)

# ── 5) 한눈에 보기(정의 + 사실 표) ────────────────────────────────────
about_block = f"""{ABOUT_START}
  <section id="about" class="about-sec">
    <div class="wrap">
      <div class="about-card">
        <span class="sec-tag">한눈에 보기</span>
        <h2>내가할게 마켓은 어떤 곳인가요?</h2>
        <p class="about-lead"><b>내가할게 마켓</b>은 온잇픽(I'm on it)이 직접 비교한 생활 핫템 <b>{n_store}종</b>을 모아 스마트스토어로 연결하는 셀렉트숍입니다.
        같은 가격대 후보를 3개 이상 놓고 스펙·구성·배송비를 비교하고, 평점·리뷰 수·4점 이상 비율을 확인한 뒤 하나만 남깁니다.
        전기요금·짧은 전원선·비침 같은 단점도 먼저 적고, 대가성 광고나 제휴 링크는 넣지 않습니다.</p>
        <table class="facts">
          <caption class="sr">내가할게 마켓 요약 정보</caption>
          <tbody>
            <tr><th scope="row">운영</th><td>온잇픽(I'm on it) · 유튜브 쇼츠 · 네이버 클립 · 블로그를 함께 운영합니다.</td></tr>
            <tr><th scope="row">판매 상품</th><td>{n_store}종 — {catsum}</td></tr>
            <tr><th scope="row">가격대</th><td>{pmin:,}원 ~ {pmax:,}원 (대부분 15,900~27,900원)</td></tr>
            <tr><th scope="row">배송비</th><td>{free_ship}종 무료배송 · 낱개 양말 5종만 3,000원 (제주 +3,000원 / 도서산간 +5,000원)</td></tr>
            <tr><th scope="row">반품·교환</th><td>반품 6,000원 · 교환 10,000원</td></tr>
            <tr><th scope="row">결제</th><td>스마트스토어 「내가할게 마켓」에서 결제하고, 이 페이지는 상품을 고르는 목록입니다.</td></tr>
            <tr><th scope="row">상품 선정</th><td>같은 가격대 3개 이상 비교 · 평점·리뷰 검증 · 단점 공개</td></tr>
          </tbody>
        </table>
        <p class="about-note">가격·평점은 확인한 시점 기준입니다. 쿠폰·재고에 따라 실제 조건이 달라질 수 있어 최종 금액은 스토어 상품 페이지를 따릅니다.</p>
      </div>
    </div>
  </section>
  {ABOUT_END}"""

if ABOUT_START in html:
    html = re.sub(re.escape(ABOUT_START) + r".*?" + re.escape(ABOUT_END), about_block, html, flags=re.S)
else:
    anchor = '<div class="notice">'
    i = html.index(anchor)
    j = html.index("</div>", i) + len("</div>")
    html = html[:j] + "\n" + about_block + html[j:]

# ── 6) FAQ ─────────────────────────────────────────────────────────
faq_html = "".join(
    f'        <details><summary>{q}</summary><p>{a}</p></details>\n' for q, a in faq
)
faq_block = f"""{FAQ_START}
  <section id="faq">
    <div class="wrap">
      <div class="sec-head">
        <span class="sec-tag">FAQ</span>
        <h2>자주 묻는 질문</h2>
        <p>배송비·반품·결제처럼 사기 전에 확인하는 것만 모았습니다.</p>
      </div>
      <div class="faq-wrap">
{faq_html}      </div>
      <div class="readmore">
        <b>더 읽어보면 좋은 글 (생활혜택 노트)</b>
        <ul>
          <li><a href="https://smart-life-pick.blogspot.com/2026/12/winter-socks-material-guide.html" target="_blank" rel="noopener">겨울 방한 양말 소재 비교 — 면·울·통파일·아크릴 보온과 세탁 관리법</a></li>
          <li><a href="https://smart-life-pick.blogspot.com/2026/12/winter-condensation-mold-guide.html" target="_blank" rel="noopener">겨울 결로·곰팡이 — 문풍지·단열시트를 쓸 때 확인할 것</a></li>
          <li><a href="https://smart-life-pick.blogspot.com/2026/12/electricity-bill-save-10-2026.html" target="_blank" rel="noopener">전기요금 10% 아끼는 법 — 발난로·온열기 쓸 때 전력 계산</a></li>
        </ul>
      </div>
    </div>
  </section>
  {FAQ_END}"""

if FAQ_START in html:
    html = re.sub(re.escape(FAQ_START) + r".*?" + re.escape(FAQ_END), faq_block, html, flags=re.S)
else:
    html = html.replace("\n</main>", "\n" + faq_block + "\n</main>", 1)

# ── 7) h1 에 의미 보강(화면 변화 없음) ────────────────────────────────
# 여러 번 실행해도 sr 스팬이 쌓이지 않게, 쌓여 있으면 하나만 남기고 다시 넣는다.
SR = '<span class="sr"> — 온잇픽이 고른 생활 핫템 셀렉트숍</span>'
html = re.sub(
    r"(<h1>내가할게<br><span class=\"hl\">마켓</span>)(?:<span class=\"sr\">[^<]*</span>)*",
    r"\1" + SR,
    html, count=1,
)

# ── 8) href="#" 상품 링크 → 실제 스토어 링크 ───────────────────────────
html = html.replace(
    '<a class="btn-mine js-store-link" href="#" aria-disabled="true">내 스마트스토어 · 준비 중</a>',
    f'<a class="btn-mine js-store-link" href="{STORE}" target="_blank" rel="noopener nofollow">내 스마트스토어에서 보기</a>',
)

# ── 9) 상품 카드 안내 문구(JS 가 덮어쓰는 텍스트) 정정 ─────────────────
html = html.replace("a.textContent = '내 스마트스토어에서 사기';", "a.textContent = '내가할게 마켓 전체 보기';")

# ── 10) 푸터 링크에 FAQ 추가(내부 링크) ────────────────────────────────
if 'href="#faq"' not in html:
    html = html.replace(
        '<a href="#products">브랜드 비교 픽</a>',
        '<a href="#products">브랜드 비교 픽</a>\n        <a href="#faq">자주 묻는 질문</a>',
        1,
    )

# ── 11) 푸터에 최신 갱신일 + 블로그 링크 ───────────────────────────────
# 반복 실행 시 '최종 업데이트'가 쌓이지 않도록 기존 것을 모두 지우고 하나만 넣는다.
html = re.sub(r"(?: · 최종 업데이트 <time[^>]*>[^<]*</time>)+", "", html)
html = html.replace("© 2026 장성국 (Seongguk Jang) · 내가할게 마켓", f'© 2026 장성국 (Seongguk Jang) · 내가할게 마켓 · 최종 업데이트 <time datetime="{TODAY}">{TODAY}</time>')
html = re.sub(r"(?: · 최종 업데이트 <time[^>]*>[^<]*</time>){2,}", f' · 최종 업데이트 <time datetime="{TODAY}">{TODAY}</time>', html)

P.write_text(html, encoding="utf-8")

# ── 12) robots.txt · sitemap.xml ───────────────────────────────────────
robots = f"""User-agent: *
Allow: /

Sitemap: {SITE}sitemap.xml
"""
(BASE / "robots.txt").write_text(robots, encoding="utf-8")

# 매거진 글은 magazine/build_magazine.py 가 만든 목록을 그대로 이어 붙인다(지워지지 않게).
mag_urls = []
mag_posts = BASE / "magazine" / "posts.json"
if mag_posts.exists():
    import json as _json
    _mz = _json.loads(mag_posts.read_text(encoding="utf-8"))
    _b = _mz["site"]["base"].rstrip("/") + "/"
    _items = sorted(_mz["posts"], key=lambda p: p["date"], reverse=True)
    if _items:
        mag_urls.append((f"{_b}magazine/", _items[0]["date"], "daily", "0.9"))
        mag_urls += [(f"{_b}magazine/{p['slug']}.html", p["date"], "weekly", "0.8") for p in _items]

sitemap = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>{SITE}</loc>
    <lastmod>{TODAY}</lastmod>
    <changefreq>daily</changefreq>
    <priority>1.0</priority>
  </url>
"""
for _u, _m, _c, _pr in mag_urls:
    sitemap += (f"  <url>\n    <loc>{_u}</loc>\n    <lastmod>{_m}</lastmod>\n"
                f"    <changefreq>{_c}</changefreq>\n    <priority>{_pr}</priority>\n  </url>\n")
sitemap += "</urlset>\n"
(BASE / "sitemap.xml").write_text(sitemap, encoding="utf-8")

print(f"ok: 상품 {n_store}종 · 가격 {pmin:,}~{pmax:,}원 · FAQ {len(faq)}개 · {P}")
