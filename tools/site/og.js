// node tools/site/og.js  -> media/og.png (animations frozen at a moment where every pill is visible)
const { chromium } = require('playwright-core'); const path = require('path');
const root = path.resolve(__dirname, '../..');
(async () => {
  const b = await chromium.launch({ channel: 'chrome' }); const p = await b.newPage({ viewport: { width: 1280, height: 640 }, deviceScaleFactor: 2 });
  await p.goto('file://' + root + '/media/_og/og.html'); await p.evaluate(() => document.fonts.ready);
  // keep the one-line title inside its column
  await p.evaluate(() => { const h = document.querySelector('h1'), w = h.parentElement.clientWidth - 112; let f = 60; while (h.scrollWidth > w && f > 30) h.style.fontSize = (--f) + 'px'; });
  await p.evaluate(() => document.getAnimations().forEach(a => { a.pause(); a.currentTime = 3000; }));
  await p.waitForTimeout(300); await p.screenshot({ path: root + '/media/og.png' }); await b.close();
})();
