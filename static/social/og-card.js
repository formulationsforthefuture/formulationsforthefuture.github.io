// Renders the link-preview card (static/social/og-card.png): the homepage title
// plate on top, the organizer row beneath. Serve the site on :8777, then:
//   HERO=520 AV=134 TYPE=1.45 OUT=social/team2 node scripts/teamcard.js
//   convert social/team2@2x.png -resize 1600x840 static/social/og-card.png
const { chromium } = require('playwright');
(async () => {
  const W = 1600, H = Number(process.env.CARD_H || 840);
  const HERO = Number(process.env.HERO || 548);
  const K    = Number(process.env.TYPE || 1.5);
  const VBX  = Number(process.env.VBX || 330);
  const VBY  = Number(process.env.VBY || 90);
  const VBW  = Number(process.env.VBW || 1020);
  const PADL = Number(process.env.PADL || 76);
  const AV   = Number(process.env.AV || 118);
  const LABEL = process.env.LABEL !== '0';
  const OUT  = process.env.OUT || 'social/team';
  const PEOPLE = [
    ['cai', 'Yang', 'Cai'], ['charikar', 'Moses', 'Charikar'],
    ['vaggos', 'Vaggos', 'Chatziafratis'], ['panageas', 'Ioannis', 'Panageas'],
    ['sharan', 'Vatsal', 'Sharan'], ['vasudeva', 'Bhavya', 'Vasudeva'],
    ['vitercik', 'Ellen', 'Vitercik'],
  ];
  const b = await chromium.launch({ args: ['--no-sandbox'] });
  const ctx = await b.newContext({ viewport: { width: W, height: H + 240 },
                                   deviceScaleFactor: 2, reducedMotion: 'reduce' });
  const p = await ctx.newPage();
  const errs = [];
  p.on('console', m => m.type() === 'error' && errs.push(m.text()));
  p.on('pageerror', e => errs.push('PAGEERROR ' + e.message));
  p.on('requestfailed', r => errs.push('FAILED ' + r.url()));
  await p.goto('http://127.0.0.1:8777/', { waitUntil: 'networkidle' });
  await p.evaluate(([w, h, hero, k, vbx, vby, vbw, padl, av, people, label]) => {
    const st = document.createElement('style');
    st.textContent = `
      body { margin: 0; }
      .site-header, .skip-link, .site-footer { display: none !important; }
      main { padding-top: 0 !important; }
      #card { width: ${w}px; height: ${h}px; overflow: hidden; background: var(--paper); }
      .hero { min-height: ${hero}px !important; height: ${hero}px !important; }
      .hero-content { max-width: none !important; margin: 0 !important;
                      padding: 0 ${padl}px 34px !important; }
      .hero h1 { font-size: ${(73.6 * k).toFixed(1)}px !important;
                 margin-bottom: ${(16 * k).toFixed(0)}px !important; }
      .hero-lede { font-size: ${(25.6 * k).toFixed(1)}px !important; max-width: none !important;
                   margin-bottom: ${(22 * k).toFixed(0)}px !important; }
      .hero-meta { font-size: ${(15.2 * k).toFixed(1)}px !important; }
      .hero-meta + .hero-meta { margin-top: ${(4.8 * k).toFixed(0)}px !important; }
      #strip { height: ${h - hero}px; padding: 0 ${padl}px;
               display: flex; flex-direction: column; justify-content: center;
               background: var(--paper); }
      #strip .lab { font-family: var(--font-body); font-size: 15px; font-weight: 600;
                    letter-spacing: 0.1em; text-transform: uppercase;
                    color: var(--accent); margin: 0 0 18px; }
      #row { display: flex; justify-content: space-between; align-items: start; }
      #row figure { margin: 0; text-align: center; width: ${av + 26}px; }
      #row img { width: ${av}px; height: ${av}px; border-radius: 50%; object-fit: cover;
                 display: block; margin: 0 auto 12px;
                 box-shadow: 0 1px 2px rgba(28,22,32,.08), 0 10px 22px -14px rgba(28,22,32,.4); }
      #row figcaption { font-family: var(--font-body); font-size: 17px; font-weight: 500;
                        line-height: 1.3; color: var(--ink); }
    `;
    document.head.appendChild(st);

    const svg = document.querySelector('.hero-svg');
    const vbh = Math.round(vbw * hero / w);
    svg.setAttribute('viewBox', `${vbx} ${vby} ${vbw} ${vbh}`);
    svg.querySelectorAll('rect').forEach(r => {
      r.setAttribute('x', vbx); r.setAttribute('y', vby);
      r.setAttribute('width', vbw); r.setAttribute('height', vbh);
    });

    const card = document.createElement('div');
    card.id = 'card';
    const heroEl = document.querySelector('.hero');
    heroEl.parentNode.insertBefore(card, heroEl);
    card.appendChild(heroEl);

    const strip = document.createElement('div');
    strip.id = 'strip';
    strip.innerHTML =
      (label ? '<p class="lab">Organizers</p>' : '') +
      '<div id="row">' + people.map(([f, g, s]) =>
        `<figure><img src="static/images/people/${f}.jpg" alt="">` +
        `<figcaption>${g}<br>${s}</figcaption></figure>`).join('') + '</div>';
    card.appendChild(strip);
    document.querySelectorAll('main > *:not(#card)').forEach(n => n.remove());
  }, [W, H, HERO, K, VBX, VBY, VBW, PADL, AV, PEOPLE, LABEL]);
  await p.waitForTimeout(900);
  await p.locator('#card').screenshot({ path: OUT + '@2x.png' });
  console.log('console errors:', errs.length ? errs.join(' | ') : 'none');
  await b.close();
})();
