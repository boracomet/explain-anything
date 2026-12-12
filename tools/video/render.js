// Render video.html to JPEG frames: node render.js <dir with video.html> [fps=30] [seconds=timeline.json dur]
const { chromium } = require('playwright-core');
const path = require('path'), fs = require('fs');
const dir = path.resolve(process.argv[2] || '.'), FPS = +(process.argv[3] || 30);
let SEC = +(process.argv[4] || 0);
try { if (!SEC) SEC = JSON.parse(fs.readFileSync(path.join(dir, 'timeline.json'))).dur; } catch (e) {}
if (!SEC) SEC = 60;
(async () => {
  const b = await chromium.launch({ channel: 'chrome' });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('file://' + path.join(dir, 'video.html'));
  await p.evaluate(() => window.ready);
  const out = path.join(dir, 'frames'); fs.mkdirSync(out, { recursive: true });
  for (let i = 0; i < FPS * SEC; i++) {
    await p.evaluate(t => seek(t), i / FPS);
    await p.screenshot({ path: `${out}/${String(i).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 93 });
    if (i % 150 === 0) console.log('frame', i);
  }
  await b.close();
})();
