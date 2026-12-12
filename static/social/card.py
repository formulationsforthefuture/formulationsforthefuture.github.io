import math, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def smooth_closed_path(pts, prec=1):
    n = len(pts)
    d = f"M{pts[0][0]:.{prec}f} {pts[0][1]:.{prec}f}"
    for i in range(n):
        p0 = pts[(i-1) % n]; p1 = pts[i]; p2 = pts[(i+1) % n]; p3 = pts[(i+2) % n]
        c1 = (p1[0] + (p2[0]-p0[0])/6.0, p1[1] + (p2[1]-p0[1])/6.0)
        c2 = (p2[0] - (p3[0]-p1[0])/6.0, p2[1] - (p3[1]-p1[1])/6.0)
        d += (f" C{c1[0]:.{prec}f} {c1[1]:.{prec}f},{c2[0]:.{prec}f} {c2[1]:.{prec}f},"
              f"{p2[0]:.{prec}f} {p2[1]:.{prec}f}")
    return d + " Z"

def contour(cx, cy, r, harmonics, squash=1.0, rot=0.0, steps=84):
    pts = []
    for i in range(steps):
        t = 2*math.pi*i/steps
        rad = r * (1 + sum(a*math.sin(k*t+ph) for k, a, ph in harmonics))
        pts.append((cx + rad*math.cos(t+rot), cy + rad*math.sin(t+rot)*squash))
    return smooth_closed_path(pts)

W, H = 1600, 900

def rings(seed):
    random.seed(seed)
    basins = [
        dict(cx=1215, cy=372, base=54, step=60, n=7, squash=0.86, rot=-0.35),
        dict(cx=1512, cy=104, base=34, step=44, n=4, squash=0.80, rot=0.55),
    ]
    # keep type clear: no mark may land in the title column or the footer band
    def clear(x, y):
        if x < 860: return False
        if y > 742 and x > 1020: return False
        return True
    out, dots = [], []
    for b in basins:
        hs = [(random.choice([2,3]), random.uniform(0.05,0.10), random.uniform(0,6.28)),
              (random.choice([4,5]), random.uniform(0.02,0.05), random.uniform(0,6.28))]
        for i in range(b["n"]):
            r = b["base"] + i*b["step"]
            g = 0.45 + 0.95*(i/max(1, b["n"]-1))
            harm = [(k, a*g, ph) for k, a, ph in hs]
            out.append(f'<path class="ring" d="{contour(b["cx"], b["cy"], r, harm, b["squash"], b["rot"])}"/>')
    for i, b in enumerate(basins):
        dots.append(f'<circle class="crit" cx="{b["cx"]}" cy="{b["cy"]}" r="{8-i*2}"/>')
    sparks = []
    for _ in range(26):
        x = random.uniform(900, 1560); y = random.uniform(60, 840)
        if not clear(x, y):
            continue
        if any((x-b["cx"])**2 + ((y-b["cy"])/b["squash"])**2 < (b["base"]+(b["n"]-1)*b["step"])**2 for b in basins):
            continue
        sparks.append(f'<circle class="spark" cx="{x:.0f}" cy="{y:.0f}" r="{random.uniform(2.4,4.0):.1f}"/>')
    return "\n      ".join(out), "\n      ".join(dots), "\n      ".join(sparks)

MARK = '''<svg class="mark" viewBox="0 0 64 64" width="%(sz)d" height="%(sz)d">
      <rect width="64" height="64" rx="14" fill="%(bg)s"/>
      <g fill="none" stroke="%(fg)s" stroke-linejoin="round">
        <path d="M32 9.5c9.6 0 21 8.9 21 22.1S42.6 54.5 32 54.5 11 45.2 11 31.6 22.4 9.5 32 9.5Z" stroke-width="3.4" opacity="0.55"/>
        <path d="M32 19c5.9 0 12.2 5.2 12.2 12.8S37.3 44.6 32 44.6s-12.2-5.3-12.2-12.8S26.1 19 32 19Z" stroke-width="3.4" opacity="0.8"/>
      </g>
      <circle cx="32" cy="31.8" r="5" fill="%(fg)s"/>
    </svg>'''

THEMES = {
 'light': dict(bg='linear-gradient(152deg,#f7f1f5 0%,#eadbe4 46%,#d9bcce 100%)',
               ink='#1c1620', soft='#4b3f49', muted='#7a6a74', rule='#c9a9bb',
               ring='#4a2d3f', ringop='0.30', crit='#541833', critop='0.9', sparkop='0.38',
               markbg='#541833', markfg='#f8f5f7', url='#6d5a66'),
 'dark':  dict(bg='linear-gradient(152deg,#2a1823 0%,#1b1219 55%,#140d12 100%)',
               ink='#f8f2f6', soft='#d9c6d2', muted='#a2909c', rule='#6b4257',
               ring='#d7a9c2', ringop='0.26', crit='#e6c3d6', critop='0.85', sparkop='0.34',
               markbg='#f3dee8', markfg='#541833', url='#9c8894'),
}

def build(theme_name):
    t = THEMES[theme_name]
    r, d, s = rings(20270429)
    return f'''<!doctype html><html><head><meta charset="utf-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,500;9..144,600&family=IBM+Plex+Sans:wght@400;500;600&display=block" rel="stylesheet">
<style>
  *{{box-sizing:border-box}}
  html,body{{margin:0;padding:0}}
  .card{{position:relative;width:{W}px;height:{H}px;overflow:hidden;
        background:{t['bg']};font-family:"IBM Plex Sans",sans-serif;color:{t['ink']}}}
  .art{{position:absolute;inset:0;width:100%;height:100%}}
  .ring{{fill:none;stroke:{t['ring']};stroke-width:1.5;opacity:{t['ringop']}}}
  .crit{{fill:{t['crit']};opacity:{t['critop']}}}
  .spark{{fill:{t['crit']};opacity:{t['sparkop']}}}
  .inner{{position:absolute;inset:0;padding:84px 92px;display:flex;flex-direction:column;justify-content:space-between}}
  .mark{{display:block;border-radius:22px}}
  h1{{margin:0;font-family:"Fraunces",serif;font-weight:600;font-size:104px;line-height:1.0;
      letter-spacing:-0.025em;color:{t['ink']};max-width:980px}}
  .sub{{margin:26px 0 0;font-family:"Fraunces",serif;font-weight:400;font-size:37px;line-height:1.25;
        letter-spacing:-0.01em;color:{t['soft']};max-width:900px}}
  .rule{{width:118px;height:3px;background:{t['rule']};margin:40px 0 26px;border-radius:2px}}
  .meta{{margin:0;font-size:24px;font-weight:500;letter-spacing:0.14em;text-transform:uppercase;color:{t['soft']}}}
  .foot{{display:flex;align-items:flex-end;justify-content:space-between}}
  .url{{font-size:25px;font-weight:500;letter-spacing:0.005em;color:{t['url']}}}
</style></head><body>
<div class="card">
  <svg class="art" viewBox="0 0 {W} {H}" fill="none">
      {r}
      {s}
      {d}
  </svg>
  <div class="inner">
    <div>
      {MARK % dict(sz=86, bg=t['markbg'], fg=t['markfg'])}
    </div>
    <div>
      <h1>Formulations<br/>for the Future</h1>
      <p class="sub">Machine Learning Theory in the Age of LLMs</p>
    </div>
    <div>
      <div class="rule"></div>
      <div class="foot">
        <p class="meta">ICLR 2027 &middot; San Francisco &middot; April 29 or 30</p>
        <span class="url">formulationsforthefuture.github.io</span>
      </div>
    </div>
  </div>
</div></body></html>'''

for name in ('light','dark'):
    open(f'social/card_{name}.html','w').write(build(name))
    print('wrote social/card_%s.html' % name)
