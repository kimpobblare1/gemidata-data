# 매일 시황 답변 템플릿 (사이트 zip → 워드 전송 후 마지막 답변)

> 말투: 친근하게(~요). 표는 쓰지 말고 짧은 소제목 + 불릿. 파일 내용 반복 설명은 최소화.
> 순서: 사이트 zip 전송(SendUserFile) → 워드 전송 → 아래 답변.

---

M/D(요일) 사이트 zip이랑 네이버 워드 둘 다 보냈어요! (그날 장 한 줄 소감 + 이모지 1개)

**📌 올리는 순서**
1. zip(`gemidata_site_YYYYMMDD.zip`) 풀어서 6개 파일 업로드 (새 페이지, 직전 글 다음글 연결, 시황 목록, 홈 카드, sitemap, rss)
2. 서치콘솔에서 `https://www.gemidata.co.kr/briefs/YYYY-MM-DD.html` 색인 요청
3. 같은 주소를 워드의 "👉 [여기에 사이트 링크 넣기]"에 넣고 네이버 발행

**⚠️ 오늘 숫자에서 알아두실 점** (있을 때만)
- 언론 간 수급 집계 차이 / 캡처 시점(장중·프리마켓) / 신용잔고 순위 갱신 여부

**🔑 오늘 핵심 데이터**
- 코스피 종가(등락률), 시가·고가·저가, 특이 이벤트
- 코스닥
- 투자자별: 외국인 / 기관 / 개인
- 외국인·기관 핵심 종목
- 교차 종목(동조 매수·동조 매도·엇갈림, 며칠째)
- 신용잔고·미수금·예탁금 변화
- 사이트 전용 "금액 기준" 섹션 포인트

**네이버 vs 사이트 제목**
- **네이버:** (홈판용, 감성·궁금증 유발)
- **사이트:** (데이터 중심 H1)

---

**🖼️ 홈판 썸네일 (1:1)**

**A안 (글자 포함)**
> 1:1 square Korean stock market thumbnail, (배경·차트 묘사), bold white Korean text "(메인 문구)" at top, smaller yellow text "(보조 문구)" below, clean modern finance infographic style, high contrast, no logos

**B안 (배경만)**
> 1:1 square (같은 콘셉트 배경), empty center for text, cinematic, no text, no logos

✏️ 편집툴 문구: **"(메인) / (보조)"**

**📷 섹션별 사진 프롬프트** (한글, 5개)
- ① 지수와 수급:
- ② TOP5:
- ③ 수급 포인트:
- ④ 공매도·신용:
- ⑤ 해석과 관전 포인트:

**🏷️ 태그** (10개, 워드 hashtags와 동일)
#코스피시황분석 #... #개미데이터

---

Sources:
- [언론사 – 기사 제목](URL) (마감 시황 기사 3~7개)

---

## 네이버 링크 받은 뒤 답변 (짧게)
"M/D 페이지에 네이버 링크 넣어뒀어요 👍 위치는 이전 글 버튼 바로 위예요. zip(`gemidata_site_YYYYMMDD_naver.zip`)엔 `briefs/YYYY-MM-DD.html` 하나만 있어서 그 파일만 덮어쓰면 끝이에요."

## 워드 DATA 작성 요령 (build_daily.py)
- title: 네이버용(홈판형). summary 3줄(1줄 일반, 2줄 bold).
- intro: "개미데이터가 정리하는 M/D 코스피·코스닥 시황과 기관·외국인 수급이에요. 오늘은 [핵심 한 문장]였어요." + 장중 흐름.
- crossTitle / crossIntro / crossPoints: 교차 종목 분류.
- note: "투자자별 수급은 한국거래소 장 마감 집계 기준이에요." + 공매도 기준일 + 시장 신용·예탁금·미수금.
- meaning 3문단 / comparison 2문단 / watchpoints 4개 / wrapup 4줄(마지막은 댓글 유도 질문, 매일 다르게).
- hashtags 10개, 그날 이슈 키워드 포함(#서킷브레이커 #미국CPI 등).
- 금지: 매일 반복되는 상투구("다만 이는 하나의 해석일 뿐이에요" 등), 외국인 연속 순매도 일수.
