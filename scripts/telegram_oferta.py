"""Oferta do dia no Telegram (@padelpt, tópico PadelProShop).

Corre no fluxo diário logo depois de o catálogo ser atualizado, por isso os
preços publicados são os da loja nesse momento.

Escolhe uma raquete em stock, entre as mais vendidas, com pelo menos 20% de
desconto (mais pontos se estiver no preço mais baixo dos 30 dias) e que não
tenha saído nas últimas 3 semanas. Publica a foto e o preço final com o
código PADELPT.

  - Token: segredo TELEGRAM_BOT_TOKEN do repositório (sem ele, não faz nada).
  - Histórico e escolhas manuais: dados/ofertas.json
      "escolhas": {"2026-12-24": 10558292885809}   (id em site/catalog.json)

Uso: python scripts/telegram_oferta.py [--seco]
"""
import datetime, hashlib, html, json, os, sys, urllib.parse
import requests

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(BASE, *a)

CODIGO = 'PADELPT'
DESCONTO = 0.10
CHAT_ID = '@padelpt'
TOPICO = 593                 # tópico PadelProShop
TOP_VENDIDOS = 60
DESCONTO_MINIMO = 0.20
SEM_REPETIR_DIAS = 21

NIVEL = {'Beginner': 'Iniciação', 'Intermediate': 'Intermédio', 'Advanced': 'Avançado', 'Professional': 'Profissional'}
FORMA = {'Round': 'Redonda', 'Teardrop': 'Lágrima', 'Diamond': 'Diamante', 'Hybrid': 'Híbrida'}


def ler_estado():
    try:
        return json.load(open(P('dados', 'ofertas.json'), encoding='utf-8'))
    except FileNotFoundError:
        return {'publicadas': [], 'escolhas': {}}


def gravar_estado(estado):
    json.dump(estado, open(P('dados', 'ofertas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def desconto(r):
    return 1 - r['price'] / r['rrp'] if r.get('rrp') and r.get('price') else 0


def escolher(raquetes, estado, hoje):
    por_id = {r['id']: r for r in raquetes}
    manual = (estado.get('escolhas') or {}).get(hoje.isoformat())
    if manual and por_id.get(int(manual), {}).get('available'):
        return por_id[int(manual)]

    limite = (hoje - datetime.timedelta(days=SEM_REPETIR_DIAS)).isoformat()
    recentes = {p['id'] for p in estado['publicadas'] if p['data'] >= limite}
    cand = [r for r in raquetes if r.get('available') and r['id'] not in recentes
            and r.get('rank', 9999) <= TOP_VENDIDOS and desconto(r) >= DESCONTO_MINIMO]
    if not cand:
        cand = [r for r in raquetes if r.get('available') and r['id'] not in recentes and desconto(r) >= 0.10]
    if not cand:
        return None

    def pontos(r):
        p = desconto(r) * 100 + max(0, TOP_VENDIDOS - r.get('rank', TOP_VENDIDOS)) * 0.5
        return p + (15 if r.get('isLow') else 0)

    melhores = sorted(cand, key=pontos, reverse=True)[:8]
    semente = int(hashlib.md5(hoje.isoformat().encode()).hexdigest(), 16)
    return melhores[semente % len(melhores)]


def euros(v):
    inteiro, dec = f'{v:.2f}'.split('.')
    return f"{int(inteiro):,}".replace(',', '.') + f',{dec} €'


def link_compra(r):
    caminho = urllib.parse.urlparse(r['url']).path
    return f'https://padelproshop.com/discount/{CODIGO}?redirect={caminho}'


def mensagem(r):
    final = round(r['price'] * (1 - DESCONTO), 2)
    poupas = r['rrp'] - final
    detalhes = [x for x in (NIVEL.get(r.get('level')), FORMA.get(r.get('shape')),
                f"{r['weightMin']}–{r['weightMax']} g" if r.get('weightMin') and r.get('weightMax') else None) if x]
    linhas = ['🔥 <b>OFERTA DO DIA</b>', '', f"🎾 <b>{html.escape(r['name'])}</b>"]
    if detalhes:
        linhas.append(' · '.join(detalhes))
    linhas += ['', f"💶 <s>{euros(r['rrp'])}</s> → {euros(r['price'])} na loja",
               f'🎟️ Com o código <b>{CODIGO}</b>: <b>{euros(final)}</b>',
               f"💰 Poupas {euros(poupas)} ({round(100 * poupas / r['rrp'])}%)"]
    if r.get('isLow'):
        linhas.append('📉 O preço mais baixo dos últimos 30 dias')
    linhas += ['', f'👉 <a href="{link_compra(r)}">Comprar com {CODIGO}</a> (o link já aplica o código)']
    return '\n'.join(linhas)


def telegram(token, metodo, campos):
    resp = requests.post(f'https://api.telegram.org/bot{token}/{metodo}', data=campos, timeout=30).json()
    if not resp.get('ok'):
        raise RuntimeError(f"Telegram {metodo}: {resp.get('description', resp)}")
    return resp


def main():
    seco = '--seco' in sys.argv
    token = os.environ.get('TELEGRAM_BOT_TOKEN', '').strip()
    if not seco and not token:
        print('Sem TELEGRAM_BOT_TOKEN: a oferta do dia não é publicada.')
        return
    hoje = datetime.date.today()
    estado = ler_estado()
    if not seco and any(p['data'] == hoje.isoformat() for p in estado['publicadas']):
        print('A oferta de hoje já foi publicada.')
        return

    catalogo = json.load(open(P('site', 'catalog.json'), encoding='utf-8'))
    r = escolher(catalogo.get('rackets', []), estado, hoje)
    if not r:
        print('Nenhuma raquete cumpre os critérios hoje.')
        return
    if seco:
        print(mensagem(r))
        return

    base = {'chat_id': CHAT_ID, 'message_thread_id': TOPICO, 'parse_mode': 'HTML'}
    try:
        resp = telegram(token, 'sendPhoto', {**base, 'photo': r['img'], 'caption': mensagem(r)})
    except Exception as e:
        print(f'sendPhoto falhou ({e}); a enviar só texto')
        resp = telegram(token, 'sendMessage', {**base, 'text': mensagem(r)})

    estado['publicadas'].append({'data': hoje.isoformat(), 'id': r['id'], 'nome': r['name'],
                                 'preco': r['price'], 'mensagem': resp['result'].get('message_id')})
    estado['publicadas'] = estado['publicadas'][-200:]
    gravar_estado(estado)
    print(f"Publicada: {r['name']} a {euros(r['price'])}")


if __name__ == '__main__':
    main()
