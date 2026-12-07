import re
src = '/home/claude/site/briefs/2026-11-21-weekly.html'
s = open(src, encoding='utf-8').read()
TITLE = '증안펀드·외국인 4.6조에 5682까지, 오픈AI 쇼크에 5241…코스피 한 주 +6.63%, 12월 첫째 주 수급 결산'
DESC = '11월 30일~12월 4일 코스피는 6.63% 오른 5,241.55로 마감했어요. 외국인은 나흘 연속 사다가 금요일 팔아 한 주 4조5,705억 원을 샀고, 개인은 7조4,622억 원을 팔았어요. 교차 종목 26건 중 21건이 엇갈림이었고, 신용잔고는 11거래일 연속 줄었어요.'
OG = '코스피 한 주 +6.63%, 증안펀드·외국인 매수로 5682까지 올랐다가 오픈AI 쇼크에 5241로 마친 한 주의 수급·교차·공매도·신용 데이터를 정리했어요.'
OLD_T = '엔비디아 쇼크·앤트로픽 상장에 코스피 한 주 -7.95%, 외국인 4.7조 매도…11월 셋째 주 수급 결산'
OLD_D = re.search(r'<meta name="description" content="([^"]+)">', s).group(1)
OLD_OG = re.search(r'<meta property="og:description" content="([^"]+)">', s).group(1)
head, rest = s.split('<div class="wrap">', 1)
assert head.count(OLD_T) == 3, head.count(OLD_T)
head = head.replace(OLD_T, TITLE).replace(OLD_D, DESC).replace(OLD_OG, OG)
head = head.replace('2026-11-21', '2026-12-05').replace('2026.11.21', '2026.12.05')
tail = '\n</body>' + rest.split('\n</body>', 1)[1]

def tr(cells, cls=None):
    out = []
    for i, c in enumerate(cells):
        k = (cls[i] if cls else '')
        out.append(f'<td class="{k}">{c}</td>' if k else f'<td>{c}</td>')
    return '      <tr>' + ''.join(out) + '</tr>'
def sgn(v): return 'up' if v.startswith('+') else ('down' if v.startswith('-') else '')

flows = [('11/30(월)','5,221.17 (+6.21%)','-26,994','+28,791','-10,251'),
         ('12/1(화)','5,284.58 (+1.21%)','-13,336','+9,251','-4,580'),
         ('12/2(수)','5,348.86 (+1.22%)','-8,448','+9,540','-9,951'),
         ('12/3(목)','5,518.27 (+3.17%)','-28,020','+11,501','+7,652'),
         ('12/4(금)','5,241.55 (-5.01%)','+2,176','-13,378','+2,485')]
flow_rows = '\n'.join(tr(r, ['', 'up' if '(+' in r[1] else 'down', sgn(r[2]), sgn(r[3]), sgn(r[4])]) for r in flows)

body = f'''<div class="wrap">
  <a class="back" href="/market-brief.html">← 시황분석 목록으로</a>
  <div class="meta"><span class="tag">주간결산</span>2026.12.05</div>
  <h1>{TITLE}</h1>

  <div class="index-summary">
    <div class="index-box">
      <div class="name">KOSPI 주간</div>
      <div class="value">5,241.55</div>
      <div class="chg up">▲ 325.87 (+6.63%)</div>
    </div>
    <div class="index-box">
      <div class="name">KOSDAQ 주간</div>
      <div class="value">711.39</div>
      <div class="chg up">▲ 2.40 (+0.34%)</div>
    </div>
  </div>

  <p><strong>11월 30일~12월 4일 닷새 동안의 거래</strong>를 수급 데이터 중심으로 묶었어요. 기준은 11/27 종가(코스피 4,915.68·코스닥 708.99)이고, 지수와 투자자별 수급은 한국거래소 장 마감 집계(언론 보도 수치), 종목별 순위·공매도·신용잔고는 개미데이터 일간 수집값이에요. 한 주 동안 코스피는 <strong>5,012.87~5,682.55 사이</strong>를 오갔어요. 목요일까지 나흘 연속 올라 한 달 만에 5500선을 되찾았지만, 금요일 하루에 5.01% 빠지며 상승분의 절반 가까이를 반납했어요. 날짜별 상세 분석은 <a href="/briefs/2026-11-30.html">11/30</a>·<a href="/briefs/2026-12-01.html">12/1</a>·<a href="/briefs/2026-12-02.html">12/2</a>·<a href="/briefs/2026-12-03.html">12/3</a>·<a href="/briefs/2026-12-04.html">12/4</a> 시황에 있어요.</p>

  <h2>일별 지수와 코스피 투자자별 순매수 (억 원)</h2>
  <div style="overflow-x:auto;">
  <table style="white-space:nowrap; min-width:520px;">
    <thead><tr><th>날짜</th><th>코스피</th><th>개인</th><th>외국인</th><th>기관</th></tr></thead>
    <tbody>
{flow_rows}
      <tr><td><strong>5일 합계</strong></td><td class="up"><strong>+6.63%</strong></td><td class="down"><strong>-74,622</strong></td><td class="up"><strong>+45,705</strong></td><td class="down"><strong>-14,645</strong></td></tr>
    </tbody>
  </table>
  </div>
  <p>지난주와 정반대의 한 주였어요. 11월 셋째 주(11/16~20)에 닷새 모두 팔았던 외국인이 이번 주엔 <strong>월~목 나흘 연속 사서 한 주 4조5,705억 원</strong>을 순매수했어요. 특히 월요일 하루에만 2조8,791억 원을 사, 8월 14일 이후 가장 많이 샀어요. 반대로 <strong>개인은 월~목 나흘 동안 7조6,798억 원</strong>을 팔아 반등을 차익 실현 기회로 썼어요. 기관은 월~수 팔고 목·금 사서 한 주 1조4,645억 원 순매도였어요. 금요일엔 외국인이 6거래일 만에 1조3,378억 원을 팔며 흐름이 꺾였어요. 코스닥은 5일 합계 개인 -2,995억·외국인 +5,443억·기관 -2,383억 원으로 0.34% 오르는 데 그쳤어요. 매체에 따라 개인 7.9조·외국인 4.6조로 집계한 곳도 있어요.</p>

  <h2>날짜별로 무슨 일이 있었나</h2>
  <div style="overflow-x:auto;">
  <table style="white-space:nowrap; min-width:560px;">
    <thead><tr><th>날짜</th><th>배경</th><th>시장 반응</th></tr></thead>
    <tbody>
      <tr><td>11/30(월)</td><td>증안펀드 출자금 납입 시작, 미국 반도체 강세, SK하이닉스 자사주 주문 2배, MSCI 변경</td><td>+6.21%, 외국인 2.9조 매수</td></tr>
      <tr><td>12/1(화)</td><td>11월 수출 1,216억 달러 사상 최대(반도체 51.8%)</td><td>+1.21%, 장중 5,393 찍고 반납</td></tr>
      <tr><td>12/2(수)</td><td>젠슨 황 미국 상원 청문회 앞둔 경계, 반도체 수출 규제 불확실성</td><td>+1.22%, 14거래일 만에 5300 회복</td></tr>
      <tr><td>12/3(목)</td><td>미국 전력망 법안 통과, 낙폭 과대 반도체 반등, 한전 25조 선납 제안</td><td>+3.17%, 한 달 만에 5500 회복</td></tr>
      <tr><td>12/4(금)</td><td>청문회 뒤 규제 불확실성, WSJ 오픈AI 성장 정체 보도</td><td>-5.01%, 양 시장 매도 사이드카</td></tr>
    </tbody>
  </table>
  </div>
  <p>11월 말 급락장에서 바닥을 다진 뒤, 이번 주 초반엔 <strong>정부의 시장 안정 의지와 외국인 매수</strong>가 반등을 이끌었어요. 증안펀드 투자관리위원회가 기존 약정액 10조7,600억 원에 대한 출자금 납입을 결정했고 30일부터 납입이 시작됐어요. 여기에 사상 최대 수출과 전력기기 호재가 더해져 코스피는 26일부터 6거래일 동안 17% 넘게 올랐어요. 하지만 금요일 오픈AI 보도 하나에 분위기가 뒤집혔어요. "AI 투자가 실제 돈이 되느냐"는 질문이 여전히 시장의 가장 큰 변수라는 걸 보여준 한 주예요.</p>

  <h2>반도체 투톱: 외국인은 사고, 기관은 팔았다</h2>
  <div style="overflow-x:auto;">
  <table style="white-space:nowrap; min-width:560px;">
    <thead><tr><th>날짜</th><th>외국인 SK하이닉스</th><th>외국인 삼성전자</th><th>기관 SK하이닉스</th><th>기관 삼성전자</th></tr></thead>
    <tbody>
      <tr><td>11/30</td><td class="up">+9,218억</td><td class="up">+5,976억</td><td class="down">-1,749억</td><td class="down">-183억</td></tr>
      <tr><td>12/1</td><td>TOP5 밖</td><td class="up">+4,264억</td><td class="down">-1,646억</td><td class="down">-306억</td></tr>
      <tr><td>12/2</td><td class="up">+4,870억</td><td class="down">-501억</td><td class="down">-2,732억</td><td class="up">+117억</td></tr>
      <tr><td>12/3</td><td class="down">-1,758억</td><td class="up">+408억</td><td class="up">+2,105억</td><td class="up">+1,694억</td></tr>
      <tr><td>12/4</td><td class="down">-2,992억</td><td>TOP5 밖</td><td class="up">+533억</td><td class="up">+1,472억</td></tr>
      <tr><td><strong>합계(TOP5 기준)</strong></td><td class="up"><strong>+9,338억</strong></td><td class="up"><strong>+10,147억</strong></td><td class="down"><strong>-3,489억</strong></td><td class="up"><strong>+2,794억</strong></td></tr>
    </tbody>
  </table>
  </div>
  <p>주 초반 사흘은 <strong>외국인이 SK하이닉스를 사고 기관이 파는</strong> 흐름이었어요. 기관은 11/30~12/2 사흘 연속 SK하이닉스를 매도 1위로 팔았어요. 그런데 목·금엔 정반대로, 기관이 사고 외국인이 팔았어요. 삼성전자는 외국인이 월·화 1조 원 넘게 샀고, 기관은 목·금 3,000억 원 넘게 샀어요. 주가는 11/27 대비 SK하이닉스가 1,110,000원 → 1,253,000원(+12.9%), 삼성전자가 179,100원 → 188,800원(+5.4%)이에요. 표의 종목 수치는 개미데이터 TOP5 집계라 최종 집계와 다를 수 있어요. 예를 들어 11/30 최종 집계로는 외국인이 SK하이닉스 1조3,805억·삼성전자 9,500억 원을 샀어요.</p>

  <h2>교차 종목 26건 중 21건이 엇갈림</h2>
  <div style="overflow-x:auto;">
  <table style="white-space:nowrap; min-width:560px;">
    <thead><tr><th>날짜</th><th>교차</th><th>동조 매수</th><th>동조 매도</th><th>엇갈림</th></tr></thead>
    <tbody>
      <tr><td>11/30</td><td>6</td><td class="up">1 (삼성전기)</td><td class="down">1 (로보티즈)</td><td>4 (SK하이닉스·삼성전자·키움증권·미래에셋증권)</td></tr>
      <tr><td>12/1</td><td>5</td><td>0</td><td>0</td><td>5 (삼성전자·현대차·SK스퀘어·삼성전기·삼성중공업)</td></tr>
      <tr><td>12/2</td><td>7</td><td class="up">1 (SK스퀘어)</td><td>0</td><td>6 (SK하이닉스·삼성전기·셀트리온·삼성전자·LS ELECTRIC·산일전기)</td></tr>
      <tr><td>12/3</td><td>4</td><td class="up">2 (삼성전자·삼성전기)</td><td>0</td><td>2 (SK하이닉스·삼성전자우)</td></tr>
      <tr><td>12/4</td><td>4</td><td>0</td><td>0</td><td>4 (SK하이닉스·SK스퀘어·삼성전자우·셀트리온)</td></tr>
      <tr><td><strong>합계</strong></td><td><strong>26</strong></td><td class="up"><strong>4</strong></td><td class="down"><strong>1</strong></td><td><strong>21</strong></td></tr>
    </tbody>
  </table>
  </div>
  <p>11월 셋째 주(26건: 동조 매수 4·동조 매도 11·엇갈림 11)와 교차 건수는 같지만, <strong>동조 매도가 11건에서 1건으로 줄고 엇갈림이 21건으로 늘었어요</strong>. 지난주엔 기관과 외국인이 함께 팔았다면, 이번 주엔 한쪽이 사면 다른 쪽이 파는 날이 대부분이었어요. 오른 장에서 한쪽은 "더 간다", 다른 쪽은 "이익 실현"으로 판단이 갈렸다는 뜻이에요. <strong>SK하이닉스는 교차에 오른 4일 모두 엇갈림</strong>이었고, 삼성전기만 동조 매수 2번으로 두 주체가 가장 자주 함께 산 종목이었어요.</p>

  <h2>공매도: 주가가 오른 주에도 SK하이닉스 공매도는 1조5,000억 원</h2>
  <div style="overflow-x:auto;">
  <table style="white-space:nowrap; min-width:480px;">
    <thead><tr><th>날짜</th><th>공매도 비중 1위</th><th>SK하이닉스 공매도</th><th>SK하이닉스 주가</th></tr></thead>
    <tbody>
      <tr><td>11/26(참고)</td><td>큐리언트 (38.65%)</td><td>178억</td><td class="up">+2.23%</td></tr>
      <tr><td>11/30</td><td>한화시스템 (21.24%)</td><td class="up">3,778억</td><td class="up">+11.44%</td></tr>
      <tr><td>12/1</td><td>NH투자증권 (17.06%)</td><td>2,542억</td><td class="up">+1.86%</td></tr>
      <tr><td>12/2</td><td>에코프로비엠 (27.50%)</td><td>2,978억</td><td class="up">+2.46%</td></tr>
      <tr><td>12/3</td><td>강원랜드 (34.90%)</td><td>2,706억</td><td class="up">+3.56%</td></tr>
      <tr><td>12/4</td><td>시노펙스 (27.45%)</td><td class="up">3,867억</td><td class="down">-6.28%</td></tr>
    </tbody>
  </table>
  </div>
  <p>금액은 개미데이터 수집값이에요(11/26은 한국거래소 집계). SK하이닉스 공매도는 11/26 178억 원에서 <strong>11/30 3,778억 원으로 20배 넘게</strong> 뛰었고, 이번 주 닷새 합계가 약 1조5,871억 원으로 매일 공매도 금액 1위였어요. 주가가 오르는 날에도 공매도가 줄지 않았다는 건, 급반등을 되돌림 기회로 보거나 현물 매수와 짝을 맞춘 헤지 물량이 많았다는 뜻으로 읽혀요. 11/30 코스피 전체 공매도는 1조3,216억 원으로 하루 만에 104.8% 늘었어요. 금요일엔 전날 급등한 HD현대일렉트릭(723억 원)·LS ELECTRIC(467억 원) 등 전력기기주에도 공매도가 몰렸어요.</p>

  <h2>시장 전체 신용·대기자금: 빚은 줄고, 예탁금은 늘었다</h2>
  <table>
    <thead><tr><th>기준일</th><th>신용융자잔고</th><th>고객예탁금</th><th>미수금</th></tr></thead>
    <tbody>
      <tr><td>11/27</td><td class="down">24조9,891억</td><td>86.2조</td><td>1조749억</td></tr>
      <tr><td>11/30</td><td class="down">24조7,624억</td><td class="up">87.7조</td><td class="down">9,502억</td></tr>
      <tr><td>12/1</td><td class="down">24조5,376억</td><td class="up">89.4조</td><td class="up">9,956억</td></tr>
      <tr><td>12/2</td><td class="down">24조5,107억</td><td class="up">91.7조</td><td class="down">8,389억</td></tr>
      <tr><td>12/3</td><td class="up">24조5,676억</td><td class="down">90.5조</td><td class="up">8,493억</td></tr>
    </tbody>
  </table>
  <div class="example">💡 신용·예탁금 통계는 하루 늦게 발표돼 12/4 수치는 다음 주에 확인할 수 있어요.</div>
  <p>11월 셋째 주엔 "빚은 그대로, 예탁금은 5.8조 원 감소"였는데, 이번 주는 반대예요. <strong>신용융자잔고는 11/18부터 12/2까지 11거래일 연속 줄었고</strong>, 12/2 24조5,107억 원은 2025년 10월 23일 이후 가장 적은 수준이었어요. 12/3에야 569억 원 늘었어요. 반면 <strong>고객예탁금은 86.2조 원에서 91.7조 원까지 5.5조 원 늘었어요</strong>. 빚을 내 사기보다 빚을 갚고, 주식을 판 돈은 계좌에 대기시킨 투자자가 많았다는 뜻이에요. 한 증권사는 신용 감소와 예탁금 증가로 수급 여건이 나아졌다고 평가했어요(삼성증권).</p>

  <h2>💡 이번 주 데이터가 말해주는 것</h2>
  <div class="insight">
    <p>이번 주는 <strong>"외국인이 돌아왔지만, 아직 믿고 머무르지는 않는 시장"</strong>이었어요. 외국인은 나흘 동안 5조9,000억 원 가까이 샀다가 금요일 하루에 1조3,000억 원 넘게 팔았어요. 교차 종목 대부분이 엇갈림이었다는 점도 같은 이야기예요. 개인은 반등마다 팔아 한 주에 7조 원 넘게 차익을 실현했고, 신용잔고는 줄었어요.</p>
    <p>증권가 시각은 엇갈려요. 증안펀드가 하단을 받치는 가운데 FOMC와 동시만기를 거친 뒤 방향이 정해질 거라는 전망이 많고, 코스피 12개월 선행 PER이 역사적 저평가 구간이라는 분석도 나와요(NH투자증권). 반면 AI 수익성 논란과 대중 반도체 규제가 남아 있어 지금의 반등을 기술적 안도 랠리로 보고, 오를 때 비중을 조절하라는 신중론도 있어요(삼성증권). 지난 흐름은 <a href="/briefs/2026-11-21-weekly.html">11월 셋째 주 수급 결산</a>에서 볼 수 있어요.</p>
  </div>

  <h2>금요일 밤 미국: 엔비디아 -7.81%, 반도체지수 -6.4%</h2>
  <div style="overflow-x:auto;">
  <table style="white-space:nowrap; min-width:440px;">
    <thead><tr><th>12/4(현지)</th><th>등락률</th></tr></thead>
    <tbody>
      <tr><td>나스닥</td><td class="down">-2.37% (24,186.78)</td></tr>
      <tr><td>S&amp;P500 / 다우</td><td class="down">-1.47% / -0.77%</td></tr>
      <tr><td>필라델피아 반도체지수</td><td class="down">-6.40%</td></tr>
      <tr><td>엔비디아 / AMD / 브로드컴</td><td class="down">-7.81% / -8.01% / -7.82%</td></tr>
      <tr><td>마이크론 / 오라클</td><td class="down">-4.47% / -9.44%</td></tr>
    </tbody>
  </table>
  </div>
  <p>한국 증시가 끝난 뒤 미국에서도 AI 관련주가 크게 빠졌어요. WSJ의 오픈AI 4분기 매출 목표 미달 보도에 더해, <strong>엔비디아가 분기보고서(10-Q)를 기한 안에 내지 못하고 SEC에 제출 지연을 통보</strong>했어요. 회사는 재무보고 내부통제에서 중대한 취약점을 확인했다고 밝혔어요. 오픈AI와 대규모 데이터센터 계약을 맺은 오라클은 2023년 5월 이후 최저치로 밀렸어요. 월요일(12/7) 국내 반도체주에 부담이 될 수 있어요.</p>

  <h2>🔭 다음 주(12/7~12/11) 일정</h2>
  <table>
    <thead><tr><th>날짜</th><th>주요 일정</th></tr></thead>
    <tbody>
      <tr><td>12/8~9(현지)</td><td>미국 12월 FOMC (0.25%p 인상 예상, 점도표 주목)</td></tr>
      <tr><td>12/10(목, 한국)</td><td>FOMC 결과·미국 11월 CPI 발표, 국내 선물·옵션 동시만기</td></tr>
      <tr><td>12/10 전후</td><td>브로드컴 실적 발표</td></tr>
    </tbody>
  </table>
  <p>NH투자증권은 다음 주 코스피 예상 범위를 <strong>5,000~5,900</strong>으로 제시했어요(LS증권 5,000~5,800). 가장 큰 변수는 한국시간 10일 하루에 몰린 FOMC 결과, 미국 CPI, 국내 동시만기예요. 기준금리 인상은 상당 부분 반영됐기 때문에, 내년 추가 인상 횟수를 보여줄 점도표가 관건이에요. 지수 방향이 뚜렷하지 않은 가운데 전력기기·2차전지·로봇 등 정책·실적 동력이 있는 업종이 번갈아 오르는 종목 장세가 예상된다는 전망도 나와요.</p>
  <div class="caution">
    ⚠️ 이 글은 지난 거래일의 데이터와 공개된 일정을 정리한 참고 자료이며, 특정 종목이나 지수의 매수·매도를 권유하는 내용이 아니에요. 투자 판단과 최종 결정은 반드시 본인의 책임 하에 신중하게 이뤄져야 합니다.
  </div>

  <div class="disclaimer">
    📊 이 글은 11/30~12/4 데이터를 기준으로 작성했어요. 다음 주 전망은 이투데이·뉴스토마토·마켓잉크 주간 전망(2026.12.5~6), 미국 증시는 이투데이·EBN·재경일보(2026.12.5) 보도를 참고했고, 발표 일정은 변경될 수 있어요.
  </div>

  <div class="post-nav">
    <a href="/briefs/2026-11-30.html">11/30</a>
    <a href="/briefs/2026-12-01.html">12/1</a>
    <a href="/briefs/2026-12-02.html">12/2</a>
    <a href="/briefs/2026-12-03.html">12/3</a>
    <a href="/briefs/2026-12-04.html">12/4 시황 →</a>
  </div>

  <div class="footer-nav">
    <a href="/">홈</a>
    <a href="/market-brief.html">시황분석 목록</a>
    <a href="/flow-archive.html">TOP5 조회</a>
    <a href="/insights.html">경제인사이트</a>
  </div>
</div>'''
out = head + body + tail
assert '2026-11-21' not in head
open('/home/claude/site/briefs/2026-12-05-weekly.html', 'w', encoding='utf-8').write(out)
print('ok', len(out))
