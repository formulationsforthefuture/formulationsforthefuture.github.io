import math, random

def smooth_closed_path(pts, prec=1):
    n=len(pts); d=f"M{pts[0][0]:.{prec}f} {pts[0][1]:.{prec}f}"
    for i in range(n):
        p0=pts[(i-1)%n]; p1=pts[i]; p2=pts[(i+1)%n]; p3=pts[(i+2)%n]
        c1=(p1[0]+(p2[0]-p0[0])/6.0, p1[1]+(p2[1]-p0[1])/6.0)
        c2=(p2[0]-(p3[0]-p1[0])/6.0, p2[1]-(p3[1]-p1[1])/6.0)
        d+=(f" C{c1[0]:.{prec}f} {c1[1]:.{prec}f},{c2[0]:.{prec}f} {c2[1]:.{prec}f},"
            f"{p2[0]:.{prec}f} {p2[1]:.{prec}f}")
    return d+" Z"

def contour(cx, cy, r, harm, squash=1.0, rot=0.0, steps=96):
    pts=[]
    for i in range(steps):
        t=2*math.pi*i/steps
        rad=r*(1+sum(a*math.sin(k*t+ph) for k,a,ph in harm))
        pts.append((cx+rad*math.cos(t+rot), cy+rad*math.sin(t+rot)*squash))
    return smooth_closed_path(pts)

S = 1080
TEXT_TOP = 648          # nothing may intrude below this
MARK_BOX = (60, 60, 240, 240)   # the logo sits here; keep the field out of it
BASINS = [
    dict(cx=600, cy=288, base=46, step=58, n=6, squash=0.88, rot=-0.35),
    dict(cx=986, cy=148, base=22, step=34, n=3, squash=0.80, rot=0.55),
    dict(cx=1016, cy=534, base=22, step=36, n=3, squash=0.92, rot=0.15),
]

def field(seed=20270429):
    random.seed(seed)
    rings=[]; dots=[]; sparks=[]
    for b in BASINS:
        hs=[(random.choice([2,3]), random.uniform(0.05,0.10), random.uniform(0,6.28)),
            (random.choice([4,5]), random.uniform(0.02,0.05), random.uniform(0,6.28))]
        for i in range(b["n"]):
            r=b["base"]+i*b["step"]; g=0.45+0.95*(i/max(1,b["n"]-1))
            rings.append('<path d="%s"/>' % contour(b["cx"],b["cy"],r,[(k,a*g,ph) for k,a,ph in hs],b["squash"],b["rot"]))
    for i,b in enumerate(BASINS):
        dots.append(f'<circle cx="{b["cx"]}" cy="{b["cy"]}" r="{11-i*3}"/>')
    for _ in range(34):
        x=random.uniform(50,1030); y=random.uniform(50,TEXT_TOP-30)
        if MARK_BOX[0]-26 < x < MARK_BOX[2]+26 and MARK_BOX[1]-26 < y < MARK_BOX[3]+26:
            continue
        if any((x-b["cx"])**2+((y-b["cy"])/b["squash"])**2 < (b["base"]+(b["n"]-1)*b["step"])**2 for b in BASINS):
            continue
        sparks.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{random.uniform(3.2,5.0):.1f}"/>')
    return "\n      ".join(rings), "\n      ".join(dots), "\n      ".join(sparks)

MARK = '''<svg viewBox="0 0 64 64" width="74" height="74" style="display:block;border-radius:19px">
      <rect width="64" height="64" rx="14" fill="{mbg}"/>
      <g fill="none" stroke="{mfg}" stroke-linejoin="round">
        <path d="M32 9.5c9.6 0 21 8.9 21 22.1S42.6 54.5 32 54.5 11 45.2 11 31.6 22.4 9.5 32 9.5Z" stroke-width="3.4" opacity="0.55"/>
        <path d="M32 19c5.9 0 12.2 5.2 12.2 12.8S37.3 44.6 32 44.6s-12.2-5.3-12.2-12.8S26.1 19 32 19Z" stroke-width="3.4" opacity="0.8"/>
      </g>
      <circle cx="32" cy="31.8" r="5" fill="{mfg}"/>
    </svg>'''

T = {
 'light': dict(g1='#f4ecf1', g2='#e6d5e1', g3='#cdabc2', glow='#fdfafc',
               ring='#45283a', rw=4.6, ro=0.40, crit='#541833', co=0.92, so=0.45,
               ink='#1c1620', soft='#4b3f49', rule='#c9a9bb', mbg='#541833', mfg='#f8f5f7'),
 'dark':  dict(g1='#33203c', g2='#20141c', g3='#140d12', glow='#5c3652',
               ring='#dfb2ca', rw=4.4, ro=0.34, crit='#f0d6e4', co=0.90, so=0.40,
               ink='#f8f2f6', soft='#d9c6d2', rule='#6b4257', mbg='#f3dee8', mfg='#541833'),
}

def build(name):
    t=T[name]; r,d,s = field()
    return f'''<!doctype html><html><head><meta charset="utf-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,500;9..144,600&family=IBM+Plex+Sans:wght@400;500;600&display=block" rel="stylesheet">
<style>
 *{{box-sizing:border-box}} html,body{{margin:0;padding:0}}
 .sq{{position:relative;width:{S}px;height:{S}px;overflow:hidden;
      background:linear-gradient(145deg,{t['g1']} 0%,{t['g2']} 46%,{t['g3']} 100%);
      font-family:"IBM Plex Sans",sans-serif}}
 .glow{{position:absolute;inset:0;background:radial-gradient(56% 56% at 56% 32%,{t['glow']} 0%,rgba(255,255,255,0) 100%)}}
 .art{{position:absolute;inset:0}}
 .inner{{position:absolute;inset:0;padding:74px 76px;display:flex;flex-direction:column;justify-content:space-between}}
 h1{{margin:0;font-family:"Fraunces",serif;font-weight:600;font-size:96px;line-height:0.99;
     letter-spacing:-0.025em;color:{t['ink']}}}
 .sub{{margin:22px 0 0;font-family:"Fraunces",serif;font-weight:400;font-size:33px;line-height:1.26;
       letter-spacing:-0.01em;color:{t['soft']};max-width:830px}}
 .rule{{width:106px;height:3px;background:{t['rule']};margin:34px 0 22px;border-radius:2px}}
 .meta{{margin:0;font-size:22px;font-weight:500;letter-spacing:0.13em;text-transform:uppercase;color:{t['soft']}}}
 .url{{margin:12px 0 0;font-size:22px;font-weight:500;color:{t['soft']};opacity:0.82}}
</style></head><body>
<div class="sq">
  <div class="glow"></div>
  <svg class="art" viewBox="0 0 {S} {S}" width="{S}" height="{S}" fill="none">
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
  <div class="inner">
    <div>{MARK.format(mbg=t['mbg'], mfg=t['mfg'])}</div>
    <div>
      <h1>Formulations<br/>for the Future</h1>
      <p class="sub">Machine Learning Theory in the Age of LLMs</p>
      <div class="rule"></div>
      <p class="meta">ICLR 2027 &middot; San Francisco &middot; April 29 or 30</p>
      <p class="url">formulationsforthefuture.github.io</p>
    </div>
  </div>
</div></body></html>'''

for n in T:
    open('square/titled_%s.html' % n, 'w').write(build(n))
    print('wrote square/titled_%s.html' % n)
