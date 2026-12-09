"""Jabbed Up video 3, the squared circle, in 3D. Scene: scenes/ring3d.js"""
import sys, math, os
os.environ.setdefault('BTH_BRAND', 'boxing')
os.environ.setdefault('BTH_HANDLE', '@jabbedup')
sys.path.insert(0, '/home/claude/three'); sys.path.insert(0, '/home/claude/vids')
from engine import *
import r3d

DUR = 27.0


def overlay(c, t, info):
    handle(c)
    ya = window(t, 14.0, 19.4, 0.3)
    if ya > 0:
        bx, by = info['back']
        pill(c, '1838', bx, by - 40, 40, CORAL, NAVY, ya)
    la = window(t, 16.4, 19.4, 0.3)
    if la > 0:
        (x0, y0), (x1, y1) = info['front']
        k = ease_out(prog(t, 16.4, 16.9))
        xe, ye = lerp(x0, x1, k), lerp(y0, y1, k)
        oy = 70
        c.drawLine(x0, y0 + oy, xe, ye + oy, stroke(YELLOW, 6, la))
        for x, y in ((x0, y0), (x1, y1)):
            c.drawLine(x, y + oy - 18, x, y + oy + 18, stroke(YELLOW, 6, la))
        pill(c, '24 FEET', (x0 + x1) / 2, (y0 + y1) / 2 + oy, 30, YELLOW, NAVY, la)
    sa = window(t, 19.8, 23.4, 0.3)
    if sa > 0:
        pts = info['circ']
        p = skia.Path(); p.moveTo(*pts[0])
        for q in pts[1:]:
            p.lineTo(*q)
        c.drawPath(p, stroke(YELLOW, 7, 0.85 * sa, dash=[20, 14], phase=-t * 40))
        cx = sum(x for x, _ in pts) / len(pts); cy = max(y for _, y in pts)
        pill(c, 'the squared circle', cx, cy + 60, 32, YELLOW, NAVY, sa)
    hook = 'A boxing ring is *a square*. So why is it called a ring?'
    if t < 3.0:
        caption(c, t, hook, 0.0, 3.0, cy=500, size=76, max_w=900, panel=None)
    if t >= 26.3:
        caption(c, t, hook, 26.3, DUR + 1, cy=500, size=76, max_w=900, panel=None, reveal_time=0.01)
    caption(c, t, 'Early prize fights happened in a *rough circle* on the ground.', 3.0, 8.6, cy=500)
    caption(c, t, 'Fans crowded in, so the space kept *getting smaller*.', 8.6, 13.6, cy=500)
    caption(c, t, 'Then in 1838, new rules set a *square*: 24 feet a side, two ropes.', 13.6, 19.4, cy=500, size=62)
    caption(c, t, 'The shape changed. The name *stuck*.', 19.4, 23.5, cy=500)
    caption(c, t, 'What else has a name that *makes no sense*?', 23.5, 26.3, cy=500, panel=VIOLET,
            panel_a=1.0, color=NAVY, hl=WHITE)


EVENTS = [(3.0, snd_pop()), (3.2, snd_whoosh(0.6, 0.3)), (8.6, snd_pop()), (9.2, snd_buzz(0.1)),
          (13.6, snd_pop()), (19.4, snd_pop()), (19.8, snd_sparkle()), (23.5, snd_pop(560)), (26.2, snd_whoosh())]
EVENTS += [(14.4 + 0.25 * j, snd_click(0.4)) for j in range(4)]
EVENTS += [(15.6, snd_boing(0.3, 0.35)), (16.1, snd_boing(0.3, 0.35))]
EVENTS += [(0.05, snd_ding(0.25, 1320)), (0.3, snd_ding(0.25, 1320))]

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'frames':
        times = [float(x) for x in sys.argv[2].split(',')]
        r3d.check3d('ring3d', overlay, times, '/home/claude/three/check/v3')
    else:
        r3d.render3d('ring3d', overlay, DUR, sys.argv[1], EVENTS)
