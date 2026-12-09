"""Análises por raquete (dados/analises.json): síntese de várias análises publicadas online,
das especificações da marca, das nossas pontuações e do histórico de preço.
Nunca dizemos que testámos a raquete. Chamado por produtos.page()."""
import datetime, html, json, os

E = html.escape
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_P = os.path.join(BASE, 'dados', 'analises.json')
DATA = json.load(open(_P, encoding='utf-8')) if os.path.exists(_P) else {}

CSS = '''
.an{background:#fff;border-radius:18px;padding:24px;margin:20px 0}.an h2{margin:0 0 6px}.an .src{font-size:13px;color:#5b6b7c;margin:0 0 16px}
.an .vd{font-size:18px;line-height:1.55;margin:0 0 18px;padding:16px 18px;background:#f4f8e2;border-radius:14px}
.an .two{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin:0 0 18px}.an .two div{border:1px solid #e4e9ef;border-radius:14px;padding:14px 16px}
.an .two h3{font-size:15px;margin:0 0 6px}.an ul{margin:0;padding-left:20px}.an li{margin:3px 0}
.an .cs{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:0 0 18px}.an .cs div{background:#f4f6f9;border-radius:12px;padding:12px}
.an .cs small{display:block;font-size:12px;color:#5b6b7c;text-transform:uppercase;letter-spacing:.06em}.an .cs b{display:block;font-size:16px}.an .cs span{font-size:12.5px;color:#5b6b7c}
.an h3{font-size:17px;margin:18px 0 6px}.an p{margin:0 0 10px}.an .pc h3{color:#2e7d5b}.an .pc div+div h3{color:#b4462e}
.an table{width:100%;border-collapse:collapse;font-size:14.5px}.an td,.an th{text-align:left;padding:9px 10px;border-bottom:1px solid #eef1f5;vertical-align:top}.an th{font-size:12.5px;color:#5b6b7c;text-transform:uppercase;letter-spacing:.05em}
.an .pr{background:#0f1b2d;color:#fff;border-radius:14px;padding:14px 18px;margin-top:16px}.an .pr b{color:#d4f24a}
@media(max-width:700px){.an{padding:18px}.an .two,.an .cs{grid-template-columns:minmax(0,1fr)}.an .cs{grid-template-columns:repeat(2,minmax(0,1fr))}}
'''


def has(x):
    return str(x.get('id')) in DATA


def title(x):
    return f"{x['name']}: analysis, specs & best price"


def price_note(x, hist, eur, code_price):
    if not hist:
        return ''
    pts = sorted(hist.items())
    lo_d, lo = min(pts, key=lambda t: (t[1], t[0]))
    lo_c = code_price(lo)
    now = x['priceCode']
    since = datetime.date.fromisoformat(pts[0][0]).strftime('%-d %B')
    if now <= lo_c + 0.01:
        return f'<div class="pr">Today it costs <b>{eur(now)}</b> with our code, the <b>lowest price we have seen</b> since we started tracking it on {since}. A good moment to buy.</div>'
    when = datetime.date.fromisoformat(lo_d).strftime('%-d %B')
    seen = f'on {when}, when we started tracking it' if lo_d == pts[0][0] else f'on {when} (we track it since {since})'
    return (f'<div class="pr">Today it costs <b>{eur(now)}</b> with our code. The lowest price we have seen was <b>{eur(lo_c)}</b> {seen}. '
            f'If you are not in a hurry, it may be worth waiting for the next sale; we update the price every morning.</div>')


def section(x, hist, byid, path_of, eur, code_price):
    a = DATA[str(x['id'])]
    upd = datetime.date.fromisoformat(a['updated']).strftime('%-d %B %Y')
    li = lambda xs: ''.join(f'<li>{E(t)}</li>' for t in xs)
    rows = ''
    for vid, diff in a.get('versions', []):
        y = byid.get(int(vid)) or byid.get(vid)
        if not y: continue
        st = eur(y['priceCode']) if y['available'] else 'out of stock'
        rows += f'<tr><td><a href="/{path_of(y)}">{E(y["name"])}</a></td><td>{E(diff)}</td><td>{st}</td></tr>'
    out = [f'<section class="an" id="analysis"><h2>Our analysis of the {E(a["short"])}</h2>',
           f'<p class="src">This analysis combines several reviews and analyses published online, the brand\'s specs, our spec-based scores and our daily price tracking. We have not play-tested this racket ourselves. Updated {upd}.</p>',
           f'<p class="vd">{E(a["verdict"])}</p>',
           f'<div class="two"><div><h3>Who it is for</h3><ul>{li(a["for"])}</ul></div><div><h3>Who should look elsewhere</h3><ul>{li(a["notfor"])}</ul></div></div>',
           '<h3>What the reviews agree on</h3><div class="cs">' + ''.join(f'<div><small>{E(k)}</small><b>{E(v)}</b><span>{E(n)}</span></div>' for k, v, n in a['consensus']) + '</div>']
    for h, t in a.get('sections', []):
        out.append(f'<h3>{E(h)}</h3><p>{E(t)}</p>')
    out.append(f'<div class="two pc"><div><h3>Strengths</h3><ul>{li(a["pros"])}</ul></div><div><h3>Weaknesses</h3><ul>{li(a["cons"])}</ul></div></div>')
    if rows:
        out.append(f'<h3>{E(a["short"])} vs other versions</h3><table><tr><th>Racket</th><th>How it differs</th><th>With code</th></tr>{rows}</table>')
    out.append(price_note(x, hist, eur, code_price))
    out.append('</section>')
    return ''.join(out), [tuple(q) for q in a.get('faq', [])]
