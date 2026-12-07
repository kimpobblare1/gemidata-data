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
for x in ['sitemap.xml', 'rss.xml']:
    m.parse(os.path.join(site, x))
sm = open(os.path.join(site, 'sitemap.xml')).read(); rs = open(os.path.join(site, 'rss.xml')).read()
print('sitemap URL', sm.count('<url>'), '/ rss item', rs.count('<item>'), '/ index 카드', open(os.path.join(site, 'index.html')).read().count('class="latest-post-link"'))
print('OK' if ok else 'FAIL')
