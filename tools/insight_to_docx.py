# -*- coding: utf-8 -*-
"""사이트 인사이트(공시 해설) 글 → 네이버 블로그 원고(docx)
사용법: python3 insight_to_docx.py <insight.html> <naver.json>
naver.json 예시 (examples/dart/naver_20261229.json):
 {"outName":"dart_20261229.docx", "label":"공시 해설 | 개미데이터 | 2026.12.29(화)",
  "title":"네이버 제목(20~35자)", "keywords":"부제 키워드 · 키워드 · 키워드",
  "intro":"네이버용 첫 문단(독자에게 말 걸기, 1~2문장)", "siteUrl":"https://www.gemidata.co.kr/insights/<slug>.html",
  "closing":"댓글 유도 질문 한 줄", "hashtags":"#태그1 #태그2 ... (10개)"}
- 본문은 사이트 글에서 그대로 가져온다(3줄 요약 → ✔ 요약, h2/h3, 문단, 표, 목록, 비유·핵심정리 박스, 막대 → 표).
- '함께 보면 좋은 글'·뒤로가기·FAQ 스크립트·하단 메뉴는 빼고, 사이트 유도 박스를 넣는다(링크는 네이버 에디터에서 직접 삽입).
- 출력: /mnt/user-data/outputs/<outName>
"""
import sys, json, re
from bs4 import BeautifulSoup, NavigableString, Tag
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

TC = RGBColor(0x0F, 0x9B, 0x8E); EM = RGBColor(0xD9, 0x53, 0x4F)
GRAY = RGBColor(0x88, 0x88, 0x88); DARK = RGBColor(0x44, 0x44, 0x44)
UP = RGBColor(0xD9, 0x53, 0x4F); DOWN = RGBColor(0x2E, 0x86, 0xDE)
NUMS = '①②③④⑤⑥⑦⑧⑨⑩'

html_path, cfg_path = sys.argv[1:3]
C = json.load(open(cfg_path, encoding='utf-8'))
soup = BeautifulSoup(open(html_path, encoding='utf-8').read(), 'html.parser')
wrap = soup.select_one('div.wrap')

doc = Document()
for s in doc.sections:
    s.left_margin = s.right_margin = Cm(2)
st = doc.styles['Normal']; st.font.name = '맑은 고딕'; st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn('w:eastAsia'), '맑은 고딕')

def run(p, text, bold=False, color=None, size=10.5, italic=False):
    r = p.add_run(text); r.bold = bold; r.italic = italic; r.font.size = Pt(size)
    r.font.name = '맑은 고딕'; r._element.rPr.rFonts.set(qn('w:eastAsia'), '맑은 고딕')
    if color is not None: r.font.color.rgb = color
    return r

def shade(p, fill):
    pPr = p._p.get_or_add_pPr(); shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:fill'), fill); pPr.append(shd)

def para(after=8, before=0, align=None):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.space_before = Pt(before)
    if align is not None: p.alignment = align
    return p

def clean(t):
    return re.sub(r'\s+', ' ', t)

def inline(p, node, size=10.5, color=None, italic=False, bold=False):
    """문단 안의 텍스트를 굵게(<strong>/<b>) 구분해 넣는다. 아이콘 span은 건너뜀."""
    for ch in node.children:
        if isinstance(ch, NavigableString):
            t = clean(str(ch))
            if t: run(p, t, bold=bold, color=color, size=size, italic=italic)
        elif isinstance(ch, Tag):
            if 'gi' in (ch.get('class') or []): continue
            if ch.name == 'br': p.add_run().add_break(); continue
            b = bold or ch.name in ('strong', 'b')
            inline(p, ch, size, EM if (b and not bold and color is None) else color, italic, b)

def cell_color(td):
    cl = td.get('class') or []
    return UP if 'up' in cl else DOWN if 'down' in cl else None

def table(headers, rows, colors=None):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers)); t.style = 'Table Grid'
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]; c.text = ''
        tcPr = c._tc.get_or_add_tcPr(); shd = OxmlElement('w:shd')
        shd.set(qn('w:val'), 'clear'); shd.set(qn('w:fill'), '0F9B8E'); tcPr.append(shd)
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run(p, h, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF), size=10)
    for ri, row in enumerate(rows):
        for ci, v in enumerate(row):
            c = t.rows[ri + 1].cells[ci]; c.text = ''
            p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            col = colors[ri][ci] if colors else None
            run(p, v, size=10, color=col, bold=col is not None)
    para(after=6)

def box(node, title=None, fill='F0F9F7'):
    if title:
        p = para(after=3, before=8); shade(p, fill); run(p, title, bold=True, color=TC, size=11)
    for el in node.find_all(['p', 'li'], recursive=True) or [node]:
        p = para(after=4); shade(p, fill); inline(p, el, size=10, color=DARK)
    if not node.find_all(['p', 'li']):
        pass
    para(after=4)

# ---------- 머리 ----------
p = para(4, align=WD_ALIGN_PARAGRAPH.CENTER); run(p, C['label'], bold=True, color=TC, size=9)
p = para(4, align=WD_ALIGN_PARAGRAPH.CENTER); run(p, C['title'], bold=True, size=18)
p = para(15, align=WD_ALIGN_PARAGRAPH.CENTER); run(p, C['keywords'], color=GRAY, size=9)

h2n = 0; skip = False
for el in wrap.children:
    if not isinstance(el, Tag): continue
    cls = el.get('class') or []
    if el.name == 'a' and 'back' in cls or 'meta' in cls or el.name in ('h1', 'script') or 'footer-nav' in cls:
        continue
    if el.name == 'h2':
        txt = clean(el.get_text()).strip()
        skip = txt.startswith('함께 보면')
        if skip: continue
        txt = re.sub(r'^\d+\.\s*', '', txt)
        p = para(7, 15); run(p, f'{NUMS[h2n]} {txt}' if h2n < len(NUMS) else txt, bold=True, color=TC, size=14); h2n += 1
        continue
    if skip and el.name == 'p':
        continue
    if 'insight-box' in cls:
        h = clean(el.find('h3').get_text()).strip() if el.find('h3') else ''
        if '요약' in h:
            p = para(6); run(p, '[ 오늘의 한 줄 요약 ]', bold=True, size=11)
            for i, li in enumerate(el.find_all('li')):
                p = para(5); run(p, '✔ ', color=TC); inline(p, li, color=None if i == 0 else None)
            p = para(10, 8); run(p, C['intro'])
        else:
            box(el, '📌 ' + h)
        continue
    if 'example' in cls:
        b = el.find('b'); t = clean(b.get_text()).strip() if b else '비유로 이해하기'
        if b: b.extract()
        p = para(3, 8); shade(p, 'F0F9F7'); run(p, '💡 ' + t, bold=True, color=TC, size=11)
        p = para(10); shade(p, 'F0F9F7'); inline(p, el, size=10, color=DARK)
        continue
    if 'bars' in cls:
        rows = [[clean(r.select_one('.bar-label').get_text()), clean(r.select_one('.bar-val').get_text())] for r in el.select('.bar-row')]
        table(['날짜', '건수'], rows)
        continue
    if el.name == 'div' and el.find('table') and not cls:
        t = el.find('table')
        hs = [clean(th.get_text()).strip() for th in t.select('thead th')]
        trs = t.select('tbody tr')
        rows = [[clean(td.get_text()).strip() for td in tr.find_all('td')] for tr in trs]
        cols = [[cell_color(td) for td in tr.find_all('td')] for tr in trs]
        table(hs, rows, cols)
        continue
    if 'disclaimer' in cls:
        p = para(4, 10); run(p, '출처', bold=True, size=10)
        p = para(8); inline(p, el, size=9, color=GRAY)
        # 사이트 유도 박스
        for i, (t, kw) in enumerate([('📊 전체 순위표는 개미데이터 사이트에서 볼 수 있어요', dict(bold=True, color=TC, size=11)),
                                      ('이 글의 원본과 공시 원문 링크는 개미데이터 사이트 글에 모아뒀어요.', dict(color=DARK, size=10)),
                                      ('👉 [여기에 사이트 링크 넣기] ' + C['siteUrl'], dict(bold=True, color=EM, size=10))]):
            p = para(10 if i == 2 else 3, 8 if i == 0 else 0); shade(p, 'F0F9F7'); run(p, t, **kw)
        continue
    if 'caution' in cls:
        p = para(10, 10); shade(p, 'FDF2F2'); inline(p, el, size=9.5, color=DARK, italic=True)
        continue
    if el.name == 'h3':
        p = para(6, 12); run(p, clean(el.get_text()).strip(), bold=True, size=11.5); continue
    if el.name in ('ul', 'ol'):
        for li in el.find_all('li', recursive=False):
            p = doc.add_paragraph(style='List Bullet'); p.paragraph_format.space_after = Pt(6); inline(p, li)
        continue
    if el.name == 'p':
        style = el.get('style') or ''
        p = para(8)
        inline(p, el, size=9 if 'font-size' in style else 10.5, color=GRAY if 'font-size' in style else None)
        continue

p = para(6, 10); run(p, C['closing'], color=TC, bold=True)
p = para(0, 12); run(p, C['hashtags'], color=GRAY, size=9)
out = '/mnt/user-data/outputs/' + C['outName']
doc.save(out); print('done:', out)
