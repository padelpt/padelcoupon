"""Google Analytics (GA4) em todas as páginas geradas, só depois de o visitante aceitar.

- Aviso de cookies discreto (Aceitar / Recusar), na língua da página quando a conhecemos.
- Sem consentimento o gtag.js nem sequer é carregado (nada é enviado ao Google).
- Evento "buy_click" em cada link para a padelproshop.com, com o nome do produto e o tipo de página.
- Página /privacy/ curta a explicar o que é medido.
Chamado no fim de paginas.py: inject() percorre site/**/*.html.
"""
import os, html

GA_ID = 'G-FJBC5KEB0F'
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARK = '<!--pc-analytics-->'

TXT = {
    'en': ('We use cookies for anonymous visit statistics (Google Analytics). No ads, no tracking across sites.', 'Accept', 'Decline', 'More info'),
    'pt': ('Usamos cookies para estatísticas anónimas de visitas (Google Analytics). Sem anúncios.', 'Aceitar', 'Recusar', 'Saber mais'),
    'es': ('Usamos cookies para estadísticas anónimas de visitas (Google Analytics). Sin anuncios.', 'Aceptar', 'Rechazar', 'Más info'),
    'fr': ('Nous utilisons des cookies pour des statistiques de visite anonymes (Google Analytics). Sans publicité.', 'Accepter', 'Refuser', 'En savoir plus'),
    'de': ('Wir verwenden Cookies für anonyme Besuchsstatistiken (Google Analytics). Keine Werbung.', 'Akzeptieren', 'Ablehnen', 'Mehr Infos'),
    'it': ('Usiamo cookie per statistiche anonime sulle visite (Google Analytics). Nessuna pubblicità.', 'Accetta', 'Rifiuta', 'Più info'),
    'nl': ('We gebruiken cookies voor anonieme bezoekstatistieken (Google Analytics). Geen advertenties.', 'Accepteren', 'Weigeren', 'Meer info'),
    'pl': ('Używamy plików cookie do anonimowych statystyk odwiedzin (Google Analytics). Bez reklam.', 'Akceptuję', 'Odrzucam', 'Więcej'),
}

CSS = ('#pcc{position:fixed;left:16px;right:16px;bottom:16px;z-index:9999;max-width:560px;margin:0 auto;background:#0f1b2d;color:#fff;'
       'border-radius:14px;padding:14px 16px;display:flex;gap:12px;align-items:center;flex-wrap:wrap;box-shadow:0 10px 30px rgba(0,0,0,.25);'
       'font:14px/1.45 system-ui,-apple-system,Segoe UI,sans-serif}#pcc p{margin:0;flex:1 1 260px}#pcc a{color:#d4f24a}'
       '#pcc button{border:0;border-radius:10px;padding:10px 16px;font:600 14px system-ui,sans-serif;cursor:pointer;min-height:42px}'
       '#pcc .y{background:#d4f24a;color:#0f1b2d}#pcc .n{background:transparent;color:#fff;border:1px solid #4a5a72}'
       '#pcc[hidden]{display:none}[dir=rtl] #pcc{direction:rtl}')


def snippet(lang):
    t = TXT.get(lang, TXT['en'])
    return f'''{MARK}
<style>{CSS}</style>
<div id="pcc" role="dialog" aria-label="Cookies" hidden><p>{html.escape(t[0])} <a href="/privacy/">{html.escape(t[3])}</a></p><button type="button" class="n" data-c="no">{html.escape(t[2])}</button><button type="button" class="y" data-c="yes">{html.escape(t[1])}</button></div>
<script>(function(){{var ID='{GA_ID}',K='pc_consent',b=document.getElementById('pcc'),on=false;
function load(){{if(on)return;on=true;window.dataLayer=window.dataLayer||[];window.gtag=function(){{dataLayer.push(arguments)}};gtag('js',new Date());gtag('config',ID,{{anonymize_ip:true}});var s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id='+ID;document.head.appendChild(s)}}
var c=null;try{{c=localStorage.getItem(K)}}catch(e){{}}
if(c==='yes')load();else if(c!=='no')b.hidden=false;
b.addEventListener('click',function(e){{var v=e.target.getAttribute('data-c');if(!v)return;try{{localStorage.setItem(K,v)}}catch(x){{}}b.hidden=true;if(v==='yes')load()}});
document.addEventListener('click',function(e){{var a=e.target.closest&&e.target.closest('a[href*="padelproshop.com"]');if(!a||!on)return;
var card=a.closest('article,.card,.dtop,.hero,dialog,.pk');var h=card&&card.querySelector('h1,h2,h3,b');var name=(h&&h.textContent||document.title).trim().slice(0,100);
gtag('event','buy_click',{{item_name:name,page_type:location.pathname.split('/')[1]||'home',link_url:a.href,transport_type:'beacon'}})}},true);
window.pcCookies=function(){{b.hidden=false}};}})();</script>
'''


PRIVACY = '''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Privacy & cookies | padelcoupon</title><meta name="robots" content="noindex,follow"><link rel="canonical" href="https://padelcoupon.com/privacy/">
<style>body{margin:0;font:16px/1.6 system-ui,-apple-system,Segoe UI,sans-serif;color:#0f1b2d;background:#f4f6f9}main{max-width:720px;margin:0 auto;padding:40px 20px}a{color:#2f5d8a}h1{font-size:30px}h2{font-size:19px;margin-top:28px}button{border:1px solid #0f1b2d;background:#fff;border-radius:10px;padding:10px 16px;font:600 14px system-ui;cursor:pointer}</style>
</head><body><main>
<p><a href="/">← padelcoupon</a></p>
<h1>Privacy &amp; cookies</h1>
<p>padelcoupon is an independent comparison site. We don't sell anything, we have no user accounts and we don't ask for your name or email.</p>
<h2>Statistics (Google Analytics)</h2>
<p>Only if you press <b>Accept</b> in the cookie notice, we use Google Analytics 4 to count visits: which pages are viewed, from which country and device, and which products people click through to the shop. IP addresses are anonymised and the data is not used for advertising. If you decline, Google Analytics is not loaded at all.</p>
<p><button type="button" onclick="try{localStorage.removeItem('pc_consent')}catch(e){};window.pcCookies&&pcCookies()">Change my cookie choice</button></p>
<h2>Links to PadelPROShop</h2>
<p>When you press a button that takes you to the shop, you go to padelproshop.com with our partner code applied. From then on, PadelPROShop's own privacy policy applies.</p>
<h2>Your choice is stored on your device</h2>
<p>We remember your Accept/Decline choice in your browser's local storage so we don't ask again. You can change it at any time with the button above.</p>
</main></body></html>
'''


def inject():
    site = os.path.join(BASE, 'site')
    os.makedirs(os.path.join(site, 'privacy'), exist_ok=True)
    open(os.path.join(site, 'privacy', 'index.html'), 'w', encoding='utf-8').write(PRIVACY)
    n = 0
    for root, _, files in os.walk(site):
        for f in files:
            if not f.endswith('.html'): continue
            p = os.path.join(root, f)
            s = open(p, encoding='utf-8').read()
            if MARK in s or '</body>' not in s: continue
            i = s.find('lang="'); lang = s[i + 6:i + 8] if i >= 0 else 'en'
            s = s.replace('</body>', snippet(lang) + '</body>', 1)
            open(p, 'w', encoding='utf-8').write(s)
            n += 1
    print('analytics: páginas com GA4 e aviso de cookies', n)


if __name__ == '__main__':
    inject()
