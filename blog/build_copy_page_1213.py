# -*- coding: utf-8 -*-
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""blog-copy.html 에 2026-12-13 새 글 2편(잠든 돈 / 촉법소년)을 글 1·2로 반영"""
import io

PAGE = "blog-copy.html"
A = open("blog/2026-12-13-a-body.html", encoding="utf-8").read().strip()
B = open("blog/2026-12-13-b-body.html", encoding="utf-8").read().strip()

TITLE_A = "잠든 내 돈 15조 5,300억 — 보험금·휴면예금·국세환급금·카드포인트 4곳 조회법"
TITLE_B = "SNS 라이브 판매 10곳 중 6곳 판매자 신원 없음 — 선입금 계좌이체가 함정인 이유"
TAGS_A = ("#숨은보험금 #내보험찾아줌 #휴면예금 #휴면예금찾아줌 #국세환급금 #미수령환급금 "
          "#카드포인트 #카드포인트현금화 #잠든돈 #숨은돈찾기 #소멸시효 #정부24 "
          "#서민금융진흥원 #연말정산 #내돈찾기 #생활비절약 #금융꿀팁 #환급금조회 "
          "#12월혜택 #생활혜택노트")
TAGS_B = ("#SNS라이브커머스 #라이브판매 #소비자원 #청약철회 #7일청약철회 #환불거부 "
          "#전자상거래법 #계좌이체사기 #선입금 #카드결제 #할부항변권 # 여신전문금융업법 "
          "#가품판매 #판매자신원 #1372 #소비자피해 #플랫폼책임 #온라인쇼핑 "
          "#논란과황당사이 #생활혜택노트")

s = open(PAGE, encoding="utf-8").read()

# --- old posts renumber
s = s.replace('<span class="num">글 1 · 정부 혜택</span>', '<span class="num">글 3 · 정부 혜택</span>')
s = s.replace('<span class="num">글 2 · 겨울 준비</span>', '<span class="num">글 4 · 겨울 준비</span>')

section_a = f'''  <!-- ================= 글 1 ================= -->
  <section class="post">
    <div class="ph">
      <span class="num">글 1 · 숨은 돈</span>
      <h2>{TITLE_A}</h2>
      <div class="meta"><span>본문 약 5,900자(공백 포함)</span><span>사진 2장</span><span>태그 20개</span></div>
    </div>

    <div class="row">
      <div class="lab">1<i>제목</i></div>
      <button class="btn" data-kind="text" data-src="a_title">제목 복사</button>
    </div>
    <div class="row">
      <div class="lab">2<i>본문</i></div>
      <button class="btn primary" data-kind="rich" data-src="a_body">본문 서식째 복사</button>
    </div>
    <div class="row">
      <div class="lab">4<i>태그</i></div>
      <button class="btn" data-kind="text" data-src="a_tags">태그 20개 복사</button>
    </div>

    <div class="imgs">
      <div class="t">3 · 사진 2장 (본문 📷 자리에 넣기)</div>
      <div class="imgrow">
        <div class="imgcard">
          <a class="pic" href="assets/blog/hidden_money_hero.jpg" target="_blank" rel="noopener"><img src="assets/blog/hidden_money_hero.jpg" alt="잠든 내 돈 네 곳 표지" loading="lazy"></a>
          <div class="cap">사진 1 · 표지
            <a class="dl" href="assets/blog/hidden_money_hero.jpg" download="잠든돈_사진1.jpg">저장</a>
          </div>
        </div>
        <div class="imgcard">
          <a class="pic" href="assets/blog/hidden_money_gate.jpg" target="_blank" rel="noopener"><img src="assets/blog/hidden_money_gate.jpg" alt="4곳 조회 지도" loading="lazy"></a>
          <div class="cap">사진 2 · 조회 지도
            <a class="dl" href="assets/blog/hidden_money_gate.jpg" download="잠든돈_사진2.jpg">저장</a>
          </div>
        </div>
      </div>
      <div class="imgnote">사진을 길게 눌러 <b>'이미지 저장'</b> 해도 됩니다. 저장이 안 되면 '저장' 버튼을 쓰세요.</div>
    </div>

    <details class="pv"><summary>본문 미리보기 (붙여넣으면 이 모양)</summary><div class="pvbody" id="pv_a"></div></details>
  </section>

  <!-- ================= 글 2 ================= -->
  <section class="post">
    <div class="ph">
      <span class="num">글 2 · 사회 논란</span>
      <h2>{TITLE_B}</h2>
      <div class="meta"><span>본문 약 5,650자(공백 포함)</span><span>사진 2장</span><span>태그 20개</span></div>
    </div>

    <div class="row">
      <div class="lab">1<i>제목</i></div>
      <button class="btn" data-kind="text" data-src="b_title">제목 복사</button>
    </div>
    <div class="row">
      <div class="lab">2<i>본문</i></div>
      <button class="btn primary" data-kind="rich" data-src="b_body">본문 서식째 복사</button>
    </div>
    <div class="row">
      <div class="lab">4<i>태그</i></div>
      <button class="btn" data-kind="text" data-src="b_tags">태그 20개 복사</button>
    </div>

    <div class="imgs">
      <div class="t">3 · 사진 2장 (본문 📷 자리에 넣기)</div>
      <div class="imgrow">
        <div class="imgcard">
          <a class="pic" href="assets/blog/live_shopping_hero.jpg" target="_blank" rel="noopener"><img src="assets/blog/live_shopping_hero.jpg" alt="SNS 라이브 판매 실태 표지" loading="lazy"></a>
          <div class="cap">사진 1 · 표지
            <a class="dl" href="assets/blog/live_shopping_hero.jpg" download="라이브판매_사진1.jpg">저장</a>
          </div>
        </div>
        <div class="imgcard">
          <a class="pic" href="assets/blog/live_shopping_law.jpg" target="_blank" rel="noopener"><img src="assets/blog/live_shopping_law.jpg" alt="전자상거래법 기한 카드" loading="lazy"></a>
          <div class="cap">사진 2 · 통계
            <a class="dl" href="assets/blog/live_shopping_law.jpg" download="라이브판매_사진2.jpg">저장</a>
          </div>
        </div>
      </div>
      <div class="imgnote">사진을 길게 눌러 <b>'이미지 저장'</b> 해도 됩니다. 저장이 안 되면 '저장' 버튼을 쓰세요.</div>
    </div>

    <details class="pv"><summary>본문 미리보기 (붙여넣으면 이 모양)</summary><div class="pvbody" id="pv_b"></div></details>
  </section>

'''

marker = '  <!-- ================= 글 1 ================= -->'
assert marker in s
s = s.replace(marker, section_a + marker, 1)

# --- insert copy sources before the script
src_block = (f'<div class="copy-src" id="a_title">{TITLE_A}</div>\n'
             f'<div class="copy-src" id="a_tags">{TAGS_A}</div>\n'
             f'<div class="copy-src" id="b_title">{TITLE_B}</div>\n'
             f'<div class="copy-src" id="b_tags">{TAGS_B}</div>\n\n'
             f'<div class="copy-src" id="a_body">{A}</div>\n\n'
             f'<div class="copy-src" id="b_body">{B}</div>\n\n')
s = s.replace('<script>', src_block + '<script>', 1)

# --- previews
s = s.replace("[['pv1','body1'],['pv2','body2']]", "[['pv_a','a_body'],['pv_b','b_body'],['pv1','body1'],['pv2','body2']]")

# --- header subtitle / footer date
s = s.replace('가격·기간·환급률은 글 작성 시점(2026년 12월 12일) 확인 기준입니다.',
              '금액·기간·통계는 글 작성 시점(2026년 12월 13일) 확인 기준입니다.')

open(PAGE, "w", encoding="utf-8").write(s)
print("written", len(s))
