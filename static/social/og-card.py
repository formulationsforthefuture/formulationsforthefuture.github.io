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

import os
W,H = 1600, int(os.environ.get("CARD_H", "900"))

LAYOUTS = {
  # A: title spans the card; the field sits to the right and is kept out of the type band
  'a': dict(basins=[dict(cx=1210, cy=300, base=48, step=58, n=6, squash=0.86, rot=-0.35),
                    dict(cx=1495, cy=726, base=26, step=40, n=3, squash=0.92, rot=0.15)],
            keepout=(70, 330, 1320, 580), sparkbox=(880, 40, 1570, 860), align='left', fit=1416),
  # B: the field keeps the reference composition; the title fits the clear left column
  'b': dict(basins=[dict(cx=1215, cy=372, base=54, step=60, n=7, squash=0.86, rot=-0.35),
                    dict(cx=1512, cy=104, base=34, step=44, n=4, squash=0.80, rot=0.55)],
            keepout=None, sparkbox=(880, 40, 1570, 780), align='left', fit=880),
}

def field(L, seed=20270429):
    random.seed(seed)
    rings=[]; dots=[]; sparks=[]
    for b in L['basins']:
        hs=[(random.choice([2,3]), random.uniform(0.05,0.10), random.uniform(0,6.28)),
            (random.choice([4,5]), random.uniform(0.02,0.05), random.uniform(0,6.28))]
        for i in range(b["n"]):
            r=b["base"]+i*b["step"]; g=0.45+0.95*(i/max(1,b["n"]-1))
            rings.append('<path d="%s"/>' % contour(b["cx"],b["cy"],r,[(k,a*g,ph) for k,a,ph in hs],b["squash"],b["rot"]))
    for i,b in enumerate(L['basins']):
        dots.append(f'<circle cx="{b["cx"]}" cy="{b["cy"]}" r="{9-i*2}"/>')
    x0,y0,x1,y1 = L['sparkbox']
    for _ in range(26):
        x=random.uniform(x0,x1); y=random.uniform(y0,y1)
        k = L['keepout']
        if k and k[0] < x < k[2] and k[1] < y < k[3]:
            continue
        if any((x-b["cx"])**2+((y-b["cy"])/b["squash"])**2 < (b["base"]+(b["n"]-1)*b["step"])**2 for b in L['basins']):
            continue
        sparks.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{random.uniform(2.6,4.0):.1f}"/>')
    return "\n      ".join(rings), "\n      ".join(dots), "\n      ".join(sparks)

T = {
 'light': dict(g1='#f7f1f5', g2='#eadbe4', g3='#d9bcce', ring='#4a2d3f', rw=1.9, ro=0.34,
               crit='#541833', co=0.9, so=0.38, ink='#1c1620'),
 'dark':  dict(g1='#2a1823', g2='#1b1219', g3='#140d12', ring='#d7a9c2', rw=1.9, ro=0.30,
               crit='#e6c3d6', co=0.85, so=0.34, ink='#f8f2f6'),
}

def build(layout, theme):
    L=LAYOUTS[layout]; t=T[theme]; r,d,s = field(L)
    mask = ''
    if L['keepout']:
        k = L['keepout']
        mask = f'''<defs><mask id="band">
      <rect width="{W}" height="{H}" fill="#fff"/>
      <rect x="{k[0]}" y="{k[1]}" width="{k[2]-k[0]}" height="{k[3]-k[1]}" fill="#000"/>
    </mask></defs>'''
    mask = ''
    maskattr = ''
    return f'''<!doctype html><html><head><meta charset="utf-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,500;9..144,600&display=block" rel="stylesheet">
<style>
 *{{box-sizing:border-box}} html,body{{margin:0;padding:0}}
 .card{{position:relative;width:{W}px;height:{H}px;overflow:hidden;
        background:linear-gradient(152deg,{t['g1']} 0%,{t['g2']} 46%,{t['g3']} 100%)}}
 .art{{position:absolute;inset:0}}
 .inner{{position:absolute;inset:0;padding:84px 92px;display:flex;align-items:center}}
 h1{{margin:0;font-family:"Fraunces",serif;font-weight:600;line-height:1.0;
     letter-spacing:-0.028em;color:{t['ink']};white-space:nowrap;
     font-size:min(132px, calc({L['fit']}px / 12.05))}}
</style></head><body>
<div class="card">
  <svg class="art" viewBox="0 0 {W} {H}" fill="none">
    {mask}
    <g{maskattr}>
      <g fill="none" stroke="{t['ring']}" stroke-width="{t['rw']}" stroke-linejoin="round" opacity="{t['ro']}">
      {r}
      </g>
      <g fill="{t['crit']}" opacity="{t['so']}">
      {s}
      </g>
      <g fill="{t['crit']}" opacity="{t['co']}">
      {d}
      </g>
    </g>
  </svg>
  <div class="inner"><h1>Formulations for the Future</h1></div>
</div></body></html>'''

for lay in LAYOUTS:
    for th in T:
        open(f'social/t_{lay}_{th}.html','w').write(build(lay, th))
print('wrote 4')
