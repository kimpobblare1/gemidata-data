# -*- coding: utf-8 -*-
"""
[2026-09-28~] 일일 통합 블로그 워드 생성 스크립트 (build_daily.py)
- 시황(briefs) + 기관·외국인 TOP5(flows)를 "워드 1개 = 네이버 글 1개"로 통합
- 출력 파일명: briefs_YYYYMMDD.docx (영문)
- 컬러: TC(틸)=0F9B8E, EM(레드)=D9534F, UP(빨강,상승)=D9534F, DOWN(파랑,하락)=2E86DE
- 표 너비는 DXA(절대 트윕) 단위 / 헤더 셀 shading은 fill만 (type SOLID 금지)
- 사용법: DATA 블록만 그날 데이터로 교체 → python3 build_daily.py
- 사이트 전용 '금액 TOP5' 표는 워드에 넣지 않는다 (네이버 글과 사이트 글 차별화)
- [12-23] /home/claude/charts_YYYYMMDD/charts.json 이 있으면 그래프 PNG를 ①·②·④ 섹션에 자동 삽입
- [09-27 검토] DATA['meaning'] 마지막 문단은 매일 다른 표현으로 쓸 것.
  아래 샘플의 '다만 이는 하나의 해석일 뿐이에요'는 애드센스 반려 원인으로 지목된 상투구이므로 그대로 복사 금지 (README 4-1)
"""
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

TC = RGBColor(0x0F, 0x9B, 0x8E)
EM = RGBColor(0xD9, 0x53, 0x4F)
UP = RGBColor(0xD9, 0x53, 0x4F)   # 상승(빨강)
DOWN = RGBColor(0x2E, 0x86, 0xDE)  # 하락(파랑)
GRAY = RGBColor(0x88, 0x88, 0x88)
DARKGRAY = RGBColor(0x44, 0x44, 0x44)
HEADER_BG = "0F9B8E"
NOTE_BG = "F0F9F7"
CAUTION_BG = "FDF2F2"

def set_cell_bg(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)

def set_cell_width(cell, dxa):
    cell.width = Cm(dxa / 566.9)  # 1cm ≈ 566.9 twips (근사)

def style_run(run, text, bold=False, color=None, size=10.5, italic=False):
    run.text = text
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = color
    run.font.name = '맑은 고딕'

def add_para(doc, text_parts, align=None, space_after=8, space_before=0):
    p = doc.add_paragraph()
    if align:
        p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    for part in text_parts:
        r = p.add_run()
        style_run(r, part.get('text', ''), bold=part.get('bold', False),
                  color=part.get('color'), size=part.get('size', 10.5),
                  italic=part.get('italic', False))
    return p

def add_h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(15)
    p.paragraph_format.space_after = Pt(7)
    r = p.add_run()
    style_run(r, text, bold=True, color=TC, size=14)
    return p

def add_h3(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run()
    style_run(r, text, bold=True, color=None, size=11.5)
    return p

def add_note_box(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.space_before = Pt(5)
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:fill'), NOTE_BG)
    pPr.append(shd)
    r = p.add_run()
    style_run(r, '💡 ' + text, italic=True, color=DARKGRAY, size=10)
    return p

def add_caution_box(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(10)
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:fill'), CAUTION_BG)
    pPr.append(shd)
    r = p.add_run()
    style_run(r, text, italic=True, color=DARKGRAY, size=9.5)
    return p

def add_site_link_box(doc):
    """네이버 글 → 사이트 유도 박스. 링크는 사용자가 네이버 에디터에서 직접 삽입한다."""
    title = DATA.get('siteLinkTitle', '📊 금액 기준 TOP5는 개미데이터 사이트에서 확인하세요')
    body = DATA.get('siteLinkBody', '이 글의 공매도·신용잔고 표는 비중·비율 순위예요. 공매도 금액과 신용잔고 금액이 큰 종목 TOP5, 그리고 두 순위를 비교한 해설은 개미데이터 사이트에만 정리해뒀어요.')
    for i, (text, kw) in enumerate([
        (title, dict(bold=True, color=TC, size=11)),
        (body, dict(color=DARKGRAY, size=10)),
        ('👉 [여기에 사이트 링크 넣기]', dict(bold=True, color=EM, size=10.5)),
    ]):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8 if i == 0 else 0)
        p.paragraph_format.space_after = Pt(10 if i == 2 else 3)
        pPr = p._p.get_or_add_pPr()
        shd = OxmlElement('w:shd')
        shd.set(qn('w:val'), 'clear')
        shd.set(qn('w:fill'), NOTE_BG)
        pPr.append(shd)
        style_run(p.add_run(), text, **kw)


def add_bullets(doc, items):
    for text in items:
        p = doc.add_paragraph(style='List Bullet')
        p.paragraph_format.space_after = Pt(6)
        r = p.add_run()
        style_run(r, text, size=10.5)

def make_table(doc, headers, rows, col_widths_cm, cell_style_fn):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        set_cell_width(hdr_cells[i], col_widths_cm[i]*566.9)
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run()
        style_run(r, h, bold=True, color=RGBColor(0xFF,0xFF,0xFF), size=10)
        set_cell_bg(hdr_cells[i], HEADER_BG)
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            set_cell_width(cells[i], col_widths_cm[i]*566.9)
            p = cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run()
            bold, color = cell_style_fn(i, val, len(row))
            style_run(r, str(val), bold=bold, color=color, size=10)
    return table

def index_cell_style(i, val, n):
    s = str(val)
    if i == 2:
        if s.startswith('▲'):
            return False, UP
        if s.startswith('▼'):
            return False, DOWN
        return False, None
    if i == 3:
        if s.startswith('+'):
            return True, UP
        if s.startswith('-') or s.startswith('−'):
            return True, DOWN
        return True, None
    return False, None

def flow_cell_style(i, val, n):
    s = str(val)
    if i >= 1:
        if s.startswith('+'):
            return True, UP
        if s.startswith('-') or s.startswith('−'):
            return True, DOWN
    return False, None

def top5_cell_style3(i, val, n):
    s = str(val)
    if i == 2:
        if s.startswith('▲'):
            return False, UP
        if s.startswith('▼'):
            return False, DOWN
        return False, None
    return False, None


def top5_cell_style(i, val, n):
    s = str(val)
    if i == 2:
        if s.startswith('▲'):
            return False, UP
        if s.startswith('▼'):
            return False, DOWN
        return False, None
    if i == n-1:
        return True, None
    return False, None



def make_rank_table(doc, items, positive_color):
    """기관/외국인 순위표 (순위·종목명·금액) — 너비는 cm 값을 받아 DXA 환산"""
    widths = [1.8, 6.5, 3.7]
    table = doc.add_table(rows=1, cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for i, h in enumerate(['순위', '종목명', '금액']):
        c = table.rows[0].cells[i]
        set_cell_width(c, widths[i] * 566.9)
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        style_run(p.add_run(), h, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF), size=10)
        set_cell_bg(c, HEADER_BG)
    for it in items:
        cells = table.add_row().cells
        vals = [(str(it['rank']), False, None, WD_ALIGN_PARAGRAPH.CENTER),
                (it['name'], False, None, WD_ALIGN_PARAGRAPH.LEFT),
                (it['amount'], True, positive_color, WD_ALIGN_PARAGRAPH.CENTER)]
        for i, (v, b, col, al) in enumerate(vals):
            set_cell_width(cells[i], widths[i] * 566.9)
            p = cells[i].paragraphs[0]; p.alignment = al
            style_run(p.add_run(), v, bold=b, color=col, size=10)
    return table


# ============================================================
# DATA — 매일 이 블록만 교체 (아래는 2026-09-23 데이터로 만든 샘플)
# ============================================================
DATA = {
    'outName': 'briefs_20261204.docx',
    'dateFull': '2026.12.04(금)',
    'title': '오픈AI 쇼크에 코스피 5% 급락 5241, 하루 455포인트 출렁',
    'shortDate': '12/4',
    'creditDate': '12/3 공표',
    'summary': [
        {'text': '코스피 5,241.55(-5.01%)·코스닥 711.39(-5.92%), 양 시장 매도 사이드카', 'bold': False},
        {'text': '오전 5,682선 → 오후 5,226선, 오픈AI 성장 정체 보도에 급락 전환', 'bold': True},
        {'text': '외국인 -1조3,378억, 6거래일 만에 순매도…SK하이닉스·삼성전기 집중 매도', 'bold': True},
    ],
    'intro': [
        {'text': '오전에 5700선 보고 기대하셨던 분들 많으셨죠. 개미데이터가 정리하는 12/4 코스피·코스닥 시황과 기관·외국인 수급이에요. 오늘은 '},
        {'text': '오전엔 천국, 오후엔 지옥', 'bold': True, 'color': TC},
        {'text': '이었어요. 코스피는 5,619.51로 출발해 장중 5,682.55까지 올랐다가, 오픈AI 보도 뒤 5,226.87까지 밀려 5,241.55에 마감했어요. 7거래일 만의 하락이에요.'},
    ],
    'indexRows': [
        ['코스피', '5,241.55', '▼ 276.72', '-5.01%'],
        ['코스닥', '711.39', '▼ 44.74', '-5.92%'],
    ],
    'flowRows': [
        ['코스피', '+2,176', '-13,378', '+2,485'],
        ['코스닥', '+3,196', '+1,226', '-4,340'],
    ],
    'indexComment': [
        {'text': '코스피는 '},
        {'text': '외국인이 1조3,378억 원을 팔았고, 기관(+2,485억)·기타법인(+8,831억)이 받아냈어요.', 'bold': True, 'color': TC},
        {'text': ' WSJ의 오픈AI 성장 정체 보도, 젠슨 황 청문회 뒤 수출 규제 불확실성, 다음 주 FOMC 경계가 겹쳤어요. 삼성전자 -6.07%(188,800원), SK하이닉스 -6.28%(1,253,000원)로 마감했어요.'},
    ],
    'instBuy': [
        {'rank': 1, 'name': '삼성전자', 'amount': '+1,472억'},
        {'rank': 2, 'name': 'SK하이닉스', 'amount': '+533억'},
        {'rank': 3, 'name': 'SK스퀘어', 'amount': '+168억'},
        {'rank': 4, 'name': 'SK텔레콤', 'amount': '+168억'},
        {'rank': 5, 'name': '미래에셋증권', 'amount': '+79억'},
    ],
    'instSell': [
        {'rank': 1, 'name': '삼성전자우', 'amount': '-311억'},
        {'rank': 2, 'name': '셀트리온', 'amount': '-146억'},
        {'rank': 3, 'name': '로보티즈', 'amount': '-86억'},
        {'rank': 4, 'name': '삼성중공업', 'amount': '-84억'},
        {'rank': 5, 'name': '한국전력', 'amount': '-82억'},
    ],
    'instComment': [
        {'text': '기관은 '},
        {'text': '삼성전자(+1,472억)·SK하이닉스(+533억)를 매수 1·2위로 샀어요.', 'bold': True, 'color': TC},
        {'text': ' 급락장에서 반도체 대형주를 받아낸 셈이에요.'},
    ],
    'foreignBuy': [
        {'rank': 1, 'name': '삼성전자우', 'amount': '+599억'},
        {'rank': 2, 'name': '셀트리온', 'amount': '+378억'},
        {'rank': 3, 'name': '삼성E&A', 'amount': '+256억'},
        {'rank': 4, 'name': '기아', 'amount': '+211억'},
        {'rank': 5, 'name': '하나금융지주', 'amount': '+205억'},
    ],
    'foreignSell': [
        {'rank': 1, 'name': 'SK하이닉스', 'amount': '-2,992억'},
        {'rank': 2, 'name': '삼성전기', 'amount': '-2,080억'},
        {'rank': 3, 'name': 'SK스퀘어', 'amount': '-1,115억'},
        {'rank': 4, 'name': '두산에너빌리티', 'amount': '-777억'},
        {'rank': 5, 'name': '현대차', 'amount': '-634억'},
    ],
    'foreignComment': [
        {'text': '외국인은 '},
        {'text': 'SK하이닉스(-2,992억)·삼성전기(-2,080억)·SK스퀘어(-1,115억)를 집중 매도', 'bold': True, 'color': EM},
        {'text': '했어요. 전날 급등한 두산에너빌리티 등 전력기기주도 팔았어요.'},
    ],
    'crossTitle': '교차 4종목 모두 엇갈림',
    'crossIntro': '오늘 기관·외국인 TOP5에 함께 오른 종목은 4개로, 모두 엇갈림이에요.',
    'crossPoints': [
        {'title': 'SK하이닉스·SK스퀘어 (엇갈림)', 'text': [
            {'text': '기관이 사고 외국인이 팔았어요.', 'bold': True, 'color': TC},
            {'text': ' SK하이닉스는 이틀 연속 같은 엇갈림이에요.'},
        ]},
        {'title': '삼성전자우·셀트리온 (엇갈림)', 'text': [
            {'text': '반대로 외국인이 사고 기관이 팔았어요. 삼성전자우는 이틀 연속 기관 매도 1위·외국인 매수 1위예요.'},
        ]},
    ],
    'shortRows': [
        [1, '시노펙스', '▼5.92%'], [2, '기업은행', '▼1.41%'], [3, 'HLB테라퓨틱스', '▼4.57%'],
        [4, 'NH투자증권', '▼3.96%'], [5, '팬오션', '▼1.49%'],
    ],
    'creditRows': [
        [1, 'HPSP', '▼7.56%'], [2, 'OCI홀딩스', '▼6.16%'], [3, '심텍', '▼8.92%'],
        [4, '에코프로', '▼5.47%'], [5, '알테오젠', '▼5.42%'],
    ],
    'note': '투자자별 수급은 이투데이 집계 기준이에요(장중 집계로는 외국인 -9,579억·개인 -4,395억·기관 +4,587억 원으로, 개인 방향은 집계마다 엇갈려요). 코스닥 수급과 TOP5 금액은 개미데이터 집계 기준이에요. 종목별 신용잔고 순위는 12/4분이 아직 갱신되지 않아 12/3 공표분이에요. 시장 전체 신용융자잔고는 12/3 기준 24조5,676억 원으로 12거래일 만에 569억 원 늘었어요.',
    'shortComment': [
        {'text': '공매도 금액 1위는 SK하이닉스(3,867억 원)예요. '},
        {'text': '전날 20% 넘게 오른 HD현대일렉트릭(723억 원, 비중 18.84%)', 'bold': True, 'color': EM},
        {'text': ' 등 전력기기주가 금액 3~5위에 올랐어요.'},
    ],
    'meaning': [
        [{'text': '하루 고점과 저점 차이가 '}, {'text': '455.68포인트', 'bold': True, 'color': TC}, {'text': '로, AI 관련 뉴스 하나에 지수가 크게 흔들리는 구간이 이어지고 있어요.'}],
        [{'text': '젠슨 황 청문회는 끝났지만 미국 의회의 반도체 수출 규제 압박은 오히려 커질 수 있다는 전망이 나와요.'}],
        [{'text': '신용잔고 금액 상위 5종목이 오늘 4~8% 일제히 내려, 빚을 낸 투자자의 부담이 커졌어요.'}],
    ],
    'comparison': [
        [{'text': '전날(12/3)과 비교하면 '}, {'text': '외국인은 1조1,501억 원 매수에서 1조3,378억 원 매도로 돌아섰어요.', 'bold': True, 'color': TC}, {'text': ' 기관 매수는 7,652억 원에서 2,485억 원으로 줄었어요.'}],
        [{'text': '교차 종목은 4개로 같지만, 동조 매수가 사라지고 모두 엇갈림이 됐어요.'}],
    ],
    'watchpoints': [
        '코스피가 5200선을 지킬지, 다음 주 초 반등이 나오는지 볼게요.',
        '다음 주 미국 FOMC와 오픈AI·엔비디아 후속 보도가 변수예요.',
        '외국인 매도가 하루로 끝날지 확인할게요.',
        '12거래일 만에 늘어난 신용잔고가 다시 줄어드는지 볼게요.',
    ],
    'wrapup': [
        [{'text': '코스피는 '}, {'text': '5.01% 내려 5,241.55', 'bold': True, 'color': TC}, {'text': '로 7거래일 만에 하락했어요.'}],
        [{'text': '외국인은 '}, {'text': 'SK하이닉스·삼성전기·SK스퀘어를 집중 매도', 'bold': True, 'color': TC}, {'text': '했고, 기관은 삼성전자·SK하이닉스를 샀어요.'}],
        [{'text': '신용잔고는 12거래일 만에 늘었지만, 오늘 급락으로 부담이 커졌어요.'}],
        [{'text': '오전엔 천국 오후엔 지옥, 여러분은 오늘 어떻게 대응하셨나요? 댓글로 알려주세요!', 'color': TC}],
    ],
    'hashtags': '#코스피시황분석 #코스피급락 #오픈AI쇼크 #젠슨황청문회 #SK하이닉스 #삼성전자 #외국인매도 #매도사이드카 #공매도 #개미데이터',
}


def load_charts(chart_dir=None):
    """daily_charts.py가 만든 그래프 PNG (없으면 빈 dict → 그래프 없이 생성)
    주간 원고: B.load_charts('/home/claude/charts_weekly_YYYYMMDD')"""
    import json, os, re
    if chart_dir:
        f = os.path.join(chart_dir, 'charts.json')
    else:
        m = re.search(r'(\d{8})', DATA['outName'])
        f = f'/home/claude/charts_{m.group(1)}/charts.json' if m else ''
    if not f or not os.path.exists(f):
        return {}
    return {c['n']: c for c in json.load(open(f, encoding='utf-8'))}


def add_chart(doc, charts, n):
    c = charts.get(n)
    if not c:
        return
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(c['png'], width=Cm(15))
    p.paragraph_format.space_after = Pt(2)
    add_para(doc, [{'text': '📊 ' + c['title'], 'color': GRAY, 'size': 9}], align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)


def build():
    doc = Document()
    charts = load_charts()
    for section in doc.sections:
        section.left_margin = Cm(2)
        section.right_margin = Cm(2)

    add_para(doc, [{'text': f"코스피시황분석 | 개미데이터 | {DATA['dateFull']}", 'bold': True, 'color': TC, 'size': 9}], align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
    add_para(doc, [{'text': DATA['title'], 'bold': True, 'size': 18}], align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
    add_para(doc, [{'text': '코스피시황분석 · 수급동향 · 기관외국인매매동향 · 공매도현황 · 신용잔고현황', 'color': GRAY, 'size': 9}], align=WD_ALIGN_PARAGRAPH.CENTER, space_after=15)

    add_para(doc, [{'text': '[ 오늘의 한 줄 요약 ]', 'bold': True, 'size': 11}], space_after=6)
    for s in DATA['summary']:
        add_para(doc, [{'text': '✔ ' + s['text'], 'bold': s['bold'], 'color': EM if s['bold'] else None, 'size': 10.5}], space_after=5)
    add_para(doc, DATA['intro'], space_before=8, space_after=10)

    add_h2(doc, '① 코스피·코스닥 지수와 수급')
    add_h3(doc, '지수 요약')
    make_table(doc, ['구분', '종가', '등락', '등락률'], DATA['indexRows'], [2.5, 3, 3, 3], index_cell_style)
    doc.add_paragraph()
    add_h3(doc, '투자자별 순매수 (억 원)')
    make_table(doc, ['구분', '개인', '외국인', '기관'], DATA['flowRows'], [2.5, 3.2, 3.2, 3.2], flow_cell_style)
    doc.add_paragraph()
    add_para(doc, DATA['indexComment'], space_after=10)
    add_chart(doc, charts, 1)

    add_h2(doc, '② 기관·외국인 순매수·순매도 TOP5')
    add_chart(doc, charts, 2)
    add_h3(doc, '기관 순매수 TOP5'); make_rank_table(doc, DATA['instBuy'], UP); doc.add_paragraph()
    add_h3(doc, '기관 순매도 TOP5'); make_rank_table(doc, DATA['instSell'], DOWN); doc.add_paragraph()
    add_para(doc, DATA['instComment'], space_after=10)
    add_h3(doc, '외국인 순매수 TOP5'); make_rank_table(doc, DATA['foreignBuy'], UP); doc.add_paragraph()
    add_h3(doc, '외국인 순매도 TOP5'); make_rank_table(doc, DATA['foreignSell'], DOWN); doc.add_paragraph()
    add_para(doc, DATA['foreignComment'], space_after=10)

    add_h2(doc, f"③ 오늘의 수급 포인트 — {DATA['crossTitle']}")
    add_para(doc, [{'text': DATA['crossIntro']}], space_after=10)
    for cp in DATA['crossPoints']:
        add_para(doc, [{'text': cp['title'] + ' — ', 'bold': True, 'size': 11}] + cp['text'], space_after=9)
    add_note_box(doc, '기관·외국인 매매 데이터는 실시간이 아니라 하루 중 정해진 시각에 집계되는 수치라 다소 시차가 있을 수 있어요.')

    add_h2(doc, '④ 공매도·신용잔고 현황')
    add_h3(doc, f"공매도 비중 TOP5 ({DATA['shortDate']} 기준)")
    make_table(doc, ['순위', '종목명', DATA.get('shortCol', '등락률')], DATA['shortRows'], [2, 5, 4], top5_cell_style3)
    doc.add_paragraph()
    add_h3(doc, f"신용잔고 비율 TOP5 ({DATA['creditDate']} 기준)")
    make_table(doc, ['순위', '종목명', DATA.get('creditCol', '등락률')], DATA['creditRows'], [2, 5, 4], top5_cell_style3)
    doc.add_paragraph()
    add_note_box(doc, DATA['note'])
    add_para(doc, DATA['shortComment'], space_after=10)
    add_chart(doc, charts, 3)
    add_site_link_box(doc)  # 네이버→사이트 유도 (링크는 사용자가 직접 삽입)

    add_h2(doc, '⑤ 데이터 해석과 관전 포인트')
    add_h3(doc, '💡 이 데이터가 의미하는 것')
    for m in DATA['meaning']:
        add_para(doc, m, space_after=8)
    add_h3(doc, '최근 흐름과 비교해보면')
    for c in DATA['comparison']:
        add_para(doc, c, space_after=8)
    add_h3(doc, '🔭 다음 관전 포인트')
    add_bullets(doc, DATA['watchpoints'])
    add_caution_box(doc, '⚠️ 위 관전 포인트는 지금까지의 데이터 흐름에 근거한 참고용 서술이며, 특정 종목이나 지수의 매수·매도를 권유하는 내용이 아니에요. 시장은 언제든 예상과 다르게 움직일 수 있으니, 실제 투자 판단과 최종 결정은 반드시 본인의 책임 하에 신중하게 이뤄져야 합니다.')

    add_h2(doc, '오늘 시황 정리')
    for w in DATA['wrapup']:
        add_para(doc, w, space_after=6)
    add_para(doc, [{'text': DATA['hashtags'], 'color': GRAY, 'size': 9}], space_before=12)

    out = '/mnt/user-data/outputs/' + DATA['outName']
    doc.save(out)
    print('done:', out)


if __name__ == '__main__':
    build()
