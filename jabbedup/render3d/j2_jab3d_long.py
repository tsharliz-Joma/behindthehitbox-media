"""Jabbed Up video 2, the jab: the 63 second TikTok cut. Scene: scenes/jab3d.js with long=1"""
import sys, math, os
os.environ.setdefault('BTH_BRAND', 'boxing')
os.environ.setdefault('BTH_HANDLE', '@jabbedup')
sys.path.insert(0, '/home/claude/three'); sys.path.insert(0, '/home/claude/vids')
from engine import *
from bx_parts import burst
import r3d
from j2_jab3d import JABS_INTRO, JABS_RANGE, ONE_TWO, FLURRY, range_line, counter, number_tag

DUR = 63.0
OFF = 8.0                       # after the replay the scene runs 8 s behind the output clock
# new shots, in output time
DOUBLES = [(33.0, 33.45), (35.6, 36.05), (37.9, 38.35), (59.6, 60.05)]
HOME = [41.0, 42.4, 44.2, 45.4]
HOLMES_J = [48.6, 49.3, 50.0, 51.6, 53.6]
HOLMES_X = [52.0]
CTA_J = [57.0]
CTA_X = [57.4]
NEW_J = [d[0] for d in DOUBLES] + HOME + HOLMES_J + CTA_J
NEW_J2 = [d[1] for d in DOUBLES]          # second jab of each double: starts from half way back
NEW_X = HOLMES_X + CTA_X
JABS = JABS_INTRO + JABS_RANGE + [a for a, _ in ONE_TWO] + FLURRY + [round(x - OFF, 3) for x in NEW_J]
CROSSES = [b for _, b in ONE_TWO] + [round(x - OFF, 3) for x in NEW_X]
EXTRA = ('&long=1&jabs=' + ','.join(str(x) for x in JABS) + '&jabs2=' + ','.join(str(round(x - OFF, 3)) for x in NEW_J2)
         + '&crosses=' + ','.join(str(x) for x in CROSSES))


def tag(c, label, x, y, a, colr=YELLOW, size=30):
    if a > 0:
        pill(c, label, x, y, size, colr, NAVY, a)


def overlay(c, t, info):
    handle(c)
    tau = info['tau']
    for h in info.get('hits', []):
        burst(c, h['s'][0], h['s'][1], prog(tau, h['t'], h['t'] + 0.35), 1.0 if h['kind'] == 2 else 0.6)
    # the first 23.5 s, as in the 27 s cut
    range_line(c, t, info, window(t, 8.6, 13.4, 0.3))
    for s in JABS_INTRO[1:]:
        number_tag(c, t, '1', info['aL'][0], info['aL'][1], s - 0.05, YELLOW)
    for a, b in ONE_TWO:
        number_tag(c, t, '1', info['aL'][0], info['aL'][1], a - 0.05, YELLOW)
        number_tag(c, t, '2', info['aR'][0], info['aR'][1], b - 0.05, CORAL)
    counter(c, t, window(t, 19.0, 23.4, 0.3))
    # replay, slowed down
    ra = window(t, 23.5, 31.5, 0.25)
    if ra > 0:
        rrect(c, 70, 660, 230, 64, 32, fill(CORAL, ra))
        text_at(c, 'REPLAY  x0.25', 185, 703, 28, NAVY, ra, 'Nunito-900')
        tag(c, 'SNAP BACK', info['aL'][0], info['aL'][1] - 110, window(t, 25.6, 31.2, 0.3))
    # new combos
    for a in NEW_J + NEW_J2:
        number_tag(c, t, '1', info['aL'][0], info['aL'][1], a - 0.05, YELLOW)
    for b in NEW_X:
        number_tag(c, t, '2', info['aR'][0], info['aR'][1], b - 0.05, CORAL)
    tag(c, 'DOUBLE', info['aL'][0], info['aL'][1] + 120, window(t, 32.6, 39.2, 0.3))
    tag(c, 'RIGHT HAND HOME', info['aR'][0], info['aR'][1] + 120, window(t, 40.2, 46.8, 0.3), MINT)
    sa = window(t, 48.0, 54.8, 0.3)
    if sa > 0:
        k = ease_out_back(prog(t, 48.0, 48.4))
        cx, cy = 540, 1660
        rrect(c, cx - 210, cy - 58, 420, 124, 36, fill(NAVY2, 0.95 * sa))
        text_at(c, 'FIRST PRO FIGHTS WON', cx, cy - 18, 24, MUTED, sa, 'Nunito-900')
        text_at(c, str(int(round(48 * ease_out(prog(t, 48.2, 50.2))))), cx, cy + 46, 62 * (0.6 + 0.4 * k), YELLOW, sa, 'Fredoka-700')
    hook = 'Coaches call this tiny punch *the most important one*.'
    if t < 3.0:
        caption(c, t, hook, 0.0, 3.0, cy=500, size=78, max_w=880, panel=None)
    if t >= 62.3:
        caption(c, t, hook, 62.3, DUR + 1, cy=500, size=78, max_w=880, panel=None, reveal_time=0.01)
    caption(c, t, 'The jab: a quick, straight punch with your *front hand*.', 3.0, 8.4, cy=500)
    caption(c, t, 'It *measures the distance*, like a range finder.', 8.4, 13.6, cy=500)
    caption(c, t, 'It *sets up* the big shots and keeps the other fighter *busy*.', 13.6, 19.0, cy=500,
            sub='1 is the jab. 2 is the cross.')
    caption(c, t, 'Many champions throw *20 to 35 jabs* every round.', 19.0, 23.5, cy=500,
            sub='CompuBox punch stats')
    caption(c, t, 'Slowed down: it shoots out straight and *snaps straight back*.', 23.5, 31.5, cy=500)
    caption(c, t, 'Double it up: *two jabs* with the same hand, no reset.', 31.5, 39.5, cy=500)
    caption(c, t, 'Keep your right hand *home*, glued to your chin.', 39.5, 47.0, cy=500)
    caption(c, t, 'Larry Holmes, often named the *best jab ever*, won his first 48 pro fights.', 47.0, 55.0,
            cy=500, size=60, sub='Boxing News, The Ring, BoxRec')
    caption(c, t, 'Double jab or the one two: *which do you throw more?*', 55.0, 62.3, cy=500, panel=VIOLET,
            panel_a=1.0, color=NAVY, hl=WHITE)


# sounds, in output time (the replay gets one soft thud per slowed jab)
J_OUT = JABS_INTRO + JABS_RANGE + [a for a, _ in ONE_TWO] + FLURRY + NEW_J + NEW_J2
X_OUT = [b for _, b in ONE_TWO] + NEW_X
EVENTS = [(s - 0.2, snd_whoosh(0.16, 0.18)) for s in J_OUT + X_OUT]
EVENTS += [(s, snd_thud(0.45)) for s in J_OUT] + [(s, snd_thud(0.75)) for s in X_OUT]
EVENTS += [(s, snd_tick(0.3)) for s in FLURRY]
EVENTS += [(23.5 + (j - 19.0) * 4, snd_thud(0.3)) for j in (19.4, 20.1, 20.8)]
EVENTS += [(3.0, snd_pop()), (8.4, snd_pop()), (8.7, snd_ding(0.18, 990)), (13.6, snd_pop()),
           (19.0, snd_pop()), (23.5, snd_pop()), (23.6, snd_whoosh(0.6, 0.2)), (31.5, snd_pop()),
           (39.5, snd_pop()), (47.0, snd_pop()), (48.2, snd_sparkle()), (55.0, snd_pop(560)), (62.2, snd_whoosh())]

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'frames':
        times = [float(x) for x in sys.argv[2].split(',')]
        r3d.check3d('jab3d', overlay, times, '/home/claude/three/check/v2L', EXTRA)
    else:
        r3d.render3d('jab3d', overlay, DUR, sys.argv[1], EVENTS, EXTRA)
