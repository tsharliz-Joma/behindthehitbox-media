"""Jabbed Up video 2, the jab, in 3D with the mannequins. Scene: scenes/jab3d.js"""
import sys, math, os
os.environ.setdefault('BTH_BRAND', 'boxing')
os.environ.setdefault('BTH_HANDLE', '@jabbedup')
sys.path.insert(0, '/home/claude/three'); sys.path.insert(0, '/home/claude/vids')
from engine import *
from bx_parts import burst
import r3d

DUR = 27.0
JABS_INTRO = [1.6, 4.0, 5.3, 6.6]
JABS_RANGE = [10.2, 11.9]
ONE_TWO = [(14.6, 15.0), (16.9, 17.3)]
FLURRY = [19.4, 20.1, 20.8, 21.5, 22.2, 22.9]
JABS = JABS_INTRO + JABS_RANGE + [a for a, _ in ONE_TWO] + FLURRY
CROSSES = [b for _, b in ONE_TWO]
EXTRA = '&jabs=' + ','.join(str(x) for x in JABS) + '&crosses=' + ','.join(str(x) for x in CROSSES)


def range_line(c, t, info, a):
    if a <= 0:
        return
    x0, y0 = info['aSh']; x1, y1 = info['oFace']
    k = ease_out(prog(t, 8.6, 9.3))
    ly = min(y0, y1) - 150
    xe = lerp(x0, x1, k)
    c.drawLine(x0, ly, xe, ly, stroke(YELLOW, 7, a, dash=[18, 12], phase=-t * 50))
    for i in range(7):
        tx = lerp(x0, x1, i / 6)
        if (tx - xe) * (x1 - x0) <= 0:
            c.drawLine(tx, ly - 16, tx, ly + 16, stroke(YELLOW, 5, a))
    c.drawLine(x0, ly + 20, x0, y0 - 20, stroke(YELLOW, 4, 0.5 * a, dash=[8, 8]))
    c.drawLine(x1, ly + 20, x1, y1 - 20, stroke(YELLOW, 4, 0.5 * a, dash=[8, 8]))
    pill(c, 'RANGE', (x0 + x1) / 2, ly - 44, 30, YELLOW, NAVY, a)


def counter(c, t, a):
    if a <= 0:
        return
    n = sum(1 for s in FLURRY if t >= s)
    shown = int(round(lerp(0, 30, n / len(FLURRY))))
    cx, cy = 540, 1660
    rrect(c, cx - 200, cy - 58, 400, 124, 36, fill(NAVY2, 0.95 * a))
    text_at(c, 'JABS THIS ROUND', cx, cy - 18, 24, MUTED, a, 'Nunito-900')
    text_at(c, str(shown), cx, cy + 46, 62, YELLOW, a, 'Fredoka-700')


def number_tag(c, t, label, x, y, start, colr):
    a = window(t, start, start + 0.7, 0.12)
    if a > 0:
        k = ease_out_back(prog(t, start, start + 0.2))
        circle(c, x, y - 90 * k, 34 * k, fill(colr, a))
        text_at(c, label, x, y - 90 * k + 13, 38 * k, NAVY, a, 'Fredoka-700')


def overlay(c, t, info):
    handle(c)
    for h in info.get('hits', []):
        burst(c, h['s'][0], h['s'][1], prog(t, h['t'], h['t'] + 0.35), 1.0 if h['kind'] == 2 else 0.6)
    range_line(c, t, info, window(t, 8.6, 13.4, 0.3))
    for s in JABS_INTRO[1:]:
        number_tag(c, t, '1', info['aL'][0], info['aL'][1], s - 0.05, YELLOW)
    for a, b in ONE_TWO:
        number_tag(c, t, '1', info['aL'][0], info['aL'][1], a - 0.05, YELLOW)
        number_tag(c, t, '2', info['aR'][0], info['aR'][1], b - 0.05, CORAL)
    counter(c, t, window(t, 19.0, 23.4, 0.3))
    hook = 'Coaches call this tiny punch *the most important one*.'
    if t < 3.0:
        caption(c, t, hook, 0.0, 3.0, cy=500, size=78, max_w=880, panel=None)
    if t >= 26.3:
        caption(c, t, hook, 26.3, DUR + 1, cy=500, size=78, max_w=880, panel=None, reveal_time=0.01)
    caption(c, t, 'The jab: a quick, straight punch with your *front hand*.', 3.0, 8.4, cy=500)
    caption(c, t, 'It *measures the distance*, like a range finder.', 8.4, 13.6, cy=500)
    caption(c, t, 'It *sets up* the big shots and keeps the other fighter *busy*.', 13.6, 19.0, cy=500,
            sub='1 is the jab. 2 is the cross.')
    caption(c, t, 'Many champions throw *20 to 35 jabs* every round.', 19.0, 23.5, cy=500,
            sub='CompuBox punch stats')
    caption(c, t, 'Who has the *best jab* you\'ve ever seen?', 23.5, 26.3, cy=500, panel=VIOLET,
            panel_a=1.0, color=NAVY, hl=WHITE)


EVENTS = [(s - 0.2, snd_whoosh(0.16, 0.18)) for s in JABS + CROSSES]
EVENTS += [(s, snd_thud(0.45)) for s in JABS] + [(s, snd_thud(0.75)) for s in CROSSES]
EVENTS += [(s, snd_tick(0.3)) for s in FLURRY]
EVENTS += [(3.0, snd_pop()), (8.4, snd_pop()), (8.7, snd_ding(0.18, 990)), (13.6, snd_pop()),
           (19.0, snd_pop()), (23.5, snd_pop(560)), (26.2, snd_whoosh())]

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'frames':
        times = [float(x) for x in sys.argv[2].split(',')]
        r3d.check3d('jab3d', overlay, times, '/home/claude/three/check/v2', EXTRA)
    else:
        r3d.render3d('jab3d', overlay, DUR, sys.argv[1], EVENTS, EXTRA)
