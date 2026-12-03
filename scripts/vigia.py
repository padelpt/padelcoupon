"""Vigia as promoções da PadelPROShop todos os dias e avisa quando algo muda.

  - Lê a descrição da página da promoção ativa ("from November 30 to December 6"). Se a loja mudar
    a data de fim (prolongar), atualiza dados/promocao.json sozinho e avisa.
  - Procura coleções novas na loja com nomes de campanha (black friday, cyber, navidad, rebajas, ...).
  - Avisa no último dia da promoção e se, depois do fim, a coleção continuar cheia.
Os avisos do dia ficam em dados/alertas.md; o workflow abre uma issue no GitHub quando o ficheiro não está vazio.
Uso: python scripts/vigia.py   (antes de fetch.py)
"""
import datetime, json, os, re, sys
import requests

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(BASE, *a)
SHOP = 'https://padelproshop.com'
UA = {'User-Agent': 'Mozilla/5.0 (compatible; padelcoupon-catalog/1.0; +https://padelcoupon.com)'}
KW = re.compile(r'black|cyber|friday|monday|navid|christmas|xmas|reyes|rebaj|sale|promo|week|days|flash|aniversario|anniversary|singles|summer|verano|invierno|winter|thursdays', re.I)
MONTHS = {m: i + 1 for i, m in enumerate(['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december'])}


def get(url):
    return requests.get(url, headers=UA, timeout=30)


def collections():
    out, page = [], 1
    while page < 20:
        j = get(f'{SHOP}/collections.json?limit=250&page={page}').json().get('collections') or []
        if not j: break
        out += j; page += 1
    return out


def dates(text, year):
    m = re.search(r'from (\w+) (\d+) to (\w+) (\d+)', text or '', re.I)
    if not m or m.group(1).lower() not in MONTHS or m.group(3).lower() not in MONTHS: return None
    a = datetime.date(year, MONTHS[m.group(1).lower()], int(m.group(2)))
    b = datetime.date(year, MONTHS[m.group(3).lower()], int(m.group(4)))
    if b < a: b = b.replace(year=year + 1)
    return a.isoformat(), b.isoformat()


def main():
    today = datetime.date.today().isoformat()
    st_path, pp = P('dados', 'vigia.json'), P('dados', 'promocao.json')
    st = json.load(open(st_path, encoding='utf-8')) if os.path.exists(st_path) else {}
    sent = set(st.get('sent', []))
    alerts = []

    def alert(key, text):
        if key not in sent:
            sent.add(key); alerts.append(text)

    pr = json.load(open(pp, encoding='utf-8')) if os.path.exists(pp) else None
    if pr:
        try:
            page = get(pr['url']).text
            desc = re.search(r'(?:name|property)="(?:og:)?description"\s+content="([^"]*)"', page)
            desc = desc.group(1) if desc else ''
            d = dates(desc, int(pr['start'][:4]))
            if d and d[1] != pr['end']:
                old = pr['end']; pr['end'] = d[1]
                pr['source'] = f"{pr['url']} (meta description, lida a {today})"
                json.dump(pr, open(pp, 'w', encoding='utf-8'), indent=1)
                alert(f"end-{d[1]}", f"**{pr['name']}: a loja mudou a data de fim de {old} para {d[1]}.** O site já foi atualizado sozinho. Texto da loja: “{desc}”")
            n = len(get(f"{SHOP}/collections/{pr['rackets_collection']}/products.json?limit=250").json().get('products') or [])
            if today == pr['end']:
                alert(f"last-{pr['end']}", f"**{pr['name']} acaba hoje ({pr['end']})** segundo a loja. Amanhã o site deixa de mostrar a campanha, a não ser que a loja prolongue.")
            if today > pr['end'] and n > 0:
                alert(f"after-{pr['end']}", f"**{pr['name']} devia ter acabado a {pr['end']}, mas a coleção da loja ainda tem {n} raquetes.** Pode ter sido prolongada sem mudar a data. Confirmar em {pr['url']}")
        except Exception as ex:
            print('vigia: promoção não verificada', ex, file=sys.stderr)

    try:
        cols = collections()
        known = set(st.get('known', []))
        promo_cols = [c for c in cols if KW.search(c['handle'])]
        if known:
            new = [c for c in promo_cols if c['handle'] not in known and (c.get('products_count') or 0) > 0]
            if new:
                alert('new-' + ','.join(sorted(c['handle'] for c in new)),
                      '**Coleções novas de campanha na loja:**\n' + '\n'.join(f"- [{c['title']}]({SHOP}/en/collections/{c['handle']}) ({c.get('products_count')} produtos)" for c in new))
        st['known'] = sorted(known | {c['handle'] for c in promo_cols})
    except Exception as ex:
        print('vigia: coleções não verificadas', ex, file=sys.stderr)

    st['sent'] = sorted(sent)[-200:]
    st['checked'] = today
    json.dump(st, open(st_path, 'w', encoding='utf-8'), indent=1)
    open(P('dados', 'alertas.md'), 'w', encoding='utf-8').write('\n\n'.join(alerts))
    print('vigia:', len(alerts), 'avisos')


if __name__ == '__main__':
    main()
