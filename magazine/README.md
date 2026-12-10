# 내가할게 마켓 매거진

홈페이지(`../index.html`)의 「📰 매거진」 탭이자, 온잇픽 회차마다 상품 글을 쌓는 블로그입니다.
GitHub Pages에 그대로 배포되므로 별도 서버가 필요 없습니다.

- 목록: `/magazine/`
- 글: `/magazine/{slug}.html`
- 사진: `/magazine/img/{slug}-01.jpg` …
- 데이터: `magazine/posts.json` (이 파일 하나가 원본)
- 생성기: `magazine/build_magazine.py`

## 새 글 올리는 절차 (온잇픽 회차마다)

1. `work/onitpick_{날짜}_{회차}/blogimg/01~06.jpg` 사진을 `magazine/img/{slug}-01~06.jpg` 로 복사한다.
   (40~90KB 유지 · 780x780 이하)
2. `magazine/posts.json` 의 `posts` 배열 맨 앞에 글 1개를 추가한다. 앱에서 생성한 BLOG.md 원고를 그대로 옮기되
   아래 칸만 상품 정보로 채운다.
3. `python3 magazine/build_magazine.py` 한 번 실행.
4. `git add -A && git commit -m "매거진: {상품명} 발행" && git push`
5. 라이브 확인: `https://jskjsk1018-wq.github.io/naegahalkke-market/magazine/{slug}.html` 가 HTTP 200이고
   제목·사진·구매 버튼이 보이는지 확인한다.

생성기가 하는 일: 글 페이지 · 목록 · 홈 상단 메뉴/미리보기 섹션 · `sitemap.xml` 갱신.
몇 번을 다시 실행해도 결과가 같으므로, 문구를 고치고 다시 돌리면 된다.
`seo/seo_enhance.py` 를 먼저 돌려도 매거진 URL은 sitemap에서 지워지지 않는다.

## posts.json 글 1개 형식

```json
{
  "slug": "upside-down-cap",              // 영문·하이픈. URL이 된다
  "date": "2026-12-11",                    // 발행일. 목록 정렬 기준
  "category": "주방·생활",                  // 겨울·방한 / 수납·정리 / 주방·생활 / 욕실·정리 / 데스크·소품 / 차량·수납
  "title": "검색어 | 상품명·가격·단점 비교",   // h1. 앞부분이 홈 카드 제목으로 쓰인다
  "seoTitle": "60자 이내 <title>",
  "excerpt": "메타 description 겸 목록 요약 (110~155자)",
  "thumb": "img/upside-down-cap-01.jpg",   // 대표 이미지(정사각)
  "tags": ["거꾸로캡", "세제 절약"],          // JSON-LD keywords + 해시태그
  "disclosure": "이 글은 내가할게 마켓에서 판매하는 상품을 소개하는 글입니다. …",
  "product": {
    "name": "거꾸로캡 펌프캡 6종 3세트 (모두 18개)",
    "price": "21,900원",
    "priceNote": "6종 3세트 = 18개 · 개당 1,217원 · 무료배송",
    "options": ["지름 2.3cm", "지름 2.7cm", "지름 3.2cm"],
    "url": "https://smartstore.naver.com/petttman/products/13940104790",
    "image": "img/upside-down-cap-03.jpg"
  },
  "video": {"label": "온잇픽 쇼츠로 보기", "url": "https://www.youtube.com/watch?v=…"},  // 없으면 생략
  "sections": [ /* 아래 4가지 중 필요한 것 */ ],
  "faq": [{"q": "질문", "a": "답"}]
}
```

### sections 항목

| type | 쓰는 칸 | 화면 |
|---|---|---|
| `text` | `h`, `id`, `paras[]`, `rows[]`, `note`, `image` | 소제목 + 문단 + (표) + (안내상자) + (사진) |
| `pc` | `pros[]`, `cons[]` | 좋은 점 / 아쉬운 점 2단 박스 |

- `paras` 안에는 `<strong>`, `<br>` 같은 인라인 태그만 쓴다.
- `rows` 는 `[["구성", "18개"], …]` 형태의 스펙 표가 된다.
- `image` 는 `{"src":"img/…jpg","alt":"사진 설명","caption":"사진 아래 한 줄"}`.
- `id` 를 넣은 섹션만 목차에 자동으로 들어간다.
- `faq` 는 FAQ 화면 + `FAQPage` 구조화 데이터가 된다.

## 지켜야 하는 것

- 사진은 `blogimg` 원본을 그대로 쓴다(로고·타사 워터마크가 없는 것만).
- 가격·옵션·배송비는 스토어 상품 페이지와 같은 값만 적는다. 확인 못 한 값은 쓰지 않는다.
- "직접 써봤다"는 표현은 실제로 써본 경우에만. 아니면 `disclosure` 에 공급사 표기·후기 정리라고 밝힌다.
- 글은 정보 9 : 상품 1 — 본문 대부분은 정보, 구매 버튼은 위·아래 두 곳.
