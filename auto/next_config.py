# -*- coding: utf-8 -*-
"""daily_anc_update.py config 중 '사이트 상태로 정해지는 값'을 계산해 출력.
사용법: python3 auto/next_config.py <site_dir> <YYYY-MM-DD>
출력(JSON): prev, list_anchor(필요할 때만), remove_index_card, rss_prev_title_prefix
"""
import sys, os, re, glob, json, html
site, D = sys.argv[1], sys.argv[2]
briefs = sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(site, 'briefs', '*.html')))
older = [b for b in briefs if b[:10] < D or (b[:10] == D and b != D)]
daily = [b for b in older if re.fullmatch(r'\d{4}-\d{2}-\d{2}', b)]
out = {'prev': daily[-1]}

# 시황 목록(market-brief) 맨 위 카드: 주간결산이면 list_anchor로
mb = open(os.path.join(site, 'market-brief.html'), encoding='utf-8').read()
first = re.search(r'<a class="post-card" href="/briefs/([^"]+)\.html">', mb).group(1)
if first != out['prev']:
    out['list_anchor'] = first

# 홈 '최신 시황' 카드 중 가장 오래된 것
ix = open(os.path.join(site, 'index.html'), encoding='utf-8').read()
cards = re.findall(r'href="/briefs/([^"]+)\.html"[^>]*>\s*<span class="(?:brief|latest)[^"]*"', ix)
if not cards:
    sec = ix[ix.find('최신 시황'):]
    cards = list(dict.fromkeys(re.findall(r'href="/briefs/([0-9][^"]+)\.html"', sec)))[:4]
out['home_cards'] = cards
out['remove_index_card'] = cards[-1] if cards else None

# rss 첫 item 제목 앞부분(유일 매칭)
rss = open(os.path.join(site, 'rss.xml'), encoding='utf-8').read()
t = html.unescape(re.search(r'<item>\s*<title>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>', rss, re.S).group(1)).strip()
pref = t[:12]
for n in range(12, len(t) + 1):
    if rss.count(t[:n]) == 1 or n == len(t):
        pref = t[:n]; break
out['rss_prev_title_prefix'] = pref
print(json.dumps(out, ensure_ascii=False, indent=1))
