// Find what is causing horizontal overflow: prints every element whose box
// extends past the viewport. Note body has overflow-x:hidden, which MASKS the
// symptom — this tool finds the cause.
//
//   BASE=http://127.0.0.1:8099 node overflow.js [page.html ...]
const { chromium } = require('playwright-core');

const BASE = process.env.BASE || 'http://127.0.0.1:8099';
const CHROME = process.env.CHROME || '/usr/bin/google-chrome';
const PAGES = process.argv.slice(2).length ? process.argv.slice(2)
                                           : ['index.html', 'what-we-do.html', 'who-we-are.html', 'contact.html'];

(async () => {
  const b = await chromium.launch({ executablePath: CHROME, args: ['--no-sandbox'] });
  for (const page of PAGES) {
    for (const w of [360, 1440]) {
      const ctx = await b.newContext({ viewport: { width: w, height: 800 } });
      const p = await ctx.newPage();
      await p.goto(`${BASE}/${page}`, { waitUntil: 'networkidle' });
      const out = await p.evaluate(() => {
        const vw = document.documentElement.clientWidth;
        const bad = [];
        document.querySelectorAll('*').forEach(el => {
          const r = el.getBoundingClientRect();
          if (r.width === 0) return;
          if (r.right > vw + 1 || r.left < -1) {
            bad.push({ tag: el.tagName, cls: String(el.className).slice(0, 40),
                       left: Math.round(r.left), right: Math.round(r.right),
                       txt: (el.textContent || '').trim().slice(0, 34) });
          }
        });
        return { vw, scrollW: document.documentElement.scrollWidth, bad: bad.slice(0, 12) };
      });
      const flag = out.scrollW > out.vw ? 'OVERFLOW' : 'clean   ';
      console.log(`${flag} ${page} @${w}  scrollW=${out.scrollW} vw=${out.vw}`);
      out.bad.forEach(x => console.log('    ', JSON.stringify(x)));
      await ctx.close();
    }
  }
  await b.close();
})();
