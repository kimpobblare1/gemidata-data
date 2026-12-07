# -*- coding: utf-8 -*-
"""주간결산 페이지(briefs/YYYY-MM-DD-weekly.html) 부속 파일 갱신.
사용법: python3 weekly_anc_update.py <site_dir> <config.json>
config: date(YYYY-MM-DD), slug(YYYY-MM-DD-weekly), top_card(현재 목록 맨 위 글 슬러그), title, excerpt, rss_desc,
        kospi_idx/pct, kosdaq_idx/pct, remove_index_card, rss_prev_title_prefix
일간 글 prev/next 체인은 건드리지 않음(일간끼리 연결 유지). 다음 일간 config에는 "list_anchor": slug 를 넣을 것.
"""
import json, re, sys, os
from datetime import datetime
site, cfgp = sys.argv[1], sys.argv[2]
c = json.load(open(cfgp, encoding='utf-8'))
D, S, TOP, T = c['date'], c['slug'], c['top_card'], c['title']
dot = D.replace('-', '.'); md = f"{int(D[5:7])}.{D[8:10]}"
rfc = datetime.strptime(D, '%Y-%m-%d').strftime('%a, %d %b %Y') + ' 17:00:00 +0900'
BASE = 'https://www.gemidata.co.kr'
def rw(p, a, b):
    p = os.path.join(site, p); s = open(p, encoding='utf-8').read()
    assert s.count(a) == 1, (p, a[:60], s.count(a)); open(p, 'w', encoding='utf-8').write(s.replace(a, b))
rw('market-brief.html', f'<a class="post-card" href="/briefs/{TOP}.html">', f'''<a class="post-card" href="/briefs/{S}.html">
    <div class="post-meta">
      <span class="tag">주간결산</span>{dot}
      <span class="post-idx {c['kospi_idx']}">코스피 {c['kospi_pct']}</span>
      <span class="post-idx {c['kosdaq_idx']}">코스닥 {c['kosdaq_pct']}</span>
    </div>
    <p class="post-title">{T}</p>
    <p class="post-excerpt">{c['excerpt']}</p>
  </a>

  <a class="post-card" href="/briefs/{TOP}.html">''')
ip = os.path.join(site, 'index.html'); s = open(ip, encoding='utf-8').read()
s2 = re.sub(r'\s*<a href="/briefs/%s.html" class="latest-post-link">.*?</a>' % re.escape(c['remove_index_card']), '', s, count=1, flags=re.S)
assert s2 != s; open(ip, 'w', encoding='utf-8').write(s2)
rw('index.html', f'<a href="/briefs/{TOP}.html" class="latest-post-link">', f'''<a href="/briefs/{S}.html" class="latest-post-link">
          <span class="latest-post-tag">주간결산</span>
          <span class="latest-post-title">{T}</span>
          <span class="latest-post-date">{md}</span>
        </a>
        <a href="/briefs/{TOP}.html" class="latest-post-link">''')
assert open(ip, encoding='utf-8').read().count('class="latest-post-link"') == 4
sp = os.path.join(site, 'sitemap.xml'); s = open(sp, encoding='utf-8').read()
for loc in [f'{BASE}/', f'{BASE}/market-brief.html']:
    s, n = re.subn(r'(<loc>%s</loc>\n    <lastmod>)[0-9-]+(</lastmod>)' % re.escape(loc), r'\g<1>' + D + r'\g<2>', s); assert n == 1
a = f'  <url>\n    <loc>{BASE}/briefs/{TOP}.html</loc>'; assert s.count(a) == 1
s = s.replace(a, f'  <url>\n    <loc>{BASE}/briefs/{S}.html</loc>\n    <lastmod>{D}</lastmod>\n    <changefreq>never</changefreq>\n    <priority>0.6</priority>\n  </url>\n' + a)
open(sp, 'w', encoding='utf-8').write(s)
rp = os.path.join(site, 'rss.xml'); s = open(rp, encoding='utf-8').read()
s, n = re.subn(r'<lastBuildDate>[^<]+</lastBuildDate>', f'<lastBuildDate>{rfc}</lastBuildDate>', s, count=1); assert n == 1
a = '  <item>\n    <title>' + c['rss_prev_title_prefix']; assert s.count(a) == 1
s = s.replace(a, f'''  <item>
    <title>{T}</title>
    <link>{BASE}/briefs/{S}.html</link>
    <guid isPermaLink="true">{BASE}/briefs/{S}.html</guid>
    <pubDate>{rfc}</pubDate>
    <description>{c['rss_desc']}</description>
  </item>

''' + a)
open(rp, 'w', encoding='utf-8').write(s)
print('weekly ancillary updated', S)

# 디자인 리뷰(12/6) 반영: 새 페이지에도 자동 적용
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design_fixes
print("design fixes:", design_fixes.apply(site), "files")
