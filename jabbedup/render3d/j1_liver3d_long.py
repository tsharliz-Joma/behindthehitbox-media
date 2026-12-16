"""Jabbed Up video 1, the liver shot: the 63 second TikTok cut. Scene: scenes/liver3d.js with long=1"""
import sys, math, os
os.environ.setdefault('BTH_BRAND', 'boxing')
os.environ.setdefault('BTH_HANDLE', '@jabbedup')
sys.path.insert(0, '/home/claude/three'); sys.path.insert(0, '/home/claude/vids')
from engine import *
from bx_parts import burst
import r3d
from j1_liver3d import gauge, vagus

DUR = 63.0
EXTRA = '&long=1'


def tag(c, label, x, y, a, colr=YELLOW, size=30):
    if a > 0:
        pill(c, label, x, y, size, colr, NAVY, a)


def overlay(c, t, info):
    handle(c)
    tau = info['tau']
    for h in info.get('hits', []):
        burst(c, h['s'][0], h['s'][1], prog(tau, h['t'], h['t'] + 0.45), 1.0)
    for b in info.get('blocks', []):
        burst(c, b['s'][0], b['s'][1], prog(tau, b['t'], b['t'] + 0.35), 0.5)
    tag(c, 'LIVER', info['lx'], info['ly'] + 150, window(t, 8.6, 13.6, 0.3), CORAL, 32)
    va = window(t, 13.6, 19.4, 0.3)
    vagus(c, t, info, prog(t, 13.8, 15.4), va)
    gauge(c, t, va, prog(t, 16.0, 16.9))
    # replay, slowed down
    ra = window(t, 23.5, 31.5, 0.25)
    if ra > 0:
        rrect(c, 70, 660, 230, 64, 32, fill(CORAL, ra))
        text_at(c, 'REPLAY  x0.25', 185, 703, 28, NAVY, ra, 'Nunito-900')
        tag(c, 'ELBOW UP', info['elbow'][0], info['elbow'][1] - 110, window(t, 24.2, 31.3, 0.3))
        tag(c, 'LIVER', info['lx'], info['ly'] + 140, window(t, 25.6, 31.3, 0.3), CORAL, 30)
    # the defence: elbow tight, the rip is blocked
    tag(c, 'ELBOW DOWN', info['elbow'][0], info['elbow'][1] - 110, window(t, 32.4, 39.3, 0.3))
    for b in info.get('blocks', []):
        tag(c, 'BLOCKED', b['s'][0], b['s'][1] + 120, window(tau, b['t'], b['t'] + 2.4, 0.2), MINT, 32)
    # the elbow lifts and it lands
    tag(c, 'ELBOW UP', info['elbow'][0], info['elbow'][1] - 110, window(t, 40.2, 43.8, 0.3))
    hook = 'The punch that drops pros *isn\'t to the head*.'
    if t < 3.0:
        caption(c, t, hook, 0.0, 3.0, cy=500, size=80, max_w=880, panel=None)
    if t >= 62.3:
        caption(c, t, hook, 62.3, DUR + 1, cy=500, size=80, max_w=880, panel=None, reveal_time=0.01)
    caption(c, t, 'It\'s a hook to the *right side*, just under the ribs.', 3.0, 8.4, cy=500)
    caption(c, t, 'That\'s where the *liver* sits, and it\'s packed with nerves.', 8.4, 13.6, cy=500)
    caption(c, t, 'Best guess: it trips the *vagus nerve* and blood pressure *drops*.', 13.6, 19.4, cy=500,
            sub='Doctors still debate the exact cause', size=62)
    caption(c, t, 'The legs give out, even when the fighter *wants to get up*.', 19.4, 23.5, cy=500)
    caption(c, t, 'Slowed down: it sneaks in low, *under the elbow*.', 23.5, 31.5, cy=500)
    caption(c, t, 'The defence: keep your right elbow *tight to your ribs*.', 31.5, 39.5, cy=500)
    caption(c, t, 'Lift that elbow for a split second and the liver is *wide open*.', 39.5, 47.0, cy=500)
    caption(c, t, 'In 2004 Bernard Hopkins stopped Oscar De La Hoya with *one left hook to the liver*.', 47.0, 55.0,
            cy=500, size=58, sub='"You want to get up, you just can\'t." De La Hoya, Sports Illustrated')
    caption(c, t, 'Head shot or body shot: *which scares you more?*', 55.0, 62.3, cy=500, panel=VIOLET,
            panel_a=1.0, color=NAVY, hl=WHITE)


HITS_OUT = [5.2, 19.6, 43.6]
EVENTS = [(h - 0.45, snd_whoosh(0.4, 0.3)) for h in HITS_OUT] + [(h, snd_thud(0.8)) for h in HITS_OUT]
EVENTS += [(25.9, snd_thud(0.5)), (34.5 - 0.45, snd_whoosh(0.4, 0.25)), (34.5, snd_thud(0.3))]
EVENTS += [(3.0, snd_pop()), (8.4, snd_pop()), (8.6, snd_buzz(0.12)), (13.6, snd_pop()), (14.0, snd_sparkle()),
           (16.0, snd_whistle(0.6, 0.25)), (19.4, snd_pop()), (23.5, snd_pop()), (23.6, snd_whoosh(0.6, 0.2)),
           (31.5, snd_pop()), (39.5, snd_pop()), (47.0, snd_pop()), (55.0, snd_pop(560)), (62.2, snd_whoosh())]

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'frames':
        times = [float(x) for x in sys.argv[2].split(',')]
        r3d.check3d('liver3d', overlay, times, '/home/claude/three/check/v1L', EXTRA)
    else:
        r3d.render3d('liver3d', overlay, DUR, sys.argv[1], EVENTS, EXTRA)
