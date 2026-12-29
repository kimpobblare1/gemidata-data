# -*- coding: utf-8 -*-
"""네이버 링크를 사이트 페이지에 추가: python3 add_naver_link.py <site_dir> <briefs/YYYY-MM-DD.html> <naver_url>
위치: post-nav 바로 위 (10/12 페이지와 동일한 disclaimer 블록)"""
import sys, os, re
site, p, url = sys.argv[1:4]
fp = os.path.join(site, p)
s = open(fp, encoding='utf-8').read()
a = '  <div class="post-nav">'
if s.count(a) != 1:  # 인사이트(공시 해설) 글은 post-nav 대신 footer-nav 위에 넣는다
    a = '  <div class="footer-nav">'
assert s.count(a) == 1, 'post-nav/footer-nav 없음'
assert 'blog.naver' not in s, '이미 네이버 링크 있음'
s = s.replace(a, f'''  <div class="disclaimer">
    <span class="gi gi-pen" aria-hidden="true"></span>이 글은 <a href="{url}" target="_blank" rel="noopener noreferrer">네이버 블로그</a>에서도 보실 수 있어요.
  </div>

''' + a)
for t in ['div', 'a']:
    assert len(re.findall(r'<%s[\s>]' % t, s)) == s.count('</%s>' % t)
open(fp, 'w', encoding='utf-8').write(s)
print('added', url, '→', p)
