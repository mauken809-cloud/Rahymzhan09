#!/usr/bin/env python3
"""Название и цена на видео за секунды, звук и монтаж исходные.
video.py видео.mp4 --name "Спортивная двойка" --price 24900 [--size S-2XL --art --rub --som] --out готово.mp4"""
import argparse, subprocess, tempfile, os
from PIL import Image, ImageDraw, ImageFilter
from foto import font, lines, runs, width
from dizain import spaced
W, H = 1080, 1920
ap = argparse.ArgumentParser(); ap.add_argument('video')
for n in 'name price out'.split(): ap.add_argument('--'+n, required=True)
for n in 'art size rub som'.split(): ap.add_argument('--'+n)
ap.add_argument('--bottom', type=int, default=355); ap.add_argument('--shade', type=float, default=.5)
a = ap.parse_args(); L = lines(a); base = H-a.bottom
sz = lambda b: 70 if b else 62
k = min(1, *((W-182)/width(t, font(b, sz(b)), sz(b)) for t, b in L)); step = 76*k
ys = [base-step*(len(L)-1-i)-(8 if i == 0 else 0) for i in range(len(L))]
T = Image.new('L', (W, H)); d = ImageDraw.Draw(T); end = 0
for (t, b), y in zip(L, ys):
    s = round(sz(b)*k); x = 72
    for p, g in runs(t, font(b, s), s): d.text((x, y), p, font=g, fill=255, anchor='ls'); x += g.getlength(p)
    end = x
f = font(True, 26); w = sum(f.getlength(c)+6 for c in 'STREET.KING')-6
if end+40 < W-110-w: spaced(d, (W-110-w, base), 'STREET.KING', f, 255, 6)
o = Image.new('L', (1, H)); top = ys[0]-330
for y in range(H): o.putpixel((0, y), int(255*a.shade*min(1, max(0, (y-top)/300))))
img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); img.putalpha(o.resize((W, H)))
g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g.putalpha(T.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v*.5)))
img = Image.alpha_composite(img, g); g = Image.new('RGBA', (W, H), (255,)*3+(0,)); g.putalpha(T); img = Image.alpha_composite(img, g)
png = tempfile.mktemp('.png'); img.save(png)
# почти 9:16 — заполняем кадр, иначе целиком на размытом фоне
q = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:stream_side_data=rotation', '-of', 'default=nw=1', a.video], capture_output=True, text=True).stdout
v = dict(r.split('=') for r in q.split() if '=' in r); r = int(v['width'])/int(v['height'])
if int(float(v.get('rotation', 0))) % 180: r = 1/r
fit = 'scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1[v]'
vf = f'[0:v]{fit}' if .5 < r < .63 else f'[0:v]split[p][q];[p]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,gblur=12,scale=1080:1920,setsar=1[b];[q]scale=1080:1920:force_original_aspect_ratio=decrease:flags=lanczos[c];[b][c]overlay=(W-w)/2:(H-h)/2[v]'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.video, '-loop', '1', '-i', png, '-filter_complex',
  vf+';[1:v]format=rgba,fade=in:st=0.1:d=0.4:alpha=1[t];[v][t]overlay=shortest=1,format=yuv420p[o]', '-map', '[o]', '-map', '0:a?', '-c:a', 'aac', '-b:a', '192k',
  '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-maxrate', '14M', '-bufsize', '28M', '-movflags', '+faststart', a.out], check=True); os.remove(png); print(a.out)
