#!/usr/bin/env python3
"""Render stickman B7 Pixel Theater sinyal HP: 1080x1920, 30fps, yuv420p.

python3 animation/render.py --output picture.mp4 [--width 1080]
    [--start S --end E] [--frame T] [--contact]
"""
import argparse
import math
import shutil
import subprocess
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from drawing import Painter, WHITE, GOLD, caption, font
from story import DURATION, FPS, CAPTIONS, CYAN, draw_scene

ROOT = Path(__file__).resolve().parent


class StagePainter(Painter):
    """Stage 540x960 (bukan 960x540 bawaan drawing.Painter)."""
    def __init__(self, im, zoom=1., offset=(0., 0.)):
        super().__init__(im, zoom, offset)
        self.scale = im.width / 540

    def clone(self, im):
        return StagePainter(im, self.zoom, self.offset)


def wrap(text_value, size, p, max_w=428):
    f = font(round(size * p.scale))
    words = text_value.split()
    lines, cur = [], ''
    for w in words:
        trial = (cur + ' ' + w).strip()
        if f.getlength(trial) / p.scale > max_w and cur:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def typography(p, t):
    for cap in CAPTIONS:
        start, end, txt = cap['start'], cap['end'], cap['text']
        # frasa terakhir diperpanjang sampai akhir ekor visual
        if txt.startswith('Yang sempit'):
            end = DURATION
        if not (start <= t < end):
            continue
        closing = start >= 22.0
        size = 35 if closing else 29
        lines = wrap(txt, size, p)
        if closing and txt.startswith('bukan berarti'):
            lines = ['≠ internet cepat.']
        if closing and txt.startswith('Bar penuh'):
            lines = ['Bar penuh']
        y0 = 118 - (len(lines) - 1) * (size * .62)
        for i, line in enumerate(lines):
            color = '#ffd34d' if (closing and i == len(lines) - 1) else '#ffffff'
            if txt.startswith('Yang sempit'):
                color = '#ffd34d'
            caption(p, 270, y0 + i * size * 1.24, [(line, color)], size, t,
                    start, end, pop=.04)
    # penanda hook kecil di detik pertama tidak perlu: bar+spinner sudah besar


def background(w, h):
    top = np.array([24, 28, 52], dtype=float)
    mid = np.array([38, 44, 78], dtype=float)
    bot = np.array([16, 18, 36], dtype=float)
    grad = np.zeros((h, 1, 3))
    for y in range(h):
        q = y / max(1, h - 1)
        grad[y, 0] = top + (mid - top) * (q / .55) if q < .55 else \
            mid + (bot - mid) * ((q - .55) / .45)
    return Image.fromarray(np.repeat(grad, w, axis=1).astype(np.uint8))


_BG_CACHE = {}


def frame(t, width=1080, antialias=2):
    w = width * antialias
    h = round(w * 16 / 9)
    if (w, h) not in _BG_CACHE:
        _BG_CACHE[(w, h)] = background(w, h)
    im = _BG_CACHE[(w, h)].copy()
    p = StagePainter(im)
    # bintang pixel latar panggung
    for i in range(46):
        sx = (i * 97) % 536 + 2
        sy = (i * 61) % 210 + 4
        tw = .35 + .65 * abs(((t * .8 + i * .37) % 1) - .5) * 2
        p.rect((sx, sy, sx + 4, sy + 4), '#ffffff', a=tw)
    draw_scene(p, t)
    theater_frame(p, t)
    # kanvas logis pixel 180x320, upscale nearest ke lebar final
    logical_w = max(90, width // 6)
    im = im.resize((logical_w, round(logical_w * 16 / 9)), Image.Resampling.BOX)
    im = im.quantize(colors=128).convert('RGB')
    im = im.resize((width, round(width * 16 / 9)), Image.Resampling.NEAREST)
    # caption setelah upscale supaya tetap terbaca, bayangan blok pixel
    p = StagePainter(im)
    typography(p, t)
    return im


def theater_frame(p, t):
    """Tirai teater pixel kiri/kanan + valance atas + lampu panggung."""
    for side in (0, 1):
        x0 = 0 if side == 0 else 500
        for i in range(5):
            shade = '#a52a24' if i % 2 else '#c23a30'
            p.rect((x0 + i * 8, 0, x0 + i * 8 + 8, 960), shade)
        p.rect((x0 + (36 if side == 0 else 0), 0, x0 + (40 if side == 0 else 4), 960), '#7e1f18')
    for i in range(27):
        shade = '#a52a24' if i % 2 else '#c23a30'
        drop = 34 + (10 if i % 2 else 0)
        p.rect((40 + i * 17, 0, 40 + i * 17 + 17, drop), shade)
    p.rect((40, 44, 500, 50), '#ffd34d')
    for i in range(9):
        lx = 70 + i * 50
        on = (int(t * 2) + i) % 2 == 0
        p.ellipse((lx - 6, 56, lx + 6, 68), '#ffd34d' if on else '#8a6a1c')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'picture.mp4')
    parser.add_argument('--width', type=int, default=1080)
    parser.add_argument('--antialias', type=int, choices=(1, 2), default=2)
    parser.add_argument('--frame', type=float)
    parser.add_argument('--start', type=float, default=0.)
    parser.add_argument('--end', type=float, default=DURATION)
    parser.add_argument('--contact', action='store_true')
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.width % 18:
        parser.error('--width must be divisible by 18 for an even 9:16 raster')
    if args.frame is not None:
        dst = args.output.with_suffix('.png')
        frame(args.frame, args.width, args.antialias).save(dst)
        print(dst)
        return
    if args.contact:
        ts = [.5, 1.5, 2.7, 3.8, 5.0, 6.0, 8.0, 9.3, 10.6, 13.8, 16.8, 18.6, 21.0, 22.4, 24.6, 25.5]
        sheet = Image.new('RGB', (4 * 270, 4 * 502), '#1b222c')
        d = ImageDraw.Draw(sheet)
        for i, t in enumerate(ts):
            x, y = i % 4 * 270, i // 4 * 502
            sheet.paste(frame(t, 540, 1).resize((270, 480), Image.Resampling.LANCZOS), (x, y + 22))
            d.text((x + 8, y + 5), f'{t:.2f}s', fill='white')
        dst = args.output.with_suffix('.jpg')
        sheet.save(dst, quality=92)
        print(dst)
        return
    ffmpeg = shutil.which('ffmpeg')
    if not ffmpeg:
        raise SystemExit('ffmpeg is required')
    cmd = [ffmpeg, '-hide_banner', '-loglevel', 'warning', '-y', '-f', 'rawvideo',
           '-pix_fmt', 'rgb24', '-s', f'{args.width}x{round(args.width * 16 / 9)}',
           '-r', str(FPS), '-i', 'pipe:0', '-an', '-c:v', 'libx264',
           '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p',
           '-movflags', '+faststart', str(args.output)]
    start = time.time()
    first, last = round(args.start * FPS), round(args.end * FPS)
    count = last - first
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for i in range(count):
            proc.stdin.write(frame((first + i) / FPS, args.width, args.antialias).tobytes())
            if i % 120 == 0:
                print(f'frame {i}/{count}, elapsed {time.time() - start:.1f}s', flush=True)
        proc.stdin.close()
        proc.wait()
        if proc.returncode:
            raise SystemExit(proc.returncode)
    print(f'Finished {args.output}, {time.time() - start:.1f}s', flush=True)


if __name__ == '__main__':
    main()
