import json
from collections import Counter
L=json.load(open('dart_post/cancel.json'))
for r in L:
    if r['name']=='SK': r['total']=72502703; r['pct']=round(15423289/72502703*100,2)
    if r['name']=='KB금융': r['shares']=4132389; r['total']=354687734; r['pct']=round(4132389/354687734*100,2)
k=sorted([r for r in L if r['pct'] is not None],key=lambda r:-r['pct'])
cnt=Counter(r['date'] for r in L)
dates=sorted(cnt)
mx=max(cnt.values())
def md(d): m,dd=d[5:7],d[8:]; return f'{int(m)}/{int(dd)}'
bars='\n'.join(f'    <div class="bar-row"><span class="bar-label">{md(d)}</span><span class="bar-track"><span class="bar" style="width:{cnt[d]/mx*100:.1f}%;background:#0A7A70"></span></span><span class="bar-val" style="color:#0A7A70">{cnt[d]}곳</span></div>' for d in dates)
def eok(a): 
    e=round(a/1e8); return f'{e:,}억' if e<10000 else f'{e//10000}조{e%10000:,}억' if e%10000 else f'{e//10000}조'
top=[]
for i,r in enumerate(k[:12],1):
    note=' (정정)' if r['corr'] else ''
    top.append(f'      <tr><td>{i}</td><td><a href="{r["url"]}" target="_blank" rel="noopener noreferrer">{r["name"]}</a>{note}</td><td>{"코스피" if r["mkt"]=="KOSPI" else "코스닥"}</td><td><strong>{r["pct"]:.2f}%</strong></td><td>{r["shares"]:,}주</td><td>{md(r["date"])}</td></tr>')
top='\n'.join(top)
n=len(L); nk=len(k)
ge5=sum(r['pct']>=5 for r in k); lt1=sum(r['pct']<1 for r in k)
import statistics; med=statistics.median(r['pct'] for r in k)
mk=Counter(r['mkt'] for r in L); how=Counter(r['how'] for r in L)
print(n,nk,ge5,lt1,med,mk,how,[r['name'] for r in k[:12]])
body=open('dart_post/body_template.html',encoding='utf-8').read()
for a,b in {'__BARS__':bars,'__TOP__':top,'__N__':str(n),'__NK__':str(nk),'__GE5__':str(ge5),'__LT1__':str(lt1),'__MED__':f'{med:.2f}','__KOSPI__':str(mk['KOSPI']),'__KOSDAQ__':str(mk['KOSDAQ']),'__OLD__':str(how['기취득 자기주식']),'__NEW__':str(n-how['기취득 자기주식'])}.items():
    body=body.replace(a,b)
assert '__' not in body.replace('__init__','')
open('dart_post/body.html','w',encoding='utf-8').write(body)
