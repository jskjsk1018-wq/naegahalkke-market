#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""blog-copy.html — 2026-12-16 갱신.

새 글 4편을 맨 앞(글 1~4)에 넣고 기존 4편을 글 5~8로 번호를 옮긴다.
- 글 1: 수도계량기 동파 (12/16 발행, water-meter-freeze-2026)
- 글 2: 국가건강검진 12/31 마감 (12/16 발행, national-health-check-2026-deadline)
- 글 3: 히터 1시간 = 전기요 15시간 (12/15 발행, heating-cost-per-hour-2026)
- 글 4: 현금바인더 봉투 6개 (12/15 발행, cash-binder-6-envelopes)
본문 이미지는 네이버에 사진으로 따로 올리므로 「📷 사진 N 넣는 자리」 표시로 바꾼다.
"""
import re
import sys
from pathlib import Path

ROOT = Path("/workspace/work/naegahalkke-market")
PAGE = ROOT / "blog-copy.html"
BLOGGER = "https://smart-life-pick.blogspot.com/2026/12/"

doc = PAGE.read_text(encoding="utf-8")
orig = doc


def to_copy_body(html: str) -> str:
    """<img ...> 를 📷 자리표시로 바꾸고, figure/p 마크업을 정리한다."""
    n = [0]

    def img_repl(m):
        n[0] += 1
        return f'<p class="mark">📷 사진 {n[0]} 넣는 자리 — 사진을 넣은 뒤 이 줄은 지워 주세요</p>'

    s = re.sub(r'<p class="ln-img">\s*<img[^>]*>\s*</p>', img_repl, html)
    s = re.sub(r'<figure[^>]*>\s*<img[^>]*>\s*</figure>', img_repl, s)
    s = re.sub(r'<img[^>]*>', img_repl, s)
    return s.strip()


def chars(html: str) -> int:
    t = re.sub(r"<[^>]+>", "", html)
    t = re.sub(r"\s+", " ", t).strip()
    return len(t)


POSTS = [
    dict(
        id="f", num="글 1 · 겨울 집관리",
        title="수도계량기 동파, 영하 5도부터 시작됩니다 — 채우기·틀기·녹이기 3단계와 신고처",
        body=to_copy_body((ROOT.parent / "blogger_post_1216/a-body.html").read_text(encoding="utf-8")),
        tags=("#동파예방 #수도계량기 #계량기동파 #한파 #한파대비 #겨울집관리 #수도관동파 "
              "#동파방지 #보온재 #계량기함 #수도꼭지 #아리수 #120다산콜재단 #수도사업소 "
              "#겨울준비 #생활정보 #절약 #생활혜택노트 #12월혜택 #겨울철가전관리"),
        img1=("freeze_warning_4step.jpg", "동파 예보 4단계와 단계별 행동 요령", "동파_사진1.jpg", "표지 · 동파 예보 4단계"),
        img2=("freeze_thaw_order.jpg", "얼었을 때 녹이는 순서 세 단계", "동파_사진2.jpg", "통계 · 녹이는 순서"),
        label="사진 1 · 표지", label2="사진 2 · 순서",
    ),
    dict(
        id="c", num="글 2 · 무료 혜택",
        title="2026년 국가건강검진 12월 31일 마감 — 짝수년도 출생자 무료, 안 받으면 생기는 일",
        body=to_copy_body((ROOT.parent / "blogger_post_1216/b-body.html").read_text(encoding="utf-8")),
        tags=("#국가건강검진 #건강검진 #무료건강검진 #2026건강검진 #짝수년도출생 #건강모아 "
              "#국민건강보험공단 #15771000 #국가암검진 #위암검진 #대장암검진 #의료급여수급권자 "
              "#차상위계층 #12월31일 #연말정산 #생활정보 #무료혜택 #절약 #생활혜택노트 #건강관리"),
        img1=("checkup_target_2026.jpg", "2026년 일반건강검진 대상자와 기간", "건강검진_사진1.jpg", "표지 · 대상 요약"),
        img2=("checkup_checklist_5.jpg", "12월 31일 전 건강검진 체크리스트", "건강검진_사진2.jpg", "통계 · 체크리스트"),
        label="사진 1 · 표지", label2="사진 2 · 체크리스트",
    ),
    dict(
        id="h", num="글 3 · 전기요금",
        title="히터 1시간 = 전기요 15시간 — 겨울 난방기기별 전기요금 계산 (2026년 12월 요금표)",
        body=to_copy_body((ROOT / "blog/2026-12-15-a-blogger.html").read_text(encoding="utf-8")),
        tags=("#전기요금 #난방비 #겨울전기요금 #누진제 #주택용저압 #온풍기 #전기요 #전기장판 "
              "#라디에이터 #히터 #난방기기 #전기료절약 #에너지절약 #400kWh #12월요금 #생활정보 "
              "#절약 #가계부 #생활혜택노트 #겨울나기"),
        img1=("electric_cost_hero.jpg", "겨울 난방기기 시간당 전기요금", "전기요금_사진1.jpg", "표지 · 543원 vs 36원"),
        img2=("electric_cost_table.jpg", "겨울 난방기기별 1시간·8시간 전기요금 표", "전기요금_사진2.jpg", "통계 · 기기별 표"),
        label="사진 1 · 표지", label2="사진 2 · 표",
    ),
    dict(
        id="m", num="글 4 · 생활비",
        title="현금바인더 예산법 — 봉투 6개로 생활비 나누는 실제 계산",
        body=to_copy_body((ROOT / "blog/2026-12-15-b-blogger.html").read_text(encoding="utf-8")),
        tags=("#현금바인더 #예산관리 #생활비관리 #봉투예산 #가계부 #무지출챌린지 #짠테크 "
              "#고정지출 #변동지출 #저축 #용돈관리 #생활비절약 #재테크 #사회초년생 #주부 "
              "#생활정보 #절약 #12월가계부 #생활혜택노트 #돈관리"),
        img1=("cashbinder_hero.jpg", "현금바인더 봉투 6개 예산법", "현금바인더_사진1.jpg", "표지 · 봉투 6개"),
        img2=("cashbinder_table.jpg", "봉투별 금액 배분 표", "현금바인더_사진2.jpg", "통계 · 배분 표"),
        label="사진 1 · 표지", label2="사진 2 · 표",
    ),
]


def section(p):
    i1, a1, d1, c1 = p["img1"]
    i2, a2, d2, c2 = p["img2"]
    return f'''  <!-- ================= {p['num']} ================= -->
  <section class="post">
    <div class="ph">
      <span class="num">{p['num']}</span>
      <h2>{p['title']}</h2>
      <div class="meta"><span>본문 약 {chars(p['body']):,}자(공백 포함)</span><span>사진 2장</span><span>태그 20개</span></div>
    </div>

    <div class="row">
      <div class="lab">1<i>제목</i></div>
      <button class="btn" data-kind="text" data-src="{p['id']}_title">제목 복사</button>
    </div>
    <div class="row">
      <div class="lab">2<i>본문</i></div>
      <button class="btn primary" data-kind="rich" data-src="{p['id']}_body">본문 서식째 복사</button>
    </div>
    <div class="row">
      <div class="lab">4<i>태그</i></div>
      <button class="btn" data-kind="text" data-src="{p['id']}_tags">태그 20개 복사</button>
    </div>

    <div class="imgs">
      <div class="t">3 · 사진 2장 (본문 📷 자리에 넣기)</div>
      <div class="imgrow">
        <div class="imgcard">
          <a class="pic" href="assets/blog/{i1}" target="_blank" rel="noopener"><img src="assets/blog/{i1}" alt="{a1}" loading="lazy"></a>
          <div class="cap">{p['label']}
            <a class="dl" href="assets/blog/{i1}" download="{d1}">저장</a>
          </div>
        </div>
        <div class="imgcard">
          <a class="pic" href="assets/blog/{i2}" target="_blank" rel="noopener"><img src="assets/blog/{i2}" alt="{a2}" loading="lazy"></a>
          <div class="cap">{p['label2']}
            <a class="dl" href="assets/blog/{i2}" download="{d2}">저장</a>
          </div>
        </div>
      </div>
      <div class="imgnote">사진을 길게 눌러 <b>'이미지 저장'</b> 해도 됩니다. 저장이 안 되면 '저장' 버튼을 쓰세요.</div>
    </div>

    <details class="pv"><summary>본문 미리보기 (붙여넣으면 이 모양)</summary><div class="pvbody" id="pv_{p['id']}"></div></details>
  </section>

'''


# 1) 기존 글 번호 1~4 → 5~8 (뒤에서부터 바꿔 충돌 방지)
for old, new in ((4, 8), (3, 7), (2, 6), (1, 5)):
    a = f'<span class="num">글 {old} · '
    b = f'<span class="num">글 {new} · '
    if a not in doc:
        sys.exit(f"기존 번호 없음: 글 {old}")
    doc = doc.replace(a, b)

# 2) 새 섹션 4개를 첫 섹션 앞에 삽입
anchor = '  <!-- ================= 글 1 ================='
if anchor not in doc:
    sys.exit("삽입 앵커 없음")
ins = "".join(section(p) for p in POSTS)
doc = doc.replace(anchor, ins + anchor, 1)

# 3) copy-src 블록 추가 (제목·태그·본문)
src_anchor = '<div class="copy-src" id="a_title">'
if src_anchor not in doc:
    sys.exit("copy-src 앵커 없음")
blocks = []
for p in POSTS:
    blocks.append(f'<div class="copy-src" id="{p["id"]}_title">{p["title"]}</div>')
    blocks.append(f'<div class="copy-src" id="{p["id"]}_tags">{p["tags"]}</div>')
blocks.append("")
for p in POSTS:
    blocks.append(f'<div class="copy-src" id="{p["id"]}_body">{p["body"]}</div>')
new_src = "\n".join(blocks) + "\n\n"
doc = doc.replace(src_anchor, new_src + src_anchor, 1)

# 4) 미리보기 페어 추가
old_pairs = "[['pv_a','a_body'],['pv_b','b_body'],['pv1','body1'],['pv2','body2']]"
if old_pairs not in doc:
    sys.exit("pv 페어 없음")
new_pairs = ("[['pv_f','f_body'],['pv_c','c_body'],['pv_h','h_body'],['pv_m','m_body'],"
             "['pv_a','a_body'],['pv_b','b_body'],['pv1','body1'],['pv2','body2']]")
doc = doc.replace(old_pairs, new_pairs, 1)

# 5) 헤더에 8편 안내
doc = doc.replace(
    "<p>버튼 <b>누르고 → 네이버 블로그 앱에서 붙여넣기</b>만 하면 서식까지 그대로 들어갑니다.</p>",
    "<p>버튼 <b>누르고 → 네이버 블로그 앱에서 붙여넣기</b>만 하면 서식까지 그대로 들어갑니다. "
    "지금 <b>8편</b>(12/16 동파·건강검진, 12/15 전기요금·현금바인더, 12/13 2편, 12/10 2편)이 들어 있습니다.</p>",
    1)

PAGE.write_text(doc, encoding="utf-8")
print("저장:", PAGE, "| 늘어난 길이:", len(doc) - len(orig))
print("섹션 수:", doc.count('<section class="post">'), "| copy-src 수:", doc.count('class="copy-src"'))
for p in POSTS:
    print(" -", p["num"], chars(p["body"]), "자")
