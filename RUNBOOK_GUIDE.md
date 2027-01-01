# 개미데이터 투자 가이드·경제뉴스 RUNBOOK (화·목)

2027-01-01 사용자 요청: "투자가이드, 경제뉴스도 화·목 12:30에 번갈아 자동으로 올려줘."
매주 화·목 12:13(KST, 12:30 무렵)에 새 세션이 이 문서를 처음부터 끝까지 따른다. **사이트(kemi main)에 확인 없이 바로 배포한다.**
- 화요일 = **투자 가이드** (cat "투자 가이드"): 개미데이터 지표·공식 통계를 읽는 법, 제도 설명
- 목요일 = **경제뉴스** (cat "경제뉴스"): 이번 주 경제·증시 뉴스 1건을 공식 자료와 개미데이터 숫자로 풀어 쓴 해설
사용자: 비개발자, 개미데이터 운영자. 친근한 ~요 말투. Word 파일명은 영문.

## 절대 지킬 것
- KIS API 키, GitHub 토큰, DART 인증키, HTS ID, 사용자 이메일은 어디에도 쓰거나 출력하지 않는다.
- 숫자는 지어내지 않는다. 개미데이터 데이터(facts·data 브랜치·dart-data), 공식 자료(한국거래소·금융투자협회·한국은행·통계청·기획재정부·금융위·DART), 검색으로 확인한 기사만 쓴다.
- 사용자의 개인 경험·영업 일화를 지어내지 않는다(쓰고 싶으면 네이버 원고에 "경험 문장 넣을 자리"만 표시).
- 투자 권유 금지. 글 끝 caution 면책 문구 유지.
- 애드센스 대비: 하루 1편만. 해석 문단 공백 제외 2,000자 이상. 표 2개 이상, 개미데이터 숫자로 계산한 표나 막대 1개 이상.
- 기사 문장을 그대로 옮기지 않는다(뉴스는 배경, 본문 20% 이하).
- About 페이지에 사용자의 유통·영업 경력을 쓰지 않는다.

## 0. 준비
1. `add_repo`로 `kimpobblare1/kemi`(push), `kimpobblare1/gemidata-data`(push)를 붙인다(도구가 없으면 건너뛰고 clone으로 진행).
2. `git clone -q --depth 1 -b automation https://github.com/kimpobblare1/gemidata-data /home/claude/auto && bash /home/claude/auto/setup.sh`
3. `git clone -q --depth 1 -b dart-data https://github.com/kimpobblare1/kemi /home/claude/dartdata` (공시 인용이 필요할 때)
4. `python3 /home/claude/auto/auto/extract.py /home/claude/gd /home/claude/site` → facts_YYYYMMDD.json (휴장일이면 경고만 보고 계속)
5. 오늘 요일(Asia/Seoul)로 종류를 정한다. 화=투자 가이드, 목=경제뉴스. 그 밖의 요일에 실행되면 가까운 요일 기준으로 정하고 메시지에 밝힌다.
6. 오늘 날짜 slug의 투자 가이드·경제뉴스 글이 이미 insights/에 있으면 아무것도 하지 않고 종료.

## 1. 주제 고르기
- 최근 인사이트 목록(insights.html 카드)과 log/guide/ 최근 6편을 보고 **같은 주제는 피한다**(공시 해설·시황과도 겹치지 않게).
- 투자 가이드 후보: 공매도 잔고 vs 거래대금, 신용융자 잔고율, 대차잔고, 프로그램 매매, 52주 신고가 종목 수, 코스피 PER·PBR 읽는 법, 배당락, 선물옵션 만기일, MSCI 리밸런싱, 환율과 외국인 수급, 금리와 증시, ETF 괴리율, 공모주 청약 일정 읽는 법 등 — 개미데이터 데이터로 직접 확인할 수 있는 것 우선.
- 경제뉴스 후보: 이번 주(직전 목요일 이후) 발표된 지표·정책·이벤트(한국은행 금통위, 수출입 동향, CPI, 고용, FOMC, 환율, 주요 기업 실적·IPO 등) 중 1건. WebSearch 3~5회로 발표 원문·날짜를 확인하고, 그 뉴스를 개미데이터 수급·신용·공매도 숫자와 연결한다.
- 주제를 고른 이유를 한 줄로 기록해 둔다(5단계 로그·메시지에 사용).

## 2. 사이트 글 만들기
1. 본문: guides_queue/2026-12-16-customer-deposit-vs-kospi-data.body.html(투자 가이드), guides_queue/2026-12-21-corporate-diary-orders-economy.body.html(경제뉴스) 구조와 examples/dart/body_template_20261229.html 의 공통 블록을 따른다 → `/home/claude/guide_YYYYMMDD/body.html`
   - wrap → back 링크 → meta(카테고리, 날짜) → H1 → 3줄 요약(insight-box) → 도입
   - 번호 h2 4~6개: 개념/뉴스 핵심(표) → 쉬운 설명(example 비유 박스 1개) → 개미데이터 데이터로 확인(표 또는 bars) → 주의할 점 → 투자자가 볼 것
   - 핵심 정리 insight-box, 함께 보면 좋은 글(최근 시황 /briefs/YYYY-MM-DD.html + 관련 인사이트 1~2개), disclaimer(공식 자료·기사 링크), caution(작성 기준 시각·투자 책임), FAQPage JSON-LD 3문항, footer-nav
   - 계산한 값은 "개미데이터 계산"이라고 밝힌다.
2. config(`/home/claude/guide_YYYYMMDD/config.json`, guides_queue/*.json 형식): slug=`YYYY-MM-DD-영문-키워드`, title(40~60자), desc(150자), og, cat("투자 가이드" 또는 "경제뉴스"), excerpt, published="YYYY-MM-DDT12:30:00+09:00"
3. 실행:
   ```
   python3 /home/claude/handoff/tools/make_insight.py /home/claude/site /home/claude/guide_YYYYMMDD/config.json /home/claude/guide_YYYYMMDD/body.html
   python3 /home/claude/handoff/tools/design_fixes.py /home/claude/site /home/claude/site/insights/<slug>.html
   python3 /home/claude/handoff/tools/validate_site.py /home/claude/site
   ```
4. 390px 스크린샷(Playwright + http.server)으로 표·막대가 깨지지 않는지(scrollWidth 390) 본다.

## 3. 배포 (확인 없이 바로)
```
cd /home/claude/site && git add -A
git -c user.name="gemidata-bot" -c user.email="actions@users.noreply.github.com" commit -m "guide: YYYY-MM-DD <주제>"
git pull --rebase origin main && git -c push.negotiate=true push origin HEAD:main
```
충돌 시 RUNBOOK.md 4단계와 같이 처리. `git ls-remote origin main` == `git rev-parse HEAD` 확인.

## 4. 네이버 원고(docx)
1. examples/dart/naver_20261229.json 형식으로 `/home/claude/guide_YYYYMMDD/naver.json` 작성: outName=`guide_YYYYMMDD.docx`(영문), label("투자 가이드 | 개미데이터 | 날짜(요일)" 또는 "경제뉴스 | …"), title(20~35자, 홈판형·질문형 가능, 사이트 제목과 다르게), keywords(5개), intro(사이트 도입과 겹치지 않게), siteUrl, closing(댓글 유도 질문, 매번 다르게), hashtags(10개, 첫 태그는 주제 핵심어, 마지막 #개미데이터)
2. `python3 /home/claude/handoff/tools/insight_to_docx.py /home/claude/site/insights/<slug>.html /home/claude/guide_YYYYMMDD/naver.json` → /mnt/user-data/outputs/guide_YYYYMMDD.docx
3. soffice로 PDF 변환해 표가 깨지지 않는지 확인(확인용 PDF는 지운다).

## 4-1. 사용자에게 보내기 (SendUserFile + SendUserMessage 한 통 + PushNotification)
- SendUserFile: guide_YYYYMMDD.docx (status proactive)
- 첫 줄: "M/D(요일) 투자 가이드(또는 경제뉴스) 글 올렸어요" + https://www.gemidata.co.kr/insights/<slug>.html
- 고른 주제와 이유 한 줄 / 사이트 제목 / 네이버 제목 / 3줄 요약
- 홈판 썸네일 A(글자 포함)·B(배경형) 프롬프트 — 생략 금지. 시황·공시 해설과 다른 배경색. B 아래 편집툴 문구 한 줄.
- 섹션별 사진 프롬프트(한글, h2 수만큼)
- 태그 10개
- Sources: 공식 자료·기사 [제목](URL)
- 마지막 줄: "네이버에 올린 뒤 링크 보내주시면 사이트 글에 연결해둘게요." (링크를 받으면 add_naver_link.py로 insights/<slug>.html에 넣고 배포)

## 5. 기록
`log/guide/YYYY-MM-DD.md`에 종류, 주제·이유, slug, 사용 자료, 커밋 해시를 3~5줄로 적고 automation 브랜치에 커밋·push(메시지 "log: guide YYYY-MM-DD").

## 실패했을 때
반쯤 만든 글은 push하지 않는다. "오늘 투자 가이드/경제뉴스 자동 발행이 ○○ 단계에서 멈췄어요" + 이유 한 줄을 SendUserMessage·PushNotification으로 보낸다.
