# -*- coding: utf-8 -*-
"""예약된 가이드 글 1편 발행: python3 auto/publish_guide.py <site_dir> <slug>
guides_queue/<slug>.json + .body.html → insights/<slug>.html, insights.html 카드, sitemap → design_fixes → validate
"""
import sys, os, subprocess
site, slug = sys.argv[1], sys.argv[2]
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
q = os.path.join(A, 'guides_queue')
if os.path.exists(os.path.join(site, 'insights', slug + '.html')):
    print('already published:', slug); sys.exit(0)
run = lambda *c: subprocess.run(c, check=True)
run('python3', os.path.join(A, 'tools/make_insight.py'), site, os.path.join(q, slug + '.json'), os.path.join(q, slug + '.body.html'))
run('python3', os.path.join(A, 'tools/design_fixes.py'), site)
out = subprocess.run(['python3', os.path.join(A, 'tools/validate_site.py'), site, f'insights/{slug}.html', 'insights.html'], capture_output=True, text=True).stdout
print(out)
if 'OK' not in out.splitlines()[-1]:
    sys.exit('validate failed')
print('published', slug)
