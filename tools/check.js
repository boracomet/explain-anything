// explain-anything check: no sideways scroll, no JS errors, screenshots at phone / tablet / desktop.
// usage: node check.js <url> [outdir]   (needs playwright-core + Google Chrome: npm i playwright-core)
const { chromium } = require('playwright-core');
const url = process.argv[2], out = process.argv[3] || '.';
(async () => {
  const b = await chromium.launch({ channel: 'chrome' });
  let bad = 0;
  for (const [name, w, h] of [['phone', 375, 812], ['tablet', 768, 1024], ['desktop', 1440, 900]]) {
    const p = await b.newPage({ viewport: { width: w, height: h } });
    const errs = [];
    // the GitHub star count is optional and rate-limited: answer it locally so a 403 is not counted as a page error
    await p.route('https://api.github.com/**', r => r.fulfill({ status: 200, contentType: 'application/json', body: '{}' }));
    p.on('pageerror', e => errs.push(e.message));
    p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    await p.goto(url, { waitUntil: 'networkidle' });
    await p.evaluate(() => document.querySelectorAll('.reveal').forEach(e => e.classList.add('is-in')));
    await p.waitForTimeout(1200);
    const sw = await p.evaluate(() => document.documentElement.scrollWidth);
    const wide = await p.evaluate(W => [...document.querySelectorAll('body *')].filter(e => { const r = e.getBoundingClientRect(); return r.right > W + 1 && getComputedStyle(e).position !== 'fixed'; }).slice(0, 5).map(e => e.tagName.toLowerCase() + '.' + [...e.classList].join('.')), w);
    // burger menu opens and closes on narrow screens
    let menu = '';
    if (w < 1081) {
      const btn = await p.$('[data-burger]');
      if (btn) { await btn.click(); const open = await p.$eval('#mnav', n => !n.hidden); await p.keyboard.press('Escape'); menu = open ? 'menu ok' : 'MENU DID NOT OPEN'; if (!open) bad++; }
    }
    await p.screenshot({ path: `${out}/check-${name}.png`, fullPage: false });
    const ok = sw <= w && errs.length === 0;
    if (!ok) bad++;
    console.log(`${name} ${w}px: scrollWidth ${sw} ${sw <= w ? 'ok' : 'OVERFLOW ' + wide.join(', ')} | errors ${errs.length ? errs.join(' / ') : 'none'} ${menu}`);
    await p.close();
  }
  await b.close();
  process.exit(bad ? 1 : 0);
})();
