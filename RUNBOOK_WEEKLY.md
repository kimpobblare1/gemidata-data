# 개미데이터 토요일 주간 결산 자동 발행 RUNBOOK

매주 토요일 11:00(KST)에 새 세션이 따른다. **확인 없이 사이트(kemi main)에 바로 배포**하고, 사용자에게는 네이버 원고(docx)와 썸네일 프롬프트 메시지만 보낸다.
공통 규칙(비밀값 금지, 숫자 지어내기 금지, 투자 권유 금지, 친근한 ~요 말투, 영문 파일명)은 RUNBOOK.md "절대 지킬 것"과 같다.

## 0. 준비
RUNBOOK.md 0단계와 같다(add_repo 2개 push → automation 클론 → setup.sh → SendUserMessage 로드).
추가로 `mkdir -p /home/claude/handoff/weekly`.

## 1. 대상 주 확인
- 이번 주 월~금(오늘=토요일 기준 -5~-1일) 중 사이트에 있는 일간 글 `briefs/YYYY-MM-DD.html`을 모은다.
- 일간 글이 하나도 없으면(한 주 내내 휴장 등) 아무것도 하지 않고 종료.
- 오늘 날짜 `briefs/YYYY-MM-DD-weekly.html`이 이미 있으면 종료.
- 일간 글이 빠진 날이 있으면 휴장인지 WebSearch로 확인하고, 휴장이 아니면 데이터(data 브랜치 flow-archive/YYYYMMDD.json)와 뉴스로 채우고 본문에 한 줄 밝힌다.

## 2. 숫자 모으기 (원천 우선순위)
1. **이번 주 일간 글 본문** — 날짜별 지수 종가·등락률, 코스피·코스닥 투자자별 순매수(한국거래소 확정치), TOP5, 교차 종목, 공매도·신용 표. 주간 합계는 이 값을 더해서 계산(코드로).
2. data 브랜치 `flow-archive/YYYYMMDD.json`(날짜별 TOP5), `credit-trend.json`(일별 신용융자잔고·고객예탁금·미수금 — 재귀 find로 {date, creditLoanBalance, custDeposit, unsettledAmt} 행 찾기).
3. WebSearch: 전주 금요일 종가(주간 등락률 기준), 금요일 밤 미국 증시(나스닥·S&P·다우·필라델피아 반도체·주요 종목), 다음 주 일정(FOMC·CPI·옵션 만기·실적), 증권사 다음 주 코스피 예상 범위.
- 모든 합계·등락률은 python으로 계산해서 확인한다.

## 3. 사이트 페이지
1. `python3 /home/claude/auto/auto/next_config.py /home/claude/site <오늘 날짜>` → home_cards, rss_prev_title_prefix 확인.
2. `examples/weekly/make_weekly_page_20261205.py`를 복사해 `/home/claude/handoff/weekly/make_weekly_page_YYYYMMDD.py` 작성:
   - `src` = 가장 최근 주간 글(`briefs/*-weekly.html` 중 최신), `OLD_T` = 그 글의 H1 제목, 날짜 치환도 그 글 날짜로.
   - 섹션 구성은 예시 그대로: 주간 지수 박스 → 일별 지수·수급 표 → 날짜별 이벤트 표 → 반도체 투톱(또는 그 주 핵심 종목) → 교차 종목 집계(동조 매수/동조 매도/엇갈림 건수) → 공매도 → 신용·예탁금 → 해석 → 금요일 밤 미국 증시 → 다음 주 관전 포인트 → post-nav(이번 주 일간 글 링크).
   - **제목 규칙: H1·네이버 제목 모두 "코스피 주간 마감"으로 시작.** 예: `코스피 주간 마감 +6.63%, 외국인 4.6조 매수…12월 첫째 주 수급 결산`
   - 출력: `/home/claude/site/briefs/YYYY-MM-DD-weekly.html`
3. config `/home/claude/handoff/weekly/config_weekly_YYYYMMDD.json` (examples/weekly/config_weekly_20261205.json 형식):
   date, slug(YYYY-MM-DD-weekly), top_card(이번 주 마지막 일간 글 날짜), title, excerpt, rss_desc, kospi_idx/pct, kosdaq_idx/pct(주간), remove_index_card(home_cards 마지막), rss_prev_title_prefix.
4. 실행 후 검증:
   ```
   python3 /home/claude/handoff/weekly/make_weekly_page_YYYYMMDD.py
   python3 /home/claude/handoff/tools/daily_charts.py --weekly /home/claude/site /home/claude/gd YYYY-MM-DD
   python3 /home/claude/handoff/tools/weekly_anc_update.py /home/claude/site /home/claude/handoff/weekly/config_weekly_YYYYMMDD.json
   python3 /home/claude/handoff/tools/validate_site.py /home/claude/site briefs/YYYY-MM-DD-weekly.html
   ```
   (weekly_anc_update가 market-brief·index·sitemap·rss 갱신 + design_fixes 자동 적용. 일간 글 prev/next 연결은 주간을 건너뛰는 게 정상.)
5. 390px 스크린샷으로 표가 깨지지 않는지 확인. 그래프(#chart1~3)와 PNG(/home/claude/charts_weekly_YYYYMMDD/chart*.png)도 Read로 열어 글자 겹침이 없는지 본다.

### 3-1. 그래프 (2026-12-23 사용자 요청: 주간 결산에도 그래프 2~3개)
- `daily_charts.py --weekly`가 3개를 만든다. 숫자는 이번 주 일간 글 표(확정치)와 data 브랜치에서만 읽는다.
  - chart1 이번 주 코스피 투자자별 순매수 합계(개인·외국인·기관) → `<h2>일별 지수…` 바로 위
  - chart2 최근 20거래일 코스피 종가 + 외국인·기관 순매수, 이번 주 구간 회색 음영 → 일별 지수 표 섹션 끝
  - chart3 시장 신용융자잔고 최근 20거래일 → h2에 "신용"이 들어간 섹션 끝(없으면 "데이터가 말해주는" 앞)
- 그래서 make_weekly_page의 일별 지수 섹션 h2는 "일별 지수"로 시작하고, 신용 섹션 h2에는 "신용"을 넣는다. 자리를 못 찾은 그래프는 빠지고 경고가 나온다. 2개 미만이면 실패로 보고 알린다.
- 주간 합계 그래프 숫자와 본문·표의 주간 합계가 같은지 확인. 본문에 그래프를 읽는 문장을 한두 번 넣는다.

## 4. 배포
RUNBOOK.md 4단계와 같다. 커밋 메시지 `weekly: YYYY-MM-DD 코스피 주간 마감 결산`.

## 5. 네이버 원고
- `examples/weekly/build_weekly_20261205.py`를 복사해 `/home/claude/handoff/weekly/build_weekly_YYYYMMDD.py` 작성(build_daily 헬퍼 B.* 재사용, 구조 동일: 헤더 → ✔ 요약 4줄 → 도입 → ①지수 ②수급 ③이벤트 ④핵심 종목 ⑤공매도·신용 + 사이트 링크 박스 ⑥다음 주 + 주의 박스 → 정리 + 해시태그).
- 그래프: build()에서 `charts = B.load_charts('/home/claude/charts_weekly_YYYYMMDD')` 후 `B.add_chart(doc, charts, 1)`은 ② 누가 사고 누가 팔았나 제목 아래, `2`는 ② 표 다음, `3`은 ⑤ 공매도·신용 끝에 넣는다.
- 출력 `/mnt/user-data/outputs/weekly_YYYYMMDD.docx`. 제목은 "코스피 주간 마감"으로 시작. 해시태그 10개, 첫 태그 #코스피주간마감.
- soffice로 PDF 변환해 깨짐 확인.

## 6. 사용자에게 보내기
RUNBOOK.md 6단계와 같은 형식:
- SendUserFile weekly_YYYYMMDD.docx + 그래프 PNG 3장(chart1~3.png, 네이버 붙여넣기용)
- SendUserMessage: "M/D~M/D 주간 결산 사이트에 올렸어요" + 주소, 네이버 제목/사이트 제목, 핵심 숫자 4~5줄, **썸네일 A/B(생략 금지)**, 사진 프롬프트, 태그, Sources, "네이버 링크 보내주시면 연결해둘게요".
- 썸네일 스타일은 이번 주 금요일 일간 글(log/)과 다른 스타일·배경색. 기본은 ② 팝 컬러 3D형이나 ① 실사 임팩트형.
- 네이버 링크를 받으면 add_naver_link.py로 `briefs/YYYY-MM-DD-weekly.html`에 넣고 배포.

## 7. 기록
`log/YYYY-MM-DD-weekly.md`(제목, 썸네일 스타일·배경색, 그래프 개수, 커밋 해시) → automation 브랜치 push (RUNBOOK.md 7단계와 같은 방법).

## 실패했을 때
반쯤 만든 페이지는 push하지 않고, 어느 단계에서 멈췄는지 한 줄로 알린다.
