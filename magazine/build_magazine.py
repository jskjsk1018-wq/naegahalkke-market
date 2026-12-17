#!/usr/bin/env python3
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""내가할게 마켓 홈페이지 「매거진」 탭을 posts.json 하나로 다시 그린다.

하는 일 (몇 번을 실행해도 결과가 같다)
1) magazine/<slug>.html  — 글 페이지 (본문·사진·구매 버튼·표·FAQ·JSON-LD)
2) magazine/index.html   — 매거진 목록
3) index.html(홈)        — 상단 메뉴 '매거진' 링크 + 매거진 미리보기 섹션 + 푸터 링크
4) sitemap.xml           — 홈 + 매거진 목록 + 각 글

쓰는 법
    python3 magazine/build_magazine.py
새 글을 넣을 때는 magazine/posts.json 의 posts 배열에 항목을 하나 더하고
사진을 magazine/img/ 에 넣은 뒤 위 명령을 한 번 실행한다.
"""
from __future__ import annotations

import html as H
import json
import re
import sys
from datetime import date
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent          # 저장소 루트
MZ = BASE / "magazine"
DATA = MZ / "posts.json"
CSS_HREF = "assets/magazine.css"

HOME_START = "<!-- MAGAZINE:HOME:START (magazine/build_magazine.py 가 생성) -->"
HOME_END = "<!-- /MAGAZINE:HOME:END -->"
MOTAG = "<!-- MAGAZINE:MOBILE-NAV -->"
MOTAG_END = "<!-- /MAGAZINE:MOBILE-NAV -->"
CSSMK_START = "<!-- MAGAZINE:CSS:START (magazine/build_magazine.py 가 생성) -->"
CSSMK_END = "<!-- /MAGAZINE:CSS:END -->"

data = json.loads(DATA.read_text(encoding="utf-8"))
SITE = data["site"]
BASE_URL = SITE["base"].rstrip("/") + "/"
STORE = SITE["store"]
BRAND = SITE["brand"]
CHANNEL = SITE["channel"]
posts = sorted(data["posts"], key=lambda p: p["date"], reverse=True)

for p in posts:
    for key in ("slug", "date", "title", "seoTitle", "excerpt", "thumb", "product", "sections"):
        if key not in p:
            sys.exit(f"posts.json: '{p.get('slug','?')}' 에 {key} 가 없습니다")
    if not (BASE / "magazine" / p["thumb"]).exists():
        sys.exit(f"posts.json: 대표 이미지가 없습니다 → magazine/{p['thumb']}")


def esc(s: str) -> str:
    return H.escape(s, quote=True)


def ko_date(iso: str) -> str:
    y, m, d = iso.split("-")
    return f"{int(y)}년 {int(m)}월 {int(d)}일"


def read_minutes(post: dict) -> int:
    text = post["title"] + post["excerpt"]
    for s in post["sections"]:
        text += s.get("h", "")
        text += " ".join(s.get("paras", []))
        text += " ".join(s.get("pros", [])) + " ".join(s.get("cons", []))
        text += " ".join(" ".join(r) for r in s.get("rows", []))
    for f in post.get("faq", []):
        text += f["q"] + f["a"]
    n = len(re.sub(r"<[^>]+>", "", text))
    return max(3, round(n / 480))


def abs_url(path: str) -> str:
    return BASE_URL + path.lstrip("/")


# ────────────────────────────────────────────────────────────── 머리말
def head(post: dict | None, *, title: str, desc: str, canon: str, image: str,
         og_type: str, extra_ld: list[dict], tags: list[str] | None = None,
         back_href: str = "index.html", back_label: str = "← 매거진 목록") -> str:
    og_image = abs_url(image)
    tag_meta = "".join(f'\n<meta property="article:tag" content="{esc(t)}">' for t in (tags or []))
    ld = "\n".join(
        '<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + "</script>"
        for x in extra_ld
    )
    publish = ""
    if post:
        publish = (
            f'\n<meta property="article:published_time" content="{post["date"]}T09:00:00+09:00">'
            f'\n<meta property="article:modified_time" content="{post["date"]}T09:00:00+09:00">'
            f'\n<meta property="article:section" content="{esc(post["category"])}">'
        )
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<link rel="canonical" href="{canon}">
<meta name="theme-color" content="#FFCD4A">
<meta name="author" content="{esc(CHANNEL)}">
<meta property="og:site_name" content="{esc(BRAND)} 매거진">
<meta property="og:locale" content="ko_KR">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{og_image}">
<meta property="og:image:secure_url" content="{og_image}">
<meta property="og:image:width" content="780">
<meta property="og:image:height" content="780">
<meta property="og:image:alt" content="{esc(title)}">
<meta property="og:url" content="{canon}">{publish}{tag_meta}
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{og_image}">
<link rel="icon" href="../assets/favicon.png">
<link rel="apple-touch-icon" href="../assets/favicon.png">
<link rel="stylesheet" as="style" crossorigin href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="{CSS_HREF}">
{ld}
</head>
<body>
<a class="sr" href="#main">본문 바로가기</a>
<header class="site">
  <div class="wrap bar">
    <a class="brand" href="../index.html">
      <img src="../assets/mark.png" alt="{esc(BRAND)} 로고">
      <span>{esc(BRAND)}<small>MAGAZINE · I'M ON IT</small></span>
    </a>
    <a class="back" href="{back_href}">{back_label}</a>
    <a class="pill" href="{STORE}" target="_blank" rel="noopener nofollow">스마트스토어 가기</a>
  </div>
</header>
<main id="main">
"""


FOOTER = f"""</main>
<footer class="site">
  <div class="wrap">
    <div class="f-top">
      <div class="f-brand">
        <img src="../assets/mark.png" alt="">
        <div><strong>{esc(BRAND)}</strong><span>MAGAZINE · {esc(CHANNEL)}</span></div>
      </div>
      <div class="f-links">
        <a href="../index.html">쇼핑 홈</a>
        <a href="index.html">매거진</a>
        <a href="{STORE}" target="_blank" rel="noopener nofollow">스마트스토어</a>
        <a href="https://www.youtube.com/@onitpick" target="_blank" rel="noopener">유튜브</a>
        <a href="https://blog.naver.com/jskjsk1018" target="_blank" rel="noopener">블로그</a>
      </div>
    </div>
    <div class="f-bot">
      <span>이 페이지의 상품은 {esc(BRAND)}({esc(STORE)})에서 판매 중이며, 결제·배송·반품은 스마트스토어에서 처리됩니다.</span>
      <span>가격·구성은 글 작성 시점 기준이며, 실제 판매 조건은 스토어 상품 페이지를 따릅니다. 사진은 공급사 상세 이미지입니다.</span>
      <span>© 2026 장성국 (Seongguk Jang) · {esc(BRAND)} · 매거진 최종 갱신 <time datetime="{{TODAY}}">{{TODAY}}</time></span>
    </div>
  </div>
</footer>
</body>
</html>
"""


# ────────────────────────────────────────────────────────────── 글 조각
def breadcrumb_ld(items: list[tuple[str, str]]) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": url}
            for i, (name, url) in enumerate(items)
        ],
    }


def render_section(s: dict) -> str:
    out = []
    if s.get("h"):
        sid = s.get("id") or ""
        ident = f' id="{sid}"' if sid else ""
        out.append(f'<h2{ident}>{s["h"]}</h2>')
    for para in s.get("paras", []):
        out.append(f"<p>{para}</p>")
    if s.get("rows"):
        rows = "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in s["rows"])
        out.append(f'<div class="fact"><table><tbody>{rows}</tbody></table></div>')
    if s.get("note"):
        out.append(f'<div class="note">{s["note"]}</div>')
    if s.get("type") == "pc":
        pro = "".join(f"<li>{x}</li>" for x in s.get("pros", []))
        con = "".join(f"<li>{x}</li>" for x in s.get("cons", []))
        out.append(
            '<div class="pc">'
            f'<div class="pro"><b>좋은 점</b><ul>{pro}</ul></div>'
            f'<div class="con"><b>아쉬운 점</b><ul>{con}</ul></div>'
            "</div>"
        )
    img = s.get("image")
    if img:
        out.append(
            '<figure>'
            f'<img src="{img["src"]}" alt="{esc(img.get("alt", ""))}" '
            f'width="{img.get("w", 780)}" height="{img.get("h", 780)}" loading="lazy" decoding="async">'
            f'<figcaption>{esc(img.get("caption", ""))}</figcaption>'
            "</figure>"
        )
    return "\n".join(out)



def deal_row(pr: dict) -> str:
    """오늘의 특가 줄 (posts.json product.deal 이 있을 때만)."""
    d = pr.get("deal")
    if not d:
        return ""
    return (f'<div class="bb-deal"><span class="dtag">🔥 오늘의 특가</span>'
            f'<b>{esc(d["price"])}</b><span class="dwas">정가 {esc(pr["price"])}</span>'
            f'<span class="duntil">{esc(d["until"])}까지</span></div>'
            f'<p class="bb-note">특가는 스토어 결제 화면에 적용됩니다. 본문·표의 가격은 정가 기준입니다.</p>')


def price_line(pr: dict, sep: str = " · ") -> str:
    d = pr.get("deal")
    if d:
        return (f'🔥 오늘의 특가 {esc(d["price"])} <s>{esc(pr["price"])}</s>'
                f'{esc(sep)}{esc(d["note"])}')
    return f'{esc(pr["price"])}{esc(sep)}{esc(pr["priceNote"])}'


def buybox(post: dict, *, compact: bool = False) -> str:
    pr = post["product"]
    opts = "".join(f"<span>{o}</span>" for o in pr.get("options", []))
    return f"""<div class="buybox">
  <div class="bb-top"><span class="bb-name">{esc(pr['name'])}</span></div>
  <div class="bb-top"><span class="bb-price">{esc(pr['price'])}<small>{esc(pr['priceNote'])}</small></span></div>
  {deal_row(pr)}
  {f'<div class="opts">{opts}</div>' if opts else ''}
  <a class="btn-buy" href="{pr['url']}" target="_blank" rel="noopener nofollow">스마트스토어에서 구매하기 →</a>
</div>"""


def render_post(post: dict, others: list[dict]) -> str:
    slug = post["slug"]
    canon = f"{BASE_URL}magazine/{slug}.html"
    ld = [
        {
            "@context": "https://schema.org",
            "@type": "BlogPosting",
            "headline": post["title"],
            "description": post["excerpt"],
            "image": [abs_url("magazine/" + post["thumb"])],
            "datePublished": post["date"],
            "dateModified": post["date"],
            "inLanguage": "ko-KR",
            "articleSection": post["category"],
            "keywords": ", ".join(post.get("tags", [])),
            "mainEntityOfPage": {"@type": "WebPage", "@id": canon},
            "author": {"@type": "Organization", "name": CHANNEL, "url": "https://www.youtube.com/@onitpick"},
            "publisher": {
                "@type": "Organization",
                "name": BRAND,
                "logo": {"@type": "ImageObject", "url": abs_url("assets/mark.png")},
            },
            "isAccessibleForFree": True,
        },
        breadcrumb_ld([
            ("내가할게 마켓", BASE_URL),
            ("매거진", f"{BASE_URL}magazine/"),
            (post["title"], canon),
        ]),
    ]
    if post.get("faq"):
        ld.append({
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": f["q"],
                 "acceptedAnswer": {"@type": "Answer", "text": f["a"]}}
                for f in post["faq"]
            ],
        })

    toc = [(s.get("id"), s["h"]) for s in post["sections"] if s.get("h") and s.get("id")]
    toc_html = ""
    if toc:
        items = "".join(f'<li><a href="#{i}">{h}</a></li>' for i, h in toc)
        toc_html = f'<nav class="toc" aria-label="목차"><b>이 글의 순서</b><ol>{items}</ol></nav>'

    body = "\n".join(render_section(s) for s in post["sections"])

    faq_html = ""
    if post.get("faq"):
        rows = "".join(f"<details><summary>{f['q']}</summary><p>{f['a']}</p></details>" for f in post["faq"])
        faq_html = f'<h2 id="faq">자주 묻는 질문</h2>\n<div class="faq">{rows}</div>'

    video_html = ""
    if post.get("video"):
        video_html = (
            f'<a class="btn-ghost" href="{post["video"]["url"]}" target="_blank" rel="noopener">'
            f'▶ {esc(post["video"]["label"])}</a>'
        )

    rel = ""
    if others:
        cards = "".join(
            f'<a class="rcard" href="{o["slug"]}.html">'
            f'<img src="{o["thumb"]}" alt="{esc(o["product"]["name"])}" loading="lazy" width="74" height="74">'
            f'<span><span class="rc-cat">{esc(o["category"])}</span>'
            f'<span class="rc-t">{esc(o["title"].split("|")[0].strip())}</span></span></a>'
            for o in others[:2]
        )
        rel = f'<section class="related"><h2>같이 읽으면 좋은 글</h2><div class="rgrid">{cards}</div></section>'

    tags_html = ""
    if post.get("tags"):
        tags_html = '<div class="opts" aria-label="태그">' + "".join(
            f'<span>#{esc(t)}</span>' for t in post["tags"]) + "</div>"

    head_html = head(
        post,
        title=post["seoTitle"],
        desc=post["excerpt"],
        canon=canon,
        image="magazine/" + post["thumb"],
        og_type="article",
        extra_ld=ld,
        tags=post.get("tags"),
    )

    return head_html + f"""
<nav class="wrap crumb" aria-label="현재 위치">
  <a href="../index.html">내가할게 마켓</a><span>›</span><a href="index.html">매거진</a><span>›</span><b>{esc(post['category'])}</b>
</nav>

<article class="post narrow">
  <div class="post-head">
    <span class="cat">{esc(post['category'])}</span>
    <h1>{post['title']}</h1>
    <div class="meta">
      <span><time datetime="{post['date']}">{ko_date(post['date'])}</time></span><span class="dot">·</span>
      <span>읽는 시간 약 {read_minutes(post)}분</span><span class="dot">·</span>
      <span>글 {esc(CHANNEL)}</span>
    </div>
    <p class="lead">{esc(post['excerpt'])}</p>
  </div>

  <figure class="hero-fig">
    <img src="{post['thumb']}" alt="{esc(post['product']['name'])}" width="780" height="780" fetchpriority="high">
  </figure>

  {buybox(post)}
  <div class="disclosure">{esc(post['disclosure'])}</div>
  {toc_html}

  <div class="body">
{body}
{faq_html}
  </div>

  <div class="cta-box">
    <b>{price_line(post['product'])}</b>
    <p>결제·배송·반품은 내가할게 마켓 스토어에서 처리됩니다. 알림받기를 눌러두면 할인 쿠폰 안내를 받을 수 있습니다.</p>
    <div class="row">
      <a class="btn-buy" href="{post['product']['url']}" target="_blank" rel="noopener nofollow">스토어에서 보기 →</a>
      {video_html}
    </div>
  </div>

  {tags_html}
  {rel}
</article>
""" + FOOTER.replace("{TODAY}", date.today().isoformat())


# ────────────────────────────────────────────────────────────── 목록
def render_index() -> str:
    canon = f"{BASE_URL}magazine/"
    ld = [
        {
            "@context": "https://schema.org",
            "@type": "Blog",
            "name": f"{BRAND} 매거진",
            "description": "온잇픽이 사기 전에 확인해야 할 것만 정리한 생활 핫템 매거진. 가격·스펙·단점·후기 기준 비교.",
            "url": canon,
            "inLanguage": "ko-KR",
            "publisher": {"@type": "Organization", "name": BRAND,
                          "logo": {"@type": "ImageObject", "url": abs_url("assets/mark.png")}},
            "blogPost": [
                {"@type": "BlogPosting", "headline": p["title"], "url": f"{canon}{p['slug']}.html",
                 "datePublished": p["date"], "image": abs_url("magazine/" + p["thumb"])}
                for p in posts
            ],
        },
        {
            "@context": "https://schema.org",
            "@type": "ItemList",
            "name": f"{BRAND} 매거진 글 목록",
            "numberOfItems": len(posts),
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "url": f"{canon}{p['slug']}.html", "name": p["title"]}
                for i, p in enumerate(posts)
            ],
        },
        breadcrumb_ld([("내가할게 마켓", BASE_URL), ("매거진", canon)]),
    ]
    cards = "".join(f"""
    <a class="pcard" href="{p['slug']}.html">
      <div class="ph">
        <img src="{p['thumb']}" alt="{esc(p['product']['name'])}" width="780" height="780" loading="lazy">
        <span class="tag">{esc(p['category'])}</span>
      </div>
      <div class="pb">
        <span class="pc-price">{price_line(p['product'])}</span>
        <h2>{esc(p['title'])}</h2>
        <p class="pc-ex">{esc(p['excerpt'])}</p>
        <span class="pc-more">읽어보기</span>
      </div>
    </a>""" for p in posts)

    head_html = head(
        None,
        title=f"매거진 | {BRAND} — 사기 전에 읽는 생활 핫템 비교",
        desc=f"온잇픽이 가격·스펙·단점·구매자 후기까지 정리한 생활 핫템 매거진 {len(posts)}편. 지금 스토어에서 파는 상품만 다룹니다.",
        canon=canon,
        image="magazine/" + posts[0]["thumb"] if posts else "assets/banner.jpg",
        og_type="website",
        extra_ld=ld,
        back_href="../index.html",
        back_label="← 쇼핑 홈",
    )
    latest = max(p["date"] for p in posts) if posts else date.today().isoformat()
    return head_html + f"""
  <section class="mz-hero">
    <div class="wrap">
      <p class="eyebrow">MAGAZINE · 온잇픽이 쓰는 비교 노트</p>
      <h1>사기 전에 읽는<br><span class="hl">생활 핫템</span> 매거진</h1>
      <p>광고 문구 대신 스펙과 후기로 씁니다. 지금 내가할게 마켓에서 파는 상품만 다루고, 아쉬운 점도 그대로 적습니다. 새 상품이 올라오면 글도 함께 올라갑니다.</p>
      <div class="mz-stats">
        <span><i>✓</i>글 {len(posts)}편</span>
        <span><i>✓</i>가격·스펙 직접 확인</span>
        <span><i>✓</i>단점 공개</span>
        <span><i>✓</i>최근 갱신 {latest}</span>
      </div>
    </div>
  </section>

  <section class="list">
    <div class="wrap">
      <div class="lgrid">{cards}
      </div>
    </div>
  </section>
""" + FOOTER.replace("{TODAY}", date.today().isoformat())


# ────────────────────────────────────────────────────────────── 홈 끼워넣기
HOME_CSS = f"""{CSSMK_START}
<style>
  /* 매거진 미리보기 (매거진 탭이 생기면서 추가) */
  .mz-sec{{padding:64px 0}}
  .mz-sec .mz-grid{{display:grid; grid-template-columns:repeat(3,1fr); gap:18px}}
  .mz-card{{display:flex; flex-direction:column; background:var(--paper); border:1px solid var(--line);
    border-radius:18px; overflow:hidden; box-shadow:var(--shadow-sm); transition:transform .2s, box-shadow .2s, border-color .2s}}
  .mz-card:hover{{transform:translateY(-4px); box-shadow:var(--shadow); border-color:#E6D6B8}}
  .mz-card .mz-ph{{position:relative; aspect-ratio:16/10; overflow:hidden; background:#EDE4D2}}
  .mz-card .mz-ph img{{width:100%; height:100%; object-fit:cover}}
  .mz-card .mz-cat{{position:absolute; left:12px; top:12px; background:rgba(20,33,61,.88); color:#fff;
    font-size:11px; font-weight:800; padding:5px 10px; border-radius:999px}}
  .mz-card .mz-txt{{padding:15px 17px 17px; display:flex; flex-direction:column; flex:1}}
  .mz-card .mz-price{{font-size:12px; font-weight:800; color:#B33A16}}
  .mz-card h3{{margin:6px 0 0; font-size:16px; line-height:1.45; letter-spacing:-.02em; color:var(--navy)}}
  .mz-card p{{margin:8px 0 0; font-size:13px; color:var(--muted); line-height:1.6}}
  .mz-more{{display:flex; align-items:center; gap:14px; flex-wrap:wrap; margin-top:24px}}
  .mz-more a.mz-all{{background:var(--navy); color:#fff; font-weight:800; font-size:14px;
    padding:12px 20px; border-radius:12px}}
  .mz-more a.mz-all:hover{{background:var(--navy-2)}}
  .mz-more span{{font-size:13px; color:var(--muted)}}
  .mz-quick{{display:none}}
  @media (max-width:960px){{
    .mz-quick{{display:inline-flex; align-items:center; gap:4px; margin-left:auto;
      background:var(--yellow-soft); color:var(--navy); border:1px solid #EBD9A8;
      font-size:12.5px; font-weight:800; padding:8px 12px; border-radius:999px; white-space:nowrap}}
    .mz-quick:hover{{background:var(--yellow)}}
    .bar .pill{{margin-left:8px}}
  }}
  @media (max-width:480px){{
    .bar{{gap:8px}}
    .mz-quick{{font-size:11.5px; padding:6px 10px}}
    .bar .pill{{font-size:11.5px; padding:8px 10px}}
  }}
  @media (max-width:960px){{ .mz-sec .mz-grid{{grid-template-columns:1fr}} .mz-sec{{padding:52px 0}} }}
</style>
{CSSMK_END}"""


def home_block() -> str:
    cards = "".join(f"""
      <a class="mz-card" href="magazine/{p['slug']}.html">
        <div class="mz-ph"><img src="magazine/{p['thumb']}" alt="{esc(p['product']['name'])}" loading="lazy" width="780" height="780"><span class="mz-cat">{esc(p['category'])}</span></div>
        <div class="mz-txt">
          <span class="mz-price">{price_line(p['product'], ' · ')}</span>
          <h3>{esc(p['title'].split('|')[0].strip())}</h3>
          <p>{esc(p['excerpt'])}</p>
        </div>
      </a>""" for p in posts[:3])
    return f"""{HOME_START}
  <section id="magazine" class="mz-sec">
    <div class="wrap">
      <div class="sec-head">
        <span class="sec-tag">Magazine</span>
        <h2>📰 매거진 — 사기 전에 읽는 글 {len(posts)}편</h2>
        <p>가격만 보고 사면 놓치는 것들을 미리 적었습니다. 스펙·후기·아쉬운 점까지 확인하고 고르세요.</p>
      </div>
      <div class="mz-grid">{cards}
      </div>
      <div class="mz-more">
        <a class="mz-all" href="magazine/">매거진 전체 보기 →</a>
        <span>새 상품이 올라오면 글이 함께 발행됩니다 · {BRAND} · {CHANNEL}</span>
      </div>
    </div>
  </section>
  {HOME_END}"""


def patch_home() -> None:
    P = BASE / "index.html"
    doc = P.read_text(encoding="utf-8")

    # 1) <head> 끝에 매거진 미리보기 CSS (한 번만)
    if CSSMK_START in doc:
        doc = re.sub(re.escape(CSSMK_START) + r".*?" + re.escape(CSSMK_END), HOME_CSS, doc, flags=re.S)
    else:
        doc = doc.replace("</head>", HOME_CSS + "\n</head>", 1)

    # 2) 미리보기 섹션 — 리뷰 채널 섹션 앞 (한 번만)
    if HOME_START in doc:
        doc = re.sub(re.escape(HOME_START) + r".*?" + re.escape(HOME_END), home_block(), doc, flags=re.S)
    else:
        anchor = '<section id="channels">'
        if anchor not in doc:
            sys.exit("index.html: '<section id=\"channels\">' 를 찾지 못했습니다")
        doc = doc.replace(anchor, home_block() + "\n\n  " + anchor, 1)

    # 3) 상단 메뉴
    if '<a href="magazine/">📰 매거진</a>' not in doc:
        doc = doc.replace(
            '<a href="#products">브랜드 비교 픽</a>',
            '<a href="#products">브랜드 비교 픽</a>\n      <a href="magazine/">📰 매거진</a>',
            1,
        )

    # 3-1) 모바일에서는 상단 메뉴가 숨으므로, 헤더에 매거진 빠른 링크를 둔다
    if MOTAG not in doc:
        doc = doc.replace(
            '<a class="pill js-store-cta" href="https://smartstore.naver.com/petttman"',
            f'{MOTAG}<a class="mz-quick" href="magazine/">📰 매거진</a>{MOTAG_END}\n    <a class="pill js-store-cta" href="https://smartstore.naver.com/petttman"',
            1,
        )

    # 4) 푸터 링크 (본문 링크 목록 안에만)
    if '<a href="magazine/">매거진 글</a>' not in doc:
        doc = doc.replace(
            '<div class="f-links">',
            '<div class="f-links">\n        <a href="magazine/">매거진 글</a>',
            1,
        )

    P.write_text(doc, encoding="utf-8")


def write_sitemap() -> None:
    urls = [(BASE_URL, max(p["date"] for p in posts), "daily", "1.0"),
            (f"{BASE_URL}magazine/", max(p["date"] for p in posts), "daily", "0.9")]
    urls += [(f"{BASE_URL}magazine/{p['slug']}.html", p["date"], "weekly", "0.8") for p in posts]
    body = "".join(
        f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{m}</lastmod>\n"
        f"    <changefreq>{c}</changefreq>\n    <priority>{pr}</priority>\n  </url>\n"
        for u, m, c, pr in urls
    )
    (BASE / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "</urlset>\n",
        encoding="utf-8",
    )


def main() -> None:
    for p in posts:
        others = [o for o in posts if o["slug"] != p["slug"]]
        (MZ / f"{p['slug']}.html").write_text(render_post(p, others), encoding="utf-8")
    (MZ / "index.html").write_text(render_index(), encoding="utf-8")
    patch_home()
    write_sitemap()
    print(f"ok: 글 {len(posts)}편 · magazine/index.html · 홈 미리보기 · sitemap.xml")
    for p in posts:
        print(f"  - magazine/{p['slug']}.html  ({p['date']})  {p['title'][:40]}")


if __name__ == "__main__":
    main()
