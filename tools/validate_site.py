# -*- coding: utf-8 -*-
"""사이트 파일 검증: python3 validate_site.py <site_dir> <html 상대경로...>
- div/a/tr/table/p 태그 짝, JSON-LD 파싱, '{{' 잔여, </html> 종료, sitemap/rss XML 파싱, index 카드 4개"""
import re, json, sys, os, xml.dom.minidom as m
site = sys.argv[1]
ok = True
for p in sys.argv[2:]:
    s = open(os.path.join(site, p), encoding='utf-8').read()
    for t in ['div', 'a', 'tr', 'table', 'p']:
        o, c = len(re.findall(r'<%s[\s>]' % t, s)), s.count('</%s>' % t)
        if o != c: print('❌', p, t, o, c); ok = False
    for j in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try: json.loads(j)
        except Exception as e: print('❌ JSON-LD', p, e); ok = False
    if '{{' in s: print('❌ {{ 남음', p); ok = False
    if not s.rstrip().endswith('</html>'): print('❌ </html> 없음', p); ok = False
    print(p, 'hl칸:', s.count('<td class="hl">'), '네이버링크:', 'blog.naver' in s)
for x in ['sitemap.xml', 'rss.xml', 'insights-rss.xml']:
    m.parse(os.path.join(site, x))
sm = open(os.path.join(site, 'sitemap.xml')).read(); rs = open(os.path.join(site, 'rss.xml')).read()
print('sitemap URL', sm.count('<url>'), '/ rss item', rs.count('<item>'), '/ index 카드', open(os.path.join(site, 'index.html')).read().count('class="latest-post-link"'))
# 검색에 공개된 글이 사이트맵·RSS에서 빠지지 않았는지 확인
import glob
ir = open(os.path.join(site, 'insights-rss.xml'), encoding='utf-8').read()
for f in sorted(glob.glob(os.path.join(site, 'insights', '*.html')) + glob.glob(os.path.join(site, 'briefs', '*.html'))):
    rel = os.path.relpath(f, site)
    if re.search(r'name="robots"[^>]*noindex', open(f, encoding='utf-8').read()): continue
    if f'/{rel}</loc>' not in sm: print('❌ 사이트맵에 없음', rel); ok = False
    if rel.startswith('insights') and f'/{rel}</link>' not in ir: print('❌ 인사이트 RSS에 없음 (sync_insights_rss.py 실행)', rel); ok = False
print('OK' if ok else 'FAIL')
