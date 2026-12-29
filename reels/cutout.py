"""Recorta uma raquete do fundo branco da foto da loja (PNG transparente, ~1150 px de altura)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
from scipy.spatial import ConvexHull


def cut(src, dst):
    im = Image.open(src).convert('RGB').resize((320, 320), Image.LANCZOS); a = np.asarray(im).astype(int)
    lab, _ = nd.label(a.min(2) > 243)
    ed = set(lab[0]) | set(lab[-1]) | set(lab[:, 0]) | set(lab[:, -1]); ed.discard(0)
    fg = nd.binary_opening(~np.isin(lab, list(ed)))
    l, c = nd.label(fg); fg = l == (np.argmax(nd.sum(fg, l, range(1, c + 1))) + 1)
    y0 = np.where(fg.any(1))[0][0]; hw = max(fg[y].sum() for y in range(y0, min(320, y0 + 170)))
    top = min(285, y0 + int(hw * 1.28)); band = [np.where(fg[y])[0][[0, -1]] for y in range(top, min(320, top + 30)) if fg[y].any()]
    if not band: raise ValueError('sem cabo')
    lo, hi = np.median([b[0] for b in band]), np.median([b[1] for b in band]); m, h = (lo + hi) / 2, (hi - lo) / 2 + 3
    for y in range(top + 12, 320):  # tira a fita do pulso
        k = np.zeros(320, bool); k[max(0, int(m - h)):int(m + h) + 1] = 1; fg[y] &= k
    p = np.argwhere(fg[:y0 + hw])[:, ::-1]; t = Image.new('L', (320, 320))
    ImageDraw.Draw(t).polygon([tuple(map(int, v)) for v in p[ConvexHull(p).vertices]], fill=255); fg |= np.asarray(t) > 0
    b = Image.fromarray((fg * 255).astype('uint8')).getbbox()
    W, H = b[2] - b[0], b[3] - b[1]
    if not (.45 < W / H < .75 and H > 200): raise ValueError(f'recorte estranho {W}x{H}')
    S = 4; big = im.crop(b).resize((W * S, H * S), Image.LANCZOS)
    al = np.asarray(Image.fromarray((fg * 255).astype('uint8')).crop(b).resize((W * S, H * S), Image.BICUBIC)) > 128
    al = nd.gaussian_filter(nd.binary_erosion(al, iterations=6).astype(float), 5) > .5
    big.putalpha(Image.fromarray((al * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(2))); big.save(dst)
    return W, H
