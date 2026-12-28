"""Cerita B10 baru: doomscrolling sebelum tidur (Slice of Life, malam).

Stage 540x960, palet malam glow cyan. Durasi narasi voice 2 25,40 dtk
+ ekor visual 0,3 dtk. Caption persis caption.json.
Storyboard: 22.00 niat tidur -> "5 menit saja" -> feed jalan terus ->
23.00 mata perih jempol jalan -> 00.00/01.00 -> alarm pagi -> lemas ->
penutup HP dibalik, yang dicuri tidurku.
"""
import json
import math
from pathlib import Path

from drawing import ease, mix, font, WHITE, GOLD
from poses import point, limb
from scene_assets import head

DURATION = 25.7
FPS = 30
CYAN = '#37e0e6'
CYAN_D = '#1597a5'
GREEN = '#79dd91'
RED = '#ef7974'
INK = '#0a101d'
PANEL = '#101a2c'
WARM = '#ffd98a'

CAPTIONS = json.loads((Path(__file__).resolve().parent / 'caption.json').read_text(encoding='utf-8'))

BED = dict(hip=(196, 652), shoulder=(188, 552), head=(184, 486), elbow=(246, 622),
           hand=(302, 566), farelbow=(226, 636), farhand=(288, 586),
           knee=(300, 676), foot=(352, 716), farknee=(272, 692), farfoot=(322, 730),
           phone=(322, 548, -5))
BED_TILT = dict(BED, head=(190, 492), hand=(306, 556), phone=(326, 538, 3),
                elbow=(250, 612), farhand=(292, 576))
SLUMP = dict(hip=(262, 618), shoulder=(252, 522), head=(244, 462), elbow=(300, 584),
             hand=(316, 640), farelbow=(208, 580), farhand=(196, 636),
             knee=(248, 700), foot=(238, 782), farknee=(282, 700), farfoot=(294, 782),
             phone=(330, 656, 12))
CALM = dict(hip=(226, 652), shoulder=(220, 552), head=(218, 486), elbow=(272, 618),
            hand=(318, 652), farelbow=(182, 620), farhand=(176, 668),
            knee=(316, 676), foot=(362, 716), farknee=(288, 692), farfoot=(330, 730),
            phone=(418, 678, 0))

KEYS = [(0.0, BED), (4.18, BED), (4.6, BED_TILT), (10.28, BED_TILT),
        (10.7, BED), (15.22, BED), (15.7, BED_TILT), (18.59, BED_TILT),
        (19.1, SLUMP), (21.94, SLUMP), (22.5, CALM), (25.7, CALM)]


def pose_at(t):
    for (t0, a), (t1, b) in zip(KEYS, KEYS[1:]):
        if t < t1:
            q = ease((t - t0) / max(.001, t1 - t0)) if t1 - t0 < 1.2 else 0.0
            out = {}
            for k in a:
                if k == 'phone':
                    out[k] = (mix(a[k][0], b[k][0], q), mix(a[k][1], b[k][1], q),
                              mix(a[k][2], b[k][2], q))
                else:
                    out[k] = point(a[k], b[k], q)
            bob = 1.6 * math.sin(t * 2.1)
            if 18.59 <= t < 21.94:
                bob = 3.2 * math.sin(t * 1.4)
            out['hip'] = (out['hip'][0], out['hip'][1] + bob * .4)
            out['shoulder'] = (out['shoulder'][0], out['shoulder'][1] + bob)
            out['head'] = (out['head'][0], out['head'][1] + bob)
            return out
    return dict(KEYS[-1][1])


def text(p, x, y, s, size, c=WHITE, a=1.0):
    p.d.text(p.p((x, y)), s, font=font(round(size * p.scale)), fill=p.alpha(c, a), anchor='mm')


def figure(p, s, t, mood='normal'):
    c = '#eef6f8'
    p.glow(s['head'][0], s['head'][1], 74, '#9fd8e8', .16)
    limb(p, [s['hip'], s['farknee'], s['farfoot']], [10, 8.5, 7], '#b9cdd6')
    limb(p, [s['hip'], s['shoulder']], [13, 12], c)
    limb(p, [s['shoulder'], s['farelbow'], s['farhand']], [9, 8, 7], '#b9cdd6')
    limb(p, [s['hip'], s['knee'], s['foot']], [10.5, 9, 7.5], c)
    limb(p, [s['shoulder'], s['elbow'], s['hand']], [9.5, 8.5, 7.5], c)
    head(p, s['head'][0], s['head'][1], 35, c)
    hx, hy = s['head']
    if mood == 'perih':
        for dx in (10, 25):
            p.ellipse((hx + dx - 6, hy - 9, hx + dx + 6, hy + 1), RED, a=.55)
            p.line([(hx + dx - 5, hy - 2), (hx + dx + 5, hy - 2)], INK, 3, caps=True)
        p.line([(hx + 6, hy - 18), (hx + 15, hy - 14)], INK, 3, caps=True)
        p.line([(hx + 29, hy - 18), (hx + 20, hy - 14)], INK, 3, caps=True)
        p.path([('M', hx + 9, hy + 20), ('Q', hx + 17, hy + 13, hx + 26, hy + 20)],
               stroke=INK, width=3)
    elif mood == 'ngantuk':
        for dx in (10, 25):
            p.path([('M', hx + dx - 6, hy - 6), ('Q', hx + dx, hy - 1, hx + dx + 6, hy - 6)],
                   stroke=INK, width=3)
        p.ellipse((hx + 11, hy + 12, hx + 25, hy + 28), INK)
        p.ellipse((hx + 14, hy + 19, hx + 22, hy + 26), RED, a=.8)
    elif mood == 'kaget':
        for dx in (10, 25):
            p.ellipse((hx + dx - 4, hy - 9, hx + dx + 4, hy + 1), INK)
        p.ellipse((hx + 12, hy + 12, hx + 24, hy + 26), INK)
    elif mood == 'tenang':
        for dx in (10, 25):
            p.path([('M', hx + dx - 6, hy - 6), ('Q', hx + dx, hy - 1, hx + dx + 6, hy - 6)],
                   stroke=INK, width=3)
        p.path([('M', hx + 9, hy + 14), ('Q', hx + 17, hy + 21, hx + 26, hy + 14)],
               stroke=INK, width=3)
    else:
        blink = .15 if (t % 3.7) > 3.58 else 1.0
        for dx in (10, 25):
            p.ellipse((hx + dx - 3, hy - 4 - 4 * blink, hx + dx + 3, hy - 4 + 4 * blink), INK)
        p.line([(hx + 10, hy + 17), (hx + 25, hy + 17)], INK, 3, caps=True)


def bedroom(p, t, dawn=0.0):
    wall = '#0d1626' if dawn < .5 else '#1a2236'
    p.rect((0, 190, 540, 800), wall)
    p.rect((0, 800, 540, 960), '#0a1120')
    p.line([(0, 800), (540, 800)], '#1d2f4a', 2)
    p.glow(435, 345, 120, CYAN if dawn < .5 else WARM, .10 + .14 * dawn)
    sky = '#0a1a30' if dawn < .5 else '#3a4a6e'
    p.rect((372, 248, 498, 442), sky, '#2b4a6e', 3, 6)
    if dawn < .5:
        p.ellipse((452, 272, 482, 302), '#e8eef2')
        p.ellipse((462, 266, 488, 296), sky)
        for i, (sx, sy) in enumerate([(392, 282), (414, 318), (398, 392), (462, 392), (420, 272)]):
            tw = .45 + .4 * math.sin(t * 2 + i * 1.7)
            p.ellipse((sx - 2.2, sy - 2.2, sx + 2.2, sy + 2.2), '#cfe8f2', a=tw)
    else:
        p.rect((375, 380, 495, 439), '#e8875a', a=.85)
        p.rect((375, 340, 495, 385), '#f4bd35', a=.55)
        p.ellipse((408, 352, 462, 406), '#fff3c4')
        p.glow(435, 379, 80, WARM, .35)
    p.line([(435, 248), (435, 442)], '#2b4a6e', 3)
    p.line([(372, 345), (498, 345)], '#2b4a6e', 3)
    p.rect((40, 668, 430, 706), '#16263f', '#0a1322', 2, 10)
    p.rect((40, 700, 430, 792), '#101d33', '#0a1322', 2, 8)
    p.rect((58, 560, 150, 680), '#1c3050', '#0a1322', 2, 16)
    p.path([('M', 210, 706), ('Q', 320, 684, 430, 702), ('L', 430, 766),
            ('Q', 320, 744, 210, 760)], fill='#173a4d', stroke='#0a1322', width=2)
    p.ellipse((110, 822, 480, 892), '#10203a', a=.8)
    p.line([(76, 800), (76, 724)], '#33475f', 5, caps=True)
    p.poly([(52, 726), (100, 726), (88, 690), (64, 690)], '#1d3a52', CYAN_D, 1.6)
    if dawn >= .5:
        p.glow(76, 712, 62, WARM, .30)


def clock_panel(p, x, y, label, c=CYAN, size=34, sub=None):
    w = 196
    p.rect((x - w / 2, y - 42, x + w / 2, y + 42), PANEL, c, 2.6, 14)
    text(p, x, y - (10 if sub else 0), label, size, c)
    if sub:
        text(p, x, y + 24, sub, 14, WHITE)


def phone_feed(p, x, y, angle, t, speed=1.0):
    p.glow(x, y, 100, CYAN, .22)
    a = math.radians(angle)

    def pt(dx, dy):
        return (x + dx * math.cos(a) - dy * math.sin(a),
                y + dx * math.sin(a) + dy * math.cos(a))

    outer = []
    for cx, cy, start in [(32, -70, -90), (32, 70, 0), (-32, 70, 90), (-32, -70, 180)]:
        for i in range(9):
            q = math.radians(start + i * 90 / 8)
            outer.append(pt(cx + 12 * math.cos(q), cy + 12 * math.sin(q)))
    p.poly(outer, '#131c2e', CYAN_D, 2.2)
    p.poly([pt(-36, -72), pt(36, -72), pt(36, 72), pt(-36, 72)], '#0d2b3a')
    cols = [CYAN, GOLD, GREEN, '#c792ea', RED]
    card_h = 52
    offset = (t * 90 * speed) % (card_h + 10)
    for i in range(4):
        cy = -72 - offset + i * (card_h + 10) + card_h / 2
        top = max(cy - card_h / 2, -68)
        bot = min(cy + card_h / 2, 68)
        if bot - top < 12:
            continue
        c = cols[i % len(cols)]
        p.poly([pt(-30, top), pt(30, top), pt(30, bot), pt(-30, bot)], '#132a42')
        if bot - top > 30:
            mx, my = pt(0, (top + bot) / 2)
            p.poly([(mx - 9, my - 11), (mx - 9, my + 11), (mx + 12, my)], c)
        lx, ly = pt(-24, top + 8)
        rx, _ = pt(10, top + 8)
        p.line([(lx, ly), (rx, ly)], c, 3.4, caps=True, a=.8)
    for i in range(3):
        yy = 30 - ((t * 160 * speed + i * 26) % 78)
        sx, sy = pt(26, yy)
        ex, ey = pt(26, yy + 16)
        p.line([(sx, sy), (ex, ey)], WHITE, 3, caps=True, a=.55)
    p.line([pt(-13, 64), pt(13, 64)], '#3d5878', 3.4, caps=True)


def phone_down(p, x, y):
    p.rect((x - 44, y - 14, x + 44, y + 14), '#131c2e', '#2b4a6e', 2.2, 10)
    p.ellipse((x - 7, y - 7, x + 7, y + 7), '#22385a', CYAN_D, 1.6)
    text(p, x, y + 38, 'HP DIBALIK', 15, CYAN)


def alarm_clock(p, x, y, t, ringing=True):
    shake = math.sin(t * 40) * 3 if ringing else 0
    x += shake
    p.glow(x, y, 70, GOLD, .22 if ringing else .08)
    for dx in (-34, 34):
        p.ellipse((x + dx - 16, y - 58, x + dx + 16, y - 30), GOLD, '#8a6a1a', 2)
        p.line([(x + dx * .6, y - 34), (x + dx, y - 44)], '#5b7a99', 4, caps=True)
    p.ellipse((x - 48, y - 48, x + 48, y + 48), '#f5f6f6', RED, 5)
    for ang in (0, 90, 180, 270):
        q = math.radians(ang)
        p.line([(x + 36 * math.cos(q), y + 36 * math.sin(q)),
                (x + 42 * math.cos(q), y + 42 * math.sin(q))], INK, 3.4, caps=True)
    p.line([(x, y), (x + 20, y + 14)], INK, 5, caps=True)
    p.line([(x, y), (x, y + 34)], INK, 4, caps=True)
    p.ellipse((x - 5, y - 5, x + 5, y + 5), RED)
    for dx in (-30, 30):
        p.line([(x + dx * .7, y + 42), (x + dx, y + 62)], '#5b7a99', 5, caps=True)
    if ringing:
        for i, r in enumerate((62, 80)):
            a = .5 - .2 * i + .2 * math.sin(t * 10 + i)
            p.path([('M', x - r, y - r * .55), ('Q', x - r - 14, y, x - r, y + r * .55)],
                   stroke=GOLD, width=3.4, a=max(.1, a))
            p.path([('M', x + r, y - r * .55), ('Q', x + r + 14, y, x + r, y + r * .55)],
                   stroke=GOLD, width=3.4, a=max(.1, a))
        text(p, x, y + 92, '05.30 — BANGUN!', 18, GOLD)


def draw_scene(p, t):
    s = pose_at(t)
    px, py, ang = s['phone']
    if t < 4.18:
        bedroom(p, t)
        clock_panel(p, 140, 300, '22.00', CYAN, 36, 'NIATNYA TIDUR')
        figure(p, s, t, 'normal')
        phone_feed(p, px, py, ang, t, speed=.7)
        p.rect((330, 372, 506, 432), PANEL, GOLD, 2.4, 12)
        text(p, 418, 402, '5 MENIT SAJA', 20, GOLD)
    elif t < 10.28:
        bedroom(p, t)
        for i in range(6):
            yy = 700 - ((t * 70 + i * 95) % 460)
            xx = 452 + math.sin(t * 1.6 + i * 1.9) * 16
            alpha = .25 + .75 * max(0., 1 - abs(yy - 470) / 260)
            p.rect((xx - 30, yy - 22, xx + 30, yy + 22), PANEL, CYAN_D, 2, 8, a=alpha)
            p.poly([(xx - 8, yy - 10), (xx - 8, yy + 10), (xx + 11, yy)], CYAN, a=alpha)
        clock_panel(p, 140, 300, '22.47', CYAN, 36, 'MASIH SCROLL')
        figure(p, s, t, 'normal')
        phone_feed(p, px, py, ang, t, speed=1.15)
        if t >= 8.17:
            p.rect((52, 392, 244, 452), PANEL, GOLD, 2.4, 12)
            text(p, 148, 414, 'ALARM 05.30', 19, GOLD)
            text(p, 148, 438, 'besok bangun cepat', 14, WHITE)
    elif t < 15.22:
        bedroom(p, t)
        clock_panel(p, 140, 300, '23.00', RED, 38, 'EH, KOK SUDAH?')
        figure(p, s, t, 'perih')
        phone_feed(p, px, py, ang, t, speed=1.5)
        for i in range(3):
            yy = 520 + ((t * 200 + i * 34) % 102)
            p.line([(392, yy), (392, yy - 24)], GOLD, 4, caps=True, a=.75)
        text(p, 418, 404, 'MATA PERIH', 19, RED)
        text(p, 418, 432, 'jempol jalan terus', 15, WHITE)
    elif t < 18.59:
        if t < 16.95:
            bedroom(p, t)
            label = '00.00' if t < 16.21 else '01.00'
            clock_panel(p, 140, 300, label, RED, 40, 'LEWAT TENGAH MALAM')
            figure(p, s, t, 'perih')
            phone_feed(p, px, py, ang, t, speed=1.8)
        else:
            bedroom(p, t, dawn=1.0)
            figure(p, s, t, 'kaget')
            phone_feed(p, px, py, ang, t, speed=.25)
            alarm_clock(p, 140, 330, t, ringing=True)
    elif t < 21.94:
        bedroom(p, t, dawn=1.0)
        alarm_clock(p, 140, 330, t, ringing=False)
        text(p, 140, 428, '05.30', 18, GOLD)
        figure(p, s, t, 'ngantuk')
        hx, hy = s['head']
        for i in range(3):
            q = (t * .45 + i / 3) % 1
            text(p, hx + 52 + q * 34, hy - 30 - q * 66, 'Z', 18 + q * 20, CYAN, a=1 - q)
        p.rect((52, 392, 236, 452), PANEL, RED, 2.4, 12)
        text(p, 144, 414, 'BADAN LEMAS', 19, RED)
        text(p, 144, 438, 'ngantuk seharian', 14, WHITE)
    else:
        bedroom(p, t)
        clock_panel(p, 140, 300, '22.00', CYAN, 36, 'MALAM INI BEDA')
        figure(p, s, t, 'tenang')
        phone_down(p, px, py)
        for i, (sx, sy) in enumerate([(372, 470), (452, 486), (410, 520)]):
            tw = .5 + .4 * math.sin(t * 2 + i * 1.7)
            p.ellipse((sx - 2.6, sy - 2.6, sx + 2.6, sy + 2.6), '#cfe8f2', a=tw)
        text(p, 418, 566, 'tidur beneran', 16, CYAN)
    return s
