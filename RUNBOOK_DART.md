# 개미데이터 DART 공시 해설 글 RUNBOOK (월·수·금)

2026-12-29 사용자 요청: "시황글만 계속 올라오는 것 같아, 다트 공시에서 땡겨 쓰는 우리만의 글을 월수금 써줘."
매주 월·수·금 10:53(KST, 사용자 요청 오전 11시 무렵)에 새 세션이 이 문서를 처음부터 끝까지 따른다. **사이트(kemi main)에 확인 없이 바로 배포한다.**
사용자: 비개발자, 개미데이터 운영자. 친근한 ~요 말투. Word 파일명은 영문.

## 절대 지킬 것
- KIS API 키, GitHub 토큰, DART 인증키, HTS ID, 사용자 이메일은 어디에도 쓰거나 출력하지 않는다.
- 숫자는 지어내지 않는다. DART 원문(daily/*.json의 document.text·kv·api.fields)과 검색으로 확인한 기사만 쓴다.
- 투자 권유 금지. 글 끝 caution 면책 문구 유지.
- 애드센스 대비: 하루 1편만. 자동 생성 티 나는 목록형 대량 페이지 금지. 해석 문단 공백 제외 1,500자 이상.
- About 페이지에 사용자의 유통·영업 경력을 쓰지 않는다.

## 0. 준비
1. `add_repo`로 `kimpobblare1/kemi`(push), `kimpobblare1/gemidata-data`(push)를 붙인다(도구가 없으면 건너뛰고 clone으로 진행).
2. `git clone -q --depth 1 -b automation https://github.com/kimpobblare1/gemidata-data /home/claude/auto && bash /home/claude/auto/setup.sh`
3. `git clone -q --depth 1 -b dart-data https://github.com/kimpobblare1/kemi /home/claude/dartdata` (DART 수집 결과. 평일 08·12·16·20시 갱신 — 오전 실행이라 전날 오후~당일 08시 공시가 주로 들어와요)
4. `python3 /home/claude/auto/auto/extract.py /home/claude/gd /home/claude/site` → facts_YYYYMMDD.json (오늘 수급·공매도·신용 순위. 휴장일이면 경고만 보고 계속)
5. 필드 설명: /home/claude/site/dart/SCHEMA.md, 카테고리 쉬운 설명: /home/claude/site/dart/guide.json

## 1. 글감 고르기
`python3 /home/claude/auto/tools/dart_candidates.py /home/claude/dartdata <직전 DART 글 다음날> /home/claude/facts_YYYYMMDD.json`
(직전 DART 글 날짜 = log/dart/ 마지막 파일)
- 새 공시가 0건(연휴 등)이면 아무것도 만들지 않고 종료(메시지도 보내지 않음).
- 아래 우선순위로 **1개 주제**를 고른다. 최근 log/dart/ 3편과 같은 주제·같은 회사는 피한다.
  1. ★ 표시(그날 기관·외국인 TOP5·공매도·신용 순위 종목)의 중요 공시 — 우리 데이터와 엮을 수 있어 가장 좋다(예: 카카오페이 EB + 공매도 41%).
  2. 시총 상위·코스피 대형주의 숫자 있는 공시(공급계약 매출액 대비 %, 유상증자·CB 조건, 자사주 취득·소각, 합병·분할).
  3. 같은 유형이 며칠 사이 몰린 경우 → dart-data를 전수 집계한 "우리만의 통계" 글(예: 2026-12-29 자사주 소각 67곳). 예시 스크립트: examples/dart/collect_cancel_20261229.py, build_body_20261229.py
- 피할 것: 정정 공시만 있는 건, 소형주 단순 거래정지, 횡령·배임 등 개인 비방으로 읽힐 수 있는 건(다룰 땐 공시 사실만).
- WebSearch 2~4회로 배경(법·제도, 회사 상황, 주가 반응)을 확인하고 출처 URL을 모은다.

## 2. 사이트 글 만들기 (인사이트, 카테고리 "공시 해설")
1. 본문: examples/dart/body_template_20261229.html 구조를 따른다 → `/home/claude/dart_YYYYMMDD/body.html`
   - wrap → back 링크 → meta(공시 해설, 날짜) → H1 → 3줄 요약(insight-box) → 도입(왜 이 공시인가, 개미데이터 데이터와 연결)
   - 번호 h2 4~5개: 무슨 공시인가(핵심 숫자 표) / 쉬운 개념 설명(example 비유 박스 1개) / 개미데이터 데이터로 본 의미 / 확인할 점 / 투자자가 볼 것
   - 핵심 정리 insight-box, 함께 보면 좋은 글(그날 시황 /briefs/YYYY-MM-DD.html + 관련 인사이트), disclaimer(DART 원문 링크 rcpNo, 기사), caution(작성 기준 시각·투자 책임), FAQPage JSON-LD 3문항, footer-nav
   - 공시 원문 표의 숫자는 그대로, 계산한 값은 "개미데이터 계산"이라고 밝힌다. 소각예정금액처럼 기준이 섞일 수 있는 값은 기준을 적는다.
2. config(`/home/claude/dart_YYYYMMDD/config.json`, examples/dart/config_20261229.json 형식): slug=`YYYY-MM-DD-영문-키워드`, title(40~60자, 회사명·핵심 숫자 포함), desc(150자), og, cat="공시 해설", excerpt, published="YYYY-MM-DDT11:00:00+09:00"
3. 실행:
   ```
   python3 /home/claude/handoff/tools/make_insight.py /home/claude/site /home/claude/dart_YYYYMMDD/config.json /home/claude/dart_YYYYMMDD/body.html
   python3 /home/claude/handoff/tools/design_fixes.py /home/claude/site /home/claude/site/insights/<slug>.html
   python3 /home/claude/handoff/tools/validate_site.py /home/claude/site
   ```
4. 390px 스크린샷(Playwright + http.server)으로 표·막대가 깨지지 않는지 본다.

## 3. 배포 (확인 없이 바로)
```
cd /home/claude/site && git add -A
git -c user.name="gemidata-bot" -c user.email="actions@users.noreply.github.com" commit -m "insight: YYYY-MM-DD <주제> (DART)"
git pull --rebase origin main && git -c push.negotiate=true push origin HEAD:main
```
충돌 시 RUNBOOK.md 4단계와 같이 처리. `git ls-remote origin main` == `git rev-parse HEAD` 확인.

## 4. 네이버 원고(docx) 만들기 (2026-12-29 사용자 요청)
1. examples/dart/naver_20261229.json 형식으로 `/home/claude/dart_YYYYMMDD/naver.json` 작성:
   outName=`dart_YYYYMMDD.docx`(영문), label, title(네이버 제목 20~35자, 홈판형·질문형 가능, 사이트 제목과 다르게), keywords(부제 5개),
   intro(네이버 독자에게 말 거는 첫 문단, 사이트 도입 문단과 겹치지 않게), siteUrl, closing(댓글 유도 질문, 매번 다르게), hashtags(10개, 첫 태그는 주제 핵심어, 마지막 #개미데이터)
2. `python3 /home/claude/handoff/tools/insight_to_docx.py /home/claude/site/insights/<slug>.html /home/claude/dart_YYYYMMDD/naver.json`
   → /mnt/user-data/outputs/dart_YYYYMMDD.docx (본문·표는 사이트 글에서 자동 변환, 사이트 유도 박스 포함)
3. soffice로 PDF 변환해 페이지·표가 깨지지 않는지 확인.

## 4-1. 사용자에게 보내기 (SendUserFile + SendUserMessage 한 통 + PushNotification)
- SendUserFile: dart_YYYYMMDD.docx (status proactive)
- 첫 줄: "M/D(요일) 공시 해설 글 올렸어요" + https://www.gemidata.co.kr/insights/<slug>.html
- 사이트 제목 / 네이버 제목 / 3줄 요약
- 홈판 썸네일 A(글자 포함)·B(배경형) 프롬프트 — 생략 금지. naver-blog-writer 5-B 형식, 그날 시황글과 다른 스타일·배경색. B 아래 편집툴 문구 한 줄.
- 섹션별 사진 프롬프트(한글, h2 수만큼)
- 태그 10개
- Sources: DART 원문·기사 [제목](URL)
- 마지막 줄: "네이버에 올린 뒤 링크 보내주시면 사이트 글에 연결해둘게요." (링크를 받으면 add_naver_link.py로 insights/<slug>.html에 넣고 배포)

## 5. 기록
`log/dart/YYYY-MM-DD.md`에 주제, slug, 사용 공시 rcpNo, 커밋 해시를 3~5줄로 적고 automation 브랜치에 커밋·push(RUNBOOK.md 7단계와 같은 방법, 메시지 "log: dart YYYY-MM-DD").

## 실패했을 때
반쯤 만든 글은 push하지 않는다. "오늘 공시 해설 글 자동 발행이 ○○ 단계에서 멈췄어요" + 이유 한 줄을 SendUserMessage·PushNotification으로 보낸다.
