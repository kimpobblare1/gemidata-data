# -*- coding: utf-8 -*-
"""
인사이트 글 생성 + 등록 (사이트 전용 글)
사용법: python3 make_insight.py <site_dir> <config.json> <body.html>

- body.html: '<div class="wrap">'부터 '</div>'(wrap 닫힘)까지의 본문. 예시는 insight_body_example_20261015.html
- config.json:
  {"slug":"2026-10-15-kospi-circuit-breaker-history-outlook", "date":"2026-10-15",
   "title":"...", "desc":"meta description 150자 내외", "og":"OG 1문장",
   "cat":"국내증시", "excerpt":"insights.html 카드 요약",
   "published":"2026-10-15T23:00:00+09:00"}
- 기준 head: 가장 최근 인사이트(insights/2026-10-15-kospi-circuit-breaker-history-outlook.html)의 head를 복사해
  title/canonical/og/JSON-LD/게시시각만 교체 (CSS: .bars 가로막대, .dbars 양방향 막대, table.num nowrap 포함)
- insights.html 목록 최상단 카드 추가, sitemap.xml에 URL 추가 + insights.html lastmod 갱신, insights-rss.xml 갱신
"""
import sys, os, re, json
site, cfgp, bodyp = sys.argv[1:4]
c = json.load(open(cfgp, encoding='utf-8'))
BASE = 'https://www.gemidata.co.kr'
REF = 'insights/2026-10-15-kospi-circuit-breaker-history-outlook.html'
src = open(os.path.join(site, REF), encoding='utf-8').read()
head = src.split('<div class="wrap">', 1)[0]
ref_url = f'{BASE}/{REF}'
url = f"{BASE}/insights/{c['slug']}.html"
head = head.replace(ref_url, url)
head = re.sub(r'<title>.*?</title>', lambda m: f"<title>{c['title']} | 개미데이터</title>", head)
head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + c['desc'], head)
head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + c['title'] + ' | 개미데이터', head)
head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + c['og'], head)
head = re.sub(r'"headline": "[^"]*"', lambda m: f'"headline": "{c["title"]}"', head)
head = re.sub(r'"description": "[^"]*"', lambda m: f'"description": "{c["desc"]}"', head)
head = re.sub(r'20\d\d-\d\d-\d\dT\d\d:\d\d:\d\d\+09:00', c['published'], head)
body = open(bodyp, encoding='utf-8').read()
assert body.lstrip().startswith('<div class="wrap">')
out = head + body.rstrip() + '\n</body></html>\n'
open(os.path.join(site, f"insights/{c['slug']}.html"), 'w', encoding='utf-8').write(out)

# insights.html 카드 (목록 최상단 = 첫 post-card 앞)
ip = os.path.join(site, 'insights.html')
s = open(ip, encoding='utf-8').read()
m = re.search(r'  <a class="post-card" href="/insights/[^"]+">', s); assert m
dot = c['date'].replace('-', '.')
s = s.replace(m.group(0), f'''  <a class="post-card" href="/insights/{c['slug']}.html">
    <div class="post-meta">
      <span class="cat">{c['cat']}</span>{dot}
    </div>
    <p class="post-title">{c['title']}</p>
    <p class="post-excerpt">{c['excerpt']}</p>
  </a>

''' + m.group(0), 1)
open(ip, 'w', encoding='utf-8').write(s)

# sitemap
sp = os.path.join(site, 'sitemap.xml')
s = open(sp, encoding='utf-8').read()
s, n = re.subn(r'(<loc>%s/insights.html</loc>\n    <lastmod>)[0-9-]+' % re.escape(BASE), r'\g<1>' + c['date'], s); assert n == 1
m = re.search(r'  <url>\n    <loc>%s/insights/[^<]+</loc>' % re.escape(BASE), s); assert m
s = s.replace(m.group(0), f'''  <url>
    <loc>{url}</loc>
    <lastmod>{c['date']}</lastmod>
    <changefreq>never</changefreq>
    <priority>0.6</priority>
  </url>
''' + m.group(0), 1)
open(sp, 'w', encoding='utf-8').write(s)

# insights-rss.xml (네이버 서치어드바이저가 새 글을 찾는 파일) — 빠진 글까지 함께 채움
import subprocess
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sync_insights_rss.py'), site], check=True)
# 홈 '읽을 만한 해설' 칸 갱신
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sync_home_insights.py'), site], check=True)
print('insight created:', url)
