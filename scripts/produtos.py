"""Uma página por produto (raquetes, sapatilhas, sacos), para o Google encontrar cada modelo.

  site/rackets/<handle>/   site/shoes/<handle>/   site/bags/<handle>/

Cada página: preço com o código, histórico de preço (dados/precos.json), especificações com notas de pesquisa,
pontuações (raquetes), produtos parecidos, FAQ e dados estruturados (Product, BreadcrumbList, FAQPage).
Chamado por paginas.py: build(cat) devolve (caminhos, caminhos_alterados_hoje).
"""
import datetime, html, json, math, os, shutil

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(BASE, *a)
URL = 'https://padelcoupon.com'
CODE = 'PADELPT'
FOLDER = {'rackets': 'rackets', 'shoes': 'shoes', 'bags': 'bags'}
LIST = {'rackets': ('Padel rackets', '/'), 'shoes': ('Padel shoes', '/padel-shoes/'), 'bags': ('Padel bags', '/padel-bags/')}
E = html.escape
PROMO_NAME = ''


def handle(x):
    return x['url'].rstrip('/').split('/products/')[-1].split('?')[0]


def path_of(x):
    return f"{FOLDER[x.get('cat') or 'rackets']}/{handle(x)}/"


def eur(v):
    return f'€{v:,.2f}'


def code_price(p):
    return round(p * 0.9, 2)


# ---------------------------------------------------------------- pontuações (iguais às do site)
BAL = {'Low': -1, 'Medium-low': -.5, 'Medium': 0, 'Medium-high': .5, 'High': 1}


def clamp(v):
    return max(1, min(10, round(v * 10) / 10))


def _power(r):
    b = {'Diamond': 8, 'Geometric': 7.5, 'Teardrop': 6, 'Round': 3.5}.get(r.get('shape'))
    return None if b is None else clamp(b + BAL.get(r.get('balance'), 0) * 1.2 + {'Hard': 1, 'Medium': 0, 'Soft': -.7}.get(r.get('feel'), 0))


def _control(r):
    b = {'Round': 8.5, 'Teardrop': 6.5, 'Geometric': 4.5, 'Diamond': 3.5}.get(r.get('shape'))
    return None if b is None else clamp(b - BAL.get(r.get('balance'), 0) * 1.2 + {'Soft': .5, 'Medium': 0, 'Hard': -.3}.get(r.get('feel'), 0))


def _comfort(r):
    b = {'Soft': 8, 'Medium': 6, 'Hard': 3.5}.get(r.get('feel'))
    if b is None: return None
    return clamp(b + (1.2 if r.get('faces') == 'Fibreglass' else .5 if r.get('faces') == 'Hybrid' else 0) - (.7 if (r.get('weightMin') or 0) >= 365 else 0))


def _handling(r):
    if r.get('weightMin') is None: return None
    w = (r['weightMin'] + r['weightMax']) / 2
    return clamp(10 - (w - 320) / 7 - BAL.get(r.get('balance'), 0) * .8)


def _spin(r):
    return {'Rough 3D': 9, 'Rough': 7.5, 'Smooth': 4}.get(r.get('surface'))


def _value(r):
    return clamp(10 - math.log(r['priceCode'] / 40) / math.log(450 / 40) * 9)


AXES = [('Power', _power), ('Control', _control), ('Comfort', _comfort), ('Handling', _handling), ('Spin', _spin), ('Value', _value)]


def scores(r):
    return [f(r) for _, f in AXES]


# ---------------------------------------------------------------- blocos
CSS = '''*{box-sizing:border-box;min-width:0}body{margin:0;background:#f4f6f9;color:#12202f;font:16px/1.6 Sora,system-ui,sans-serif}
a{color:inherit}.strip{display:block;text-decoration:none;background:#d4f24a;color:#0f1b2d;text-align:center;font-size:14px;padding:9px 16px}.strip:hover{text-decoration:underline}.strip b{font-weight:800}
.top{background:#0f1b2d}.tin{max-width:1100px;margin:auto;padding:14px 20px;display:flex;align-items:center;gap:18px;flex-wrap:wrap}
.logo{font:800 22px/1 Sora,system-ui,sans-serif;letter-spacing:-.035em;color:#fff;text-decoration:none}.logo span{color:#d4f24a}
.nav{margin-left:auto;display:flex;gap:4px;flex-wrap:wrap}.nav a{color:#c9d3e2;text-decoration:none;font-size:14px;font-weight:600;padding:6px 10px;border-radius:8px}.nav a:hover{color:#fff}
main{max-width:1100px;margin:auto;padding:18px 20px 48px}
.bc{font-size:13px;color:#5b6b7c;margin-bottom:10px}.bc a{text-decoration:none}.bc a:hover{text-decoration:underline}
h1{font-size:clamp(24px,3.4vw,36px);line-height:1.15;letter-spacing:-.025em;margin:0 0 18px}
h2{font-size:20px;margin:0 0 12px;letter-spacing:-.01em}
.hero{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:24px}
.pic{background:#fff;border:1px solid #dde3ea;border-radius:18px;aspect-ratio:1;display:grid;place-items:center;overflow:hidden;position:relative}.pic img{width:86%;height:86%;object-fit:contain}
.off{position:absolute;top:14px;left:14px;background:#c8322b;color:#fff;font-weight:700;font-size:15px;padding:4px 10px;border-radius:8px}
.box{background:#fff;border:1px solid #dde3ea;border-radius:18px;padding:22px}
.brand{font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#5b6b7c}
.price{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;margin:8px 0 2px}.price b{font-size:38px;line-height:1;letter-spacing:-.02em}.price s{color:#5b6b7c}
.with{color:#2e7d5b;font-weight:700;font-size:14px}
.badges{display:flex;gap:6px;flex-wrap:wrap;margin:14px 0}.bd{font-size:13px;font-weight:600;border-radius:999px;padding:4px 11px;background:#eef2f7}.bd.ok{background:#e3f5ea;color:#1b6b45}.bd.no{background:#fde8e6;color:#a3261f}.bd.low{background:#d4f24a;color:#0f1b2d}
.btn{display:flex;align-items:center;justify-content:center;min-height:52px;border-radius:12px;font:700 16px Sora,system-ui,sans-serif;text-decoration:none;background:#d4f24a;color:#0f1b2d;border:0;cursor:pointer;width:100%}
.cpn{margin-top:12px;display:flex;align-items:center;justify-content:space-between;gap:10px;background:#0f1b2d;color:#fff;border-radius:12px;padding:10px 12px 10px 16px}.cpn b{color:#d4f24a;letter-spacing:.08em;font-size:18px}.cpn span{font-size:13px;color:#c9d3e2}
.cpn button{background:transparent;color:#fff;border:1.5px solid #ffffff66;border-radius:9px;font:700 13px Sora,system-ui,sans-serif;min-height:38px;padding:0 12px;cursor:pointer}
.facts{margin:14px 0 0;padding:0;list-style:none;font-size:14px;color:#3b4b5c;display:grid;gap:4px}
section{margin-top:22px}
.chart .cv svg{width:100%;height:auto;display:block;font-size:12px;fill:#5b6b7c;touch-action:pan-y}.chart .cv svg text{fill:#5b6b7c}.cw{position:relative;margin-top:14px}.cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}.cards span{line-height:1.3}.cards div{background:#f4f6f9;border:1px solid #e3e8ef;border-radius:12px;padding:12px 14px}.cards span{display:block;font-size:13px;color:#5b6b7c}.cards b{display:block;font-size:22px;letter-spacing:-.02em;color:#0f1b2d}.cards small{font-size:12px;color:#2e7d5b}.chd{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin:0 0 14px}.chd h2{margin:0}.rg[hidden]{display:none}.rg{display:inline-flex;background:#eef2f7;border-radius:10px;padding:3px}.rg button{border:0;background:none;font:600 13px Sora,system-ui,sans-serif;color:#5b6b7c;padding:6px 12px;border-radius:8px;cursor:pointer}.rg button.on{background:#fff;color:#0f1b2d;box-shadow:0 1px 3px rgba(15,27,45,.12)}.tip{position:absolute;pointer-events:none;background:#0f1b2d;color:#fff;border-radius:8px;padding:6px 10px;font-size:12px;white-space:nowrap;line-height:1.3}.tip span{display:block;color:#b9c4d0}.tip b{font-size:15px}.tip[hidden]{display:none}@media(max-width:640px){.cards{gap:6px}.cards div{padding:10px}.cards span,.cards small{font-size:11px}.cards b{font-size:16px}}
.chart p{font-size:13px;color:#5b6b7c;margin:8px 0 0}
dl.sp{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:0}
dl.sp div{background:#f4f6f9;border-radius:10px;padding:9px 12px}dl.sp dt{font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#5b6b7c}dl.sp dd{margin:2px 0 0;font-weight:600;font-size:15px}dl.sp dd small{font-weight:400;color:#5b6b7c}
.note{margin-top:12px;background:#f4f8e2;border-radius:12px;padding:12px 14px;font-size:14px}.note p{margin:4px 0 0}
.sc{display:grid;grid-template-columns:110px minmax(0,1fr) 92px;gap:10px;align-items:center;margin:9px 0;font-size:14px}
.sc .t{position:relative;height:12px;background:#eef2f7;border-radius:6px}.sc .t i{position:absolute;left:0;top:0;bottom:0;border-radius:6px;background:#0f1b2d}.sc .t u{position:absolute;top:-4px;bottom:-4px;width:2px;background:#c8322b}
.sc .v{text-align:right;font-size:13px;color:#5b6b7c}.sc .v b{color:#12202f;font-size:15px}.lg{font-size:13px;color:#5b6b7c;margin:0 0 6px}
.sim{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}
.sim a{background:#fff;border:1px solid #dde3ea;border-radius:14px;overflow:hidden;text-decoration:none;display:flex;flex-direction:column}.sim a:hover{border-color:#0f1b2d}
.sim .im{aspect-ratio:1;background:#fff;display:grid;place-items:center;border-bottom:1px solid #eef1f5}.sim img{width:84%;height:84%;object-fit:contain}
.sim .b{padding:10px 12px;display:flex;flex-direction:column;gap:2px;font-size:13px}.sim .b strong{font-size:14px;line-height:1.3}.sim .b em{font-style:normal;font-weight:800;font-size:16px}
details{border-bottom:1px solid #dde3ea;padding:12px 0}summary{cursor:pointer;font-weight:600}details p{color:#5b6b7c;margin:8px 0 0}
.more{display:inline-block;margin-top:14px;font-weight:700}
footer{max-width:1100px;margin:auto;padding:0 20px 40px;color:#5b6b7c;font-size:13px}
@media(max-width:760px){.hero{grid-template-columns:minmax(0,1fr)}.pic{aspect-ratio:auto;height:300px}.sim{grid-template-columns:repeat(2,minmax(0,1fr))}.nav{margin:0 auto}.nav a{padding:6px 7px;font-size:13px}.tin{justify-content:center}.sc{grid-template-columns:84px minmax(0,1fr) 80px}.box{padding:16px}}
'''


CHART_JS = r"""(function(){document.querySelectorAll('.chart[data-h]').forEach(function(el){
var P=JSON.parse(el.getAttribute('data-h')),D=function(s){return new Date(s+'T12:00:00Z')},DAY=864e5,
end=D(P[P.length-1][0]),first=D(P[0][0]),cv=el.querySelector('.cv'),tip=el.querySelector('.tip'),
eur=function(v){return '€'+v.toLocaleString('en-GB',{minimumFractionDigits:2,maximumFractionDigits:2})},
fd=function(d,o){return d.toLocaleDateString('en-GB',o||{day:'numeric',month:'short',timeZone:'UTC'})};
function at(t){var v=P[0][1];for(var i=0;i<P.length;i++){if(D(P[i][0])<=t)v=P[i][1];else break}return v}
function draw(days){var W=Math.max(cv.clientWidth,280),H=W<500?200:240,L=W<500?44:56,R=10,T=12,B=28;
var t0=new Date(Math.max(first,end-days*DAY)),pts=[[t0,at(t0)]];
P.forEach(function(p){var t=D(p[0]);if(t>t0)pts.push([t,p[1]])});
var vs=pts.map(function(p){return p[1]}),lo=Math.min.apply(0,vs),hi=Math.max.apply(0,vs),
step=[1,2,5,10,20,25,50,100].find(function(s){return (hi-lo)/s<=3})||100,
y0=Math.floor((lo-(hi-lo?0:step))/step)*step,y1=Math.ceil((hi+(hi-lo?0:step))/step)*step;if(y1-y0<step*2)y1=y0+step*2;
var sp=Math.max(end-t0,DAY),X=function(t){return L+(t-t0)/sp*(W-L-R)},Y=function(v){return T+(y1-v)/(y1-y0)*(H-T-B)};
var d='',q;pts.forEach(function(p,i){d+=(i?'L'+X(p[0]).toFixed(1)+','+q+' ':'M'+X(p[0]).toFixed(1)+',')+(i?'L'+X(p[0]).toFixed(1)+',':'')+(q=Y(p[1]).toFixed(1))+' '});
d+='L'+X(end).toFixed(1)+','+q;var g='';
for(var v=y0;v<=y1+1e-9;v+=step)g+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="#e3e8ef"/><text x="'+(L-8)+'" y="'+(Y(v)+4)+'" text-anchor="end">€'+v+'</text>';
var n=W<500?3:5;for(var k=0;k<n;k++){var t=new Date(+t0+sp*k/(n-1));g+='<text x="'+X(t)+'" y="'+(H-8)+'" text-anchor="'+(k?k==n-1?'end':'middle':'start')+'">'+fd(t)+'</text>'}
var lp=pts.reduce(function(a,p){return p[1]<=a[1]?p:a});
cv.innerHTML='<svg viewBox="0 0 '+W+' '+H+'" width="'+W+'" height="'+H+'" role="img" aria-label="Price history with code"><defs><linearGradient id="cg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d4f24a" stop-opacity=".55"/><stop offset="1" stop-color="#d4f24a" stop-opacity="0"/></linearGradient></defs>'+g+
'<path d="'+d+'L'+X(end).toFixed(1)+','+(H-B)+' L'+L+','+(H-B)+'Z" fill="url(#cg)"/><path d="'+d+'" fill="none" stroke="#0f1b2d" stroke-width="2.5" stroke-linejoin="round"/>'+
'<circle cx="'+X(lp[0])+'" cy="'+Y(lp[1])+'" r="4.5" fill="#2e7d5b" stroke="#fff" stroke-width="2"/><circle cx="'+X(end)+'" cy="'+Y(pts[pts.length-1][1])+'" r="4.5" fill="#0f1b2d" stroke="#fff" stroke-width="2"/>'+
'<g class="hv" style="display:none"><line y1="'+T+'" y2="'+(H-B)+'" stroke="#5b6b7c" stroke-dasharray="3 3"/><circle r="5" fill="#0f1b2d" stroke="#fff" stroke-width="2"/></g><rect x="'+L+'" y="0" width="'+(W-L-R)+'" height="'+H+'" fill="transparent"/></svg>';
var s=cv.querySelector('svg'),hv=s.querySelector('.hv');
function mv(e){var r=s.getBoundingClientRect(),cx=(e.touches?e.touches[0].clientX:e.clientX)-r.left,x=Math.min(Math.max(cx*W/r.width,L),W-R),
t=new Date(+t0+(x-L)/(W-L-R)*sp);t=new Date(Math.round((t-D(P[0][0]))/DAY)*DAY+ +D(P[0][0]));if(t<t0)t=t0;if(t>end)t=end;
var v=at(t),px=X(t);hv.style.display='';hv.querySelector('line').setAttribute('x1',px);hv.querySelector('line').setAttribute('x2',px);
var c=hv.querySelector('circle');c.setAttribute('cx',px);c.setAttribute('cy',Y(v));
tip.innerHTML='<span>'+fd(t,{weekday:'short',day:'numeric',month:'short',timeZone:'UTC'})+'</span><b>'+eur(v)+'</b>';tip.hidden=false;
var tw=tip.offsetWidth,lx=px*r.width/W;tip.style.left=Math.min(Math.max(lx-tw/2,0),r.width-tw)+'px';tip.style.top=Math.max(Y(v)*r.height/H-58,0)+'px'}
function out(){hv.style.display='none';tip.hidden=true}
s.addEventListener('mousemove',mv);s.addEventListener('mouseleave',out);s.addEventListener('touchstart',mv,{passive:true});s.addEventListener('touchmove',mv,{passive:true});s.addEventListener('touchend',function(){setTimeout(out,1500)})}
var bs=el.querySelectorAll('.rg button'),cur=+(el.querySelector('.rg .on')||{}).dataset?.d||365;
bs.forEach(function(b){b.onclick=function(){bs.forEach(function(o){o.classList.toggle('on',o==b);o.setAttribute('aria-pressed',o==b)});cur=+b.dataset.d;draw(cur)}});
draw(cur);var rw;addEventListener('resize',function(){clearTimeout(rw);rw=setTimeout(function(){draw(cur)},150)})})})();"""


def chart(hist, x):
    """Histórico do preço com o código: cartões de mínimos, períodos e gráfico interativo (JS) com versão SVG estática."""
    pts = sorted((d, code_price(p)) for d, p in hist.items())
    today = datetime.date.today().isoformat()
    if not pts:
        pts = [(today, x['priceCode'])]
    # só as mudanças de preço (o primeiro e o último dia ficam sempre)
    ch = [pts[0]] + [p for i, p in enumerate(pts[1:-1], 1) if p[1] != pts[i - 1][1]] + ([pts[-1]] if len(pts) > 1 else [])
    last = datetime.date.fromisoformat(pts[-1][0])
    first = datetime.date.fromisoformat(pts[0][0])
    tracked = (last - first).days
    lo_in = lambda days: min(v for d, v in pts if (last - datetime.date.fromisoformat(d)).days <= days)
    since = first.strftime('%-d %b %Y')
    lo_all = min(v for _, v in pts)
    lo_date = max(d for d, v in pts if v == lo_all)
    cards = (f'<div><span>Today with code</span><b>{eur(x["priceCode"])}</b></div>'
             f'<div><span>Lowest in 30 days</span><b>{eur(lo_in(30))}</b></div>'
             f'<div><span>Lowest tracked</span><b>{eur(lo_all)}</b><small>on {datetime.date.fromisoformat(lo_date).strftime("%-d %b")}</small></div>')
    # períodos: mostra um período só se houver dados mais antigos do que o período anterior
    opts, prev = [], 0
    for d, lab in ((30, '30 days'), (90, '90 days'), (180, '6 months'), (365, '1 year')):
        if d == 30 or tracked > prev:
            opts.append((d, lab))
        prev = d
    default = 90 if any(d == 90 for d, _ in opts) else opts[0][0]
    rg = ''.join(f'<button type="button" data-d="{d}" aria-pressed="{str(d == default).lower()}"{" class=\"on\"" if d == default else ""}>{lab}</button>' for d, lab in opts)
    rg = f'<div class="rg" role="group" aria-label="Period"{" hidden" if len(opts) < 2 else ""}>{rg}</div>'
    # versão estática (sem JS e para o Google)
    vals = [v for _, v in pts]
    lo, hi = min(vals), max(vals)
    pad = max((hi - lo) * .25, hi * .05, 1)
    y0, y1 = lo - pad, hi + pad
    W, H, L, R, T, B = 640, 220, 72, 16, 16, 30
    span = max(tracked, 1)
    X = lambda d: L + (datetime.date.fromisoformat(d) - first).days / span * (W - L - R)
    Y = lambda v: T + (y1 - v) / (y1 - y0) * (H - T - B)
    seg = []
    for i, (d, v) in enumerate(pts):
        seg.append(f'L{X(d):.1f},{Y(pts[i - 1][1]):.1f} L{X(d):.1f},{Y(v):.1f}' if i else f'M{X(d):.1f},{Y(v):.1f}')
    line = ' '.join(seg) if len(pts) > 1 else f'M{L},{Y(vals[0]):.1f} L{W - R},{Y(vals[0]):.1f}'
    svg = (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Price history of {E(x["name"])} with code {CODE}">'
           f'<path d="{line}" fill="none" stroke="#0f1b2d" stroke-width="3"/></svg>')
    msg = (f'Prices with code {CODE}, checked every morning since {first.strftime("%-d %B %Y")}.'
           + (' The chart fills in day by day.' if tracked < 30 else '')
           + f' Shop price without code {eur(x["price"])}' + (f', RRP {eur(x["rrp"])}' if x.get('rrp') and x['rrp'] > x['price'] else '') + '.')
    data = json.dumps([[d, v] for d, v in ch], separators=(',', ':'))
    return (f'<div class="chart" data-h=\'{data}\'><div class="chd"><h2>Price history</h2>{rg}</div><div class="cards">{cards}</div>'
            f'<div class="cw"><div class="cv">{svg}</div><div class="tip" hidden></div></div><p>{msg}</p></div><script>{CHART_JS}</script>')


def label(r, k, v):
    s = (r.get('src') or {}).get(k, '')
    if s.startswith('deduced'): return f'{E(str(v))} <small>(estimated)</small>'
    if s == 'research': return f'{E(str(v))} <small>(researched)</small>'
    return E(str(v))


def wt(r):
    if r.get('weightMin') is None: return None
    return f"{r['weightMin']} g" if r['weightMin'] == r['weightMax'] else f"{r['weightMin']}–{r['weightMax']} g"


def specs_racket(r):
    rows = [('Brand', E(r['brand'])), ('Collection', E(str(r['year'])) if r.get('year') else None), ('Level', label(r, 'level', r['level'])),
            ('Play style', label(r, 'style', r['style'])), ('Shape', label(r, 'shape', r['shape'])), ('Balance', label(r, 'balance', r['balance'])),
            ('Weight', label(r, 'weight', wt(r))), ('Feel', label(r, 'feel', r['feel'])),
            ('Faces', label(r, 'faces', r['faces'] if r['src'].get('faces') else r.get('facesRaw') or r['faces'])),
            ('Core', label(r, 'core', r['core'] if r['src'].get('core') else r.get('coreRaw') or r['core'])),
            ('Surface', label(r, 'surface', r['surface'] if r['src'].get('surface') else r.get('surfaceRaw') or r['surface'])),
            ('Frame', label(r, 'frame', r['frame']))]
    out = '<dl class="sp">' + ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in rows if v) + '</dl>'
    if r.get('note'):
        out += f'<div class="note"><b>Research note</b><p>{E(r["note"])}</p><p style="color:#5b6b7c;font-size:13px">Based on several publicly available sources online.</p></div>'
    elif any(str(v).startswith('deduced') for v in r['src'].values()):
        out += '<p class="lg" style="margin-top:10px">Values marked (estimated) are not published by the shop yet and are worked out from the other specs.</p>'
    return out


def specs_other(x):
    rows = [('Brand', E(x['brand'])), ('Type', E(x.get('sub') or '')), ('Collection', E(str(x['year'])) if x.get('year') else None)]
    if x.get('sizes'): rows.append(('Sizes in stock', E(', '.join(map(str, x['sizes'])))))
    return '<dl class="sp">' + ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in rows if v) + '</dl>'


def score_block(r, avg):
    sc = scores(r)
    rows = ''
    for (name, _), v, a in zip(AXES, sc, avg):
        if v is None: continue
        diff = v - a
        d = f'{diff:+.1f}' if abs(diff) >= .3 else '≈ avg'
        rows += (f'<div class="sc"><b>{name}</b><div class="t"><i style="width:{v * 10:.0f}%"></i><u style="left:{a * 10:.0f}%"></u></div>'
                 f'<span class="v"><b>{v:.1f}</b> {d}</span></div>')
    good = [n for (n, _), v, a in zip(AXES, sc, avg) if v is not None and v - a >= .8]
    bad = [n for (n, _), v, a in zip(AXES, sc, avg) if v is not None and a - v >= .8]
    sm = ''
    if good: sm += f'<p><b style="color:#2e7d5b">Stands out for:</b> {", ".join(good).lower()}</p>'
    if bad: sm += f'<p><b style="color:#c8322b">Weaker on:</b> {", ".join(bad).lower()}</p>'
    lvl = (r.get('level') or 'all').lower()
    return (f'<p class="lg">Scores from 1 to 10 worked out from the specs. The red mark is the average of {lvl} rackets.</p>{rows}{sm}')


def similar(x, pool, n=4):
    if x.get('cat'):
        cand = [y for y in pool if y['id'] != x['id'] and y['available'] and y.get('sub') == x.get('sub')]
    else:
        cand = [y for y in pool if y['id'] != x['id'] and y['available'] and y.get('level') == x.get('level') and y.get('shape') == x.get('shape')]
        if len(cand) < n:
            cand += [y for y in pool if y['id'] != x['id'] and y['available'] and y.get('level') == x.get('level') and y not in cand]
    fam = lambda y: ' '.join(y['name'].lower().split()[:3])
    cand.sort(key=lambda y: (abs(math.log(y['priceCode'] / x['priceCode'])), y.get('rank') or 10 ** 6))
    out, seen = [], {fam(x)}
    for y in cand:
        if fam(y) in seen: continue
        seen.add(fam(y)); out.append(y)
        if len(out) == n: break
    return out


def card(y):
    img = y.get('imgLocal') or y.get('img') or ''
    return (f'<a href="/{path_of(y)}"><span class="im"><img src="{E(img)}" alt="{E(y["name"])}" loading="lazy"></span>'
            f'<span class="b"><span class="brand">{E(y["brand"])}</span><strong>{E(y["name"])}</strong><em>{eur(y["priceCode"])}</em></span></a>')


def page(x, kind, hist, pool, avg, gone=False):
    import analise
    an_html, an_qa = ('', [])
    pth = path_of(x)
    name = x['name']
    off = round((1 - x['price'] / x['rrp']) * 100) if x['rrp'] > x['price'] else 0
    img = x.get('imgLocal') or x.get('img') or ''
    img_abs = URL + img if img.startswith('/') else img
    noun = {'rackets': 'racket', 'shoes': 'shoes', 'bags': 'bag'}[kind]
    if kind == 'rackets':
        title = f'{name}: specs, price history & 10% code | padelcoupon'
        facts = [x.get('level') and f"For {x['level'].lower()} players", ' · '.join(v for v in [x.get('shape'), x.get('balance') and x['balance'].lower() + ' balance', wt(x)] if v)]
    else:
        title = f'{name}: price history & 10% code | padelcoupon'
        facts = [x.get('sub')]
    desc = (f'{name} for {eur(x["priceCode"])} with code {CODE}' + (f' ({off}% off the shop RRP)' if off else '') +
            '. ' + ('Specs, scores, ' if kind == 'rackets' else '') + 'price history and similar ' + {'rackets': 'rackets', 'shoes': 'shoes', 'bags': 'bags'}[kind] + ', updated every day.')
    low = x.get('isLow') and not gone
    badges = ''.join([
        '<span class="bd no">No longer sold at PadelPROShop</span>' if gone else '<span class="bd ok">In stock</span>' if x['available'] else '<span class="bd no">Out of stock</span>',
        '<span class="bd low">Lowest price in 30 days</span>' if low else '',
        f'<span class="bd">{E(PROMO_NAME)} deal</span>' if x.get('promo') and PROMO_NAME else '',
    ])
    if kind == 'rackets' and analise.has(x) and not gone:
        an_html, an_qa = analise.section(x, hist, {y['id']: y for y in pool}, path_of, eur, code_price)
        title = analise.title(x)
        desc = f"Our analysis of the {name}: who it suits, strengths and weaknesses, other versions and the best price with code {CODE} ({eur(x['priceCode'])} today)."
    sims = similar(x, pool)
    lst_name, lst_href = LIST[kind]
    if gone:
        x = dict(x, available=False)
    qa = [(f'Is the {name} still available?', f'No. It is no longer sold at PadelPROShop. Below are similar {kind} in stock, and code {CODE} takes 10% off all of them.')] if gone else []
    qa += an_qa
    qa += [(f'Does code {CODE} work on the {name}?', f'Yes. {CODE} takes an extra 10% off at PadelPROShop on every product, sale items included. With the code the {noun} costs {eur(x["priceCode"])} today.'),
          (f'Is this the lowest price for the {name}?', f'We check the price every morning. The lowest price with the code since we started tracking is {eur(min([code_price(p) for p in hist.values()] or [x["priceCode"]]))}.')]
    ld = [{'@context': 'https://schema.org', '@type': 'Product', 'name': name, 'image': img_abs, 'sku': str(x['id']),
           'brand': {'@type': 'Brand', 'name': x['brand']}, 'url': f'{URL}/{pth}',
           'offers': {'@type': 'Offer', 'price': f'{x["price"]:.2f}', 'priceCurrency': 'EUR', 'url': x['url'],
                      'availability': 'https://schema.org/' + ('InStock' if x['available'] else 'OutOfStock'),
                      'seller': {'@type': 'Organization', 'name': 'PadelPROShop'}}},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
              {'@type': 'ListItem', 'position': 1, 'name': 'padelcoupon', 'item': URL + '/'},
              {'@type': 'ListItem', 'position': 2, 'name': lst_name, 'item': URL + lst_href},
              {'@type': 'ListItem', 'position': 3, 'name': name, 'item': f'{URL}/{pth}'}]},
          {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
              {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in qa]}]
    specs = specs_racket(x) if kind == 'rackets' else specs_other(x)
    score = f'<section class="box"><h2>Where it stands out</h2>{score_block(x, avg)}</section>' if kind == 'rackets' else ''
    sim = f'<section id="similar"><h2>{'In stock now: ' if gone else ''}Similar {lst_name.lower().replace("padel ", "")} to compare</h2><div class="sim">{"".join(card(y) for y in sims)}</div></section>' if sims else ''
    more = {'rackets': 'Compare all padel rackets by price, level, shape and weight →', 'shoes': 'See all padel shoes in your size →', 'bags': 'See all padel bags →'}[kind]
    if len(title) > 62: title = title.replace(' | padelcoupon', '')
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{URL}/{pth}">{'<meta name="robots" content="noindex,follow">' if gone else ''}
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{URL}/{pth}"><meta property="og:type" content="product"><meta property="og:image" content="{E(img_abs)}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 32 32%22%3E%3Ccircle cx=%2216%22 cy=%2216%22 r=%2214%22 fill=%22%23d4f24a%22/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Sora:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>{CSS}{analise.CSS if an_html else ''}</style>
<script type="application/ld+json">{json.dumps(ld[1:] if gone else ld, ensure_ascii=False)}</script>
</head>
<body>
<a class="strip" href="https://padelproshop.com/discount/PADELPT?redirect=/en" target="_blank" rel="noopener sponsored"><b>Use code {CODE} · 10% OFF</b> everything at PadelPROShop →</a>
<header class="top"><div class="tin"><a class="logo" href="/">padel<span>coupon</span></a><nav class="nav" aria-label="Main"><a href="/">Rackets</a><a href="/padel-shoes/">Shoes</a><a href="/padel-bags/">Bags</a><a href="/guides/">Guides</a><a href="/padelproshop-discount-code/">Discount code</a></nav></div></header>
<main>
<nav class="bc" aria-label="Breadcrumb"><a href="/">padelcoupon</a> › <a href="{lst_href}">{lst_name}</a> › {E(x['brand'])}</nav>
<h1>{E(name)}</h1>
<div class="hero">
  <div class="pic">{f'<span class="off">−{off}%</span>' if off else ''}<img src="{E(img)}" alt="{E(name)}"></div>
  <div class="box">
    <span class="brand">{E(x['brand'])}</span>
    <div class="price"><b>{eur(x['priceCode'])}</b>{f"<s>{eur(x['rrp'])}</s>" if x['rrp'] > x['priceCode'] else ''}</div>
    <span class="with">{f"last price seen on {datetime.date.fromisoformat(x['lastSeen']).strftime('%-d %B %Y')}, with our code" if gone else 'with our discount code, applied automatically'}</span>
    <div class="badges">{badges}</div>
    {'<a class="btn" href="#similar">See similar ' + {'rackets': 'rackets', 'shoes': 'shoes', 'bags': 'bags'}[kind] + ' in stock</a>' if gone else f'<a class="btn" href="{E(x["buy"])}" target="_blank" rel="noopener">View at PadelPROShop</a>'}
    <div class="cpn"><div><b>{CODE}</b><br><span>10% off everything, sale items included</span></div><button type="button" id="cp">Copy code</button></div>
    <ul class="facts">{''.join(f'<li>{E(f)}</li>' for f in facts if f)}{'<li>This product is no longer in the PadelPROShop catalogue. Code ' + CODE + ' still takes 10% off the alternatives below.</li>' if gone else f"<li>Shop price today {eur(x['price'])} · you pay {eur(x['priceCode'])} with the code</li>"}</ul>
  </div>
</div>
{an_html}
<section class="box">{chart(hist, x)}</section>
<section class="box"><h2>{'Specs' if kind == 'rackets' else 'Details'}</h2>{specs}</section>
{score}
{sim}
<section><h2>FAQ</h2>{''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in qa)}</section>
<a class="more" href="{lst_href}">{more}</a>
</main>
<footer>padelcoupon is an independent comparison site, not operated by PadelPROShop. Prices and stock come from padelproshop.com and are refreshed every morning; the shop's checkout price is the final one. Code {CODE} is our official partner code.</footer>
<script>document.getElementById('cp').addEventListener('click',async e=>{{try{{await navigator.clipboard.writeText('{CODE}');e.target.textContent='Copied!'}}catch(x){{e.target.textContent='{CODE}'}}}});</script>
</body>
</html>
'''


def build(cat):
    global PROMO_NAME
    pm = cat['meta'].get('promo') or {}
    PROMO_NAME = pm.get('name', '') if pm and datetime.date.today().isoformat() <= pm.get('end', '') else ''
    hist = json.load(open(P('dados', 'precos.json'), encoding='utf-8')) if os.path.exists(P('dados', 'precos.json')) else {}
    R = cat['rackets']
    prods = cat.get('products', [])
    # médias das pontuações por nível (para a marca vermelha)
    avg = {}
    for lvl in {r.get('level') for r in R} | {None}:
        grp = [scores(r) for r in R if lvl is None or r.get('level') == lvl]
        avg[lvl] = [round(sum(s[i] for s in grp if s[i] is not None) / max(1, sum(1 for s in grp if s[i] is not None)), 1) for i in range(len(AXES))]
    for f in FOLDER.values():
        shutil.rmtree(P('site', f), ignore_errors=True)
    paths, changed = [], []
    today = datetime.date.today().isoformat()
    for kind, items, pool in [('rackets', R, R), ('shoes', [p for p in prods if p['cat'] == 'shoes'], [p for p in prods if p['cat'] == 'shoes']),
                              ('bags', [p for p in prods if p['cat'] == 'bags'], [p for p in prods if p['cat'] == 'bags'])]:
        for x in items:
            pth = path_of(x)
            h = hist.get(str(x['id']), {})
            out = P('site', pth)
            os.makedirs(out, exist_ok=True)
            open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(page(x, kind, h, pool, avg.get(x.get('level'), avg[None])))
            paths.append(pth)
            ds = sorted(h)
            if len(ds) < 2 or ds[-1] != today or h[ds[-1]] != h[ds[-2]]:
                changed.append(pth)  # novo ou preço mudou hoje
    # produtos que saíram da loja: página mantida (noindex), fora do sitemap
    import arquivo
    kinds = {'shoes': 'shoes', 'bags': 'bags'}
    gone = 0
    for x in arquivo.gone(cat):
        kind = kinds.get(x.get('cat'), 'rackets')
        pool = R if kind == 'rackets' else [p for p in prods if p['cat'] == x['cat']]
        if os.path.exists(P('site', 'img', f"{x['id']}.webp")): x['imgLocal'] = f"/img/{x['id']}.webp"
        out = P('site', path_of(x)); os.makedirs(out, exist_ok=True)
        open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(page(x, kind, hist.get(str(x['id']), {}), pool, avg.get(x.get('level'), avg[None]), gone=True))
        gone += 1
    print('páginas de produtos retirados', gone)
    return paths, changed


if __name__ == '__main__':
    cat = json.load(open(P('site', 'catalog.json'), encoding='utf-8'))
    p, c = build(cat)
    print('páginas de produto', len(p), 'alteradas hoje', len(c))
