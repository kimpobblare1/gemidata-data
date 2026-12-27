/**
 * 합병개미 디펜스 전용 시세 파일 만들기 (game-market.json)
 *
 * 기준: 업종마다 정해 둔 ETF 하나의 "전 거래일 종가 대비 등락률" (한국거래소 정규장 종가)
 * - 장중에는 거래일이라는 표시(live)만 남기고, 오후 3시 40분 이후 첫 실행 때 그날 값을 확정해요.
 * - 한 번 확정한 날은 다시 바꾸지 않아요. 모든 사용자가 같은 결과를 보게 하려는 장치예요.
 * - ETF 조회는 확정할 때만 해서 하루 5번이면 충분해요.
 * - 최근 60거래일 기록을 history에 쌓아요.
 */
const fs = require('fs');
const path = require('path');

const CLOSE_HM = 1540;   // 이 시각(한국) 이후 값만 그날의 확정값으로 봐요
const KEEP_DAYS = 60;

// 업종별 기준 ETF. 바꾸려면 여기만 고치면 돼요. 게임은 이 이름과 코드를 그대로 보여줘요.
const ETF = {
  chip: { code: '091160', name: 'KODEX 반도체' },
  batt: { code: '305720', name: 'KODEX 2차전지산업' },
  bio: { code: '364970', name: 'TIGER 바이오TOP10' },
  ship: { code: '466920', name: 'SOL 조선TOP3플러스' },
  bank: { code: '139270', name: 'TIGER 200 금융' },
};

function kstParts(ms) {
  const s = new Date(ms + 9 * 3600e3).toISOString();
  return { ymd: s.slice(0, 10).replace(/-/g, ''), hm: Number(s.slice(11, 13) + s.slice(14, 16)) };
}

const num = (x) => (x ? { v: Number(x.value), c: Number(x.change), p: Number(x.changePct) } : null);

// ETF 5개의 종가와 등락률. 하나라도 이상하면 null을 돌려줘서 이번에는 확정하지 않고 다음 실행 때 다시 받아요
async function fetchEtfs(call) {
  const etf = {};
  for (const [key, item] of Object.entries(ETF)) {
    // J = 한국거래소. 넥스트레이드 저녁 거래가 섞이지 않은 정규장 종가를 쓰기 위해서예요
    const res = await call('/uapi/domestic-stock/v1/quotations/inquire-price', 'FHKST01010100', {
      FID_COND_MRKT_DIV_CODE: 'J', FID_INPUT_ISCD: item.code,
    });
    const o = res?.output;
    const price = Number(o?.stck_prpr);
    const p = o?.prdy_ctrt === undefined || o.prdy_ctrt === '' ? NaN : Number(o.prdy_ctrt);
    if (!(price > 0) || !Number.isFinite(p) || Math.abs(p) > 31) {
      console.error(`[게임 시세] ${item.name}(${item.code}) 값이 이상해요: ${JSON.stringify({ price: o?.stck_prpr, p: o?.prdy_ctrt })}`);
      return null;
    }
    etf[key] = { ...item, price, p };
  }
  return etf;
}

/**
 * @param data          collect.js의 정리된 데이터 (지수, 수집 시각)
 * @param lastTradeDate 최근 거래일 'YYYYMMDD'
 * @param prev          이전 game-market.json 내용 (없으면 null)
 * @param getEtfs       ETF 값을 받아 오는 함수. 확정할 때만 불러요
 * @returns 새로 저장할 내용. 저장할 게 없으면 null
 */
async function buildGameMarket(data, lastTradeDate, prev, getEtfs) {
  if (!data.indices?.kospi || !/^\d{8}$/.test(String(lastTradeDate || ''))) return null;
  const date = String(lastTradeDate);
  const t = kstParts(data.updatedAt);
  const history = prev?.history ?? [];
  const latest = prev?.latest ?? null;
  if (!(t.ymd > date || t.hm >= CLOSE_HM)) return { v: 2, latest, live: { date, at: data.updatedAt }, history }; // 장중
  if (latest?.src === 'etf' && latest.date >= date) return { ...prev, v: 2, live: null };                       // 이미 확정한 날
  const etf = await getEtfs();
  if (!etf) return null;
  const sec = Object.fromEntries(Object.entries(etf).map(([k, x]) => [k, x.p]));
  const rec = { date, at: data.updatedAt, final: true, src: 'etf', kospi: num(data.indices.kospi), kosdaq: num(data.indices.kosdaq), sec, etf };
  const row = { date, src: 'etf', kospi: rec.kospi.p, kosdaq: rec.kosdaq?.p ?? null, sec };
  return { v: 2, latest: rec, live: null, history: [...history.filter((h) => h.date !== date), row].slice(-KEEP_DAYS) };
}

async function writeGameMarket(outDir, data, lastTradeDate, call) {
  const file = path.join(outDir, 'game-market.json');
  let prev = null;
  try { prev = JSON.parse(fs.readFileSync(file, 'utf8')); } catch { /* 첫 실행 */ }
  const next = await buildGameMarket(data, lastTradeDate, prev, () => fetchEtfs(call));
  if (!next) { console.log('[게임 시세] 값을 다 받지 못해 이전 파일을 유지해요'); return; }
  fs.writeFileSync(file, JSON.stringify(next));
  console.log(`[게임 시세] 저장 완료 (확정: ${next.latest?.date ?? '아직 없음'}${next.live ? ', 장중' : ''})`);
}

module.exports = { ETF, fetchEtfs, buildGameMarket, writeGameMarket };
