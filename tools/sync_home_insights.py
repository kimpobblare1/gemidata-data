# -*- coding: utf-8 -*-
"""홈에 '읽을 만한 해설' 칸(최신 인사이트 4개)을 넣거나 갱신해요: python3 sync_home_insights.py <site_dir>
insights.html 목록의 위 4개 글을 써요. 홈에 칸이 없으면 '최신 시황' 위에 새로 만들어요."""
import sys, os, re
site = sys.argv[1]; ip = os.path.join(site, 'index.html')
L = open(os.path.join(site, 'insights.html'), encoding='utf-8').read()
cards = re.findall(r'<a class="post-card[^"]*" href="(/insights/[^"]+)">.*?<span class="cat">(.*?)</span>\s*([\d.]+).*?<p class="post-title">(.*?)</p>', L, re.S)[:4]
assert len(cards) == 4
A, B = '    <!-- home-insights:start -->\n', '    <!-- home-insights:end -->\n'
rows = ''.join(f'''        <a href="{u}" class="home-insight-link">
          <span class="home-insight-title">{t.strip()}</span>
          <span class="home-insight-meta">{c} · {d[5:]}</span>
        </a>
''' for u, c, d, t in cards)
block = A + f'''    <style>.home-insight-link{{display:block;padding:12px 4px;border-bottom:1px solid var(--border);text-decoration:none;color:var(--text)}}.home-insight-title{{display:block;font-size:14.5px;font-weight:700;line-height:1.5}}.home-insight-meta{{display:block;margin-top:3px;font-size:12px;color:var(--text-soft)}}.home-insight-link:hover .home-insight-title{{color:var(--accent)}}</style>
    <div class="panel" style="margin-bottom:14px;">
      <div class="panel-head">
        <h3><span class="gi gi-bulb" aria-hidden="true"></span>읽을 만한 해설</h3>
      </div>
      <div style="padding:4px 16px 16px;">
{rows}        <a href="/insights.html" style="display:block; margin-top:12px; text-align:center; font-size:12.5px; font-weight:700; color:var(--accent); padding:9px; border:1px solid var(--border); border-radius:8px; text-decoration:none;">해설 전체보기 →</a>
      </div>
    </div>
''' + B
s = open(ip, encoding='utf-8').read()
if A in s: s = s[:s.index(A)] + block + s[s.index(B) + len(B):]
else:
    anchor = '    <!-- ================= 최신 시황·수급분석 글'
    assert s.count(anchor) == 1; s = s.replace(anchor, block + '\n' + anchor)
    s, n = re.subn(r'\n\s*<a href="/flows\.html"[^>]*>지난 기관·외국인 분석 →</a>', '', s); assert n == 1
open(ip, 'w', encoding='utf-8').write(s); print('home insights', [c[0] for c in cards])
