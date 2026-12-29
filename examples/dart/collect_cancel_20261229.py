import json,os,re,sys
def num(v):
    v=(v or '').replace(',','').strip()
    return int(v) if v.isdigit() else None
rows={}
for d in sorted(os.listdir('dartdata/daily')):
    for it in json.load(open(f'dartdata/daily/{d}'))['items']:
        if it['category']['name']!='주식 소각 결정' or '자회사' in it['title']: continue
        kv={}
        for k in (it['document'] or {}).get('kv',[]):
            kv[re.sub(r'\s','',k['key'])]=k['value']
        def g(*keys):
            for kk,v in kv.items():
                if all(x in kk for x in keys): return v
        r=dict(date=it['rcept_dt'],name=it['corp']['name'],mkt=it['corp']['market'],title=it['title'],
          shares=num(g('소각할주식','보통주')),total=num(g('발행주식','보통주')),amt=num(g('소각예정금액')),
          how=(g('취득방법') or '').strip(),when=(g('소각예정일') or '').strip(),url=it['source_url'])
        rows[it['corp']['name']]=r  # 같은 회사는 마지막(정정) 값
L=sorted(rows.values(),key=lambda r:-(r['amt'] or 0))
for r in L:
    r['pct']=round(r['shares']/r['total']*100,2) if r['shares'] and r['total'] else None
json.dump(L,open('dart_post/cancel.json','w'),ensure_ascii=False,indent=1)
print(len(L), sum(r['amt'] or 0 for r in L)/1e8)
from collections import Counter
print(Counter(r['mkt'] for r in L)); print(Counter(r['how'] for r in L))
print(Counter(r['date'] for r in L))
for r in L[:15]: print(r['date'],r['name'],r['mkt'],r['shares'],r['total'],r['pct'],round((r['amt'] or 0)/1e8),r['how'],r['when'])
print('-- top pct'); 
for r in sorted([r for r in L if r['pct']],key=lambda r:-r['pct'])[:10]: print(r['name'],r['pct'],round(r['amt']/1e8))
