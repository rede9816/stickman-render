"""Cerita B10: sinyal penuh tapi video muter terus (Slice of Life, malam).

Stage 540x960, palet malam glow cyan. Durasi mengikuti narasi voice 2
(25,40 dtk) + ekor visual 0,3 dtk. Caption persis caption.json.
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

CAPTIONS = json.loads((Path(__file__).resolve().parent / 'caption.json').read_text(encoding='utf-8'))

SIT = dict(hip=(198, 642), shoulder=(204, 542), head=(210, 476), elbow=(252, 612),
           hand=(296, 566), farelbow=(238, 628), farhand=(282, 584),
           knee=(288, 658), foot=(302, 736), farknee=(252, 674), farfoot=(250, 740),
           phone=(312, 548, -6))
SIT_SHAKE = dict(SIT, head=(214, 480), hand=(300, 556), phone=(316, 538, 4),
                 elbow=(256, 604), farhand=(286, 574))
STAND = dict(hip=(322, 604), shoulder=(328, 500), head=(334, 434), elbow=(372, 566),
             hand=(404, 522), farelbow=(292, 556), farhand=(282, 612),
             knee=(314, 684), foot=(304, 764), farknee=(348, 684), farfoot=(362, 764),
             phone=(418, 504, -4))
SHRUG = dict(STAND, elbow=(386, 540), hand=(420, 486), farelbow=(276, 532),
             farhand=(244, 500), head=(330, 430), phone=(432, 470, 8))
POINT = dict(hip=(118, 648), shoulder=(122, 550), head=(126, 486), elbow=(162, 592),
             hand=(202, 556), farelbow=(92, 606), farhand=(88, 656),
             knee=(110, 726), foot=(100, 800), farknee=(140, 726), farfoot=(154, 800),
             phone=(216, 540, -6))
TOWER = dict(hip=(150, 620), shoulder=(156, 520), head=(162, 454), elbow=(206, 540),
             hand=(244, 478), farelbow=(122, 576), farhand=(112, 632),
             knee=(142, 700), foot=(132, 780), farknee=(172, 700), farfoot=(186, 780),
             phone=(258, 460, -10))

KEYS = [(0.0, SIT), (3.13, SIT), (3.45, SIT_SHAKE), (4.5, SIT), (6.9, SIT),
        (7.45, STAND), (9.9, STAND), (10.3, SHRUG), (12.17, SHRUG),
        (12.6, TOWER), (15.02, TOWER), (15.45, POINT), (20.37, POINT),
        (20.85, SIT), (25.7, SIT)]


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
            out['hip'] = (out['hip'][0], out['hip'][1] + bob * .4)
            out['shoulder'] = (out['shoulder'][0], out['shoulder'][1] + bob)
            out['head'] = (out['head'][0], out['head'][1] + bob)
            if 6.9 < t < 7.45:
                step = abs(math.sin((t - 6.9) * 14)) * 7
                out['foot'] = (out['foot'][0], out['foot'][1] - step)
                out['farfoot'] = (out['farfoot'][0], out['farfoot'][1] - (7 - step))
            return out
    return dict(KEYS[-1][1])


def text(p, x, y, s, size, c=WHITE, a=1.0):
    p.d.text(p.p((x, y)), s, font=font(round(size * p.scale)), fill=p.alpha(c, a), anchor='mm')


def signal_bars(p, x, y, scale=1.0, filled=4, c=CYAN, a=1.0):
    for i in range(4):
        h = (10 + i * 9) * scale
        w = 9 * scale
        bx = x + i * 14 * scale
        col = c if i < filled else '#2a3a52'
        p.rect((bx, y - h, bx + w, y), col, radius=2 * scale, a=a)


def spinner(p, x, y, r, t, c=CYAN):
    for i in range(10):
        ang = t * 5.2 + i * math.tau / 10
        alpha = .15 + .85 * (i / 9)
        px, py = x + r * math.cos(ang), y + r * math.sin(ang)
        d = 3.2 + 2.4 * (i / 9)
        p.ellipse((px - d, py - d, px + d, py + d), c, a=alpha)


def phone(p, x, y, angle, t, mode='loading'):
    p.glow(x, y, 95, CYAN, .20)
    a = math.radians(angle)
    def pt(dx, dy):
        return (x + dx * math.cos(a) - dy * math.sin(a),
                y + dx * math.sin(a) + dy * math.cos(a))
    outer = []
    for cx, cy, start in [(30, -66, -90), (30, 66, 0), (-30, 66, 90), (-30, -66, 180)]:
        for i in range(9):
            q = math.radians(start + i * 90 / 8)
            outer.append(pt(cx + 12 * math.cos(q), cy + 12 * math.sin(q)))
    p.poly(outer, '#131c2e', CYAN_D, 2.2)
    p.poly([pt(-34, -68), pt(34, -68), pt(34, 68), pt(-34, 68)], '#0d2b3a')
    sx, sy = pt(-26, -46)
    signal_bars(p, sx, sy, .62, 0 if mode == 'plane' else 4)
    if mode == 'plane':
        px, py = pt(16, -56)
        p.poly([(px-16,py+4),(px+14,py-10),(px+8,py+2),(px+16,py+8),(px+4,py+8),(px-2,py+14),(px-6,py+8),(px-16,py+10)], GOLD)
        cx, cy = pt(0, 6)
        text(p, cx, cy - 14, 'MODE', 17, GOLD)
        text(p, cx, cy + 12, 'PESAWAT', 15, GOLD)
        text(p, cx, cy + 42, 'ON', 20, GOLD)
    elif mode == 'restart':
        cx, cy = pt(0, 4)
        for i in range(26):
            q = i / 25
            ang = -math.pi / 2 + q * math.tau * .82
            px, py = cx + 27 * math.cos(ang), cy + 27 * math.sin(ang)
            p.ellipse((px - 3.4, py - 3.4, px + 3.4, py + 3.4), CYAN, a=.25 + .75 * q)
        tip_ang = -math.pi / 2 + math.tau * .82
        tx, ty = cx + 27 * math.cos(tip_ang), cy + 27 * math.sin(tip_ang)
        p.poly([(tx + 12, ty - 2), (tx - 4, ty - 11), (tx - 2, ty + 9)], CYAN)
        text(p, cx, cy + 52, 'RESTART', 15, WHITE)
    else:
        cx, cy = pt(0, 2)
        spinner(p, cx, cy, 26, t)
        text(p, cx, cy + 52, 'LOADING', 12, WHITE)
    p.line([pt(-13, 60), pt(13, 60)], '#3d5878', 3.4, caps=True)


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
    blink = .15 if (t % 3.7) > 3.58 else 1.0
    for dx in (10, 25):
        p.ellipse((hx + dx - 3, hy - 4 - 4 * blink, hx + dx + 3, hy - 4 + 4 * blink), INK)
    if mood == 'kesel':
        p.line([(hx + 6, hy - 18), (hx + 15, hy - 13)], INK, 3, caps=True)
        p.line([(hx + 29, hy - 18), (hx + 20, hy - 13)], INK, 3, caps=True)
        p.path([('M', hx + 9, hy + 20), ('Q', hx + 17, hy + 13, hx + 26, hy + 20)],
               stroke=INK, width=3)
    elif mood == 'paham':
        p.path([('M', hx + 8, hy + 13), ('Q', hx + 17, hy + 22, hx + 27, hy + 13)],
               stroke=INK, width=3)
    else:
        p.line([(hx + 10, hy + 17), (hx + 25, hy + 17)], INK, 3, caps=True)


def bedroom(p, t, window_glow=0.0):
    p.rect((0, 190, 540, 800), '#0d1626')
    p.rect((0, 800, 540, 960), '#0a1120')
    p.line([(0, 800), (540, 800)], '#1d2f4a', 2)
    p.glow(432, 330, 120, CYAN, .10 + .16 * window_glow)
    p.rect((372, 248, 498, 442), '#0a1a30', '#2b4a6e', 3, 6)
    p.line([(435, 248), (435, 442)], '#2b4a6e', 3)
    p.line([(372, 345), (498, 345)], '#2b4a6e', 3)
    p.ellipse((452, 272, 482, 302), '#e8eef2')
    p.ellipse((462, 266, 488, 296), '#0a1a30')
    for i, (sx, sy) in enumerate([(392, 282), (414, 318), (398, 392), (462, 392), (420, 272)]):
        tw = .45 + .4 * math.sin(t * 2 + i * 1.7)
        p.ellipse((sx - 2.2, sy - 2.2, sx + 2.2, sy + 2.2), '#cfe8f2', a=tw)
    p.rect((38, 262, 132, 372), PANEL, '#22385a', 2, 4)
    signal_bars(p, 58, 330, 1.15, 4)
    text(p, 85, 352, '4G', 17, CYAN)
    p.rect((52, 668, 372, 706), '#16263f', '#0a1322', 2, 10)
    p.rect((52, 700, 372, 792), '#101d33', '#0a1322', 2, 8)
    p.rect((66, 636, 168, 676), '#1c3050', '#0a1322', 2, 12)
    p.path([('M', 150, 706), ('Q', 250, 686, 372, 704), ('L', 372, 760),
            ('Q', 260, 742, 150, 758)], fill='#173a4d', stroke='#0a1322', width=2)
    p.ellipse((120, 822, 470, 892), '#10203a', a=.8)
    p.line([(84, 800), (84, 712)], '#33475f', 5, caps=True)
    p.poly([(58, 714), (110, 714), (96, 676), (72, 676)], '#1d3a52', CYAN_D, 1.6)
    p.glow(84, 700, 62, '#ffd98a', .20)


def router(p, x, y, t):
    p.glow(x, y, 56, CYAN, .16)
    for dx, ang in [(-26, -.5), (26, .5)]:
        ex, ey = x + dx + 22 * math.sin(ang), y - 52
        p.line([(x + dx, y - 8), (ex, ey)], '#5b7a99', 4, caps=True)
        p.ellipse((ex - 4, ey - 4, ex + 4, ey + 4), CYAN)
    p.rect((x - 52, y - 16, x + 52, y + 18), '#16263f', CYAN_D, 2, 8)
    for i in range(4):
        on = math.sin(t * 6 + i * 1.6) > -0.2
        p.ellipse((x - 36 + i * 20 - 4, y - 4, x - 36 + i * 20 + 4, y + 4),
                  GREEN if on else '#274435')
    for r in (30, 48, 66):
        q = ((t * .7 + r / 90) % 1)
        p.path([('M', x - r * .72, y - 34 - r * .72),
                ('Q', x, y - 34 - r * 1.25, x + r * .72, y - 34 - r * .72)],
               stroke=CYAN, width=3, a=.55 * (1 - q))


def tower(p, x, y, t):
    p.glow(x, y - 300, 90, CYAN, .14)
    p.line([(x - 62, y), (x - 14, y - 300)], '#4d6a8a', 5, caps=True)
    p.line([(x + 62, y), (x + 14, y - 300)], '#4d6a8a', 5, caps=True)
    for i in range(6):
        q0, q1 = i / 6, (i + 1) / 6
        lx0, lx1 = mix(x - 62, x - 14, q0), mix(x - 62, x - 14, q1)
        rx0, rx1 = mix(x + 62, x + 14, q0), mix(x + 62, x + 14, q1)
        y0, y1 = mix(y, y - 300, q0), mix(y, y - 300, q1)
        p.line([(lx0, y0), (rx0, y0)], '#33506e', 3)
        p.line([(lx0, y0), (rx1, y1)], '#33506e', 2.4)
        p.line([(rx0, y0), (lx1, y1)], '#33506e', 2.4)
    p.line([(x, y - 300), (x, y - 356)], '#5b7a99', 5, caps=True)
    blink = .35 + .65 * max(0., math.sin(t * 3.4))
    p.ellipse((x - 7, y - 366, x + 7, y - 352), RED, a=blink)
    p.glow(x, y - 359, 34, RED, .3 * blink)
    for dx in (-30, 30):
        p.rect((x + dx - 9, y - 330, x + dx + 9, y - 288), '#16263f', CYAN_D, 2, 4)
    text(p, x, y + 34, 'MENARA', 19, CYAN)


def pipe_scene(p, t, s):
    p.rect((0, 190, 540, 960), '#0b1424')
    for i in range(26):
        sx = (i * 83) % 530 + 5
        sy = 215 + (i * 47) % 120
        p.ellipse((sx - 1.8, sy - 1.8, sx + 1.8, sy + 1.8), '#cfe8f2', a=.35)
    sources = [(105, 'TETANGGA'), (270, 'ADIK GAME'), (435, 'TV STREAMING')]
    for x, label in sources:
        p.rect((x - 72, 252, x + 72, 356), PANEL, '#22385a', 2, 10)
        text(p, x, 382, label, 16, WHITE)
        for i in range(5):
            yy = 402 + i * 26 + (t * 40) % 26
            if yy < 520:
                p.ellipse((x - 3, yy - 3, x + 3, yy + 3), CYAN, a=.5)
    p.poly([(66, 302), (105, 268), (144, 302)], '#1d3a52', CYAN_D, 2)
    p.rect((76, 302, 134, 342), '#16263f', CYAN_D, 2)
    p.rect((96, 316, 114, 342), '#ffd98a')
    p.rect((218, 292, 322, 334), '#16263f', CYAN_D, 2, 20)
    p.line([(240, 306), (240, 322)], CYAN, 5, caps=True)
    p.line([(232, 314), (248, 314)], CYAN, 5, caps=True)
    for dx, dy, c in [(292, 304, RED), (306, 316, GOLD), (292, 328, GREEN)]:
        p.ellipse((dx - 5, dy - 5, dx + 5, dy + 5), c)
    p.rect((382, 276, 488, 332), '#0d2b3a', CYAN_D, 2, 6)
    p.poly([(424, 292), (424, 316), (448, 304)], CYAN)
    p.line([(412, 344), (458, 344)], '#5b7a99', 5, caps=True)
    py = 566
    p.glow(270, py, 150, CYAN, .10)
    p.poly([(96, 512), (150, py - 19), (150, py + 19), (96, 620)], '#132238', CYAN_D, 2)
    p.rect((150, py - 19, 452, py + 19), '#0d2b3a', CYAN, 3)
    p.rect((452, py - 30, 486, py + 30), '#132238', CYAN_D, 2, 6)
    text(p, 301, py - 48, 'JALUR DATA — SEMPIT!', 19, GOLD)
    cols = [CYAN, GOLD, GREEN, '#c792ea', RED, CYAN, GOLD, GREEN]
    for i, c in enumerate(cols):
        crawl = (t * 16 + i * 37) % 300
        jitter = math.sin(t * 9 + i * 2.2) * 1.6
        bx = 162 + crawl
        by = py + jitter
        p.glow(bx, by, 22, c, .35)
        p.ellipse((bx - 12, by - 12, bx + 12, by + 12), c)
        p.ellipse((bx - 4, by - 6, bx + 3, by + 1), WHITE, a=.75)
    phone(p, 452, 716, -4, t, 'loading')
    text(p, 452, 826, 'HP KAMU', 16, WHITE)
    figure(p, s, t, 'kesel')
    p.rect((0, 856, 540, 960), '#0a1120')


def draw_scene(p, t):
    s = pose_at(t)
    if 15.02 <= t < 20.37:
        pipe_scene(p, t, s)
        return s
    bedroom(p, t, window_glow=1.0 if 6.9 <= t < 12.17 else 0.0)
    px, py, ang = s['phone']
    if t < 3.13:
        figure(p, s, t, 'kesel')
        phone(p, px, py, ang, t, 'loading')
        p.rect((330, 372, 506, 440), PANEL, CYAN, 2.4, 12)
        signal_bars(p, 348, 428, 1.1, 4)
        text(p, 456, 408, 'PENUH!', 20, CYAN)
        p.line([(398, 440), (352, 492)], CYAN, 3, caps=True)
    elif t < 6.9:
        figure(p, s, t, 'kesel')
        if t < 4.5:
            phone(p, px, py, ang, t, 'restart')
            text(p, 418, 420, 'RESTART HP', 20, WHITE)
        elif t < 5.45:
            phone(p, px, py, ang, t, 'plane')
            p.rect((356, 392, 484, 440), PANEL, GOLD, 2.4, 24)
            p.ellipse((436, 398, 478, 434), GOLD)
            text(p, 396, 416, 'ON', 19, GOLD)
        else:
            phone(p, px, py, ang, t, 'loading')
            p.rect((356, 392, 484, 440), PANEL, CYAN_D, 2.4, 24)
            p.ellipse((362, 398, 404, 434), '#5b7a99')
            text(p, 448, 416, 'OFF', 19, WHITE)
            text(p, 420, 472, 'tetap lemot…', 18, RED)
    elif t < 9.9:
        router(p, 448, 742, t)
        figure(p, s, t, 'kesel')
        phone(p, px, py, ang, t, 'loading')
        text(p, 448, 796, 'ROUTER', 16, CYAN)
    elif t < 12.17:
        figure(p, s, t, 'normal')
        phone(p, px, py, ang, t, 'loading')
        p.rect((52, 420, 252, 540), PANEL, GREEN, 2.6, 14)
        text(p, 152, 452, 'KUOTA', 22, WHITE)
        p.rect((72, 476, 232, 502), '#12351f', GREEN, 2, 8)
        p.rect((76, 480, 228, 498), GREEN, radius=6)
        text(p, 152, 524, 'masih banyak!', 17, GREEN)
    elif t < 15.02:
        tower(p, 428, 796, t)
        for i in range(14):
            q = (i + (t * 1.6) % 1) / 14
            if q > 1:
                continue
            bx = mix(px + 30, 428, q)
            by = mix(py - 40, 470, q) - math.sin(q * math.pi) * 46
            p.ellipse((bx - 4, by - 4, bx + 4, by + 4), CYAN, a=.35 + .65 * q)
        figure(p, s, t, 'paham')
        phone(p, px, py, ang, t, 'loading')
        signal_bars(p, px - 52, py - 100, 1.0, 4)
        text(p, px + 62, py - 116, '= nyambung', 16, CYAN)
    else:
        figure(p, s, t, 'paham' if t > 22 else 'normal')
        phone(p, px, py, ang, t, 'loading')
        p.rect((330, 372, 506, 440), PANEL, CYAN, 2.4, 12)
        signal_bars(p, 348, 428, 1.1, 4)
        text(p, 456, 408, 'PENUH', 20, CYAN)
    return s
