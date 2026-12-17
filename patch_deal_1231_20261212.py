#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright (c) 2026 장성국 (Seongguk Jang). All Rights Reserved.
# 본 소프트웨어 및 소스 코드는 저작권자의 사전 서면 허가 없이 복제, 수정, 배포, 역공학 또는 상업적으로 이용할 수 없습니다.
"""특가 종료일 12/14 → 12/31 일괄 치환 (성국님 2026-12-12 "특가기간 좀 더 늘리자 판매될 때까지는").

- 대상: index.html, magazine/*.html, magazine/posts.json, sitemap 관련 없음
- 스토어 실제 즉시할인 종료일이 2026-12-31T23:59:59+09:00 로 변경 완료된 뒤에 실행한다.
- 기본 dry-run, --apply 로 실제 저장.
"""
import glob
import os
import re
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
FILES = [os.path.join(BASE, 'index.html'), os.path.join(BASE, 'magazine', 'posts.json')] + \
        sorted(glob.glob(os.path.join(BASE, 'magazine', '*.html')))

# 순서 중요: 좁은 문구부터
RULES = [
    ('12월 11일부터 14일 23:59까지', '12월 11일부터 31일 23:59까지'),
    ('12/14(월) 23:59 마감', '12/31(목) 23:59 마감'),
    ('12/14(월) 23:59까지', '12/31(목) 23:59까지'),
    ('12월 14일 23시 59분까지', '12월 31일 23시 59분까지'),
    ('12월 14일 23:59까지', '12월 31일 23:59까지'),
    ('12월 14일 23:59', '12월 31일 23:59'),
    ('12월 14일까지', '12월 31일까지'),
    ('12월 14일', '12월 31일'),
    ('12/14까지', '12/31까지'),
    ('12/14 23:59', '12/31 23:59'),
    ('12/14', '12/31'),
]


def main(apply=False):
    grand = 0
    for path in FILES:
        if not os.path.exists(path):
            continue
        src = open(path, encoding='utf-8').read()
        out = src
        counts = []
        for a, b in RULES:
            n = out.count(a)
            if n:
                counts.append((a, b, n))
                out = out.replace(a, b)
        if out != src:
            grand += sum(c[2] for c in counts)
            rel = os.path.relpath(path, BASE)
            print(f'--- {rel}: ' + ', '.join(f'{n}× "{a}"' for a, b, n in counts))
            if apply:
                open(path, 'w', encoding='utf-8').write(out)
    print('total replacements', grand, 'applied' if apply else 'dry-run')
    # 잔여 확인
    left = []
    for path in FILES:
        if not os.path.exists(path):
            continue
        txt = open(path, encoding='utf-8').read()
        for m in re.finditer(r'.{0,20}(?:12/14|12월 14일).{0,20}', txt):
            left.append(f'{os.path.relpath(path, BASE)}: {m.group(0)}')
    if left:
        print('남은 12/14 문구:', *left[:20], sep='\n  ')
    else:
        print('남은 12/14 문구 없음')


if __name__ == '__main__':
    main(apply='--apply' in sys.argv)
