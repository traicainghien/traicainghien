/** Read-only Search Console snapshot: search demand and a small indexing sample. */
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');

const ROOT = path.resolve(__dirname, '..');
const SITE = 'sc-domain:traicainghien.com';
const ORIGIN = 'https://traicainghien.com';
const INSPECT = [
  '/',
  '/bai-viet/deep-work-nghe-thuat-tap-trung-sau-trai-cai-nghien-20261113',
  '/bai-viet/lay-lai-su-tap-trung-thoat-khoi-doomscrolling-20261123',
  '/bai-viet/dopamine-detox-7-ngay-thao-go-kich-thich-re-tien',
  '/bai-viet/thoat-khoi-brain-rot-lay-lai-su-tap-trung-dinh-cao-20261112',
  '/bai-viet/tai-sao-nguoi-thong-minh-van-chon-sai-va-cach-be-k-20261203',
];

function key() {
  const file = fs.readdirSync(ROOT).find(name => /^traicainghien-bot-.*\.json$/.test(name));
  if (!file) throw new Error('Service account key missing in project root');
  return JSON.parse(fs.readFileSync(path.join(ROOT, file), 'utf8'));
}

async function token() {
  const account = key();
  const now = Math.floor(Date.now() / 1000);
  const b64 = value => Buffer.from(JSON.stringify(value)).toString('base64url');
  const unsigned = `${b64({alg:'RS256',typ:'JWT'})}.${b64({iss:account.client_email,scope:'https://www.googleapis.com/auth/webmasters.readonly',aud:'https://oauth2.googleapis.com/token',iat:now,exp:now+3600})}`;
  const signature = crypto.sign('RSA-SHA256', Buffer.from(unsigned), account.private_key).toString('base64url');
  const response = await fetch('https://oauth2.googleapis.com/token', {
    method: 'POST', headers: {'content-type':'application/x-www-form-urlencoded'},
    body: new URLSearchParams({grant_type:'urn:ietf:params:oauth:grant-type:jwt-bearer',assertion:`${unsigned}.${signature}`}),
  });
  if (!response.ok) throw new Error(`OAuth HTTP ${response.status}`);
  const data = await response.json();
  return data.access_token;
}

async function post(url, bearer, body) {
  const response = await fetch(url, {
    method:'POST', headers:{authorization:`Bearer ${bearer}`,'content-type':'application/json'},
    body:JSON.stringify(body),
  });
  if (!response.ok) throw new Error(`${url.split('/').slice(-1)[0]} HTTP ${response.status}`);
  return response.json();
}

async function main() {
  const bearer = await token();
  // Search Console performance data is delayed; exclude the most recent two days.
  const end = new Date(Date.now() - 2 * 86400000);
  const start = new Date(end.getTime() - 27 * 86400000);
  const iso = value => value.toISOString().slice(0, 10);
  const query = (dimensions, rowLimit) => post(
    `https://www.googleapis.com/webmasters/v3/sites/${encodeURIComponent(SITE)}/searchAnalytics/query`,
    bearer, {startDate:iso(start),endDate:iso(end),dimensions,rowLimit},
  );
  const [totals, pages, queries] = await Promise.all([
    query([],1), query(['page'],250), query(['query'],250),
  ]);
  const inspected = [];
  for (const suffix of INSPECT) {
    const url = `${ORIGIN}${suffix}`;
    try {
      const data = await post('https://searchconsole.googleapis.com/v1/urlInspection/index:inspect', bearer, {
        inspectionUrl:url, siteUrl:SITE,
      });
      const status = data.inspectionResult?.indexStatusResult || {};
      inspected.push({url, coverageState:status.coverageState, indexingState:status.indexingState,
        robotsTxtState:status.robotsTxtState, pageFetchState:status.pageFetchState,
        googleCanonical:status.googleCanonical, userCanonical:status.userCanonical,
        lastCrawlTime:status.lastCrawlTime});
    } catch (error) {
      inspected.push({url,error:error.message});
    }
  }
  console.log(JSON.stringify({period:{start:iso(start),end:iso(end)},total:totals.rows?.[0] || null,
    pages:pages.rows || [], queries:queries.rows || [], inspected},null,2));
}

main().catch(error => { console.error(error.message); process.exitCode = 1; });
