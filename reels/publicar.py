"""Publica os 3 reels do dia: 8h quiz da raquete, 14h e 20h corridas (hora de Lisboa).

O GitHub atrasa as tarefas agendadas, por isso começa antes da hora: gera o reel com os preços do momento,
espera pela hora certa e publica no Instagram @padelcoupon. Não usa o Telegram.
  IG_TOKEN              segredo com a chave do Instagram; sem ele nada é publicado
  REELS_PAUSA=1         variável do repositório para parar tudo
Uso: python reels/publicar.py [--verificar] [--jogo quiz|corrida14|corrida20] [--seco]
"""
import argparse, datetime, json, os, subprocess, sys, time
from zoneinfo import ZoneInfo
import requests
HERE = os.path.dirname(os.path.abspath(__file__)); EST = os.path.join(HERE, 'estado.json')
SLOTS = {'quiz': (8, 'quiz'), 'corrida14': (14, 'race'), 'corrida20': (20, 'race')}
API = 'https://graph.instagram.com/v26.0'
env = lambda k: os.environ.get(k, '').strip()
agora = lambda: datetime.datetime.now(ZoneInfo('Europe/Lisbon'))


def estado(): return json.load(open(EST, encoding='utf-8')) if os.path.exists(EST) else {'publicados': [], 'usados': {}}


def jogo_da_hora(now, e):
    feitos = {(p['data'], p['jogo']) for p in e['publicados']}
    for g, (h, _) in SLOTS.items():
        t = now.replace(hour=h, minute=0, second=0, microsecond=0)
        if t - datetime.timedelta(minutes=55) <= now <= t + datetime.timedelta(hours=3) and (now.date().isoformat(), g) not in feitos: return g, t
    return None, None


def aviso(texto):
    """Mostra o aviso no GitHub (resumo da execução e, se for preciso agir, uma Issue)."""
    print(texto)
    if env('GITHUB_STEP_SUMMARY'): open(env('GITHUB_STEP_SUMMARY'), 'a', encoding='utf-8').write(texto + '\n\n')


def problema(texto):
    aviso(texto); os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    open(os.path.join(HERE, 'out', 'avisos.md'), 'a', encoding='utf-8').write(texto + '\n\n')


class IGErro(Exception): pass


def ig(metodo, url, **kw):
    try: r = requests.request(metodo, url, timeout=180, headers={'Authorization': 'Bearer ' + env('IG_TOKEN'), **kw.pop('headers', {})}, **kw)
    except requests.RequestException as ex: raise IGErro(type(ex).__name__)
    try: j = r.json()
    except ValueError: j = {}
    if r.status_code >= 400 or 'error' in j: raise IGErro(f"{r.status_code} {(j.get('error') or {}).get('message') if isinstance(j.get('error'), dict) else j}")
    return j


def ja_saiu(caption, now):
    """Evita publicar duas vezes se uma execução anterior caiu a meio."""
    for m in ig('GET', f'{API}/me/media', params={'fields': 'id,caption,timestamp', 'limit': 10}).get('data', []):
        t = datetime.datetime.strptime(m['timestamp'], '%Y-%m-%dT%H:%M:%S%z')
        if (m.get('caption') or '').split('\n')[0].strip() == caption.split('\n')[0].strip() and now - t < datetime.timedelta(hours=5): return m['id']


def instagram(mp4, caption, capa_ms):
    uid = ig('GET', f'{API}/me', params={'fields': 'user_id,username'}); uid = uid['user_id']
    c = ig('POST', f'{API}/{uid}/media', data={'media_type': 'REELS', 'upload_type': 'resumable', 'caption': caption, 'share_to_feed': 'true', 'thumb_offset': str(capa_ms)})
    up = c.get('uri') or f"https://rupload.facebook.com/ig-api-upload/v26.0/{c['id']}"
    with open(mp4, 'rb') as f: ig('POST', up, data=f, headers={'Authorization': 'OAuth ' + env('IG_TOKEN'), 'offset': '0', 'file_size': str(os.path.getsize(mp4))})
    for _ in range(60):
        s = ig('GET', f"{API}/{c['id']}", params={'fields': 'status_code,status'})
        if s['status_code'] == 'FINISHED': return uid, c['id']
        if s['status_code'] in ('ERROR', 'EXPIRED'): raise IGErro(str(s.get('status')))
        time.sleep(10)
    raise IGErro('o Instagram demorou demasiado a processar o vídeo')


def renovar():
    """A chave dura 60 dias; renova-a todas as segundas."""
    try: j = ig('GET', 'https://graph.instagram.com/refresh_access_token', params={'grant_type': 'ig_refresh_token', 'access_token': env('IG_TOKEN')})
    except IGErro as ex: problema(f'⚠️ Não consegui renovar a chave do Instagram ({ex}). Gera uma nova na Meta e atualiza o segredo IG_TOKEN.'); return
    if j.get('access_token') != env('IG_TOKEN'): problema('⚠️ A Meta mudou a chave do Instagram. Gera uma nova e atualiza o segredo IG_TOKEN nas próximas semanas.')


def testar():
    """Confirma a chave do Instagram e o Telegram sem publicar nada."""
    if not env('IG_TOKEN'): msg = '❌ Falta o segredo IG_TOKEN no GitHub.'
    else:
        try:
            me = ig('GET', f'{API}/me', params={'fields': 'user_id,username,account_type'})
            lim = ig('GET', f"{API}/{me['user_id']}/content_publishing_limit", params={'fields': 'quota_usage'})  # só responde se houver permissão para publicar
            msg = f"✅ Instagram ligado: @{me['username']}. Permissão para publicar confirmada. Os reels saem sozinhos às 8h, 14h e 20h."
        except IGErro as ex: msg = f'❌ A chave do Instagram não funcionou: {ex}'
    aviso(msg)
    if msg.startswith('❌'): raise SystemExit(1)


def main():
    a = argparse.ArgumentParser(); a.add_argument('--verificar', action='store_true'); a.add_argument('--jogo', choices=list(SLOTS)); a.add_argument('--seco', action='store_true'); a.add_argument('--testar', action='store_true'); o = a.parse_args()
    if o.testar: testar(); return
    e, now = estado(), agora(); g, hora = (o.jogo, now) if o.jogo else jogo_da_hora(now, e)
    if env('REELS_PAUSA') == '1' and not o.seco: g = None
    if not o.jogo and not o.seco and env('TEM_CHAVE') == 'nao': print('Falta o segredo IG_TOKEN: nada a publicar.'); g = None
    if o.verificar:
        print('jogo:', g)
        if env('GITHUB_OUTPUT'): open(env('GITHUB_OUTPUT'), 'a').write(f"jogo={g or ''}\n")
        return
    if not g: print('Nada para publicar agora.'); return
    dia = now.date().isoformat(); subprocess.run([sys.executable, os.path.join(HERE, 'build.py'), SLOTS[g][1], '--hora', str(SLOTS[g][0]), '--date', dia], check=True)
    base = os.path.join(HERE, 'out', f'{dia}-{SLOTS[g][0]:02d}-{SLOTS[g][1]}'); d = json.load(open(base + '.json', encoding='utf-8')); cap = d['caption']
    if o.seco: print(cap); return
    auto = bool(env('IG_TOKEN'))
    if not auto: aviso('ℹ️ Reel gerado como teste, sem publicar: falta o segredo IG_TOKEN. O vídeo está em Artifacts, nesta página.'); return
    mid = None
    if auto:
        if now.weekday() == 0 and g == 'quiz': renovar()
        try:
            mid = ja_saiu(cap, now)
            if not mid:
                uid, cid = instagram(base + '.mp4', cap, d['capa_ms'])
                time.sleep(max(0, (hora - agora()).total_seconds()))
                try: mid = ig('POST', f'{API}/{uid}/media_publish', data={'creation_id': cid})['id']
                except IGErro:
                    time.sleep(30); mid = ja_saiu(cap, now)
                    if not mid: raise
        except IGErro as ex:
            problema(f'❌ O reel das {SLOTS[g][0]}h não saiu no Instagram: {ex}'); raise SystemExit(f'Instagram: {ex}')
        aviso(f'✅ Reel das {SLOTS[g][0]}h publicado no Instagram')
    e['publicados'] = (e['publicados'] + [dict(data=dia, jogo=g, tema=d['theme'], ids=[r['id'] for r in d['rackets']], vencedora=d['win'], instagram=mid)])[-200:]
    for r in d['rackets']: e['usados'][str(r['id'])] = now.date().toordinal()
    json.dump(e, open(EST, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__': main()
