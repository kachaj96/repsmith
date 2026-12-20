#!/usr/bin/env node
// Screenshots of the sample at the same phone size as the 0.23 "before" shots (390 x 844, 1x).
// Usage: npm run build && node scripts/shots.mjs <out dir> [scale]
import http from 'node:http';
import { readFileSync, existsSync, mkdirSync, statSync } from 'node:fs';
import { join, extname, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const dist = join(dirname(fileURLToPath(import.meta.url)), '../dist');
const out = process.argv[2] || '/tmp/repsmith-react-shots'; mkdirSync(out, { recursive: true });
const scale = Number(process.argv[3] || 1);
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.woff2': 'font/woff2', '.woff': 'font/woff' };
const srv = http.createServer((q, r) => { let f = join(dist, decodeURIComponent(q.url.split('?')[0])); if (!existsSync(f) || statSync(f).isDirectory()) f = join(dist, 'index.html'); r.setHeader('content-type', MIME[extname(f)] || 'application/octet-stream'); r.end(readFileSync(f)); }).listen(0);
const base = `http://127.0.0.1:${srv.address().port}/index.html`;
const b = await chromium.launch();
let bad = 0;
for (const theme of ['light', 'dark']) for (const screen of ['today', 'workout', 'timer']) {
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: scale, colorScheme: theme, locale: 'pl-PL', reducedMotion: 'reduce' });
  const p = await ctx.newPage(); p.on('pageerror', e => { bad++; console.log('ERR', e.message); });
  await p.goto(`${base}?screen=${screen}&theme=${theme}&still`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  const over = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
  if (over > 0) { bad++; console.log(`overflow ${theme} ${screen} ${over}px`); }
  await p.screenshot({ path: join(out, `${theme}-${screen}.png`) });
  await ctx.close();
}
await b.close(); srv.close();
console.log(bad ? `FAIL ${bad}` : `ok: 6 shots in ${out}`); process.exit(bad ? 1 : 0);
