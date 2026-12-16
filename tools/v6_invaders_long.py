"""Behind the Hitbox: the Space Invaders video, 63 second TikTok cut. The first 23.5 s are the original."""
import sys, math
from engine import *
import v6_invaders as V

DUR = 63.0


def scene(c, tt):
    """The original scene at time tt, without its captions."""
    keep = V.caption
    V.caption = lambda *a, **k: None
    try:
        V.draw(c, tt)
    finally:
        V.caption = keep


def notes(c, t, a, tempo):
    if a <= 0:
        return
    beat = int(t * tempo) % 4
    for i in range(4):
        on = i == beat
        x = 330 + i * 140
        circle(c, x, 1560, 40 if on else 30, fill(YELLOW if on else PANEL3, a))
    text_at(c, 'the march', 540, 1650, 30, MUTED, a, 'Nunito-900')


def coins(c, t, a):
    if a <= 0:
        return
    n = int(lerp(0, 18, smooth(prog(t, 39.6, 44.0))))
    for i in range(n):
        x = 380 + (i % 3) * 160
        y = 1240 - (i // 3) * 46
        rrect(c, x - 62, y - 22, 124, 44, 22, fill(YELLOW, a))
        rrect(c, x - 62, y - 22, 124, 14, 7, fill(WHITE, 0.35 * a))
    pill(c, '4,000,000,000', 540, 860, 44, YELLOW, NAVY, a * window(t, 44.2, 46.8, 0.2))


def draw(c, t):
    if t < 23.5:
        V.draw(c, t)
        return
    if t >= 62.3:
        V.draw(c, 0.0)
        return
    if t < 31.0:
        scene(c, 14.5 + (t - 23.5) * 0.5)
        notes(c, t, window(t, 23.5, 31.0, 0.3), lerp(2.0, 7.0, prog(t, 23.5, 31.0)))
    elif t < 39.0:
        scene(c, 18.3 + (t - 31.0) * 0.15)
        a = window(t, 31.0, 39.0, 0.3)
        pill(c, 'speed up: accident', 540, 1540, 34, CORAL, NAVY, a * window(t, 32.0, 39.0, 0.2))
        pill(c, 'drumbeat: accident', 540, 1640, 34, CORAL, NAVY, a * window(t, 33.2, 39.0, 0.2))
    elif t < 47.0:
        background(c, t)
        handle(c)
        a = window(t, 39.0, 47.0, 0.3)
        coins(c, t, a)
        bit(c, 540, 1470, 130, look=(0, -0.4), mood='o' if t > 44.2 else 'smile', phase=t,
            blink=blink_at(t, [41.0, 45.5]))
    elif t < 55.0:
        scene(c, 19.5 + (t - 47.0) * 0.28)
    else:
        scene(c, 23.3)

    caption(c, t, 'Even the music sped up: every step of the march played a *drumbeat*.', 23.5, 31.0, cy=480,
            size=60, sub='IEEE Spectrum')
    caption(c, t, 'Midway\'s Bill Adams said the speed up and the sound were *both accidents*.', 31.0, 39.0,
            cy=480, size=60)
    caption(c, t, 'It was a smash: by mid 1981, players had spent over *4 billion quarters* on it.', 39.0, 47.0,
            cy=480, size=60, sub='Steve Bloom\'s book Video Invaders, via IEEE Spectrum')
    caption(c, t, 'A hardware limit became the game\'s *heartbeat*.', 47.0, 55.0, cy=480)
    caption(c, t, 'What\'s your favourite *happy accident* in games?', 55.0, 62.3, cy=480, panel=VIOLET,
            panel_a=1.0, color=NAVY, hl=WHITE)


BASE = V.build_events()
EVENTS = [e for e in BASE if e[0] < 23.4]
_tt = 23.5
while _tt < 30.8:
    EVENTS.append((_tt, snd_tick(0.25)))
    _tt += 1.0 / lerp(2.0, 7.0, prog(_tt, 23.5, 31.0))
EVENTS += [(23.5, snd_pop()), (31.0, snd_pop()), (32.0, snd_buzz(0.1)), (33.2, snd_buzz(0.1)), (39.0, snd_pop()),
           (44.2, snd_ding(0.3, 1318)), (44.3, snd_sparkle()), (47.0, snd_pop()), (55.0, snd_pop(560)),
           (62.2, snd_whoosh())]

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'frames':
        for tt in [26.0, 30.0, 35.0, 42.0, 45.5, 51.0, 58.0, 62.6]:
            frame_png(draw, tt, f'/home/claude/vids/check/v6L_{tt:05.2f}.png')
    else:
        render(draw, DUR, sys.argv[1], EVENTS)
