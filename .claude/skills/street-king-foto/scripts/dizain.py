#!/usr/bin/env python3
"""Вырезанная вещь (PNG с прозрачностью) -> дизайнерский пост и сторис.
dizain.py вещь.png --name .. --size .. --price .. [--art --rub --som] [--style light|dark] [--rot -8] [--out папка]"""
import argparse, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from foto import font, lines, runs, width
ST = {'light': dict(a=(244, 241, 236), b=(205, 199, 191), big=(122, 26, 44), txt=(28, 24, 24), sub=(122, 26, 44)),
      'dark': dict(a=(112, 84, 46), b=(10, 9, 8), big=(214, 172, 96), txt=(255, 255, 255), sub=(222, 184, 112))}
def spaced(d, xy, t, f, fill, gap):
    x, y = xy
    for c in t: d.text((x, y), c, font=f, fill=fill, anchor='ls'); x += f.getlength(c)+gap
    return x-gap
def make(cut, a, W, H, top, bottom, side):
    c = ST[a.style]; L = lines(a); m = 72
    yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((xx-W/2)/(W*.78), (yy-H*.42)/(H*.56)).clip(0, 1)[..., None]
    r = r*r*(3-2*r); g = np.array(c['a'])*(1-r)+np.array(c['b'])*r
    g += np.random.default_rng(1).normal(0, 1.6, (H, W, 1)); im = Image.fromarray(g.clip(0, 255).astype('uint8'))
    d = ImageDraw.Draw(im); base = H-bottom; step = 64; first = base-step*(len(L)-2)-82
    # крупное слово за вещью
    s = 100; f = font(True, s); bb = f.getbbox(a.word); s = int(s*(W-2*m+30)/(bb[2]-bb[0])); f = font(True, s)
    bb = f.getbbox(a.word); d.text((W/2-(bb[0]+bb[2])/2, top-bb[1]), a.word, font=f, fill=c['big'])
    # вещь
    t0 = top+(bb[3]-bb[1])*.42; room = first-75-t0
    k = min((W-2*side)/cut.width, room/cut.height)
    g = cut.resize((round(cut.width*k), round(cut.height*k)), Image.LANCZOS)
    x, y = (W-g.width)//2, round(t0+(room-g.height)/2)
    al = Image.new('L', (W, H)); al.paste(g.getchannel('A'), (x, y))
    for blur, dx, dy, o in ((45, 18, 42, .42), (10, 5, 9, .30)):
        sh = ImageChops.offset(al.filter(ImageFilter.GaussianBlur(blur)), dx, dy).point(lambda v: int(v*o)); im.paste((8, 5, 5), mask=sh)
    if a.style == 'dark':  # тонкий контровой свет, чтобы чёрное не терялось
        im.paste((205, 165, 95), mask=al.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v*.55)))
    im.paste(g, (x, y), g)
    d = ImageDraw.Draw(im)
    for i, (t, b) in enumerate(L):
        y = first if i == 0 else base-step*(len(L)-1-i); sz = 66 if b else 54; f = font(b, sz); x = m
        for p, q in runs(t, f, sz): d.text((x, y), p, font=q, fill=c['txt'], anchor='ls'); x += q.getlength(p)
    f = font(True, 26); w = sum(f.getlength(ch)+6 for ch in 'STREET.KING')-6
    spaced(d, (W-m-w, base), 'STREET.KING', f, c['sub'], 6)
    return im
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('cut')
    for n in 'name price'.split(): ap.add_argument('--'+n, required=True)
    for n in 'art size rub som'.split(): ap.add_argument('--'+n)
    ap.add_argument('--style', choices=list(ST), default='light'); ap.add_argument('--word', default='KING')
    ap.add_argument('--rot', type=float, default=0); ap.add_argument('--out', default='.')
    a = ap.parse_args(); cut = Image.open(a.cut).convert('RGBA')
    p = np.asarray(cut).astype(float); al = p[..., 3:]/255   # поворот без тёмной каймы
    bands = [Image.fromarray((p[..., i]*al[..., 0]).astype('float32')).rotate(a.rot, Image.BICUBIC, expand=True) for i in range(3)]
    A = cut.getchannel('A').rotate(a.rot, Image.BICUBIC, expand=True); q = np.maximum(np.asarray(A)/255., 1/255)
    cut = Image.fromarray(np.dstack([np.asarray(b)/q for b in bands]+[np.asarray(A)]).clip(0, 255).astype('uint8'), 'RGBA')
    cut = cut.crop(A.point(lambda v: 255*(v > 40)).getbbox())
    os.makedirs(a.out, exist_ok=True); n = os.path.splitext(os.path.basename(a.cut))[0].replace('-cut', '')
    for tag, H, top, bot, side in (('post', 1350, 70, 75, 60), ('story', 1920, 250, 350, 45)):
        f = f'{a.out}/{n}_{a.style}_{tag}.jpg'; make(cut, a, 1080, H, top, bot, side).save(f, quality=95, subsampling=0); print(f)
