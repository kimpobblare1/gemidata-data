# 개미데이터 평일 마감 글 자동 발행 RUNBOOK

매 영업일 21:00(KST)에 새 세션이 이 문서를 처음부터 끝까지 따라 한다.
**사용자 승인 없이 사이트(kemi 저장소 main)에 바로 배포한다.** 사용자에게는 마지막에 네이버 블로그 원고(docx)와 썸네일 프롬프트만 보낸다.

사용자: 비개발자, 개미데이터(gemidata.co.kr) 운영자. 친근한 ~요 말투. Word 파일명은 영문.

## 운영 목표 (2026-12-17 사용자 요청)
1순위는 애드센스 승인, 2순위는 방문자 늘리기.
- 글은 양보다 해석과 고유 데이터. 자동 생성 페이지를 대량으로 만들지 않는다. 공시해설 목록 페이지(disclosures.html)는 애드센스 승인 뒤에 추가한다.
- 새 글은 사이트맵과 RSS(시황=rss.xml, 인사이트=insights-rss.xml)에 꼭 들어가야 한다. validate_site.py가 빠진 글을 찾으면 FAIL을 낸다. 인사이트 RSS는 `tools/sync_insights_rss.py <site>`로 채운다.

## 절대 지킬 것
- KIS API 키, GitHub 토큰, HTS ID, 사용자 이메일은 어디에도 쓰거나 출력하지 않는다.
- About 페이지에 사용자의 유통·영업 경력을 쓰지 않는다.
- 숫자는 지어내지 않는다. 데이터 JSON과 뉴스로 확인된 것만 쓴다.
- 투자 권유 표현 금지(템플릿 면책 문구 유지).

## 0. 준비
1. `add_repo`로 `kimpobblare1/kemi`(push), `kimpobblare1/gemidata-data`(push)를 붙인다.
2. `git clone -q --depth 1 -b automation https://github.com/kimpobblare1/gemidata-data /home/claude/auto`
3. `bash /home/claude/auto/setup.sh`
   → /home/claude/site(사이트=kemi), /home/claude/gd(데이터), /home/claude/h(템플릿), /home/claude/handoff(tools, build_daily.py)
4. ToolSearch로 SendUserMessage를 불러둔다.

## 1. 휴장일·중복 확인
`python3 /home/claude/auto/auto/extract.py /home/claude/gd /home/claude/site` 실행 (오늘 날짜 자동, KST).
- `antdata.json 갱신 시각이 오늘 아님` 경고 → 한국거래소 휴장일이다. WebSearch로 한 번 확인하고, 휴장이면 **아무것도 만들지 않고 종료**(메시지도 보내지 않음).
  알려진 휴장일: 2026-12-25, 2026-12-31(연말 휴장). 2027년은 검색으로 확인.
- `오늘 글 이미 있음: True` → 이미 발행됨. 종료.
- facts_YYYYMMDD.json(/home/claude/facts_*.json)이 이후 모든 표의 원천이다.

## 2. 뉴스 조사 (WebSearch, 3~6회)
- "코스피 마감 M월 D일", "외국인 순매수 코스피 마감 M/D", "코스닥 마감", "원달러 환율 마감" 등.
- **코스피·코스닥 투자자별 순매수는 한국거래소 장 마감 확정치(연합뉴스·뉴스1·한경 등 다수 기사 값)를 쓴다.**
  facts의 flows_eok는 KIS 잠정치라 확정치와 다를 수 있다. 기사끼리 다르면 다수 값을 쓰고 본문 note에 차이를 한 줄로 적는다.
- 지수 시가·고가·저가, 하루 이벤트(사이드카, 정책, 미국장, 환율), 삼성전자·SK하이닉스 정규장 종가를 확인한다.
  facts의 종목 가격·등락률은 넥스트레이드 시간외가 섞일 수 있으니 정규장 종가는 기사로 따로 적는다.
- 출처 URL을 모아둔다(사용자 메시지 Sources용).

## 3. 사이트 페이지 만들기
1. `python3 /home/claude/auto/auto/next_config.py /home/claude/site YYYY-MM-DD` → prev, list_anchor, remove_index_card, rss_prev_title_prefix.
2. `examples/site_fill_example_20261204.py`를 복사해 `/home/claude/site_fill_YYYYMMDD.py`를 쓴다(구조 그대로, 내용만 교체).
   - 템플릿: /home/claude/h/daily_merged_template.html → 출력: /home/claude/site/briefs/YYYY-MM-DD.html
   - TOP5 표 = facts instBuy/instSell/foreignBuy/foreignSell(억 원, 반올림). `hl` 표시는 facts.cross 종목에만.
   - 공매도 비중 TOP5 = facts.shortByRatio, 신용잔고 비율 TOP5 = facts.creditByRate, 금액 순 = shortByAmount/creditByAmount.
     공매도 기준일 = dataAsOf.shortSale, 신용 기준 = dataAsOf.creditBalance.publishDate "공표". 오늘이 아니면 실제 날짜를 적는다.
   - 시장 신용(marketCredit)은 하루 늦은 값이다. 날짜를 꼭 표기한다.
   - EXTRA 섹션(장중 흐름 표 + 이슈 표 1~2개)을 `<h2>🔭 다음 관전 포인트</h2>` 앞에 넣는다.
   - `{{해석 마무리…}}`·관전 포인트·마무리 문장은 매일 다른 표현으로. 상투구 반복 금지.
3. **제목 규칙 (2026-12-07 사용자 요청): 사이트 H1과 네이버 제목 모두 맨 앞에 "코스피 마감"을 넣는다.**
   - 사이트 H1 예: `코스피 마감 5,271 +0.57%…외국인 SK하이닉스 3천억 매도에도 기관이 받쳐` (40~60자)
   - 네이버 제목 예: `코스피 마감 0.57% 상승, 외국인은 왜 SK하이닉스를 팔았을까` (20~35자, 홈판형)
   - 본문 첫 문장·요약에도 "마감" 단어를 자연스럽게 1~2회.
4. config `/home/claude/config_YYYYMMDD.json` (examples/config_example_20261204.json 형식):
   date, prev, (list_anchor 있으면 포함), title(=H1), excerpt(2문장), rss_desc(2문장), kospi_idx/up|down, kospi_pct("▲0.57%"), kosdaq_idx, kosdaq_pct, remove_index_card, rss_prev_title_prefix.
5. 실행 (그래프는 site_fill 바로 다음, daily_anc_update 전):
   ```
   python3 /home/claude/site_fill_YYYYMMDD.py
   python3 /home/claude/handoff/tools/daily_charts.py /home/claude/site /home/claude/gd /home/claude/facts_YYYYMMDD.json YYYY-MM-DD
   python3 /home/claude/handoff/tools/daily_anc_update.py /home/claude/site /home/claude/config_YYYYMMDD.json
   python3 /home/claude/handoff/tools/validate_site.py /home/claude/site
   ```
   daily_anc_update가 끝에 design_fixes(아이콘·한눈에 보기 박스)를 자동 적용한다. validate가 OK가 아니면 고치고 다시.
6. 390px 스크린샷(Playwright, http.server)으로 새 페이지 상단·표가 깨지지 않는지 본다. 그래프(#chart1~3)도 요소 스크린샷으로 한 번 보고, PNG(/home/claude/charts_YYYYMMDD/chart*.png)도 Read로 열어 글자 겹침·잘림이 없는지 확인한다.

### 3-1. 그래프 (2026-12-23 사용자 요청: 시황글마다 그래프 2~3개로 가독성 높이기)
- `tools/daily_charts.py`가 3개를 만든다. 숫자는 모두 원천에서 읽고 손으로 넣지 않는다.
  - chart1 최근 10거래일 코스피 종가 + 외국인·기관 순매수: 발행된 일간 글의 지수 박스·투자자별 표(=그날 확정치)를 읽는다. 그래서 site_fill로 오늘 글을 먼저 만든 뒤 실행한다.
  - chart2 오늘 외국인·기관 TOP5(facts, ★=교차 종목)
  - chart3 시장 신용융자잔고 최근 20거래일(gd/credit-trend.json + facts.marketCredit)
- 사이트: 투자자별 표 아래(chart1), TOP5의 "기관" 표 위(chart2), 사이트 전용 '금액 기준' 섹션 앞(chart3)에 `<figure class="gd-chart">`로 들어간다. 다시 돌려도 중복되지 않는다.
- chart1은 일간 글이 5개 미만이거나 오늘 표를 못 읽으면 빠진다(그래프 2개). 그래도 2개 미만이면 실패로 보고 사용자에게 알린다.
- 본문(site_fill·DATA)에 그래프를 읽는 문장을 한두 번 넣는다. 예: "위 그래프처럼 외국인은 10거래일 내내 팔았고…" — 그래프와 본문 숫자가 같은지 확인.
- 디자인 규칙: 이중 축 금지(패널 분리), 상승=빨강 #D42A36·하락=파랑 #2563EB, 선=틸 #0A7A70, 라벨은 끝값·핵심값만.

## 4. 배포 (확인 없이 바로)
```
cd /home/claude/site
git add -A
git -c user.name="gemidata-bot" -c user.email="actions@users.noreply.github.com" commit -m "brief: YYYY-MM-DD 코스피 마감"
git pull --rebase origin main      # 15분마다 스냅샷 봇이 index.html을 커밋하므로 필수
git -c push.negotiate=true push origin HEAD:main
```
- rebase 충돌 시: `git rebase --abort`, `git fetch --depth=20 origin main && git reset --hard origin/main`, 3-5단계(daily_anc_update부터)를 다시 하고 재시도. 최대 3번.
- `git ls-remote origin main` == `git rev-parse HEAD` 로 반영 확인.

## 5. 네이버 원고 (docx)
- examples/DATA_example_20261204.txt 형식으로 `/home/claude/DATA_YYYYMMDD.txt` 작성 → build_daily.py의 DATA에 끼워 넣어 실행:
  ```
  python3 - <<'EOF'
  s=open('/home/claude/handoff/build_daily.py',encoding='utf-8').read()
  st=s.index('DATA = {'); en=s.index('\n}\n',st)+3
  s=s[:st]+open('/home/claude/DATA_YYYYMMDD.txt',encoding='utf-8').read().strip()+'\n'+s[en:]
  open('/home/claude/handoff/build_daily.py','w',encoding='utf-8').write(s)
  EOF
  python3 /home/claude/handoff/build_daily.py
  ```
  → /mnt/user-data/outputs/briefs_YYYYMMDD.docx. outName·dateFull·title(네이버 제목, "코스피 마감" 포함) 확인.
  build_daily.py가 /home/claude/charts_YYYYMMDD/charts.json을 읽어 그래프를 ①(지수와 수급 끝)·②(TOP5 제목 아래)·④(공매도·신용 끝)에 자동으로 넣는다. PDF 확인 때 그래프가 들어갔는지 본다.
- 요령은 examples/blog_reply_template.md 아래 "워드 DATA 작성 요령". hashtags 10개, 첫 태그 #코스피마감.
- soffice로 PDF 변환해 페이지가 깨지지 않는지 확인.

## 6. 사용자에게 보내기
1. SendUserFile: briefs_YYYYMMDD.docx와 그래프 PNG(chart1~3.png)를 한 번에 (status proactive). 워드 그림이 네이버 붙여넣기에서 빠질 수 있어 PNG를 따로 준다.
2. SendUserMessage 한 통 (친근한 ~요, 짧게):
   - 첫 줄: "M/D(요일) 코스피 마감 글 사이트에 올렸어요" + 사이트 주소 https://www.gemidata.co.kr/briefs/YYYY-MM-DD.html
   - 네이버 제목 / 사이트 제목
   - 오늘 숫자에서 알아둘 점(집계 차이·기준일)이 있으면 1~2줄
   - **홈판 썸네일 A(글자 포함)·B(배경형) 프롬프트 — 절대 생략 금지.** naver-blog-writer 스킬 5-B 형식(1:1, 한글 프롬프트, 글자 줄 선언·"그 외 글자 금지").
     스타일은 요일로 돌린다: 월 ① 실사 임팩트형 / 화 ② 팝 컬러 3D형 / 수 ③ 속보·경고형 / 목 ④ 대비 분할형 / 금 ⑤ 인물 리액션형.
     단, 그날 장 성격과 너무 안 맞으면 바꿔도 되지만 직전 영업일(log/)과 같은 스타일·배경색은 피한다.
     B 아래에 편집툴 문구 한 줄.
   - 📈 그래프 자리 안내 한 줄: chart1→①, chart2→② 제목 아래, chart3→④ 끝 (원고에도 들어가 있음)
   - 섹션별 사진 프롬프트 5개(한글). 그래프가 들어가는 ①·②·④ 자리 사진은 선택 사항이라고 적는다.
   - 태그 10개
   - Sources: 참고 기사 [제목](URL)
   - 마지막 줄: "네이버에 올린 뒤 링크 보내주시면 사이트에 연결해둘게요."
3. 사용자가 이 세션에 네이버 링크를 보내면:
   `python3 /home/claude/handoff/tools/add_naver_link.py /home/claude/site briefs/YYYY-MM-DD.html <URL>` → validate → 4단계처럼 commit("brief: YYYY-MM-DD 네이버 링크")·pull --rebase·push → "연결해뒀어요" 한 줄.

## 7. 기록
`log/YYYY-MM-DD.md`에 사이트 제목, 네이버 제목, 썸네일 스타일·배경색, 그래프 개수, 커밋 해시를 3~5줄로 적고 automation 브랜치에 커밋·push:
```
cd /home/claude/auto && git add log && git -c user.name="gemidata-bot" -c user.email="actions@users.noreply.github.com" commit -m "log: YYYY-MM-DD" && git pull --rebase origin automation && git push origin HEAD:automation
```

## 참고
- 토요일 주간 결산은 RUNBOOK_WEEKLY.md.
- design_fixes.py는 모든 페이지 하단에 소개·개인정보처리방침·문의하기 링크를 자동으로 붙인다(애드센스 대비). 지우지 말 것.
- 본문은 데이터 표만 나열하지 말고 해석 문단을 충분히(공백 제외 1,500자 이상) 쓴다. 자동 생성 티 나는 상투구 반복 금지(애드센스 저품질 판정 예방).

## 실패했을 때
- 어느 단계든 막히면 사이트에 반쯤 만든 것을 push하지 않는다. SendUserMessage로 "오늘 마감 글 자동 발행이 ○○ 단계에서 멈췄어요" + 이유 한 줄을 보낸다.
