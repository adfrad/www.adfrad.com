// Full-page screenshots, scrolled first so every reveal has fired.
//
//   OUTDIR=/tmp/dgq-shots node shots.js
//   OUTDIR=/tmp/dgq-shots node shots.js index.html:1440 index.html:360
const { chromium } = require('playwright-core');

const BASE = process.env.BASE || 'http://127.0.0.1:8099';
const CHROME = process.env.CHROME || '/usr/bin/google-chrome';
const OUT = process.env.OUTDIR || '/tmp/dgq-shots';
const WANT = process.argv.slice(2).length ? process.argv.slice(2)
                                          : ['index.html:1440', 'what-we-do.html:1440', 'who-we-are.html:1440', 'contact.html:1440',
                                             'index.html:360', 'contact.html:360'];

(async () => {
  const b = await chromium.launch({ executablePath: CHROME, args: ['--no-sandbox'] });
  for (const spec of WANT) {
    const [page, wStr] = spec.split(':');
    const w = parseInt(wStr || '1440', 10);
    const ctx = await b.newContext({ viewport: { width: w, height: 900 }, reducedMotion: 'no-preference' });
    const p = await ctx.newPage();
    await p.goto(`${BASE}/${page}`, { waitUntil: 'networkidle' });
    await p.evaluate(async () => {
      for (let y = 0; y < document.body.scrollHeight; y += 300) {
        window.scrollTo(0, y); await new Promise(r => setTimeout(r, 30));
      }
      window.scrollTo(0, 0);
    });
    await p.waitForTimeout(1500);
    const name = `${page.replace('.html', '')}-${w}.png`;
    await p.screenshot({ path: `${OUT}/${name}`, fullPage: true });
    console.log('shot', name);
    await ctx.close();
  }
  await b.close();
})();
