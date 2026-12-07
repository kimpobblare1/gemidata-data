# -*- coding: utf-8 -*-
"""data 브랜치 JSON → 오늘 마감 글에 쓸 숫자 정리 (facts.json + 사람이 읽는 요약 출력)

사용법: python3 auto/extract.py <data_dir> <site_dir> [YYYY-MM-DD]
  data_dir : gemidata-data data 브랜치 클론 (antdata.json, credit-trend.json, flow-archive/)
  site_dir : kemi 클론 (직전 글 날짜 찾기용)
출력: <data_dir>/../facts_YYYYMMDD.json, 화면에 요약

단위 메모 (KIS 원자료)
  flowByMarket.*.amount, *NetBuyAmount, matched*Amount : 백만원 → /100 = 억 원
  shortValue : 원 → /1e8 = 억 원
  loanBalanceAmt : 만원 → /1e4 = 억 원
  marketCredit.* : 억 원
"""
import json, os, re, sys, glob
from datetime import datetime, timezone, timedelta

data_dir, site_dir = sys.argv[1], sys.argv[2]
KST = timezone(timedelta(hours=9))
today = sys.argv[3] if len(sys.argv) > 3 else datetime.now(KST).strftime('%Y-%m-%d')
D = json.load(open(os.path.join(data_dir, 'antdata.json'), encoding='utf-8'))['data']

def eok_m(v):  # 백만원 → 억
    return round(float(v) / 100)
def fmt(n, sign=True):
    s = f'{abs(int(n)):,}'
    return (('+' if n > 0 else '-' if n < 0 else '') + s) if sign else s

upd = datetime.fromtimestamp(D['updatedAt'] / 1000, KST)
facts = {'date': today, 'updatedAt_kst': upd.strftime('%Y-%m-%d %H:%M'), 'dataAsOf': D.get('dataAsOf')}

# 지수
idx = {}
for k in ('kospi', 'kosdaq'):
    v = D['indices'][k]
    idx[k] = {'close': float(v['value']), 'chg': float(v['change']), 'pct': float(v['changePct'])}
facts['indices'] = idx

# 투자자별 (억 원)
flows = {}
for mk in ('kospi', 'kosdaq'):
    f = D['flowByMarket'][mk]
    flows[mk] = {who: eok_m(f[who]['amount']) for who in ('individual', 'foreign', 'institution')}
facts['flows_eok'] = flows

# TOP5 (억 원)
def top5(key, field, sell=False):
    lst = D[key][:5]
    return [{'name': x['name'], 'code': x['code'], 'eok': eok_m(x[field]), 'pct': float(x['changePct']), 'price': x['price']} for x in lst]
facts['instBuy'] = top5('institutionBuyTop', 'institutionNetBuyAmount')
facts['instSell'] = top5('institutionSellTop', 'institutionNetBuyAmount')
facts['foreignBuy'] = top5('foreignBuyTop', 'foreignNetBuyAmount')
facts['foreignSell'] = top5('foreignSellTop', 'foreignNetBuyAmount')

# 교차 분류
inst = {x['name']: ('매수', i + 1, x['eok']) for i, x in enumerate(facts['instBuy'])}
inst.update({x['name']: ('매도', i + 1, x['eok']) for i, x in enumerate(facts['instSell'])})
frg = {x['name']: ('매수', i + 1, x['eok']) for i, x in enumerate(facts['foreignBuy'])}
frg.update({x['name']: ('매도', i + 1, x['eok']) for i, x in enumerate(facts['foreignSell'])})
cross = []
for nm in inst:
    if nm in frg:
        a, b = inst[nm], frg[nm]
        kind = '동조 매수' if a[0] == b[0] == '매수' else '동조 매도' if a[0] == b[0] == '매도' else '엇갈림'
        cross.append({'name': nm, 'kind': kind, 'inst': f'기관 {a[0]} {a[1]}위({fmt(a[2])}억)', 'foreign': f'외국인 {b[0]} {b[1]}위({fmt(b[2])}억)'})
facts['cross'] = cross

# 공매도 (전체 시장 리스트: 비중 순 / 금액 순)
ss = D['shortSaleTop']
facts['shortByRatio'] = [{'name': x['name'], 'ratio': float(x['shortVolumeRatio']), 'pct': float(x['changePct']), 'eok': round(float(x['shortValue']) / 1e8)} for x in ss[:5]]
facts['shortByAmount'] = [{'name': x['name'], 'ratio': float(x['shortVolumeRatio']), 'pct': float(x['changePct']), 'eok': round(float(x['shortValue']) / 1e8)}
                          for x in sorted(ss, key=lambda x: -float(x['shortValue']))[:5]]
# 신용잔고 종목
cb = D['creditBalanceTop']
facts['creditByRate'] = [{'name': x['name'], 'rate': float(x['loanBalanceRate']), 'pct': float(x['changePct']), 'eok': round(float(x['loanBalanceAmt']) / 1e4)} for x in cb[:5]]
facts['creditByAmount'] = [{'name': x['name'], 'rate': float(x['loanBalanceRate']), 'pct': float(x['changePct']), 'eok': round(float(x['loanBalanceAmt']) / 1e4)}
                           for x in sorted(cb, key=lambda x: -float(x['loanBalanceAmt']))[:5]]
facts['marketCredit'] = D.get('marketCredit')

# 대형주 (시총 상위 5)
facts['megacaps'] = [{'name': x['name'], 'price': x['price'], 'pct': round(float(x['changePct']), 2)} for x in D['marketCapTop'][:5]]

# 직전 글 (주간결산 제외)
briefs = sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(site_dir, 'briefs', '*.html')))
daily = [b for b in briefs if re.fullmatch(r'\d{4}-\d{2}-\d{2}', b) and b < today]
facts['prev_daily'] = daily[-1] if daily else None
facts['already_published'] = today in briefs

# 경고
warn = []
if facts['dataAsOf'] and facts['dataAsOf'].get('shortSale') != today.replace('-', ''):
    warn.append(f"공매도 데이터 기준일이 {facts['dataAsOf'].get('shortSale')}예요 (오늘 아님) → 표 제목에 실제 기준일 표기")
if upd.strftime('%Y-%m-%d') != today:
    warn.append(f'antdata.json 갱신 시각이 {facts["updatedAt_kst"]} (오늘 아님) → 휴장일인지 확인')
facts['warnings'] = warn

out = os.path.join(os.path.dirname(os.path.abspath(data_dir)), f'facts_{today.replace("-", "")}.json')
json.dump(facts, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# 사람이 읽는 요약
print('==', today, '| 데이터 갱신', facts['updatedAt_kst'], '| 기준일', facts['dataAsOf'])
for k, v in idx.items():
    print(f"{k.upper():7s} {v['close']:,.2f}  {v['chg']:+,.2f}  {v['pct']:+.2f}%")
for mk, f in flows.items():
    print(f"{mk} 수급(억, KIS 잠정): 개인 {fmt(f['individual'])} / 외국인 {fmt(f['foreign'])} / 기관 {fmt(f['institution'])}")
for k in ('instBuy', 'instSell', 'foreignBuy', 'foreignSell'):
    print(k, ', '.join(f"{x['name']}({fmt(x['eok'])})" for x in facts[k]))
print('교차:', '; '.join(f"{c['name']} {c['kind']} [{c['inst']} / {c['foreign']}]" for c in cross) or '없음')
print('공매도 비중:', ', '.join(f"{x['name']} {x['ratio']}%" for x in facts['shortByRatio']))
print('공매도 금액:', ', '.join(f"{x['name']} {x['eok']:,}억({x['ratio']}%)" for x in facts['shortByAmount']))
print('신용 비율:', ', '.join(f"{x['name']} {x['rate']}%" for x in facts['creditByRate']))
print('신용 금액:', ', '.join(f"{x['name']} {x['eok']:,}억" for x in facts['creditByAmount']))
print('시장 신용:', facts['marketCredit'])
print('직전 일간 글:', facts['prev_daily'], '| 오늘 글 이미 있음:', facts['already_published'])
for w in warn: print('⚠', w)
print('saved', out)
