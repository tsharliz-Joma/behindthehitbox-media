"""Jabbed Up video 1, the liver shot, in 3D with the mannequins. Scene: scenes/liver3d.js"""
import sys, math, os
os.environ.setdefault('BTH_BRAND', 'boxing')
os.environ.setdefault('BTH_HANDLE', '@jabbedup')
sys.path.insert(0, '/home/claude/three'); sys.path.insert(0, '/home/claude/vids')
from engine import *
from bx_parts import burst
import r3d

DUR = 27.0
HITS = [5.2, 19.6]
GX, GY, GR = 850, 820, 80


def gauge(c, t, a, drop):
    if a <= 0:
        return
    rrect(c, GX - GR - 26, GY - GR - 26, GR * 2 + 52, GR + 70, 34, fill(PANEL, 0.92 * a))
    for start, sweep, colr in [(180, 60, CORAL), (240, 60, YELLOW), (300, 60, MINT)]:
        p = skia.Path(); p.addArc(skia.Rect.MakeXYWH(GX - GR, GY - GR, GR * 2, GR * 2), start, sweep)
        c.drawPath(p, stroke(colr, 16, a, cap=False))
    ang = math.radians(lerp(-30, -158, ease_out(drop)) + 3 * math.sin(t * 20) * (1 - drop))
    c.drawLine(GX, GY, GX + math.cos(ang) * GR * 0.82, GY + math.sin(ang) * GR * 0.82, stroke(WHITE, 8, a))
    circle(c, GX, GY, 11, fill(WHITE, a))
    pill(c, 'BLOOD PRESSURE', GX, GY + 66, 22, PANEL3, WHITE, a)


def vagus(c, t, info, k, a):
    """Dashed nerve line from the liver up through the chest to the head, drawn on as k goes 0 to 1."""
    if a <= 0 or k <= 0:
        return
    P = [(info['lx'], info['ly']), tuple(info['chest']), tuple(info['neck']), tuple(info['head'])]
    pts = []
    for s in range(len(P) - 1):           # Catmull-Rom through the four points
        p0, p1, p2, p3 = P[max(0, s - 1)], P[s], P[s + 1], P[min(len(P) - 1, s + 2)]
        for i in range(12):
            u = i / 12
            pts.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u * u
                                   + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u ** 3) for j in range(2)))
    pts.append(P[-1])
    m = max(1, int((len(pts) - 1) * k))
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:m + 1]:
        p.lineTo(*q)
    c.drawPath(p, stroke(YELLOW, 9, a, dash=[22, 14], phase=-t * 60))
    circle(c, pts[m][0], pts[m][1], 12 if k < 1 else 16 + 3 * math.sin(t * 8), fill(YELLOW, a))


def overlay(c, t, info):
    handle(c)
    for h in info.get('hits', []):
        burst(c, h['s'][0], h['s'][1], prog(t, h['t'], h['t'] + 0.45), 1.0)
    pa = window(t, 8.6, 13.6, 0.3)
    if pa > 0:
        pill(c, 'LIVER', info['lx'], info['ly'] + 150, 32, CORAL, NAVY, pa)
    va = window(t, 13.6, 19.4, 0.3)
    vagus(c, t, info, prog(t, 13.8, 15.4), va)
    gauge(c, t, va, prog(t, 16.0, 16.9))
    hook = 'The punch that drops pros *isn\'t to the head*.'
    if t < 3.0:
        caption(c, t, hook, 0.0, 3.0, cy=500, size=80, max_w=880, panel=None)
    if t >= 26.3:
        caption(c, t, hook, 26.3, DUR + 1, cy=500, size=80, max_w=880, panel=None, reveal_time=0.01)
    caption(c, t, 'It\'s a hook to the *right side*, just under the ribs.', 3.0, 8.4, cy=500)
    caption(c, t, 'That\'s where the *liver* sits, and it\'s packed with nerves.', 8.4, 13.6, cy=500)
    caption(c, t, 'Best guess: it trips the *vagus nerve* and blood pressure *drops*.', 13.6, 19.4, cy=500,
            sub='Doctors still debate the exact cause', size=62)
    caption(c, t, 'The legs give out, even when the fighter *wants to get up*.', 19.4, 23.5, cy=500)
    caption(c, t, 'Head shot or body shot: *which scares you more?*', 23.5, 26.3, cy=500, panel=VIOLET,
            panel_a=1.0, color=NAVY, hl=WHITE)


EVENTS = [(h - 0.45, snd_whoosh(0.4, 0.3)) for h in HITS] + [(h, snd_thud(0.8)) for h in HITS]
EVENTS += [(3.0, snd_pop()), (8.4, snd_pop()), (8.6, snd_buzz(0.12)), (13.6, snd_pop()), (14.0, snd_sparkle()),
           (16.0, snd_whistle(0.6, 0.25)), (19.4, snd_pop()), (23.5, snd_pop(560)), (26.2, snd_whoosh())]

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'frames':
        times = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else [0.0, 4.9, 5.25, 6.0, 10.5, 15.0, 17.5, 19.65, 20.6, 24.5, 26.6]
        r3d.check3d('liver3d', overlay, times, '/home/claude/three/check/v1')
    else:
        r3d.render3d('liver3d', overlay, DUR, sys.argv[1], EVENTS)
