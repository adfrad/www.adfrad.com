// Page checks: console errors, overflow, invisible content, broken images,
// tap-target sizes, focus ring, form + clipboard behaviour.
//
//   BASE=http://127.0.0.1:8099 CHROME=/usr/bin/google-chrome node check.js
//
// Runs every page at 1440px and 360px under BOTH motion preferences, because
// headless Chrome defaults to prefers-reduced-motion: reduce — which silently
// disables the blink, the entrance and the ticker if you only test the default.
const { chromium } = require('playwright-core');

const BASE = process.env.BASE || 'http://127.0.0.1:8099';
const CHROME = process.env.CHROME || '/usr/bin/google-chrome';
const PAGES = ['index.html', 'what-we-do.html', 'who-we-are.html', 'contact.html', '404.html'];

(async () => {
  const browser = await chromium.launch({ executablePath: CHROME, args: ['--no-sandbox'] });
  let problems = 0;

  for (const motion of ['reduce', 'no-preference']) {
    for (const width of [1440, 360]) {
      const ctx = await browser.newContext({ viewport: { width, height: 900 }, reducedMotion: motion });
      const page = await ctx.newPage();
      const errs = [], failed = [];
      page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
      page.on('pageerror', e => errs.push('PAGEERROR ' + e.message));
      page.on('requestfailed', r => failed.push(r.url() + ' :: ' + (r.failure() || {}).errorText));

      for (const p of PAGES) {
        await page.goto(`${BASE}/${p}`, { waitUntil: 'networkidle' });
        await page.evaluate(async () => {
          for (let y = 0; y < document.body.scrollHeight; y += 400) {
            window.scrollTo(0, y); await new Promise(r => setTimeout(r, 40));
          }
          window.scrollTo(0, 0);
        });
        await page.waitForTimeout(700);

        const r = await page.evaluate(() => {
          const de = document.documentElement;
          const hidden = [...document.querySelectorAll('.reveal, .enter')]
            .filter(el => getComputedStyle(el).opacity !== '1')
            .map(el => el.className);
          const brokenImgs = [...document.images]
            .filter(i => !i.complete || i.naturalWidth === 0)
            .map(i => i.getAttribute('src'));
          // WCAG 2.5.8 exempts targets inside a sentence: their size is set by
          // the line-height of the surrounding text, not by the author.
          const isInline = el => {
            const par = el.parentElement;
            return par && /^(P|DD|DT|LI|H2|H3|SPAN)$/.test(par.tagName) &&
                   par.childNodes.length > 1 && !el.className;
          };
          const tiny = [...document.querySelectorAll('a,button,input,select,textarea')]
            .filter(el => {
              if (isInline(el)) return false;
              const b = el.getBoundingClientRect();
              return b.height > 0 && b.height < 44;
            })
            .map(el => el.tagName + '.' + el.className + ' ' + Math.round(el.getBoundingClientRect().height) + 'px');
          const noLabel = [...document.querySelectorAll('a,button')]
            .filter(el => !(el.textContent || '').trim() && !el.getAttribute('aria-label'))
            .map(el => el.outerHTML.slice(0, 80));
          return {
            overflow: de.scrollWidth - window.innerWidth,
            hidden, brokenImgs, tiny, noLabel,
            h1: document.querySelectorAll('h1').length
          };
        });

        const bad = [];
        if (r.overflow > 0) bad.push(`horizontal overflow ${r.overflow}px`);
        if (r.hidden.length) bad.push(`${r.hidden.length} invisible element(s)`);
        if (r.brokenImgs.length) bad.push('broken imgs: ' + r.brokenImgs.join(','));
        if (r.tiny.length) bad.push(`${r.tiny.length} targets <44px: ${r.tiny.slice(0, 3).join(' | ')}`);
        if (r.noLabel.length) bad.push('unlabelled: ' + r.noLabel.join(' | '));
        if (r.h1 !== 1) bad.push(`h1 count ${r.h1}`);
        if (errs.length) bad.push('console: ' + errs.join(' | '));
        if (failed.length) bad.push('reqfail: ' + failed.join(' | '));
        if (bad.length) { problems++; console.log(`FAIL ${motion} ${width}px ${p}\n   - ` + bad.join('\n   - ')); }
        else console.log(`ok   ${motion} ${width}px ${p}`);
      }
      await ctx.close();
    }
  }

  // The entire point of the contact redesign: there must be nothing in the raw
  // source for a harvester to take. Checked against the fetched HTML, not the
  // rendered DOM, because that is exactly what a harvester sees.
  for (const p of PAGES) {
    let html = '';
    try { html = await (await fetch(`${BASE}/${p}`)).text(); } catch (e) { html = ''; }
    const found = (html.match(/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/g) || [])
      .filter(e => !/@(example|test|localhost)\./.test(e));
    if (found.length) {
      problems++;
      console.log(`FAIL raw source ${p} leaks address(es): ${[...new Set(found)].join(', ')}`);
    } else {
      console.log(`ok   raw source ${p} contains no email address`);
    }
  }

  // Interaction checks (motion on, desktop)
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, reducedMotion: 'no-preference' });
  const page = await ctx.newPage();
  await page.goto(`${BASE}/contact.html`, { waitUntil: 'networkidle' });
  await page.keyboard.press('Tab'); await page.keyboard.press('Tab');
  console.log('focus ring:', JSON.stringify(await page.evaluate(() => {
    const s = getComputedStyle(document.activeElement);
    return { el: document.activeElement.tagName, text: (document.activeElement.textContent || '').trim().slice(0, 24),
             outline: `${s.outlineWidth} ${s.outlineStyle} ${s.outlineColor}` };
  })));

  await page.fill('#f-name', 'Ada');
  await page.fill('#f-email', 'ada@example.com');
  await page.fill('#f-message', 'Hello there.');
  await page.click('button[type=submit]');
  await page.waitForTimeout(1500);
  const formState = await page.evaluate(() => {
    const s = document.querySelector('[data-form-status]');
    return { shown: !s.hidden, state: s.getAttribute('data-state'),
             text: (s.textContent || '').trim().slice(0, 70) };
  });
  console.log('form submit ->', JSON.stringify(formState));
  // The endpoint must never pretend. Whatever happened, the visitor is told.
  if (!formState.shown || !formState.text) {
    problems++; console.log('   - form gave the visitor no feedback at all');
  }

  // The blink must actually fire when motion is allowed.
  await page.goto(`${BASE}/index.html`, { waitUntil: 'networkidle' });
  const blinks = await page.evaluate(() => new Promise(res => {
    let n = 0;
    const st = document.querySelector('.mark-stage');
    const t = setInterval(() => { if (st.classList.contains('blinking')) n++; }, 60);
    setTimeout(() => { clearInterval(t); res(n); }, 14000);
  }));
  console.log('blink frames observed in 14s:', blinks, blinks > 0 ? '(ok)' : '(NONE — check reduce-motion or the observer)');
  if (!blinks) problems++;

  await ctx.close();
  await browser.close();
  console.log(problems ? `\n${problems} check(s) failed` : '\nAll checks passed');
  process.exit(problems ? 1 : 0);
})();
