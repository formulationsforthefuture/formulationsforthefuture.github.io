import math, random

def smooth_closed_path(pts, prec=1):
    n = len(pts)
    d = f"M{pts[0][0]:.{prec}f} {pts[0][1]:.{prec}f}"
    for i in range(n):
        p0=pts[(i-1)%n]; p1=pts[i]; p2=pts[(i+1)%n]; p3=pts[(i+2)%n]
        c1=(p1[0]+(p2[0]-p0[0])/6.0, p1[1]+(p2[1]-p0[1])/6.0)
        c2=(p2[0]-(p3[0]-p1[0])/6.0, p2[1]-(p3[1]-p1[1])/6.0)
        d += (f" C{c1[0]:.{prec}f} {c1[1]:.{prec}f},{c2[0]:.{prec}f} {c2[1]:.{prec}f},"
              f"{p2[0]:.{prec}f} {p2[1]:.{prec}f}")
    return d + " Z"

def contour(cx, cy, r, harmonics, squash=1.0, rot=0.0, steps=96):
    pts=[]
    for i in range(steps):
        t = 2*math.pi*i/steps
        rad = r*(1 + sum(a*math.sin(k*t+ph) for k,a,ph in harmonics))
        pts.append((cx+rad*math.cos(t+rot), cy+rad*math.sin(t+rot)*squash))
    return smooth_closed_path(pts)

S = 1000  # square viewBox

# One dominant basin just off-centre, two satellites: reads as the hero's field
# but balanced for a square frame and safe inside a circular crop.
BASINS = [
    dict(cx=470, cy=455, base=52, step=62, n=7, squash=0.88, rot=-0.35),
    dict(cx=805, cy=215, base=30, step=44, n=4, squash=0.80, rot=0.55),
    dict(cx=742, cy=790, base=26, step=40, n=4, squash=0.92, rot=0.15),
]

def field(seed=20270429):
    random.seed(seed)
    rings, dots, sparks = [], [], []
    for b in BASINS:
        hs = [(random.choice([2,3]), random.uniform(0.05,0.10), random.uniform(0,6.28)),
              (random.choice([4,5]), random.uniform(0.02,0.05), random.uniform(0,6.28))]
        for i in range(b["n"]):
            r = b["base"] + i*b["step"]
            g = 0.45 + 0.95*(i/max(1,b["n"]-1))
            rings.append('<path class="ring" d="%s"/>' %
                         contour(b["cx"], b["cy"], r, [(k,a*g,ph) for k,a,ph in hs], b["squash"], b["rot"]))
    for i,b in enumerate(BASINS):
        dots.append(f'<circle class="crit" cx="{b["cx"]}" cy="{b["cy"]}" r="{11-i*3}"/>')
    C = S/2.0
    for _ in range(40):
        x = random.uniform(60, 940); y = random.uniform(60, 940)
        if math.hypot(x-C, y-C) > 452:            # stay inside a circular crop
            continue
        if any((x-b["cx"])**2 + ((y-b["cy"])/b["squash"])**2 < (b["base"]+(b["n"]-1)*b["step"])**2 for b in BASINS):
            continue
        sparks.append(f'<circle class="spark" cx="{x:.0f}" cy="{y:.0f}" r="{random.uniform(3.2,5.2):.1f}"/>')
    return "\n    ".join(rings), "\n    ".join(dots), "\n    ".join(sparks)

# faithful = the page's own stable values; bold = same geometry, readable when small
THEMES = {
 'light':   dict(g1='#f4ecf1', g2='#e6d5e1', g3='#cdabc2', glow='#fdfafc',
                 ring='#45283a', rw=4.6, ro=0.50, crit='#541833', co=0.95, so=0.55),
 'light2':  dict(g1='#f4ecf1', g2='#e6d5e1', g3='#cdabc2', glow='#fdfafc',
                 ring='#45283a', rw=6.2, ro=0.55, crit='#541833', co=0.95, so=0.60),
 'light3':  dict(g1='#f4ecf1', g2='#e6d5e1', g3='#cdabc2', glow='#fdfafc',
                 ring='#45283a', rw=8.0, ro=0.60, crit='#541833', co=0.95, so=0.65),
 'dark':    dict(g1='#33203c', g2='#20141c', g3='#140d12', glow='#5a3550',
                 ring='#e0b4cc', rw=4.4, ro=0.40, crit='#f0d6e4', co=0.92, so=0.45),
 'dark2':   dict(g1='#33203c', g2='#20141c', g3='#140d12', glow='#5a3550',
                 ring='#e0b4cc', rw=6.0, ro=0.45, crit='#f0d6e4', co=0.92, so=0.50),
 'dark3':   dict(g1='#33203c', g2='#20141c', g3='#140d12', glow='#5a3550',
                 ring='#e0b4cc', rw=7.8, ro=0.50, crit='#f0d6e4', co=0.92, so=0.55),
}

def build(name):
    t = THEMES[name]; r, d, s = field()
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}" width="{S}" height="{S}">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['g1']}"/>
      <stop offset="45%" stop-color="{t['g2']}"/>
      <stop offset="100%" stop-color="{t['g3']}"/>
    </linearGradient>
    <radialGradient id="glow" cx="58%" cy="40%" r="56%">
      <stop offset="0%" stop-color="{t['glow']}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{t['glow']}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="{S}" height="{S}" fill="url(#sky)"/>
  <rect width="{S}" height="{S}" fill="url(#glow)"/>
  <g fill="none" stroke="{t['ring']}" stroke-width="{t['rw']}" stroke-linejoin="round" opacity="{t['ro']}">
    {r}
  </g>
  <g fill="{t['crit']}" opacity="{t['so']}">
    {s}
  </g>
  <g fill="{t['crit']}" opacity="{t['co']}">
    {d}
  </g>
</svg>
'''

for n in THEMES:
    open('square/sq_%s.svg' % n, 'w').write(build(n))
    print('wrote square/sq_%s.svg' % n)
