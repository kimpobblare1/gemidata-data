# -*- coding: utf-8 -*-
"""개미데이터 디자인 리뷰(2026-12-06) 반영 스크립트 — 여러 번 돌려도 안전(idempotent).

사용법: python3 tools/design_fixes.py /home/claude/site [추가 html 파일 ...]
daily_anc_update.py / weekly_anc_update.py 끝에서 자동 호출된다.
"""
import sys, os, re, glob, html as H

MARK = 'gd-fix-20261206'

# ---------- 아이콘 (선 아이콘, CSS mask) ----------
def _svg(body):
    s = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' "
         "stroke-width='2' stroke-linecap='round' stroke-linejoin='round'>" + body + "</svg>")
    return "url(\"data:image/svg+xml," + s.replace('<', '%3C').replace('>', '%3E').replace('#', '%23') + "\")"

ICONS = {
    'bulb':  "<path d='M9 18h6M10 22h4'/><path d='M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.3 1 2.3h6c0-1 .4-1.8 1-2.3A7 7 0 0 0 12 2z'/>",
    'clock': "<circle cx='12' cy='12' r='9'/><path d='M12 7v5l3 2'/>",
    'alert': "<path d='M10.3 3.9 2.2 18a2 2 0 0 0 1.7 3h16.2a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z'/><path d='M12 9v4M12 17h.01'/>",
    'chart': "<path d='M3 3v18h18'/><path d='M8 16v-5M13 16V8M18 16v-3'/>",
    'pen':   "<path d='M12 20h9'/><path d='M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z'/>",
    'eye':   "<path d='M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z'/><circle cx='12' cy='12' r='3'/>",
    'pin':   "<path d='M12 17v5'/><path d='M9 3h6l-1 6 3 3v2H7v-2l3-3z'/>",
    'news':  "<rect x='3' y='4' width='18' height='16' rx='2'/><path d='M7 8h10M7 12h10M7 16h6'/>",
    'book':  "<path d='M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5z'/><path d='M4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5'/>",
    'mega':  "<path d='M3 11v2a1 1 0 0 0 1 1h3l5 4V6L7 10H4a1 1 0 0 0-1 1z'/><path d='M16 9a4 4 0 0 1 0 6'/>",
    'cal':   "<rect x='3' y='5' width='18' height='16' rx='2'/><path d='M16 3v4M8 3v4M3 10h18'/>",
    'up':    "<path d='M3 17l6-6 4 4 8-8'/><path d='M15 7h6v6'/>",
    'down':  "<path d='M3 7l6 6 4-4 8 8'/><path d='M15 17h6v-6'/>",
    'chat':  "<path d='M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z'/>",
    'share': "<path d='M4 12v8h16v-8'/><path d='M12 3v13M7 8l5-5 5 5'/>",
    'hand':  "<path d='M18 11V6a2 2 0 0 0-4 0v5M14 10V4a2 2 0 0 0-4 0v6M10 10.5V6a2 2 0 0 0-4 0v8a8 8 0 0 0 16 0v-2a2 2 0 0 0-4 0'/>",
    'sun':   "<circle cx='12' cy='12' r='4'/><path d='M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4'/>",
    'moon':  "<path d='M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z'/>",
    'check': "<path d='M20 6 9 17l-5-5'/>",
}
EMOJI2ICON = {
    '💡': 'bulb', '⏰': 'clock', '⏳': 'clock', '⚠': 'alert', '📊': 'chart', '📝': 'pen',
    '🔭': 'eye', '📌': 'pin', '📰': 'news', '📖': 'book', '📢': 'mega', '📅': 'cal',
    '📈': 'up', '📉': 'down', '💬': 'chat', '📤': 'share', '✋': 'hand', '✓': 'check',
}
EMO_RE = re.compile('(' + '|'.join(map(re.escape, EMOJI2ICON)) + ')️? ?')

def gi(name):
    return f'<span class="gi gi-{name}" aria-hidden="true"></span>'

ICON_CSS = '.gi{display:inline-block;width:1.05em;height:1.05em;vertical-align:-0.17em;margin-right:5px;background:currentColor;flex-shrink:0;-webkit-mask:var(--gi) center/contain no-repeat;mask:var(--gi) center/contain no-repeat}\n' + \
    '\n'.join(f'.gi-{k}{{--gi:{_svg(v)}}}' for k, v in ICONS.items()) + \
    '\nh1 .gi,h2 .gi,h3 .gi{color:var(--accent)}\n'

CSS = f'''
  /* {MARK} : 디자인 리뷰 반영 */
  .new-badge{{position:static!important;display:inline-block;margin-left:3px;vertical-align:2px;background:#C8323A!important;color:#fff;font-size:9px;font-weight:800;padding:1px 4px!important;line-height:1.3;border-radius:5px}}
  .tab-nav{{position:relative}}
  @media (max-width:1040px){{.tab-nav::after{{content:"";position:absolute;top:0;right:0;bottom:1px;width:36px;pointer-events:none;background:linear-gradient(to right,transparent,var(--surface) 80%)}}}}
  .table-scroll{{background:linear-gradient(to right,var(--surface) 30%,transparent) left center/24px 100% no-repeat local,linear-gradient(to left,var(--surface) 30%,transparent) right center/24px 100% no-repeat local,radial-gradient(farthest-side at 0 50%,rgba(0,0,0,.14),transparent) left center/10px 100% no-repeat scroll,radial-gradient(farthest-side at 100% 50%,rgba(0,0,0,.14),transparent) right center/10px 100% no-repeat scroll}}
  .gd-summary{{background:var(--accent-soft);border-radius:12px;padding:14px 16px;margin:0 0 24px}}
  .gd-summary-title{{font-size:13px;font-weight:800;color:var(--accent);margin:0 0 8px;display:flex;align-items:center}}
  .gd-summary ul{{margin:0;padding-left:18px}}
  .gd-summary li{{font-size:14.5px;line-height:1.65;margin:2px 0;color:var(--text)}}
  .gd-more-btn{{display:block;width:100%;margin:6px 0 24px;padding:13px;border:1px solid var(--border);border-radius:12px;background:var(--surface);color:var(--accent);font-weight:700;font-size:14px;cursor:pointer;font-family:inherit}}
  .gd-more-btn:hover{{border-color:var(--accent)}}
  .post-card.gd-hidden{{display:none}}
  {ICON_CSS}
'''

JS = f'''<script>/* {MARK} */(function(){{
var n=document.querySelector('.tab-nav-inner'),a=n&&n.querySelector('.tab-link.active');
if(a&&n.scrollWidth>n.clientWidth){{var x=a.getBoundingClientRect().left-n.getBoundingClientRect().left+n.scrollLeft;n.scrollLeft=Math.max(0,x-n.clientWidth/2+a.offsetWidth/2);}}
}})();</script>
'''

# 리스트 페이지(시황분석 목록 등): 처음 20개만 보여주고 더보기
MORE_JS = f'''<script>/* {MARK}-more */(function(){{
var cards=[].slice.call(document.querySelectorAll('.post-card'));var STEP=20;if(cards.length<=STEP)return;
var shown=STEP;cards.forEach(function(c,i){{if(i>=shown)c.classList.add('gd-hidden');}});
var b=document.createElement('button');b.type='button';b.className='gd-more-btn';
function label(){{b.textContent='이전 글 더보기 ('+(cards.length-shown)+'개 남음)';}}label();
cards[cards.length-1].parentNode.insertBefore(b,cards[cards.length-1].nextSibling);
b.addEventListener('click',function(){{var to=Math.min(cards.length,shown+STEP);for(var i=shown;i<to;i++)cards[i].classList.remove('gd-hidden');shown=to;if(shown>=cards.length)b.remove();else label();}});
}})();</script>
'''

SPLIT_RE = re.compile(r'(<head\b.*?</head>|<script\b.*?</script>|<style\b.*?</style>|<!--.*?-->|<[^>]+>)', re.S | re.I)

def replace_emoji_in_text(s):
    parts = SPLIT_RE.split(s)
    out = []
    for p in parts:
        if p.startswith('<'):
            out.append(p)
        else:
            out.append(EMO_RE.sub(lambda m: gi(EMOJI2ICON[m.group(1)]), p))
    return ''.join(out)

def summary_box(s):
    """시황 글 상단 '한눈에 보기' — meta description을 2~3문장 요약으로."""
    if 'gd-summary' in s.split('</style>', 1)[-1]:
        return s
    m = re.search(r'<meta name="description" content="([^"]+)"', s)
    if not m or '<div class="index-summary">' not in s:
        return s
    desc = H.unescape(m.group(1)).strip()
    sents = [x.strip() for x in re.split(r'(?<=[요다])\.\s*', desc) if x.strip()]
    sents = [x if x.endswith('.') else x + '.' for x in sents][:3]
    if len(sents) < 2:
        return s
    box = ('\n  <div class="gd-summary"><p class="gd-summary-title">' + gi('check') + '한눈에 보기</p><ul>'
           + ''.join(f'<li>{H.escape(x)}</li>' for x in sents) + '</ul></div>\n')
    i = s.index('<div class="index-summary">')
    j = s.index('</div>\n  </div>', i) + len('</div>\n  </div>')
    return s[:j] + '\n' + box + s[j:]


# ---------- 애드센스 대비 (2026-12-07) ----------
LEGAL = ('<a href="/about.html">소개</a>\n    <a href="/data-policy.html">데이터 출처</a>\n    <a href="/privacy.html">개인정보처리방침</a>\n    <a href="/contact.html">문의하기</a>')
def legal_footer(s):
    """모든 페이지 하단에 소개·개인정보처리방침·문의하기 링크 (애드센스: 정책 페이지 접근성)"""
    if 'href="/privacy.html"' in s and 'href="/data-policy.html"' in s:
        return s
    if 'href="/privacy.html"' in s and 'href="/data-policy.html"' not in s:
        # 이미 정책 링크 묶음이 있는 페이지: 개인정보처리방침 링크 앞에 '데이터 출처'만 추가
        m = re.search(r'\n(\s*)<a( style="[^"]*")? href="/privacy\.html">', s)
        if m:
            st = m.group(2) or ''
            return s[:m.start()] + f'\n{m.group(1)}<a{st} href="/data-policy.html">데이터 출처</a>' + s[m.start():]
    m = list(re.finditer(r'(<div class="footer-nav">.*?)(\n  </div>)', s, re.S))
    if m:
        mm = m[-1]
        links = [l for l in LEGAL.split('\n    ') if re.search(r'href="([^"]+)"', l).group(1) not in mm.group(1)]
        return s[:mm.end(1)] + ''.join('\n    ' + l for l in links) + s[mm.end(1):]
    block = ('<div class="footer-nav gd-legal" style="max-width:860px;margin:40px auto 24px;padding:16px 20px 0;border-top:1px solid #E5E7EB;'
             'font-size:12.5px;display:flex;gap:16px;flex-wrap:wrap">\n    ' + LEGAL.replace('<a ', '<a style="color:#646A73;text-decoration:none" ') + '\n  </div>\n')
    i = s.rfind('</body>')
    return s[:i] + block + s[i:]

def patch_common(s):
    s = s.replace('--text-soft:#8A8F98', '--text-soft:#646A73')
    s = s.replace('--flat:#9AA0A8', '--flat:#6E747D')
    s = s.replace('--accent:#0F9B8E;', '--accent:#0A7A70;')
    s = s.replace('--up:#E5484D', '--up:#D42A36').replace('--down:#3B82F6', '--down:#2563EB')
    s = s.replace('--up:#D64545', '--up:#D42A36').replace('--down:#3B6FE0', '--down:#2563EB')
    if MARK not in s:
        s = s.replace('</style>', CSS + '</style>', 1)
        s = s.replace('</body>', JS + '</body>', 1)
    s = replace_emoji_in_text(s)
    s = legal_footer(s)
    return s

def patch_index(s):
    # H1
    s = s.replace('<h2 class="page-title">시장 스냅샷</h2>\n    <p class="page-sub">코스피·코스닥 수급 현황과 공매도·신용잔고 TOP10 (ETF 제외)</p>',
                  '<h1 class="page-title">오늘의 코스피 수급·공매도·신용잔고</h1>\n    <p class="page-sub">개미데이터가 매일 정리해요 · 코스피·코스닥 수급 현황과 공매도·신용잔고 TOP10 (ETF 제외)</p>')
    # 다크 모드 토글 → 상단 헤더 오른쪽 아이콘
    old_toggle = re.search(r'\n    <div class="theme-toggle-wrap">.*?</div>\n', s, re.S)
    if old_toggle:
        s = s.replace(old_toggle.group(0), '\n', 1)
        btn = ('\n    <button class="theme-icon-btn" id="theme-toggle" role="switch" aria-checked="false" '
               'aria-label="다크 모드 전환" title="다크 모드" onclick="toggleTheme()"><span class="switch-thumb">'
               + gi('sun') + '</span></button>')
        s = s.replace('<span class="brand-tag">데일리 코스피 공매도 순위·신용잔고 보는 사이트</span>',
                      '<span class="brand-tag">데일리 코스피 공매도 순위·신용잔고 보는 사이트</span>' + btn, 1)
    s = s.replace("thumb.textContent = isDark ? '🌙' : '☀️';",
                  "thumb.innerHTML = isDark ? '<span class=\"gi gi-moon\" aria-hidden=\"true\"></span>' : '<span class=\"gi gi-sun\" aria-hidden=\"true\"></span>';")
    # 수급 잠정치 안내
    if 'gd-flow-note' not in s:
        s = s.replace('\n    <div class="index-grid">',
                      '\n    <div class="index-grid">', 1)
        k = s.index('<div class="index-grid">')
        # index-grid 닫는 위치: credit-card 다음 첫 "\n    </div>\n"
        e = s.index('\n    </div>\n', s.index('credit-card', k)) + len('\n    </div>\n')
        note = ('    <p class="gd-flow-note">' + gi('clock') + '카드의 개인·외국인·기관 금액(억 원)은 장중 잠정 집계라 장 마감 확정치와 다를 수 있어요. '
                '확정치는 <a href="/market-brief.html">시황분석</a>에서 확인하세요.</p>\n')
        s = s[:e] + note + s[e:]
    # 차트 라벨 '(현재 기준)' → 날짜
    s = s.replace("setLatestLabel('credit-trend-credit-latest', last?.creditLoanBalance);",
                  "setLatestLabel('credit-trend-credit-latest', last?.creditLoanBalance, last?.date);")
    s = s.replace("setLatestLabel('credit-trend-deposit-latest', last?.custDeposit);",
                  "setLatestLabel('credit-trend-deposit-latest', last?.custDeposit, last?.date);")
    s = s.replace("setLatestLabel('credit-trend-unsettled-latest', last?.unsettledAmt);",
                  "setLatestLabel('credit-trend-unsettled-latest', last?.unsettledAmt, last?.date);")
    s = s.replace("function setLatestLabel(elId, eokVal){", "function setLatestLabel(elId, eokVal, ymd){")
    s = s.replace("el.textContent = eokVal == null ? '' : `${fmtEokToJo(eokVal)} (현재 기준)`;",
                  "el.textContent = eokVal == null ? '' : `${fmtEokToJo(eokVal)} (${ymd ? ymd.slice(4,6)+'/'+ymd.slice(6,8) : '최근'} 기준)`;")
    # JS 문자열 속 이모지
    CLK = '<span class="gi gi-clock" aria-hidden="true"></span>'
    ALR = '<span class="gi gi-alert" aria-hidden="true"></span>'
    s = s.replace("'⏳ 데이터 불러오는 중...'", "'데이터 불러오는 중...'")
    s = s.replace("'⚠ 데이터를 불러오지 못했어요: '", "'데이터를 불러오지 못했어요: '")
    s = s.replace("'⚠ 추이 데이터를 불러오지 못했어요.'", "'추이 데이터를 불러오지 못했어요.'")
    s = s.replace("asofEl.innerHTML = `⚠️ ", "asofEl.innerHTML = `" + ALR)
    s = s.replace("asofEl.textContent = `⏰ ${fmtBsopDate(mc.date)}", "asofEl.innerHTML = `" + CLK + "${fmtBsopDate(mc.date)}")
    s = s.replace("? '⏰ 기관 매매", "? '" + CLK + "기관 매매").replace(": '⏰ 외국인 매매", ": '" + CLK + "외국인 매매")
    s = s.replace("emptyNote.textContent = isTooEarly\n        ? '⏰ ", "emptyNote.innerHTML = isTooEarly\n        ? '" + CLK)
    # 모바일: TOP 표에서 '변동금액' 열 숨김 (오른쪽 비중·금액 칸이 보이도록)
    if 'gd-mobile-cols' not in s:
        rules = []
        for m in re.finditer(r'<thead><tr>(.*?)</tr></thead>\s*<tbody id="([^"]+)"', s, re.S):
            ths = re.findall(r'<th[^>]*>(.*?)</th>', m.group(1))
            if '변동금액' in ths and len(ths) >= 6:
                n = ths.index('변동금액') + 1
                tid = m.group(2)
                rules.append(f'#{tid} td:nth-child({n})')
                rules.append(f'table:has(#{tid}) th:nth-child({n})')
        if rules:
            css = ('\n  /* gd-mobile-cols */\n  @media (max-width:640px){ ' + ','.join(rules) + '{display:none} }\n')
            s = s.replace('</style>', css + '</style>', 1)
    # 헤더 아이콘 버튼 / 메모 스타일
    if 'theme-icon-btn{' not in s:
        s = s.replace('</style>', '''
  .topbar-inner{position:relative}
  .theme-icon-btn{margin-left:auto;align-self:center;width:34px;height:34px;border-radius:50%;border:1px solid var(--border);background:var(--surface);color:var(--text-soft);display:flex;align-items:center;justify-content:center;cursor:pointer;padding:0}
  .theme-icon-btn:hover{color:var(--accent);border-color:var(--accent)}
  .theme-icon-btn .switch-thumb{display:flex;font-size:16px}
  .theme-icon-btn .gi{margin:0}
  .gd-flow-note{font-size:11.5px;color:var(--text-soft);margin:-4px 0 16px;line-height:1.5}
  .gd-flow-note a{color:var(--accent);font-weight:700}
  @media (max-width:480px){ .brand-tag{display:none} .gd-flow-note{margin:-4px 0 12px} }
</style>''', 1)
    if 'gd-chip' not in s:
        s = s.replace('</style>', '\n  /* gd-chip: 비율 칩 글자 대비 (테두리 진하기로 크기 표현은 유지) */\n  :root:not(.dark) .ratio-chip{color:#8A4B06!important}\n</style>', 1)
    return s

def patch_list(s):
    if MARK + '-more' not in s and s.count('class="post-card"') > 20:
        s = s.replace('</body>', MORE_JS + '</body>', 1)
    if 'gd-meta-fit2' not in s:
        s = s.replace('</style>', '''
  /* gd-meta-fit2 */
  .post-idx{white-space:nowrap}
  @media (max-width:480px){ .post-meta{font-size:11px;gap:5px;flex-wrap:nowrap} .post-meta .tag{padding:2px 6px;white-space:nowrap} .post-idx{font-size:11px} }
</style>''', 1)
    return s

def patch_file(path, site):
    s0 = s = open(path, encoding='utf-8').read()
    s = patch_common(s)
    rel = os.path.relpath(path, site) if site else ''
    if rel == 'index.html':
        s = patch_index(s)
    if rel in ('market-brief.html', 'insights.html', 'flows.html'):
        s = patch_list(s)
    if rel.startswith('briefs' + os.sep):
        s = summary_box(s)
    if s != s0:
        open(path, 'w', encoding='utf-8').write(s)
        return True
    return False

def apply(site, extra=()):
    files = glob.glob(os.path.join(site, '**', '*.html'), recursive=True)
    n = sum(patch_file(f, site) for f in files)
    for f in extra:
        if os.path.exists(f):
            n += patch_file(f, None)
    return n

if __name__ == '__main__':
    site = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/site'
    print('design fixes applied to', apply(site, sys.argv[2:]), 'files')
