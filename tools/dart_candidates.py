# -*- coding: utf-8 -*-
"""DART 공시 글감 후보 뽑기 (월·수·금 공시 해설 글용)
사용법: python3 dart_candidates.py <dart-data 클론 폴더> <since YYYY-MM-DD> [facts.json]
- daily/*.json 중 since 이후 접수분을 모아 카테고리별 건수, 시총·수급 관련 종목 공시, 원문 길이 큰 공시를 보여준다.
- facts.json(extract.py 결과)을 주면 그날 기관·외국인 TOP5·공매도·신용 순위 종목과 겹치는 공시를 ★로 표시한다.
"""
import sys, os, json
from collections import Counter
d, since = sys.argv[1], sys.argv[2].replace('-', '')
names = set()
if len(sys.argv) > 3:
    f = json.load(open(sys.argv[3], encoding='utf-8'))
    for k in ('instBuy', 'instSell', 'foreignBuy', 'foreignSell', 'shortByRatio', 'shortByAmount', 'creditByRate', 'creditByAmount', 'megacaps'):
        names |= {x['name'] for x in f.get(k, [])}
items = []
for fn in sorted(os.listdir(os.path.join(d, 'daily'))):
    if fn[:8] >= since:
        items += json.load(open(os.path.join(d, 'daily', fn), encoding='utf-8'))['items']
print(f'{since} 이후 공시 {len(items)}건')
print('카테고리:', Counter(i['category']['name'] for i in items).most_common())
print('\n== 수급·공매도·신용 순위 종목과 겹치는 공시 (★) / 코스피 공시')
for i in items:
    c = i['corp']; star = '★' if c['name'] in names else ' '
    if star == '★' or c['market'] == 'KOSPI':
        print(star, i['rcept_dt'], c['name'], c['market'], i['category']['name'], '|', i['title'][:70], '|', i['source_url'])
