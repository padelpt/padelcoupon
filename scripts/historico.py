"""Guarda o preço de cada produto todos os dias (últimos 120 dias) em dados/precos.json
e acrescenta ao catálogo o preço mínimo dos últimos 30 dias ('low30') e se o preço de hoje é o mais baixo ('isLow').
Uso: python scripts/historico.py   (depois de outros.py, antes de imagens.py)
"""
import json, os, datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(BASE, *a)
KEEP = 120


def main():
    today = datetime.date.today()
    path = P('dados', 'precos.json')
    hist = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}
    cat = json.load(open(P('site', 'catalog.json'), encoding='utf-8'))
    items = cat['rackets'] + cat.get('products', [])
    for x in items:
        h = hist.setdefault(str(x['id']), {})
        h[today.isoformat()] = x['price']
    cut = (today - datetime.timedelta(days=KEEP)).isoformat()
    live = {str(x['id']) for x in items}
    ap = P('dados', 'arquivo.json')
    if os.path.exists(ap): live |= set(json.load(open(ap, encoding='utf-8')))  # produtos que saíram da loja mantêm o histórico
    hist = {k: {d: p for d, p in v.items() if d >= cut} for k, v in hist.items() if k in live}
    json.dump(hist, open(path, 'w', encoding='utf-8'), separators=(',', ':'), sort_keys=True)
    c30 = (today - datetime.timedelta(days=30)).isoformat()
    for x in items:
        h = hist.get(str(x['id']), {})
        last30 = [p for d, p in h.items() if d >= c30]
        x['days'] = len(h)
        x['low30'] = min(last30) if last30 else x['price']
        x['isLow'] = len(h) >= 14 and x['price'] <= x['low30']
    payload = json.dumps(cat, ensure_ascii=False, separators=(',', ':'))
    open(P('site', 'catalog.json'), 'w', encoding='utf-8').write(payload)
    open(P('site', 'catalog.js'), 'w', encoding='utf-8').write('window.CATALOG=' + payload + ';')
    print('histórico:', len(hist), 'produtos; dias guardados até agora:', max((len(v) for v in hist.values()), default=0))


if __name__ == '__main__':
    main()
