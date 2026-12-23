# -*- coding: utf-8 -*-
"""
일일 마감 글 그래프 3종 생성기 (2026-12-23 사용자 요청: 시황글에 그래프 2~3개)

사용법 (site_fill 실행 뒤, daily_anc_update 전에):
  python3 /home/claude/handoff/tools/daily_charts.py /home/claude/site /home/claude/gd /home/claude/facts_YYYYMMDD.json YYYY-MM-DD

만드는 것
  chart1  최근 10거래일 코스피 종가 + 외국인·기관 순매수 (발행된 일간 글의 표 값 = 기사 확정치)
  chart2  오늘 외국인·기관 순매수/순매도 TOP5 (facts, 개미데이터 잠정 집계)
  chart3  시장 신용융자잔고 최근 20거래일 (gd/credit-trend.json + facts.marketCredit)

출력
  /home/claude/charts_YYYYMMDD/chartN.svg, chartN.png(워드·네이버용 2배 해상도), charts.json
  사이트 글(briefs/YYYY-MM-DD.html)에 <figure class="gd-chart"> 3개를 정해진 자리에 넣는다(다시 돌려도 중복 없음).

규칙(dataviz): 이중 축 금지(패널 분리), 막대 굵기 24px 이하·끝 4px 둥글게, 선 2px,
라벨은 끝값·핵심값만, 상승=빨강 #D42A36 / 하락=파랑 #2563EB(검증 통과), 선=틸 #0A7A70.
숫자는 지어내지 않는다: 모든 값은 위 원천에서만 읽는다.
"""
import glob, html, json, os, re, sys

UP, DOWN, LINE = '#D42A36', '#2563EB', '#0A7A70'
INK, SOFT, GRID = '#16181C', '#646A73', '#E8EAED'
W = 420  # viewBox 폭 (모바일 350px에서도 글자 10px 이상)


def esc(t):
    return html.escape(str(t), quote=True)


def num(t):
    return int(t.replace(',', '').replace('−', '-').replace('+', ''))


def fmt_eok(v, sign=True):
    s = f'{abs(v):,}'
    return (('+' if v > 0 else '-' if v < 0 else '') if sign else '') + s


def fmt_jo(eok):
    """억 → '1조1,319억' 형식"""
    a = abs(eok); jo, rest = divmod(a, 10000)
    sgn = '-' if eok < 0 else '+'
    if jo and rest:
        return f'{sgn}{jo}조{rest:,}억'
    if jo:
        return f'{sgn}{jo}조'
    return f'{sgn}{rest:,}억'


def nice_ticks(lo, hi, n=4):
    import math
    span = hi - lo or abs(hi) or 1
    raw = span / n
    mag = 10 ** math.floor(math.log10(raw))
    step = min((s * mag for s in (1, 2, 2.5, 5, 10) if s * mag >= raw), default=10 * mag)
    start = math.floor(lo / step) * step
    ticks, t = [], start
    while t <= hi + step * 0.001:
        ticks.append(round(t, 6)); t += step
    if ticks[-1] < hi:
        ticks.append(round(ticks[-1] + step, 6))
    return ticks


def bar_path(x, y0, y1, w, r=4):
    """세로 막대: 기준선(y0) 쪽은 각지게, 데이터 끝(y1)은 둥글게"""
    h = abs(y1 - y0); r = min(r, h / 2, w / 2)
    if y1 < y0:  # 위로
        return (f'M{x:.1f},{y0:.1f}V{y1 + r:.1f}Q{x:.1f},{y1:.1f} {x + r:.1f},{y1:.1f}'
                f'H{x + w - r:.1f}Q{x + w:.1f},{y1:.1f} {x + w:.1f},{y1 + r:.1f}V{y0:.1f}Z')
    return (f'M{x:.1f},{y0:.1f}V{y1 - r:.1f}Q{x:.1f},{y1:.1f} {x + r:.1f},{y1:.1f}'
            f'H{x + w - r:.1f}Q{x + w:.1f},{y1:.1f} {x + w:.1f},{y1 - r:.1f}V{y0:.1f}Z')


def hbar_path(x0, x1, y, h, r=4):
    """가로 막대: 기준선(x0) 쪽은 각지게, 끝(x1)은 둥글게"""
    w = abs(x1 - x0); r = min(r, w / 2, h / 2)
    if x1 > x0:
        return (f'M{x0:.1f},{y:.1f}H{x1 - r:.1f}Q{x1:.1f},{y:.1f} {x1:.1f},{y + r:.1f}'
                f'V{y + h - r:.1f}Q{x1:.1f},{y + h:.1f} {x1 - r:.1f},{y + h:.1f}H{x0:.1f}Z')
    return (f'M{x0:.1f},{y:.1f}H{x1 + r:.1f}Q{x1:.1f},{y:.1f} {x1:.1f},{y + r:.1f}'
            f'V{y + h - r:.1f}Q{x1:.1f},{y + h:.1f} {x1 + r:.1f},{y + h:.1f}H{x0:.1f}Z')


def svg_open(h, label):
    return (f'<svg viewBox="0 0 {W} {h}" width="100%" role="img" aria-label="{esc(label)}" '
            f'xmlns="http://www.w3.org/2000/svg" style="display:block;font-family:inherit">'
            f'<rect width="{W}" height="{h}" fill="#FFFFFF"/>')


def text(x, y, t, size=11, fill=SOFT, anchor='start', weight=400):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}">{esc(t)}</text>')


# ───────────────────────── 데이터 ─────────────────────────
def history(site, date, n=10):
    rows = []
    for f in sorted(glob.glob(os.path.join(site, 'briefs', '20??-??-??.html'))):
        d = os.path.basename(f)[:-5]
        if d > date:
            continue
        s = open(f, encoding='utf-8').read()
        m = re.search(r'<td>코스피</td><td[^>]*>([+\-−]?[\d,]+)억</td><td[^>]*>([+\-−]?[\d,]+)억</td><td[^>]*>([+\-−]?[\d,]+)억</td>', s)
        k = re.search(r'<div class="name">KOSPI</div>\s*<div class="value">([\d,.]+)</div>', s)
        if m and k:
            rows.append({'date': d, 'kospi': float(k.group(1).replace(',', '')),
                         'ind': num(m.group(1)), 'frg': num(m.group(2)), 'inst': num(m.group(3))})
    return rows[-n:]


def credit_series(gd, facts, n=20):
    s = json.load(open(os.path.join(gd, 'credit-trend.json'), encoding='utf-8'))['data']['series']
    pts = {x['date']: x['creditLoanBalance'] for x in s}
    mc = facts.get('marketCredit') or {}
    if mc.get('date') and mc.get('creditLoanBalance'):
        pts[mc['date']] = mc['creditLoanBalance']
    return sorted(pts.items())[-n:]


def md(d):  # 20261222 / 2026-12-22 → 12/22
    d = d.replace('-', '')
    return f'{int(d[4:6])}/{int(d[6:8])}'


# ───────────────────────── chart1 ─────────────────────────
def chart1(rows):
    n = len(rows)
    L, R = 52, 16
    pw = W - L - R
    slot = pw / n
    xs = [L + slot * (i + 0.5) for i in range(n)]
    out = []
    # 패널1: 코스피 종가
    t1, h1 = 34, 118
    vals = [r['kospi'] for r in rows]
    ticks = nice_ticks(min(vals), max(vals), 3)
    lo, hi = ticks[0], ticks[-1]
    Y = lambda v: t1 + h1 - (v - lo) / (hi - lo) * h1
    out.append(text(L - 44, 18, '코스피 종가', 12, INK, weight=700))
    for t in ticks:
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{Y(t):.1f}" y2="{Y(t):.1f}" stroke="{GRID}" stroke-width="1"/>')
        out.append(text(L - 6, Y(t) + 4, f'{t:,.0f}', 10.5, SOFT, 'end'))
    pts = ' '.join(f'{x:.1f},{Y(v):.1f}' for x, v in zip(xs, vals))
    out.append(f'<polyline points="{pts}" fill="none" stroke="{LINE}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
    for x, r in zip(xs, rows):
        out.append(f'<circle cx="{x:.1f}" cy="{Y(r["kospi"]):.1f}" r="9" fill="transparent"><title>{md(r["date"])} 코스피 {r["kospi"]:,.2f}</title></circle>')
    ex, ey = xs[-1], Y(vals[-1])
    out.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="4.5" fill="{LINE}" stroke="#FFFFFF" stroke-width="2"/>')
    imax = max(range(n), key=lambda i: vals[i])
    below = n > 1 and vals[-2] > vals[-1] and ey < t1 + h1 - 14
    out.append(text(ex - 8, ey + 20 if below else ey - 10, f'{vals[-1]:,.2f}', 11, INK, 'end', 700))
    if imax != n - 1:
        out.append(text(xs[imax], Y(vals[imax]) - 8, f'고점 {vals[imax]:,.0f}', 10, SOFT, 'middle'))
    # 패널2·3: 외국인·기관 (같은 눈금)
    allv = [r['frg'] for r in rows] + [r['inst'] for r in rows] + [0]
    fticks = nice_ticks(min(allv), max(allv), 5)
    flo, fhi = fticks[0], fticks[-1]
    bw = min(24, slot * 0.56)
    y_next = t1 + h1 + 34
    for key, name in (('frg', '외국인 순매수(억 원)'), ('inst', '기관 순매수(억 원)')):
        top, h = y_next + 12, 84
        F = lambda v: top + h - (v - flo) / (fhi - flo) * h
        out.append(text(L - 44, y_next + 2, name, 12, INK, weight=700))
        for t in (flo, 0, fhi):
            out.append(f'<line x1="{L}" x2="{W - R}" y1="{F(t):.1f}" y2="{F(t):.1f}" stroke="{GRID if t else "#C9CDD3"}" stroke-width="1"/>')
            out.append(text(L - 6, F(t) + 4, f'{t / 10000:g}조' if t else '0', 10.5, SOFT, 'end'))
        for i, (x, r) in enumerate(zip(xs, rows)):
            v = r[key]
            if v == 0:
                continue
            c = UP if v > 0 else DOWN
            out.append(f'<path d="{bar_path(x - bw / 2, F(0), F(v), bw)}" fill="{c}"><title>{md(r["date"])} {name.split("(")[0]} {fmt_eok(v)}억</title></path>')
        v = rows[-1][key]
        ly = F(v) - 6 if v >= 0 else F(v) + 14
        out.append(text(xs[-1] + bw / 2, ly, fmt_jo(v), 10.5, INK, 'end', 700))
        y_next = top + h + 22
    for x, r in zip(xs, rows):
        out.append(text(x, y_next - 2, md(r['date']), 10, SOFT, 'middle'))
    H = y_next + 6
    label = f'최근 {n}거래일 코스피 종가와 외국인·기관 순매수'
    return svg_open(H, label) + ''.join(out) + '</svg>', label


# ───────────────────────── chart2 ─────────────────────────
def chart2(facts):
    cross = {c['name'] for c in facts.get('cross', [])}
    blocks = [('외국인', facts['foreignBuy'], facts['foreignSell']),
              ('기관', facts['instBuy'], facts['instSell'])]
    NAMEW, R = 112, 58
    mid = NAMEW + (W - NAMEW - R) * 0.5
    half = (W - NAMEW - R) * 0.5
    rh, bh = 21, 13
    out, y = [], 6
    for title, buy, sell in blocks:
        items = [(x['name'], x['eok']) for x in buy] + [(x['name'], x['eok']) for x in sell]
        m = max(abs(v) for _, v in items) or 1
        out.append(text(4, y + 14, f'{title} 순매수·순매도 TOP5 (억 원)', 12, INK, weight=700))
        y += 24
        y0 = y
        for nm, v in items:
            star = ' ★' if nm in cross else ''
            out.append(text(NAMEW - 8, y + bh - 2, nm + star, 11, INK, 'end'))
            x1 = mid + v / m * half
            c = UP if v > 0 else DOWN
            out.append(f'<path d="{hbar_path(mid, x1, y, bh)}" fill="{c}"><title>{title} {nm} {fmt_eok(v)}억</title></path>')
            if v > 0:
                out.append(text(x1 + 5, y + bh - 2, fmt_eok(v), 10.5, INK, 'start', 700))
            else:
                out.append(text(x1 - 5 if x1 - 5 > NAMEW + 30 else mid + 5, y + bh - 2, fmt_eok(v), 10.5, INK,
                                'end' if x1 - 5 > NAMEW + 30 else 'start', 700))
            y += rh
        out.append(f'<line x1="{mid:.1f}" x2="{mid:.1f}" y1="{y0 - 4}" y2="{y - 4}" stroke="#C9CDD3" stroke-width="1"/>')
        y += 14
    out.append(text(4, y + 2, '★ 기관·외국인 TOP5에 함께 오른 종목', 10, SOFT))
    H = y + 10
    label = '오늘 외국인·기관 순매수·순매도 TOP5'
    return svg_open(H, label) + ''.join(out) + '</svg>', label


# ───────────────────────── chart3 ─────────────────────────
def chart3(series):
    n = len(series)
    L, R, T, h = 52, 16, 34, 150
    pw = W - L - R
    xs = [L + pw * i / (n - 1) for i in range(n)]
    vals = [v / 10000 for _, v in series]  # 억 → 조
    ticks = nice_ticks(min(vals), max(vals), 3)
    lo, hi = ticks[0], ticks[-1]
    Y = lambda v: T + h - (v - lo) / (hi - lo) * h
    out = [text(L - 44, 18, '시장 신용융자잔고 (조 원)', 12, INK, weight=700)]
    for t in ticks:
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{Y(t):.1f}" y2="{Y(t):.1f}" stroke="{GRID}" stroke-width="1"/>')
        out.append(text(L - 6, Y(t) + 4, f'{t:g}', 10.5, SOFT, 'end'))
    area = f'M{xs[0]:.1f},{T + h}L' + 'L'.join(f'{x:.1f},{Y(v):.1f}' for x, v in zip(xs, vals)) + f'L{xs[-1]:.1f},{T + h}Z'
    out.append(f'<path d="{area}" fill="{LINE}" fill-opacity="0.1"/>')
    pts = ' '.join(f'{x:.1f},{Y(v):.1f}' for x, v in zip(xs, vals))
    out.append(f'<polyline points="{pts}" fill="none" stroke="{LINE}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
    for x, (d, v) in zip(xs, series):
        out.append(f'<circle cx="{x:.1f}" cy="{Y(v / 10000):.1f}" r="8" fill="transparent"><title>{md(d)} {v:,}억 원</title></circle>')
    out.append(f'<circle cx="{xs[-1]:.1f}" cy="{Y(vals[-1]):.1f}" r="4.5" fill="{LINE}" stroke="#FFFFFF" stroke-width="2"/>')
    out.append(text(xs[-1], Y(vals[-1]) - 10, f'{series[-1][1] / 10000:.2f}조', 11, INK, 'end', 700))
    out.append(f'<circle cx="{xs[0]:.1f}" cy="{Y(vals[0]):.1f}" r="4" fill="{LINE}" stroke="#FFFFFF" stroke-width="2"/>')
    sy = Y(vals[0]) + 18 if Y(vals[0]) < T + 16 else Y(vals[0]) - 10
    out.append(text(xs[0] + 8, sy, f'{series[0][1] / 10000:.2f}조', 10.5, SOFT, 'start'))
    step = max(1, (n - 1) // 4)
    idx = list(range(0, n, step))
    if idx[-1] != n - 1:
        if n - 1 - idx[-1] < step * 0.6:
            idx[-1] = n - 1
        else:
            idx.append(n - 1)
    for i in idx:
        out.append(text(xs[i], T + h + 18, md(series[i][0]), 10, SOFT, 'middle'))
    H = T + h + 26
    label = f'시장 신용융자잔고 최근 {n}거래일'
    return svg_open(H, label) + ''.join(out) + '</svg>', label


# ───────────────────────── 조립 ─────────────────────────
def figure(i, svg, title, cap, table_html=''):
    det = (f'<details style="margin-top:6px;font-size:12.5px;color:#646A73"><summary style="cursor:pointer">표로 보기</summary>{table_html}</details>'
           if table_html else '')
    return (f'\n  <figure class="gd-chart" id="chart{i}" style="margin:22px auto 26px;max-width:560px">\n'
            f'    <p style="margin:0 0 8px;font-size:14px;font-weight:700;color:#16181C">📊 {esc(title)}</p>\n'
            f'    {svg}\n'
            f'    <figcaption style="font-size:12px;color:#646A73;margin-top:6px;line-height:1.6">{esc(cap)}</figcaption>{det}\n'
            f'  </figure>\n')


def tbl(head, rows):
    h = ''.join(f'<th>{esc(x)}</th>' for x in head)
    b = ''.join('<tr>' + ''.join(f'<td>{esc(c)}</td>' for c in r) + '</tr>' for r in rows)
    return f'<table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'


def main():
    site, gd, facts_path, date = sys.argv[1:5]
    facts = json.load(open(facts_path, encoding='utf-8'))
    ymd = date.replace('-', '')
    od = f'/home/claude/charts_{ymd}'
    os.makedirs(od, exist_ok=True)
    charts = []

    rows = history(site, date)
    if len(rows) >= 5 and rows[-1]['date'] == date:
        svg, label = chart1(rows)
        charts.append({'n': 1, 'svg': svg, 'title': f'최근 {len(rows)}거래일 코스피와 외국인·기관 수급',
                       'cap': '지수·수급은 각 날짜 개미데이터 마감 글 기준(한국거래소 장 마감 집계, 언론 보도 값). 빨강=순매수, 파랑=순매도.',
                       'table': tbl(['날짜', '코스피', '외국인(억)', '기관(억)', '개인(억)'],
                                    [[md(r['date']), f"{r['kospi']:,.2f}", fmt_eok(r['frg']), fmt_eok(r['inst']), fmt_eok(r['ind'])] for r in rows]),
                       'anchor': '  <!-- ===== 여기부터 구 flows 글 내용'})
    else:
        print('chart1 건너뜀: 오늘 글 표를 못 읽었거나 과거 글이 5개 미만', file=sys.stderr)

    svg, label = chart2(facts)
    charts.append({'n': 2, 'svg': svg, 'title': '오늘 외국인·기관은 무엇을 사고팔았나',
                   'cap': '개미데이터 잠정 집계(억 원). 장 마감 확정치와 다를 수 있어요.', 'table': '',
                   'anchor': '  <h3>기관</h3>'})

    ser = credit_series(gd, facts)
    if len(ser) >= 5:
        svg, label = chart3(ser)
        last = ser[-1][0]
        charts.append({'n': 3, 'svg': svg, 'title': f'빚투 잔고, 최근 {len(ser)}거래일 흐름',
                       'cap': f'시장 전체 신용융자잔고, {md(ser[0][0])}~{md(last)}. 하루 늦게 공표되는 값이라 마지막 점이 오늘보다 하루 이전이에요.',
                       'table': tbl(['날짜', '신용융자잔고(억 원)'], [[md(d), f'{v:,}'] for d, v in ser]),
                       'anchor': '  <!-- ===== 사이트 전용 섹션: 네이버 글에는 넣지 않는다'})

    # 사이트 글에 삽입 (기존 그래프 제거 후 다시)
    page = os.path.join(site, 'briefs', f'{date}.html')
    s = open(page, encoding='utf-8').read()
    s = re.sub(r'\n  <figure class="gd-chart".*?</figure>\n', '', s, flags=re.S)
    for c in charts:
        a = c['anchor']
        assert s.count(a) == 1, f'anchor not unique/missing: {a}'
        s = s.replace(a, figure(c['n'], c['svg'], c['title'], c['cap'], c['table']).lstrip('\n') + '\n' + a, 1)
    open(page, 'w', encoding='utf-8').write(s)

    # 워드·네이버용 PNG (2배)
    from playwright.sync_api import sync_playwright
    meta = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 760, 'height': 900}, device_scale_factor=2)
        for c in charts:
            open(f"{od}/chart{c['n']}.svg", 'w', encoding='utf-8').write(c['svg'])
            pg.set_content('<html><body style="margin:0;background:#fff;font-family:\'Noto Sans CJK KR\',sans-serif">'
                           f'<div id="c" style="width:720px;padding:16px;background:#fff">'
                           f'<div style="font-size:22px;font-weight:700;color:#16181C;margin:0 0 10px">{esc(c["title"])}</div>'
                           f'{c["svg"]}<div style="font-size:15px;color:#646A73;margin-top:8px">{esc(c["cap"])}</div>'
                           f'<div style="font-size:14px;color:#0A7A70;font-weight:700;margin-top:4px">개미데이터 gemidata.co.kr</div></div></body></html>')
            pg.locator('#c').screenshot(path=f"{od}/chart{c['n']}.png")
            meta.append({'n': c['n'], 'png': f"{od}/chart{c['n']}.png", 'title': c['title'], 'cap': c['cap']})
        b.close()
    json.dump(meta, open(f'{od}/charts.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'charts {len(charts)}개 → {page} 삽입, PNG {od}')


if __name__ == '__main__':
    main()
