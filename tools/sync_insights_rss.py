# -*- coding: utf-8 -*-
"""insights-rss.xml에 빠진 인사이트 글을 채워요: python3 sync_insights_rss.py <site_dir>
- insights.html 목록 순서(최신 먼저)에 있는 글 중 RSS에 없는 글만 추가해요. 이미 있는 항목은 건드리지 않아요.
- 발행 시각은 글 안의 datePublished, 설명은 목록 카드 요약을 써요. noindex 글은 넣지 않아요."""
import sys, os, re, html
from datetime import datetime, timezone, timedelta
from email.utils import format_datetime
site = sys.argv[1]
BASE = 'https://www.gemidata.co.kr'
KST = timezone(timedelta(hours=9))
rp = os.path.join(site, 'insights-rss.xml')
rss = open(rp, encoding='utf-8').read()
cards = re.findall(r'<a class="post-card[^"]*" href="/insights/([^"]+)\.html">.*?<p class="post-title">(.*?)</p>\s*<p class="post-excerpt">(.*?)</p>',
                   open(os.path.join(site, 'insights.html'), encoding='utf-8').read(), re.S)
def plain(t):  # HTML 문구 → XML에 안전한 글자
    return html.escape(html.unescape(re.sub(r'<[^>]+>', '', t)).strip(), quote=False)
def when(slug):
    src = open(os.path.join(site, 'insights', slug + '.html'), encoding='utf-8').read()
    if re.search(r'name="robots"[^>]*noindex', src): return None
    m = re.search(r'"datePublished":\s*"([^"]+)"', src)
    if not m: sys.exit('datePublished 없음: ' + slug)
    d = datetime.fromisoformat(m.group(1))
    return d if d.tzinfo else d.replace(tzinfo=KST)
items = {m.group(1): m.group(0) for m in re.finditer(r'  <item>(?:(?!</item>).)*?/insights/([^<"]+)\.html</link>.*?</item>\n', rss, re.S)}
added = []
for slug, title, desc in cards:
    if slug in items: continue
    d = when(slug)
    if d is None: continue
    u = f'{BASE}/insights/{slug}.html'
    items[slug] = (f'  <item>\n    <title>{plain(title)}</title>\n    <link>{u}</link>\n    <guid isPermaLink="true">{u}</guid>\n'
                   f'    <pubDate>{format_datetime(d.astimezone(KST))}</pubDate>\n    <description>{plain(desc)}</description>\n  </item>\n')
    added.append(slug)
if added:
    from email.utils import parsedate_to_datetime
    pub = lambda x: parsedate_to_datetime(re.search(r'<pubDate>(.*?)</pubDate>', x).group(1))
    body = sorted(items.values(), key=pub, reverse=True)
    i, j = rss.index('  <item>'), rss.rindex('</item>\n') + len('</item>\n')
    rss = rss[:i] + '\n'.join(body) + rss[j:]
    rss = re.sub(r'<lastBuildDate>.*?</lastBuildDate>', f'<lastBuildDate>{format_datetime(pub(body[0]))}</lastBuildDate>', rss)
    open(rp, 'w', encoding='utf-8').write(rss)
print('insights-rss 추가', len(added), '/ 전체', len(items))
