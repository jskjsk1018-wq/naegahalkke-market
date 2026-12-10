# 내가할게 마켓 · 공식 홈페이지

온잇픽(I'm on it)이 검증한 싸고 좋은 핫템을 모아 보여주는 브랜드 쇼룸입니다.
서버비 0원 — **GitHub Pages**로만 돌아가는 정적 페이지(HTML 1장 + 이미지 6장)입니다.

- 주소: https://jskjsk1018-wq.github.io/naegahalkke-market/

## 파일

```
index.html        페이지 전체 (CSS·JS 포함)
assets/banner.jpg 스마트스토어·SNS 공용 배너 (1920×1080)
assets/mark.png   로고 마크 (원형)
assets/favicon.png 파비콘
assets/p1~p3.jpg  상품 사진 (정사각형)
```

로고·배너 원본은 `downloads/naegahalkke_logo.png`, `downloads/naegahalkke_banner.jpg`이고,
편집용 소스는 `work/naegahalkke_brand/build_assets.py`(PIL)입니다.

## 스마트스토어 주소 넣기 (한 곳만 고치면 됩니다)

`index.html` 맨 아래 `<script>` 안의 `STORE` 값을 채우면
페이지의 모든 `내 스마트스토어 · 준비 중` 버튼과 상단 배지가 자동으로 살아납니다.

```js
const STORE = {
  smartstore: "https://smartstore.naver.com/내스토어",
  coupang: ""   // 쿠팡을 같이 쓰면 쿠팡 스토어/검색 주소
};
```

## 상품 바꾸기

`<article class="prod">` 한 덩어리를 통째로 복사해서 아래 값만 바꾸면 됩니다.

- `assets/pN.jpg` — 상품 사진(정사각형, 760×760 권장)
- `꿀템 #22` — 회차 번호
- 브랜드명 / 상품명 / 한 줄 후킹 / 평점·리뷰 수 / 가격 / 배송 문구
- `네이버에서 최저가 확인` 링크 — 판매처 상품 주소
- `내 스마트스토어 · 준비 중` — 자동 연결(위 `STORE` 값)

가격·평점은 확인한 날짜를 함께 적어 두세요. (페이지 하단에 기준 문구가 있습니다.)

## SEO·GEO 보강 (상품을 바꾼 뒤 한 번)

```bash
python3 seo/seo_enhance.py
```

`index.html` 안의 `<!-- SEO:GEO ... -->` 블록과 `robots.txt`·`sitemap.xml`을 현재 상품 목록 기준으로 다시 만듭니다. 반복 실행해도 중복되지 않습니다.

- `<head>`: title·description·canonical·robots·OG(1200×630 `assets/og_1200x630.jpg`)·twitter·preconnect
- JSON-LD `@graph`: Organization(OnlineStore) · WebSite · WebPage · ItemList(전 상품 Product/Offer) · FAQPage
- 본문: 「한눈에 보기」 사실 표 · 「자주 묻는 질문」 8문항 · 「더 읽어보면 좋은 글」(생활혜택 노트 3편)
- 상품을 추가/삭제하면 이 스크립트만 돌리면 표·JSON-LD 숫자가 함께 맞춰집니다.

## 배포(수정 후)

```bash
cd work/naegahalkke_market
git add -A && git commit -m "update"
git push
```

푸시하면 GitHub Pages가 1분 안에 다시 빌드합니다. (방문자 캐시는 최대 10분)
