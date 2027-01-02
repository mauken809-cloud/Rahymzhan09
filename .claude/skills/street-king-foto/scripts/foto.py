#!/usr/bin/env python3
"""Фото товара -> готовые картинки STREET.KING: пост 4:5 и сторис 9:16.
foto.py фото.jpg --name КУРТКА --price 61990 [--art 6609] [--size M-2XL]
        [--rub 12200] [--som 12200] [--fx .5 --fy .5] [--pos left|right] [--out папка]"""
import argparse, os
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
FALLBACK = ['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
            '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf']
def font(bold, s): return ImageFont.truetype(f"{A}/Lato-{'Bold' if bold else 'Regular'}.ttf", s)
def rub_font(s):
    for p in FALLBACK:
        if os.path.exists(p): return ImageFont.truetype(p, int(s*.92))
    raise SystemExit('Нет шрифта со знаком рубля')
def runs(t, f, s):  # в Lato нет знака рубля
    out = []
    for part in t.replace('₽', '\0₽\0').split('\0'):
        if part: out.append((part, rub_font(s) if part == '₽' else f))
    return out
def width(t, f, s): return sum(g.getlength(p) for p, g in runs(t, f, s))
def num(v):
    v = str(v).replace(' ', '').replace('.', '')
    return f'{int(v):,}'.replace(',', '.') if v.isdigit() else str(v)
def lines(a):
    L = [(a.name.upper(), True)]
    if a.art: L.append((f'ART|{a.art}', False))
    if a.size: L.append((a.size, False))
    p = [num(v)+u for v, u in ((a.price, '₸'), (a.rub, '₽'), (a.som, 'сом')) if v]
    if p: L.append((' | '.join(p), False))
    return L
def extend(im, W, H, up=.3):
    """Фото целиком, сверху и снизу размытое продолжение его же краёв."""
    im = im.resize((W, round(W*im.height/im.width)), Image.LANCZOS); h = im.height
    y = round((H-h)*up); e = 24
    bg = Image.new('RGB', (W, H)); bg.paste(im, (0, y)); bg.paste(im.crop((0, 0, W, e)).resize((W, y+e)), (0, 0)); low = im.crop((0, h-3, W, h)).resize((2, 1), Image.BOX); bg.paste(low.resize((W, H-y-h+e), Image.BICUBIC), (0, y+h-e))
    bg = bg.filter(ImageFilter.GaussianBlur(W*.035)); f = round(W*.07); m = Image.new('L', (1, H), 0)
    for i in range(h): m.putpixel((0, y+i), int(255*min(1, i/f, (h-1-i)/f)))
    return Image.composite(im_on(im, W, H, y), bg, m.resize((W, H)))
def im_on(im, W, H, y):
    c = Image.new('RGB', (W, H)); c.paste(im, (0, y)); return c
def erase(im, box):
    """Убрать старую плашку: тянем фон сверху и снизу вдоль его линий (полосы, стена)."""
    import numpy as np
    x0, y0, x1, y1 = box; A = np.asarray(im).astype(float); xs = np.arange(x0, x1); n = A.shape[1]
    t, b = A[y0-4:y0].mean(0), A[y1:y1+4].mean(0)
    row = lambda r, x: np.stack([np.interp(x, np.arange(n), r[:, c]) for c in range(3)], 1)
    mid = (xs-xs.mean())/(len(xs)/2); best = None
    for a in np.arange(-60, 61, 1.):          # сдвиг и наклон линий
        for s in np.arange(-15, 16, 1.5):
            d = a+s*mid; e = np.abs(row(t, xs-d/2)-row(b, xs+d/2)).mean()+.03*abs(a)
            if best is None or e < best[0]: best = (e, a, s)
    _, a, s = best; out = A.copy(); hh = y1-y0
    for y in range(y0, y1):
        u = (y-y0+.5)/hh; d = a+s*mid
        out[y, x0:x1] = row(t, xs-d*u)*(1-u)+row(b, xs+d*(1-u))*u
    print('erase: сдвиг', best); return Image.fromarray(out.clip(0, 255).astype('uint8'))
def make(im, a, W, H, bottom):
    if W/H < .8*im.width/im.height: im = extend(im, W, H)   # обрезка срезала бы вещь
    else: im = ImageOps.fit(im, (W, H), Image.LANCZOS, centering=(a.fx, a.fy))
    k = W/921; m = a.margin or round(67*k); L = lines(a)
    sz = lambda b: round((58 if b else 48)*k)
    shrink = min(1, *((W-2*m)/width(t, font(b, sz(b)), sz(b)) for t, b in L))
    step = 56*k*shrink; first = 71*k*shrink
    base = H-bottom; ys = [base-step*(len(L)-1-i) for i in range(len(L))]
    if len(L) > 1: ys[0] = ys[1]-first
    shade = Image.new('L', (1, H)); top = ys[0]-260*k   # мягкое затемнение под текстом
    for y in range(H): shade.putpixel((0, y), int(255*a.shade*min(1, max(0, (y-top)/(base-top)))))
    im = Image.composite(Image.new('RGB', (W, H)), im, shade.resize((W, H)))
    txt = Image.new('L', (W, H)); d = ImageDraw.Draw(txt)
    for (t, b), y in zip(L, ys):
        s = round(sz(b)*shrink); f = font(b, s)
        x = m if a.pos == 'left' else W-m-width(t, f, s)
        for p, g in runs(t, f, s):
            d.text((x, y), p, font=g, fill=255, anchor='ls'); x += g.getlength(p)
    glow = txt.filter(ImageFilter.GaussianBlur(7*k)).point(lambda v: int(v*.45))
    im.paste((0, 0, 0), mask=glow); im.paste((255, 255, 255), mask=txt)
    return im
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('photo')
    for n in 'name price'.split(): ap.add_argument('--'+n, required=True)
    for n in 'art size rub som'.split(): ap.add_argument('--'+n)
    ap.add_argument('--fx', type=float, default=.5); ap.add_argument('--fy', type=float, default=.5)
    ap.add_argument('--shade', type=float, default=.45)
    ap.add_argument('--pos', choices=['left', 'right'], default='left'); ap.add_argument('--out', default='.')
    ap.add_argument('--erase', help='x0,y0,x1,y1 старой плашки на фото')
    ap.add_argument('--bottom', type=int, default=110, help='отступ текста снизу в посте')
    ap.add_argument('--margin', type=int, help='отступ текста от края')
    ap.add_argument('--height', type=int, default=1350, help='высота поста; 1080 — квадрат без обрезки')
    ap.add_argument('--story-bottom', type=int, default=350)
    a = ap.parse_args()
    im = ImageOps.exif_transpose(Image.open(a.photo)).convert('RGB')
    if a.erase: im = erase(im, [int(v) for v in a.erase.split(',')])
    if min(im.size) < 1000: print('Внимание: фото маленькое', im.size)
    os.makedirs(a.out, exist_ok=True); n = os.path.splitext(os.path.basename(a.photo))[0]
    for tag, H, bot in (('post', a.height, a.bottom), ('story', 1920, a.story_bottom)):
        p = f'{a.out}/{n}_{tag}.jpg'; make(im, a, 1080, H, bot).save(p, quality=95, subsampling=0); print(p)
