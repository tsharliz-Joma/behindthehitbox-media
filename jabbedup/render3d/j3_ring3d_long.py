"""Jabbed Up video 3, the squared circle: the 63 second TikTok cut. Scene: scenes/ring3d.js with long=1"""
import sys, math, os
os.environ.setdefault('BTH_BRAND', 'boxing')
os.environ.setdefault('BTH_HANDLE', '@jabbedup')
sys.path.insert(0, '/home/claude/three'); sys.path.insert(0, '/home/claude/vids')
from engine import *
import r3d
from j3_ring3d import overlay as overlay27

DUR = 63.0
EXTRA = '&long=1'


def measure(c, t, info, a):
    if a <= 0:
        return
    (x0, y0), (x1, y1) = info['front']
    oy = 70
    c.drawLine(x0, y0 + oy, x1, y1 + oy, stroke(YELLOW, 6, a))
    for x, y in ((x0, y0), (x1, y1)):
        c.drawLine(x, y + oy - 18, x, y + oy + 18, stroke(YELLOW, 6, a))
    pill(c, f"{int(round(info['feet']))} FEET", (x0 + x1) / 2, (y0 + y1) / 2 + oy, 30, YELLOW, NAVY, a)


def overlay(c, t, info):
    if t < 23.5:
        # the 27 s cut's overlay, minus its question card and closing hook (those move to the end)
        overlay27(c, min(t, 23.49), info)
        return
    handle(c)
    measure(c, t, info, window(t, 24.0, 31.2, 0.3))
    ra = window(t, 33.4, 39.2, 0.3)
    if ra > 0:
        pill(c, '4 ROPES', min(max(info['ropes'][0], 170), 910), info['ropes'][1] - 40, 32, CORAL, NAVY, ra)
    sa = window(t, 40.4, 57.3, 0.3)
    if sa > 0:
        pill(c, 'SCRATCH', info['scratch'][0], info['scratch'][1] - 46, 30, YELLOW, NAVY, sa)
    ca = window(t, 47.4, 52.4, 0.25)
    if ca > 0:
        cx, cy = 540, 1660
        left = max(0, 38 - int(t - 47.4))
        rrect(c, cx - 200, cy - 58, 400, 124, 36, fill(NAVY2, 0.95 * ca))
        text_at(c, 'SECONDS TO GET BACK', cx, cy - 18, 24, MUTED, ca, 'Nunito-900')
        text_at(c, str(left), cx, cy + 46, 62, CORAL if left <= 35 else YELLOW, ca, 'Fredoka-700')
    hook = 'A boxing ring is *a square*. So why is it called a ring?'
    if t >= 62.3:
        caption(c, t, hook, 62.3, DUR + 1, cy=500, size=76, max_w=900, panel=None, reveal_time=0.01)
    caption(c, t, 'Today a pro ring can be anywhere from *16 to 24 feet* a side.', 23.5, 31.5, cy=500,
            sub='Set by each boxing commission')
    caption(c, t, 'Those two ropes from 1838? Today there are *four*.', 31.5, 39.5, cy=500,
            sub='US state boxing rules')
    caption(c, t, 'The old rules drew a line in the middle called *the scratch*.', 39.5, 47.0, cy=500,
            sub='London Prize Ring Rules')
    caption(c, t, 'Knocked down? You had 38 seconds to get back to it, or you *lost*.', 47.0, 52.5, cy=500,
            size=60, sub='30 seconds to rest, then 8 to reach the line')
    caption(c, t, 'That\'s where *"up to scratch"* comes from.', 52.5, 57.5, cy=500, sub='World Wide Words')
    caption(c, t, 'Big ring or small ring: *which suits your style?*', 57.5, 62.3, cy=500, panel=VIOLET,
            panel_a=1.0, color=NAVY, hl=WHITE)


EVENTS = [(3.0, snd_pop()), (3.2, snd_whoosh(0.6, 0.3)), (8.6, snd_pop()), (9.2, snd_buzz(0.1)),
          (13.6, snd_pop()), (19.4, snd_pop()), (19.8, snd_sparkle())]
EVENTS += [(14.4 + 0.25 * j, snd_click(0.4)) for j in range(4)]
EVENTS += [(15.6, snd_boing(0.3, 0.35)), (16.1, snd_boing(0.3, 0.35))]
EVENTS += [(0.05, snd_ding(0.25, 1320)), (0.3, snd_ding(0.25, 1320))]
EVENTS += [(23.5, snd_pop()), (24.4, snd_whoosh(0.8, 0.2)), (28.8, snd_whoosh(0.8, 0.2)), (31.5, snd_pop()),
           (32.6, snd_boing(0.3, 0.35)), (33.2, snd_boing(0.3, 0.35)), (39.5, snd_pop()), (39.9, snd_sparkle()),
           (47.0, snd_pop()), (52.5, snd_pop()), (57.5, snd_pop(560)), (62.2, snd_whoosh())]
EVENTS += [(47.4 + j, snd_tick(0.3)) for j in range(5)]

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'frames':
        times = [float(x) for x in sys.argv[2].split(',')]
        r3d.check3d('ring3d', overlay, times, '/home/claude/three/check/v3L', EXTRA)
    else:
        r3d.render3d('ring3d', overlay, DUR, sys.argv[1], EVENTS, EXTRA)
