"""Guarda a última ficha conhecida de cada produto em dados/arquivo.json.

Quando um produto sai do catálogo da loja, a página dele continua a existir durante DIAS dias,
marcada como "já não está à venda", com o último preço, o histórico e alternativas
(em vez de dar erro 404 a quem chega pelo Google ou por um link antigo).
Uso: python scripts/arquivo.py   (depois de outros.py, antes de historico.py)
"""
import json, os, datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(BASE, *a)
DAYS = 180


def load():
    p = P('dados', 'arquivo.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}


def gone(cat):
    """Produtos do arquivo que já não estão no catálogo (ainda dentro do prazo)."""
    live = {str(x['id']) for x in cat['rackets'] + cat.get('products', [])}
    return [v for k, v in load().items() if k not in live]


def main():
    today = datetime.date.today().isoformat()
    cut = (datetime.date.today() - datetime.timedelta(days=DAYS)).isoformat()
    arq = load()
    cat = json.load(open(P('site', 'catalog.json'), encoding='utf-8'))
    for x in cat['rackets'] + cat.get('products', []):
        rec = {k: v for k, v in x.items() if k not in ('promo', 'isLow', 'low30', 'days')}
        rec['lastSeen'] = today
        arq[str(x['id'])] = rec
    arq = {k: v for k, v in arq.items() if v.get('lastSeen', today) >= cut}
    json.dump(arq, open(P('dados', 'arquivo.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'), sort_keys=True)
    print('arquivo:', len(arq), 'produtos;', len(gone(cat)), 'já saíram da loja')


if __name__ == '__main__':
    main()
