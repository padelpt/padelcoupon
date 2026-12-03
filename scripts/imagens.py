"""Descarrega a foto principal de cada produto, converte para WebP (320 px) e grava em site/img/<id>.webp.
Só descarrega as fotos novas; apaga as de produtos que já não existem. Marca 'imgLocal' no catálogo.
Uso: python scripts/imagens.py   (depois de normalizar.py e outros.py)
"""
import json, os, io, sys
from concurrent.futures import ThreadPoolExecutor
import requests
from PIL import Image

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(BASE, *a)
W = 320


def fetch(item):
    pid, url = item
    out = P('site', 'img', f'{pid}.webp')
    if os.path.exists(out): return pid, True
    if not url: return pid, False
    try:
        r = requests.get(url + ('&' if '?' in url else '?') + f'width={W}', timeout=30, headers={'Accept': 'image/webp,image/png,image/*'})
        im = Image.open(io.BytesIO(r.content)).convert('RGBA')
        bg = Image.new('RGB', im.size, 'white'); bg.paste(im, mask=im.split()[3])
        bg.thumbnail((W, W)); bg.save(out, 'WEBP', quality=74, method=6)
        return pid, True
    except Exception as ex:
        print('foto falhou', pid, ex, file=sys.stderr); return pid, False


def main():
    os.makedirs(P('site', 'img'), exist_ok=True)
    cat = json.load(open(P('site', 'catalog.json'), encoding='utf-8'))
    items = [(x['id'], x.get('img')) for x in cat['rackets'] + cat.get('products', [])]
    with ThreadPoolExecutor(8) as ex:
        ok = dict(ex.map(fetch, items))
    keep = {f'{i}.webp' for i, _ in items}
    ap = P('dados', 'arquivo.json')
    if os.path.exists(ap): keep |= {f'{i}.webp' for i in json.load(open(ap, encoding='utf-8'))}
    for f in os.listdir(P('site', 'img')):
        if f not in keep: os.remove(P('site', 'img', f))
    for x in cat['rackets'] + cat.get('products', []):
        x['imgLocal'] = f"/img/{x['id']}.webp" if ok.get(x['id']) else None
    cat['meta']['localImages'] = True
    payload = json.dumps(cat, ensure_ascii=False, separators=(',', ':'))
    open(P('site', 'catalog.json'), 'w', encoding='utf-8').write(payload)
    open(P('site', 'catalog.js'), 'w', encoding='utf-8').write('window.CATALOG=' + payload + ';')
    print('fotos', sum(ok.values()), 'de', len(items))


if __name__ == '__main__':
    main()
