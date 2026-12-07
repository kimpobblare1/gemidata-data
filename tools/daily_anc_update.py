# -*- coding: utf-8 -*-
"""
매일 시황 페이지(briefs/YYYY-MM-DD.html)를 만든 뒤, 부속 파일 5개를 한 번에 갱신하는 스크립트.
사용법:  python3 daily_anc_update.py <site_dir> <config.json>

config.json 예시 (10/15 실제 값):
{
  "date": "2026-10-15",            # 새 글 날짜
  "prev": "2026-10-14",            # 직전 글 날짜 (주간결산이면 "2026-10-11-weekly"처럼 슬러그 그대로)
  "prev_label": "2026.10.14 일간 시황",   # 직전 글 '다음 글' 링크에 쓰일 라벨이 아니라, 직전 글의 '이전 글' 라벨을 찾기 위한 값 → 아래 설명
  "title": "외국인 삼성전자·SK하이닉스 3조 매도…코스피 7.57% 폭락 5554, …",
  "excerpt": "market-brief 카드 요약 2문장",
  "rss_desc": "rss description 2문장",
  "kospi_idx": "down", "kospi_pct": "▼7.57%",
  "kosdaq_idx": "down", "kosdaq_pct": "▼7.65%",
  "remove_index_card": "2026-10-11-weekly",   # 홈 '최신 시황' 카드 4개 유지: 가장 오래된 카드 슬러그
  "rss_prev_title_prefix": "외국인 SK하이닉스 7천억대"   # rss 첫 item 제목 앞부분(유일하게 매칭되는 문자열)
}
직전 글 처리: 직전 글의 post-nav는 '<a href="/briefs/(그 전 글)">← 이전 글 (...)</a>\n    <span></span>' 형태.
이 스크립트는 <span></span>을 다음 글 링크로 바꾸고, rel="prev" 줄 뒤에 rel="next"를 추가한다.
각 치환은 '정확히 1번' 매칭되어야 하며, 아니면 AssertionError로 멈춘다(잘못된 덮어쓰기 방지).
"""
import json, re, sys, os
from datetime import datetime

site, cfgp = sys.argv[1], sys.argv[2]
c = json.load(open(cfgp, encoding='utf-8'))
D, P, T = c['date'], c['prev'], c['title']
dot = D.replace('-', '.')
md = f"{int(D[5:7])}.{D[8:10]}"
dt = datetime.strptime(D, '%Y-%m-%d')
rfc = dt.strftime('%a, %d %b %Y') + ' 18:00:00 +0900'
BASE = 'https://www.gemidata.co.kr'

def rw(p, pairs):
    p = os.path.join(site, p)
    s = open(p, encoding='utf-8').read()
    for a, b in pairs:
        n = s.count(a) if isinstance(a, str) else len(a.findall(s))
        assert n == 1, (p, str(a)[:70], n)
        s = s.replace(a, b) if isinstance(a, str) else a.sub(lambda m: b(m), s)
    open(p, 'w', encoding='utf-8').write(s)

# 1) 직전 글: rel=next + 다음 글 링크
prevp = f'briefs/{P}.html'
s = open(os.path.join(site, prevp), encoding='utf-8').read()
m = re.search(r'<link rel="prev" href="[^"]+">', s); assert m
s = s.replace(m.group(0), m.group(0) + f'\n<link rel="next" href="{BASE}/briefs/{D}.html">', 1)
m2 = re.search(r'(<a href="/briefs/[^"]+">← 이전 글 \([^)]*\)</a>\n    )<span></span>', s); assert m2, 'post-nav span 없음'
s = s.replace(m2.group(0), m2.group(1) + f'<a href="/briefs/{D}.html">다음 글 ({dot} 일간 시황) →</a>', 1)
open(os.path.join(site, prevp), 'w', encoding='utf-8').write(s)

# 2) market-brief.html 카드
LA = c.get('list_anchor', P)  # 주간결산 직후엔 주간 슬러그를 넣어 목록 맨 위에 새 글이 오게 함
card = f'''<a class="post-card" href="/briefs/{D}.html">
    <div class="post-meta">
      <span class="tag">시황분석</span>{dot}
      <span class="post-idx {c['kospi_idx']}">코스피 {c['kospi_pct']}</span>
      <span class="post-idx {c['kosdaq_idx']}">코스닥 {c['kosdaq_pct']}</span>
    </div>
    <p class="post-title">{T}</p>
    <p class="post-excerpt">{c['excerpt']}</p>
  </a>

  <a class="post-card" href="/briefs/{LA}.html">'''
rw('market-brief.html', [(f'<a class="post-card" href="/briefs/{LA}.html">', card)])

# 3) index.html 최신 카드 (맨 위 추가 + 가장 오래된 카드 제거 → 4개 유지)
ip = os.path.join(site, 'index.html')
s = open(ip, encoding='utf-8').read()
s2 = re.sub(r'\s*<a href="/briefs/%s.html" class="latest-post-link">.*?</a>' % re.escape(c['remove_index_card']), '', s, count=1, flags=re.S)
assert s2 != s, '제거할 카드 없음'
open(ip, 'w', encoding='utf-8').write(s2)
rw('index.html', [(f'<a href="/briefs/{LA}.html" class="latest-post-link">', f'''<a href="/briefs/{D}.html" class="latest-post-link">
          <span class="latest-post-tag">시황·수급</span>
          <span class="latest-post-title">{T}</span>
          <span class="latest-post-date">{md}</span>
        </a>
        <a href="/briefs/{LA}.html" class="latest-post-link">''')])
assert open(ip, encoding='utf-8').read().count('class="latest-post-link"') == 4

# 4) sitemap.xml
sp = os.path.join(site, 'sitemap.xml')
s = open(sp, encoding='utf-8').read()
for loc in [f'{BASE}/', f'{BASE}/market-brief.html']:
    s, n = re.subn(r'(<loc>%s</loc>\n    <lastmod>)[0-9-]+(</lastmod>)' % re.escape(loc), r'\g<1>' + D + r'\g<2>', s); assert n == 1, loc
a = f'  <url>\n    <loc>{BASE}/briefs/{LA}.html</loc>'
assert s.count(a) == 1
s = s.replace(a, f'''  <url>
    <loc>{BASE}/briefs/{D}.html</loc>
    <lastmod>{D}</lastmod>
    <changefreq>never</changefreq>
    <priority>0.6</priority>
  </url>
''' + a)
open(sp, 'w', encoding='utf-8').write(s)

# 5) rss.xml
rp = os.path.join(site, 'rss.xml')
s = open(rp, encoding='utf-8').read()
s, n = re.subn(r'<lastBuildDate>[^<]+</lastBuildDate>', f'<lastBuildDate>{rfc}</lastBuildDate>', s, count=1); assert n == 1
a = '  <item>\n    <title>' + c['rss_prev_title_prefix']
assert s.count(a) == 1, 'rss 첫 item 매칭 실패'
s = s.replace(a, f'''  <item>
    <title>{T}</title>
    <link>{BASE}/briefs/{D}.html</link>
    <guid isPermaLink="true">{BASE}/briefs/{D}.html</guid>
    <pubDate>{rfc}</pubDate>
    <description>{c['rss_desc']}</description>
  </item>

''' + a)
open(rp, 'w', encoding='utf-8').write(s)
print('ancillary updated for', D)

# 디자인 리뷰(12/6) 반영: 새 페이지에도 자동 적용
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design_fixes
print("design fixes:", design_fixes.apply(site), "files")
