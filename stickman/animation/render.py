#!/usr/bin/env python3
"""Render stickman B3 Retro TV sinyal HP: 1080x1920, 30fps, yuv420p.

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


def wrap(text_value, size, p, max_w=438):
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
        size = 32 if closing else 26
        lines = wrap(txt.upper(), size, p)
        if closing and txt.startswith('bukan berarti'):
            lines = ['≠ internet cepat.']
        if closing and txt.startswith('Bar penuh'):
            lines = ['Bar penuh']
        y0 = 118 - (len(lines) - 1) * (size * .62)
        for i, line in enumerate(lines):
            color = '#e0483e' if (closing and i == len(lines) - 1) else '#f5f6f6'
            if txt.startswith('Yang sempit'):
                color = '#e0483e'
            caption(p, 270, y0 + i * size * 1.24, [(line, color)], size, t,
                    start, end, pop=.04)
    # penanda hook kecil di detik pertama tidak perlu: bar+spinner sudah besar


def background(w, h):
    top = np.array([16, 20, 24], dtype=float)
    mid = np.array([10, 13, 16], dtype=float)
    bot = np.array([6, 8, 10], dtype=float)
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
    draw_scene(p, t)
    if antialias != 1:
        im = im.resize((width, round(width * 16 / 9)), Image.Resampling.LANCZOS)
    im = crt_finish(im, t, strength=1.0)
    # caption digambar setelah finish CRT supaya inti huruf tetap tajam (kontrak B3)
    p = StagePainter(im)
    typography(p, t)
    bezel_hud(p, t)
    return crt_finish(im, t, strength=0.35)


def crt_finish(im, t, strength=1.0):
    """Finish televisi analog hemat: bloom lembut, fringe kromatik, scanline,
    vignette, noise tipis deterministik, pita terang bergulir sangat halus."""
    from PIL import ImageFilter
    arr = np.asarray(im).astype(np.float32)
    h, w = arr.shape[:2]
    # bloom: bagian terang dibaurkan balik
    blur = np.asarray(im.filter(ImageFilter.GaussianBlur(max(2, w // 270)))).astype(np.float32)
    bright = np.clip(blur - 90, 0, None) / 165.0
    arr = arr + blur * bright * 0.35 * strength
    # fringe kromatik: R geser kiri, B geser kanan (cool left / warm right)
    shift = max(1, round(w / 540))
    arr[:, :, 0] = np.roll(arr[:, :, 0], -shift, axis=1)
    arr[:, :, 2] = np.roll(arr[:, :, 2], shift, axis=1)
    # scanline halus
    rows = np.ones((h, 1, 1), dtype=np.float32)
    period = max(3, round(h / 480))
    rows[period - 1::period] = 1.0 - 0.16 * strength
    arr *= rows
    # pita terang bergulir sangat halus
    band_y = ((t * 0.07) % 1.3 - 0.15) * h
    yy = np.arange(h, dtype=np.float32).reshape(h, 1, 1)
    arr += np.exp(-((yy - band_y) ** 2) / (2 * (h * 0.05) ** 2)) * 7.0 * strength
    # noise tipis deterministik per frame
    rng = np.random.default_rng(int(t * FPS * 7) + 11)
    arr += rng.normal(0, 0.8 * strength, (h, w, 1)).astype(np.float32)
    # vignette
    yv, xv = np.mgrid[0:h, 0:w].astype(np.float32)
    d = ((xv - w / 2) / (w * 0.72)) ** 2 + ((yv - h / 2) / (h * 0.62)) ** 2
    arr *= (1.0 - 0.38 * strength * np.clip(d - 0.55, 0, 1)).reshape(h, w, 1)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def bezel_hud(p, t):
    """Bingkai layar TV jadul + penanda kanal hemat."""
    p.rect((7, 7, 533, 953), '#000000', '#394248', 2.2, 26, a=0.0)
    # garis bingkai dalam (glow tepi layar)
    for inset, col, a in [(10, '#5c686e', .9), (16, '#222a2f', .8)]:
        p.d.rounded_rectangle(
            (*p.p((inset, inset)), *p.p((540 - inset, 960 - inset))),
            radius=24 * p.scale, outline=p.alpha(col, a),
            width=max(1, round(2.4 * p.scale)))
    # penanda kanal + jam siaran (hemat, sudut atas)
    f = font(round(15 * p.scale))
    p.d.text(p.p((30, 34)), 'CH 03', font=f, fill=p.alpha('#9aa4a8', .85), anchor='lm')
    tc = f'{int(t // 60):02d}:{int(t % 60):02d}'
    p.d.text(p.p((510, 34)), tc, font=f, fill=p.alpha('#9aa4a8', .85), anchor='rm')
    if int(t * 1.4) % 2 == 0:
        p.ellipse((450, 52, 460, 62), '#e0483e', a=.9)
    p.d.text(p.p((510, 57)), 'ON AIR', font=font(round(12 * p.scale)),
             fill=p.alpha('#9aa4a8', .8), anchor='rm')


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
