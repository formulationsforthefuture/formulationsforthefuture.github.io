// Renders the homepage title plate as the link-preview card (static/social/og-card.png).
// Serve the site on :8777, then:
//   TYPE=1.68 VBX=330 VBY=90 VBW=1020 PADL=76 PADB=58 OUT=social/og node scripts/herocard.js
//   convert social/og@2x.png -resize 1600x840 static/social/og-card.png
// TYPE scales the hero type above the live page's own size so it survives a
// timeline card's downscale; VB* is the window onto the contour field.
const { chromium } = require('playwright');
(async () => {
  const H    = Number(process.env.CARD_H || 840);
  const W    = 1600;
  const K    = Number(process.env.TYPE  || 1);      // type scale vs the live page
  const VBX  = Number(process.env.VBX   || 0);      // field window: left
  const VBY  = Number(process.env.VBY   || 0);      // field window: top
  const VBW  = Number(process.env.VBW   || 1440);   // field window: width (smaller = zoomed in)
  const PADL = Number(process.env.PADL  || 90);
  const PADB = Number(process.env.PADB  || 70);
  const OUT  = process.env.OUT || 'social/hero_card';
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
  const box = await p.evaluate(([h, k, vbx, vby, vbw, padl, padb]) => {
    const st = document.createElement('style');
    st.textContent = `
      .site-header, .skip-link { display: none !important; }
      main { padding-top: 0 !important; }
      .hero { min-height: ${h}px !important; height: ${h}px !important; }
      .hero-content { max-width: none !important;
                      margin: 0 !important;
                      padding: 0 ${padl}px ${padb}px !important; }
      .hero h1 { font-size: ${(73.6 * k).toFixed(1)}px !important;
                 margin-bottom: ${(16 * k).toFixed(0)}px !important; }
      .hero-lede { font-size: ${(25.6 * k).toFixed(1)}px !important;
                   max-width: none !important;
                   margin-bottom: ${(24 * k).toFixed(0)}px !important; }
      .hero-meta { font-size: ${(15.2 * k).toFixed(1)}px !important; }
      .hero-meta + .hero-meta { margin-top: ${(4.8 * k).toFixed(0)}px !important; }
    `;
    document.head.appendChild(st);
    const svg = document.querySelector('.hero-svg');
    const vbh = Math.round(vbw * h / 1600);
    svg.setAttribute('viewBox', `${vbx} ${vby} ${vbw} ${vbh}`);
    // the gradient plates were cut to the original box: cover the window instead
    svg.querySelectorAll('rect').forEach(r => {
      r.setAttribute('x', vbx); r.setAttribute('y', vby);
      r.setAttribute('width', vbw); r.setAttribute('height', vbh);
    });
    const t = document.querySelector('.hero h1').getBoundingClientRect();
    return { titleW: Math.round(t.width), titleRight: Math.round(t.right) };
  }, [H, K, VBX, VBY, VBW, PADL, PADB]);
  console.log('title width', box.titleW, '| right edge', box.titleRight, '| overflow',
              box.titleRight > W - 40 ? 'YES' : 'no');
  await p.waitForTimeout(700);
  await p.locator('.hero').screenshot({ path: OUT + '@2x.png' });
  console.log('console errors:', errs.length ? errs.join(' | ') : 'none');
  await b.close();
})();
