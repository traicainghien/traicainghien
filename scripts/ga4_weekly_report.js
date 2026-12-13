#!/usr/bin/env node
// Read-only GA4 snapshot for the Trại Cai Nghiện property.
const fs = require('node:fs');
const https = require('node:https');
const crypto = require('node:crypto');

const PROPERTY_ID = '567604900';
const KEY_PATH = process.env.GOOGLE_SERVICE_ACCOUNT_FILE;

function request(hostname, path, method, headers, body) {
  return new Promise((resolve, reject) => {
    const req = https.request({ hostname, path, method, headers }, res => {
      let data = '';
      res.on('data', chunk => { data += chunk; });
      res.on('end', () => resolve({ status: res.statusCode, body: data }));
    });
    req.on('error', reject);
    if (body) req.write(body);
    req.end();
  });
}

function vietnamDate(offsetDays) {
  const date = new Date(Date.now() + offsetDays * 86400000);
  const parts = new Intl.DateTimeFormat('en-CA', {
    timeZone: 'Asia/Ho_Chi_Minh', year: 'numeric', month: '2-digit', day: '2-digit'
  }).formatToParts(date);
  const part = type => parts.find(p => p.type === type).value;
  return `${part('year')}-${part('month')}-${part('day')}`;
}

async function accessToken(key) {
  const now = Math.floor(Date.now() / 1000);
  const encode = value => Buffer.from(JSON.stringify(value)).toString('base64url');
  const header = encode({ alg: 'RS256', typ: 'JWT' });
  const claim = encode({
    iss: key.client_email,
    scope: 'https://www.googleapis.com/auth/analytics.readonly',
    aud: 'https://oauth2.googleapis.com/token',
    iat: now,
    exp: now + 3600
  });
  const signed = `${header}.${claim}`;
  const signature = crypto.sign('RSA-SHA256', Buffer.from(signed), key.private_key).toString('base64url');
  const form = new URLSearchParams({
    grant_type: 'urn:ietf:params:oauth:grant-type:jwt-bearer',
    assertion: `${signed}.${signature}`
  }).toString();
  const response = await request('oauth2.googleapis.com', '/token', 'POST', {
    'Content-Type': 'application/x-www-form-urlencoded'
  }, form);
  if (response.status !== 200) throw new Error(`Google OAuth HTTP ${response.status}: ${response.body}`);
  return JSON.parse(response.body).access_token;
}

async function report(token, startDate, endDate, dimensions, metrics) {
  const body = JSON.stringify({
    dateRanges: [{ startDate, endDate }],
    dimensions: dimensions.map(name => ({ name })),
    metrics: metrics.map(name => ({ name })),
    limit: 100
  });
  const response = await request('analyticsdata.googleapis.com',
    `/v1beta/properties/${PROPERTY_ID}:runReport`, 'POST', {
      Authorization: `Bearer ${token}`,
      'Content-Type': 'application/json'
    }, body);
  if (response.status !== 200) {
    const hint = response.status === 403
      ? 'Grant the service account Viewer access to the Trại Cai Nghiện GA4 property.'
      : response.body;
    throw new Error(`GA4 HTTP ${response.status}: ${hint}`);
  }
  return JSON.parse(response.body);
}

function firstMetrics(result, names) {
  const values = result.rows?.[0]?.metricValues || [];
  return Object.fromEntries(names.map((name, index) => [name, Number(values[index]?.value || 0)]));
}

async function main() {
  if (!KEY_PATH) throw new Error('Set GOOGLE_SERVICE_ACCOUNT_FILE to the existing service account JSON path.');
  const key = JSON.parse(fs.readFileSync(KEY_PATH, 'utf8'));
  const token = await accessToken(key);
  const metrics = ['activeUsers', 'newUsers', 'sessions', 'engagedSessions', 'screenPageViews'];
  const periods = [
    { name: 'current', startDate: vietnamDate(-7), endDate: vietnamDate(-1) },
    { name: 'previous', startDate: vietnamDate(-14), endDate: vietnamDate(-8) }
  ];
  const output = { propertyId: PROPERTY_ID, periods: {} };
  for (const period of periods) {
    const [totals, events, campaigns, pages, sources] = await Promise.all([
      report(token, period.startDate, period.endDate, [], metrics),
      report(token, period.startDate, period.endDate, ['eventName'], ['eventCount']),
      report(token, period.startDate, period.endDate, ['sessionCampaignName'], ['sessions']),
      report(token, period.startDate, period.endDate, ['pagePath'], ['screenPageViews']),
      report(token, period.startDate, period.endDate, ['sessionSourceMedium'], ['sessions'])
    ]);
    output.periods[period.name] = {
      startDate: period.startDate,
      endDate: period.endDate,
      totals: firstMetrics(totals, metrics),
      events: (events.rows || []).map(row => ({ name: row.dimensionValues[0].value, count: Number(row.metricValues[0].value) })),
      campaigns: (campaigns.rows || []).map(row => ({ name: row.dimensionValues[0].value, sessions: Number(row.metricValues[0].value) })),
      pages: (pages.rows || []).map(row => ({ path: row.dimensionValues[0].value, views: Number(row.metricValues[0].value) })),
      trafficSources: (sources.rows || []).map(row => ({ sourceMedium: row.dimensionValues[0].value, sessions: Number(row.metricValues[0].value) }))
    };
  }
  process.stdout.write(`${JSON.stringify(output, null, 2)}\n`);
}

main().catch(error => { console.error(error.message); process.exitCode = 1; });
