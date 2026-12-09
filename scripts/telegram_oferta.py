"""Publicação diária no Telegram (@padelpt, tópico PadelProShop).

Corre no fluxo diário às ~11h e ~21h (hora de Lisboa), logo depois de o
catálogo ser atualizado, por isso os preços publicados são os da loja nesse
momento. Cada publicação é uma raquete diferente.

Escolhe uma raquete em stock, entre as mais vendidas, com pelo menos 20% de
desconto (mais pontos se estiver no preço mais baixo dos 30 dias) e que não
tenha saído nas últimas 3 semanas. Publica a foto e o preço final com o
código PADELPT.

  - Token: segredo TELEGRAM_BOT_TOKEN do repositório (sem ele, não faz nada).
  - Histórico e escolhas manuais: dados/ofertas.json
      "escolhas": {"2026-12-24 manha": 10558292885809}   (manha ou noite; id em site/catalog.json)

Uso: python scripts/telegram_oferta.py [--seco]
"""
import datetime, hashlib, html, json, os, sys, urllib.parse
from zoneinfo import ZoneInfo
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

# Destaques temporários de uma marca/coleção (ex.: nova coleção adidas 2027).
# Entre "de" e "ate": de manhã sai sempre um produto do destaque; à noite também
# nos dias em "dia_inteiro"; nos outros dias a noite fica com uma raquete qualquer.
DESTAQUES = [
    {'marca': 'adidas', 'texto': '2027', 'de': '2026-12-08', 'ate': '2026-12-13',
     'dia_inteiro': ['2026-12-08']},
]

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


def escolher(raquetes, estado, hoje, turno):
    por_id = {r['id']: r for r in raquetes}
    manual = (estado.get('escolhas') or {}).get(f'{hoje.isoformat()} {turno}')
    if manual and por_id.get(int(manual), {}).get('available'):
        return por_id[int(manual)]

    limite = (hoje - datetime.timedelta(days=SEM_REPETIR_DIAS)).isoformat()
    recentes = {p['id'] for p in estado['publicadas'] if p['data'] >= limite}
    semente = int(hashlib.md5(f'{hoje.isoformat()} {turno}'.encode()).hexdigest(), 16)

    for d in DESTAQUES:
        if not (d['de'] <= hoje.isoformat() <= d['ate']):
            continue
        if turno == 'noite' and hoje.isoformat() not in d.get('dia_inteiro', []):
            continue
        cand = [r for r in raquetes if r.get('available') and r['id'] not in recentes
                and d['marca'] in (r.get('brand', '') + ' ' + r['name']).lower()
                and d['texto'] in r['name']]
        if cand:
            cand.sort(key=lambda r: (r.get('rank') or 9999))
            return cand[:8][semente % min(8, len(cand))]
    cand = [r for r in raquetes if r.get('available') and r['id'] not in recentes
            and (r.get('rank') or 9999) <= TOP_VENDIDOS and desconto(r) >= DESCONTO_MINIMO]
    if not cand:
        cand = [r for r in raquetes if r.get('available') and r['id'] not in recentes and desconto(r) >= 0.10]
    if not cand:
        return None

    def pontos(r):
        p = desconto(r) * 100 + max(0, TOP_VENDIDOS - (r.get('rank') or TOP_VENDIDOS)) * 0.5
        return p + (15 if r.get('isLow') else 0)

    melhores = sorted(cand, key=pontos, reverse=True)[:8]
    return melhores[semente % len(melhores)]


def euros(v):
    inteiro, dec = f'{v:.2f}'.split('.')
    return f"{int(inteiro):,}".replace(',', '.') + f',{dec} €'


def link_compra(r):
    caminho = urllib.parse.urlparse(r['url']).path
    return f'https://padelproshop.com/discount/{CODIGO}?redirect={caminho}'


def precos(r):
    final = round(r['price'] * (1 - DESCONTO), 2)
    antes = max(r.get('rrp') or 0, r['price'])
    return final, antes, antes - final


def mensagem(r, turno='manha'):
    final, antes, poupas = precos(r)
    detalhes = [x for x in (NIVEL.get(r.get('level')), FORMA.get(r.get('shape')),
                f"{r['weightMin']}–{r['weightMax']} g" if r.get('weightMin') and r.get('weightMax') else None) if x]
    linhas = [f"🎾 <b>{html.escape(r['name'])}</b>"]
    if detalhes:
        linhas.append(' · '.join(detalhes))
    loja = (f"💶 <s>{euros(antes)}</s> → {euros(r['price'])} na loja" if antes > r['price']
            else f"💶 {euros(r['price'])} na loja")
    linhas += ['', loja,
               f'🎟️ Com o código <b>{CODIGO}</b>: <b>{euros(final)}</b>',
               f"💰 Poupas {euros(poupas)} ({round(100 * poupas / antes)}%)"]
    if r.get('isLow'):
        linhas.append('📉 O preço mais baixo dos últimos 30 dias')
    linhas += ['', f'👉 <a href="{link_compra(r)}">Comprar com {CODIGO}</a> (o link já aplica o código)']
    return '\n'.join(linhas)


def mensagem_instagram(r, turno='manha'):
    """Mesma oferta, em texto simples para colar no canal do Instagram
    (sem negrito, sem riscado e com o link por extenso)."""
    final, antes, poupas = precos(r)
    detalhes = [x for x in (NIVEL.get(r.get('level')), FORMA.get(r.get('shape')),
                f"{r['weightMin']}–{r['weightMax']} g" if r.get('weightMin') and r.get('weightMax') else None) if x]
    linhas = [f"🎾 {r['name']}"]
    if detalhes:
        linhas.append(' · '.join(detalhes))
    loja = (f"💶 Antes {euros(antes)} → agora {euros(r['price'])} na loja" if antes > r['price']
            else f"💶 {euros(r['price'])} na loja")
    linhas += ['', loja,
               f'🎟️ Com o código {CODIGO}: {euros(final)}',
               f"💰 Poupas {euros(poupas)} ({round(100 * poupas / antes)}%)"]
    if r.get('isLow'):
        linhas.append('📉 O preço mais baixo dos últimos 30 dias')
    linhas += ['', f'👉 Compra aqui, o link já aplica o código {CODIGO}:', link_compra(r)]
    return '\n'.join(linhas)


def enviar_instagram(token, r, turno):
    """Envia a versão para o Instagram em privado ao João (segredo TELEGRAM_JOAO_CHAT_ID)
    e guarda-a em dados/instagram.txt."""
    texto = mensagem_instagram(r, turno)
    open(P('dados', 'instagram.txt'), 'w', encoding='utf-8').write(texto + '\n')
    chat = os.environ.get('TELEGRAM_JOAO_CHAT_ID', '').strip()
    if not chat:
        print('Sem TELEGRAM_JOAO_CHAT_ID: versão para o Instagram só guardada em dados/instagram.txt')
        return
    try:
        telegram(token, 'sendPhoto', {'chat_id': chat, 'photo': foto(r),
                                      'caption': '📸 Foto para o canal do Instagram'})
    except Exception as e:
        print(f'Foto para o Instagram falhou ({e})')
    telegram(token, 'sendMessage', {'chat_id': chat, 'text': texto, 'disable_web_page_preview': 'true'})
    print('Versão para o Instagram enviada em privado.')


def foto(r):
    """O Telegram não aceita WebP por link: pede ao CDN da Shopify a foto em JPG."""
    url = r['img']
    if 'cdn.shopify.com' in url:
        url += ('&' if '?' in url else '?') + 'width=1000&format=jpg'
    return url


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
    agora = datetime.datetime.now(ZoneInfo('Europe/Lisbon'))
    hoje, turno = agora.date(), ('manha' if agora.hour < 16 else 'noite')
    minutos = agora.hour * 60 + agora.minute
    na_janela = (10 * 60 + 30 <= minutos < 16 * 60) or minutos >= 20 * 60 + 30
    if not seco and not na_janela and os.environ.get('PUBLICAR_FORCADO') != 'true':
        print(f'Fora das janelas de publicação (10h30–16h e depois das 20h30): {agora:%H:%M}.')
        return
    estado = ler_estado()
    if not seco and any(p['data'] == hoje.isoformat() and p.get('turno', 'manha') == turno
                        for p in estado['publicadas']):
        print(f'A oferta de hoje ({turno}) já foi publicada.')
        return

    catalogo = json.load(open(P('site', 'catalog.json'), encoding='utf-8'))
    r = escolher(catalogo.get('rackets', []), estado, hoje, turno)
    if not r:
        print('Nenhuma raquete cumpre os critérios hoje.')
        return
    if seco:
        print(mensagem(r, turno))
        print('\n--- Instagram ---\n' + mensagem_instagram(r, turno))
        return

    base = {'chat_id': CHAT_ID, 'message_thread_id': TOPICO, 'parse_mode': 'HTML'}
    try:
        resp = telegram(token, 'sendPhoto', {**base, 'photo': foto(r), 'caption': mensagem(r, turno)})
    except Exception as e:
        print(f'sendPhoto falhou ({e}); a enviar só texto')
        resp = telegram(token, 'sendMessage', {**base, 'text': mensagem(r, turno)})

    estado['publicadas'].append({'data': hoje.isoformat(), 'turno': turno, 'id': r['id'], 'nome': r['name'],
                                 'preco': r['price'], 'mensagem': resp['result'].get('message_id')})
    estado['publicadas'] = estado['publicadas'][-200:]
    gravar_estado(estado)
    print(f"Publicada: {r['name']} a {euros(r['price'])}")
    try:
        enviar_instagram(token, r, turno)
    except Exception as e:
        print(f'Versão para o Instagram falhou ({e})')


if __name__ == '__main__':
    main()
