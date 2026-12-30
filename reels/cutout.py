"""Recorta uma raquete da foto da loja (PNG transparente, sem fita do pulso e com os furos SEMPRE abertos).

Usa a foto original da loja, que é grande e já traz transparência. Se ela falhar, a raquete é
recusada (nunca se usa a miniatura do site, que fica mal recortada). As originais ficam em reels/hi (não vai para o repositório)."""
import io, os, time, urllib.request
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd


HI = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hi')


def original(src, url):
    f = os.path.join(HI, os.path.splitext(os.path.basename(src))[0] + '.png')
    if not os.path.exists(f):
        if not url: return None
        try:
            for v in range(3):
                try: b = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read(); break
                except Exception:
                    if v == 2: raise
                    time.sleep(3)
            im = Image.open(io.BytesIO(b)).convert('RGBA'); im.thumbnail((1400, 1400), Image.LANCZOS); os.makedirs(HI, exist_ok=True); im.save(f)
        except Exception as e: print('foto original indisponível:', os.path.basename(src), e); return None
    return Image.open(f).convert('RGBA')


def furos(rgb, fg, a):
    """Furos que a foto deixou tapados: manchas claras, redondas e do tamanho dos outros furos."""
    y = np.where(fg.any(1))[0]; H = y[-1] - y[0]; out = np.zeros_like(fg)
    l, n = nd.label(nd.binary_fill_holes(fg) & (a < 100)); t = nd.sum(l > 0, l, range(1, n + 1)) if n else np.array([]); t = [v for v in t if (H * .012) ** 2 < v < (H * .05) ** 2]; med = np.median(t) if len(t) > 20 else None
    lab, _ = nd.label((rgb.min(2) > (190 if med else 240)) & fg)
    for k, o in enumerate(nd.find_objects(lab), 1):
        h, w = o[0].stop - o[0].start, o[1].stop - o[1].start
        if not (H * .012 < h < H * .05 and .7 < h / w < 1.4 and o[0].stop < y[0] + H * .62): continue
        q = (lab[o] == k).sum()
        if .66 < q / (h * w) < .88 and (not med or .7 * med < q < 1.6 * med): out[o] |= lab[o] == k
    return out


def fino(im):
    """Recorte a partir da original com transparência. Devolve None se a foto não servir."""
    a = np.asarray(im.getchannel('A')).astype(float); m = a > 128
    if m[:6].any() or m[:, :3].all() or m.mean() > .6: return None
    l, c = nd.label(m); m = l == (np.argmax(nd.sum(m, l, range(1, c + 1))) + 1)
    y0, H = np.where(m.any(1))[0][0], m.shape[0]; w = m.sum(1); cheia = nd.binary_fill_holes(m)
    hw = max(np.ptp(np.where(cheia[y])[0]) for y in range(y0, min(H, y0 + int((H - y0) * .5))) if cheia[y].any()); top = y0 + int(hw * 1.36)
    ys = [y for y in range(y0 + int(hw * .3), y0 + int(hw * .8))]; eixo = np.median([np.where(cheia[y])[0][[0, -1]].mean() for y in ys])
    def corrida(y, cx):  # troço da linha que contém o cabo
        x = np.where(m[y])[0]
        if not len(x): return None
        r = [q for q in np.split(x, np.where(np.diff(x) > 1)[0] + 1)]; q = min(r, key=lambda q: 0 if q[0] <= cx <= q[-1] else min(abs(q[0] - cx), abs(q[-1] - cx)))
        return (q[0], q[-1]) if q[0] - hw * .08 <= cx <= q[-1] + hw * .08 else None
    b = [corrida(y, eixo) for y in range(top, min(H, top + int(hw * .22)))]; b = [q for q in b if q]
    if len(b) < 8: return None
    lo, hi = np.median([q[0] for q in b]), np.median([q[1] for q in b]); h = (hi - lo) / 2; cx = (lo + hi) / 2; k = np.ones_like(m); fim = top; E, D = lo, hi
    for y in range(top, H):
        q = corrida(y, cx)
        k[y] = 0
        if not q: continue
        E, D = max(q[0], E - .7, cx - h * 1.45), min(q[1], D + .7, cx + h * 1.45)  # a fita sai de repente; o cabo só alarga aos poucos
        if D - E > h * 1.7: fim = y
        k[y, int(E):int(D) + 1] = 1
    k[fim + 1:] = 0; m &= k; l, c = nd.label(m); m = l == (np.argmax(nd.sum(m, l, range(1, c + 1))) + 1); kk = k.copy(); kk[:top] = 1; a = np.where(nd.binary_dilation(m, iterations=2) & kk, a, 0); a = np.clip((a - 110) * 255 / 130, 0, 255)
    rgb = np.asarray(im.convert('RGB')); a[nd.binary_dilation(furos(rgb, m, a), iterations=1)] = 0
    al = Image.fromarray(a.astype('uint8')); x = al.point(lambda v: 255 * (v > 60)).getbbox(); W, A = x[2] - x[0], x[3] - x[1]
    if not .4 < W / A < .63: return None  # sem cabo ou com fita agarrada
    s = 1400 / A; t = (round(W * s), 1400); cor = nd.distance_transform_edt(a < 250, return_distances=False, return_indices=True)  # limpa o halo branco das margens
    im = Image.fromarray(rgb[cor[0], cor[1]]).crop(x).resize(t, Image.LANCZOS)
    if s > 1.3: im = im.filter(ImageFilter.UnsharpMask(2, 60, 2))
    im.putalpha(al.crop(x).resize(t, Image.BICUBIC).filter(ImageFilter.GaussianBlur(1)).point(lambda v: max(0, min(255, int((v - 90) * 1.7)))))
    return im


def cut(src, dst, url=None):
    im = original(src, url); r = fino(im) if im else None
    if not r: raise ValueError('sem foto original que dê um recorte limpo')  # picks.py escolhe outra raquete
    r.save(dst); return r.size
