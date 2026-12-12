// explain-anything before/after shots.
// usage: node shots.js <before-url> <after-url> <outdir> [--compose]   (--compose: only redo the comparison images)
// writes: before-desktop.png before-phone.png after-desktop.png after-phone.png after-phone-menu.png after-full.jpg
//         before-after-desktop.png before-after-phone.png
// needs playwright-core and Google Chrome (npm i playwright-core); run it from the folder that has node_modules.
const { chromium } = require('playwright-core');
const fs = require('fs'), path = require('path');
const COMPOSE = process.argv.includes('--compose');
const [before, after, outArg] = process.argv.slice(2).filter(a => a !== '--compose');
if (!before || !after) { console.log('usage: node shots.js <before-url> <after-url> <outdir>'); process.exit(1); }
const O = path.resolve(outArg || '.'); fs.mkdirSync(O, { recursive: true });
const host = u => { try { return new URL(u).host.replace(/^www\./, ''); } catch (e) { return u; } };

async function open(b, url, w, h) {
  const p = await b.newPage({ viewport: { width: w, height: h } });
  await p.goto(url, { waitUntil: 'networkidle', timeout: 60000 }).catch(() => {});
  // dismiss common cookie banners without accepting tracking where possible
  for (const t of ['Reject all', 'Reject', 'Decline', 'Only necessary', 'Necessary only']) {
    const btn = await p.$(`button:has-text("${t}")`).catch(() => null);
    if (btn) { await btn.click().catch(() => {}); break; }
  }
  await p.evaluate(() => document.querySelectorAll('.reveal').forEach(e => e.classList.add('is-in'))).catch(() => {});
  await p.waitForTimeout(2200);
  return p;
}

const card = (src, lab, w) => `<figure style="margin:0;width:${w}px"><figcaption style="font:500 22px/1 ui-monospace,Menlo,monospace;letter-spacing:.08em;text-transform:uppercase;color:#6b6b66;margin:0 0 14px">${lab}</figcaption><img src="${src}" style="width:100%;display:block;border:1px solid #e6e6e1;border-radius:10px"></figure>`;

(async () => {
  const b = await chromium.launch({ channel: 'chrome' });
  if (!COMPOSE) {
  let p = await open(b, before, 1440, 900); await p.screenshot({ path: O + '/before-desktop.png' }); await p.close();
  p = await open(b, before, 390, 844); await p.screenshot({ path: O + '/before-phone.png' }); await p.close();
  p = await open(b, after, 1440, 900);
  await p.screenshot({ path: O + '/after-desktop.png' });
  await p.screenshot({ path: O + '/after-full.jpg', type: 'jpeg', quality: 80, fullPage: true });
  await p.close();
  p = await open(b, after, 390, 844);
  await p.screenshot({ path: O + '/after-phone.png' });
  const burger = await p.$('[data-burger]');
  if (burger) { await burger.click(); await p.waitForTimeout(400); }
  await p.screenshot({ path: O + '/after-phone-menu.png' }); await p.close();
  }

  const tmp = path.join(O, '_cmp.html'), c = await b.newPage({ viewport: { width: 2000, height: 800 } });
  const show = async h => { fs.writeFileSync(tmp, `<body style="margin:0;padding:48px;background:#fdfdfc;display:flex;gap:44px">${h}</body>`); await c.goto('file://' + tmp); await c.waitForTimeout(400); };
  await show(card('before-desktop.png', 'Before · ' + host(before), 928) + card('after-desktop.png', 'After · explain-anything', 928));
  await c.screenshot({ path: O + '/before-after-desktop.png', fullPage: true });
  await c.setViewportSize({ width: 1100, height: 800 });
  await show(card('before-phone.png', 'Before', 300) + card('after-phone.png', 'After', 300) + card('after-phone-menu.png', 'After · menu', 300));
  await c.screenshot({ path: O + '/before-after-phone.png', fullPage: true });
  fs.unlinkSync(tmp);
  await b.close();
  console.log('shots written to', O);
})();
