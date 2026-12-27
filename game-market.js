/**
 * 합병개미 디펜스 전용 시세 파일 만들기 (game-market.json)
 * - collect.js가 이미 받아 온 데이터만 다시 정리해요. KIS API를 더 부르지 않아요.
 * - 오후 3시 40분 이후 첫 실행 때 그날 값을 "확정"하고, 그 뒤로는 바꾸지 않아요.
 *   (모든 사용자가 같은 결과를 보게 하려는 장치예요)
 * - 최근 60거래일 기록을 history에 쌓아요.
 */
const fs = require('fs');
const path = require('path');

const CLOSE_HM = 1540;   // 이 시각(한국) 이후 값만 그날의 확정값으로 봐요
const KEEP_DAYS = 60;

// 업종별 대표 종목. 바꾸려면 게임 코드의 SECTOR도 똑같이 바꿔야 해요.
const SECTOR = {
  chip: ['005930', '000660', '042700'],
  batt: ['373220', '006400', '051910', '003670', '086520', '247540'],
  bio: ['207940', '068270', '196170', '326030', '000100', '128940'],
  ship: ['329180', '009540', '042660', '010140'],
  bank: ['105560', '055550', '086790', '316140', '138040', '024110', '032830', '000810', '006800'],
};

function kstParts(ms) {
  const s = new Date(ms + 9 * 3600e3).toISOString();
  return { ymd: s.slice(0, 10).replace(/-/g, ''), hm: Number(s.slice(11, 13) + s.slice(14, 16)) };
}

// 시가총액 가중 평균 등락률 = 묶음 전체의 시가총액이 전 거래일보다 몇 % 변했는지
function sectorChanges(rows) {
  const byCode = {};
  for (const x of rows || []) byCode[x.code] = x;
  const sec = {};
  const parts = {};
  for (const [key, codes] of Object.entries(SECTOR)) {
    const list = codes.map((c) => byCode[c])
      .filter((x) => x && Number(x.marketCap) > 0 && Number.isFinite(Number(x.changePct)) && Number(x.changePct) > -100);
    if (!list.length) return null; // 한 업종이라도 비면 저장하지 않고 이전 값을 지켜요
    let nowCap = 0;
    let prevCap = 0;
    for (const x of list) {
      nowCap += Number(x.marketCap);
      prevCap += Number(x.marketCap) / (1 + Number(x.changePct) / 100);
    }
    sec[key] = Math.round((nowCap / prevCap - 1) * 1e4) / 100;
    parts[key] = list.map((x) => x.name);
  }
  return { sec, parts };
}

const num = (x) => (x ? { v: Number(x.value), c: Number(x.change), p: Number(x.changePct) } : null);

/**
 * @param data          collect.js의 정리된 데이터
 * @param lastTradeDate 최근 거래일 'YYYYMMDD'
 * @param prev          이전 game-market.json 내용 (없으면 null)
 * @returns 새로 저장할 내용. 저장할 게 없으면 null
 */
function buildGameMarket(data, lastTradeDate, prev) {
  const s = sectorChanges(data.marketCapTop);
  if (!s || !data.indices?.kospi || !/^\d{8}$/.test(String(lastTradeDate || ''))) return null;
  const t = kstParts(data.updatedAt);
  const rec = {
    date: String(lastTradeDate), at: data.updatedAt,
    final: t.ymd > lastTradeDate || t.hm >= CLOSE_HM,
    kospi: num(data.indices.kospi), kosdaq: num(data.indices.kosdaq), ...s,
  };
  const history = prev?.history ?? [];
  if (!rec.final) return { v: 1, latest: prev?.latest ?? null, live: rec, history }; // 장중: 확정값은 그대로 둬요
  if (prev?.latest?.date >= rec.date) return { ...prev, live: null };                 // 이미 확정한 날: 다시 바꾸지 않아요
  const row = { date: rec.date, kospi: rec.kospi.p, kosdaq: rec.kosdaq?.p ?? null, sec: rec.sec };
  return { v: 1, latest: rec, live: null, history: [...history.filter((h) => h.date !== rec.date), row].slice(-KEEP_DAYS) };
}

function writeGameMarket(outDir, data, lastTradeDate) {
  const file = path.join(outDir, 'game-market.json');
  let prev = null;
  try { prev = JSON.parse(fs.readFileSync(file, 'utf8')); } catch { /* 첫 실행 */ }
  const next = buildGameMarket(data, lastTradeDate, prev);
  if (!next) { console.log('[게임 시세] 값이 비어 있어 이전 파일을 유지해요'); return; }
  fs.writeFileSync(file, JSON.stringify(next));
  console.log(`[게임 시세] 저장 완료 (확정: ${next.latest?.date ?? '아직 없음'}${next.live ? ', 장중 갱신' : ''})`);
}

module.exports = { buildGameMarket, writeGameMarket };
