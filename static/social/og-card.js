const { chromium } = require('playwright');
(async () => {
  const H = Number(process.env.CARD_H || 840);
  const W = 1600;
  const SHIFT = Number(process.env.SHIFT || 0);
  const OUT = process.env.OUT || 'social/hero_card';
  const K = Number(process.env.TYPE || 1);
  const b = await chromium.launch({ args: ['--no-sandbox'] });
  const ctx = await b.newContext({
    viewport: { width: W, height: H + 200 },
    deviceScaleFactor: 2,
    reducedMotion: 'reduce',
  });
  const p = await ctx.newPage();
  const errs = [];
  p.on('console', m => m.type() === 'error' && errs.push(m.text()));
  p.on('pageerror', e => errs.push('PAGEERROR ' + e.message));
  await p.goto('http://127.0.0.1:8777/', { waitUntil: 'networkidle' });
  await p.evaluate(([h, shift, k]) => {
    const st = document.createElement('style');
    st.textContent = `
      .site-header, .skip-link { display: none !important; }
      main { padding-top: 0 !important; }
      .hero { min-height: ${h}px !important; height: ${h}px !important; }
    `;
    if (k !== 1) {
      const t = document.createElement('style');
      t.textContent = `
        .hero-content { max-width: ${Math.round(1152 * k)}px !important;
                        padding: 0 1.5rem ${Math.round(56 * k)}px !important; }
        .hero h1 { font-size: ${(73.6 * k).toFixed(1)}px !important;
                   margin-bottom: ${(16 * k).toFixed(0)}px !important; }
        .hero-lede { font-size: ${(25.6 * k).toFixed(1)}px !important;
                     max-width: none !important;
                     margin-bottom: ${(24 * k).toFixed(0)}px !important; }
        .hero-meta { font-size: ${(15.2 * k).toFixed(1)}px !important; }
        .hero-meta + .hero-meta { margin-top: ${(4.8 * k).toFixed(0)}px !important; }
      `;
      document.head.appendChild(t);
    }
    document.head.appendChild(st);
    const svg = document.querySelector('.hero-svg');
    const vbH = Math.round(1440 * h / 1600);
    svg.setAttribute('viewBox', `0 0 1440 ${vbH}`);
    // the gradient plates were cut to the old box: grow them to the new one
    svg.querySelectorAll('rect').forEach(r => r.setAttribute('height', vbH));
    // re-centre the contour field in the taller frame
    if (shift) svg.querySelectorAll('g.contours, g.crits')
                  .forEach(g => g.setAttribute('transform', `translate(0 ${shift})`));
  }, [H, SHIFT, K]);
  await p.waitForTimeout(700);
  await p.locator('.hero').screenshot({ path: OUT + '@2x.png' });
  console.log('console errors:', errs.length ? errs.join(' | ') : 'none');
  await b.close();
})();
