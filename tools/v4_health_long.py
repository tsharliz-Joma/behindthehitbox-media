"""Behind the Hitbox: the health bar video, 63 second TikTok cut. The first 23.5 s are the original video."""
import sys, math
from engine import *
import v4_health as V

DUR = 63.0
BX, BW, BH = V.BX, V.BW, V.BH
BIT_X, BIT_BY, BIT_S = V.BIT_X, V.BIT_BY, V.BIT_S


def bomb(c, t, a):
    """A plain bomb timer with an alarm clock that rings while the timer runs low."""
    if a <= 0:
        return
    x, y, w, h = 300, 860, 480, 230
    rrect(c, x, y, w, h, 40, fill(PANEL2, a))
    rrect(c, x + 30, y + 40, w - 60, h - 80, 26, fill(NAVY2, a))
    left = max(1, int(round(lerp(9, 1, smooth(prog(t, 31.4, 37.0))))))
    done = t > 37.2
    text_at(c, f'0:0{left}', x + w / 2, y + h / 2 + 40, 110, MINT if done else CORAL, a, 'Fredoka-700')
    for i, dx in enumerate((-60, 60)):
        c.drawLine(x + w / 2 + dx * 0.5, y, x + w / 2 + dx, y - 34, stroke(MUTED, 8, a))
    # alarm clock
    ring = 0 if done else math.sin(t * 40) * 8 * window(t, 32.5, 36.8, 0.2)
    cx, cy = 880, 1120
    circle(c, cx + ring, cy, 70, fill(YELLOW, a))
    circle(c, cx + ring, cy, 54, fill(NAVY, a))
    c.drawLine(cx + ring, cy, cx + ring, cy - 34, stroke(WHITE, 7, a))
    c.drawLine(cx + ring, cy, cx + ring + 26, cy + 8, stroke(WHITE, 7, a))
    for dx in (-50, 50):
        circle(c, cx + dx + ring * 1.4, cy - 68, 22, fill(YELLOW, a))
    if done:
        pill(c, 'DEFUSED', x + w / 2, y + h + 60, 34, MINT, NAVY, a * window(t, 37.2, 39.0, 0.15))


def enemy_bar(c, t, a):
    if a <= 0:
        return
    hp = 0.85
    hp -= 0.25 * smooth(prog(t, 40.0, 40.4)) + 0.25 * smooth(prog(t, 41.2, 41.6)) + 0.22 * smooth(prog(t, 42.4, 42.8))
    hp += 0.45 * smooth(prog(t, 43.6, 44.6))
    text_at(c, 'ENEMY IN A DUEL', BX, V.BAR1_Y - 22, 30, MUTED, a, 'Nunito-900', align='left')
    rrect(c, BX, V.BAR1_Y, BW, BH, BH / 2, fill(PANEL2, a))
    rrect(c, BX, V.BAR1_Y, max(BH, BW * hp), BH, BH / 2, fill(CORAL, a))
    ta = window(t, 43.6, 46.6, 0.25)
    if ta > 0:
        pill(c, '+ quietly topped up', 640, V.BAR1_Y + BH + 60, 32, YELLOW, NAVY, ta)


def draw(c, t):
    if t < 23.5:
        V.draw(c, t)
        return
    background(c, t)
    handle(c)
    mood, look, eyes, hop, sq = 'flat', (0.6, 0.0), 1.0, 0.0, 0.0
    # 23.5 to 31: barely made it
    a1 = window(t, 23.2, 31.0, 0.3)   # already fully on at 23.5, so no dip at the join
    if a1 > 0:
        V.bar(c, V.BAR1_Y, 0.06 + 0.02 * math.sin(t * 6), a1, 'HEALTH', t=t)
        pill(c, 'barely made it', W / 2, V.BAR1_Y + BH + 70, 34, CORAL, NAVY, a1 * window(t, 24.6, 31.0, 0.25))
        mood, look = 'o', (math.sin(t * 2), -0.2)
        for i in range(3):   # sweat
            k = ((t * 0.9 + i / 3) % 1.0)
            circle(c, BIT_X - 80 + 60 * i, BIT_BY - 170 + 140 * k, 12, fill(MINT, a1 * (1 - k)))
    # 31 to 39: bomb timer
    a2 = window(t, 31.0, 39.0, 0.3)
    bomb(c, t, a2)
    if a2 > 0:
        mood, look = ('smile', (0, -0.2)) if t > 37.2 else ('o', (0.4, -0.3))
        if t > 37.2:
            hop = abs(math.sin((t - 37.2) * math.pi * 1.7)) * 50
    # 39 to 47: enemy topped up
    a3 = window(t, 39.0, 47.0, 0.3)
    enemy_bar(c, t, a3)
    if a3 > 0:
        mood, look, eyes = ('o', (0.5, -0.4), 1.25) if t > 43.6 else ('flat', (0.6, -0.4), 1.0)
        if 39.6 < t < 43.0:
            for h in (40.0, 41.2, 42.4):
                if h <= t < h + 0.3:
                    sq = 0.25 * math.sin(math.pi * prog(t, h, h + 0.3))
    # 47 to 55: don't trust it
    a4 = window(t, 47.0, 55.0, 0.3)
    if a4 > 0:
        V.bar(c, V.BAR1_Y, 0.15 + 0.6 * (0.5 + 0.5 * math.sin(t * 2.2)), a4, 'HEALTH ?', t=t)
        text_at(c, '?', 985, V.BAR1_Y + 56, 90, YELLOW, a4 * (0.6 + 0.4 * math.sin(t * 5)), 'Fredoka-700')
        mood, look = 'smile', (-0.3, -0.2)
    # 55 to 63: question, then back to the opening
    if t >= 55.0:
        V.bar(c, V.BAR1_Y, 0.15 if t >= 62.3 else 0.07 + 0.02 * math.sin(t * 6), 1.0, 'HEALTH', t=t)
        mood, look = 'o', (math.sin(t * 5), 0)
    bit(c, BIT_X, BIT_BY - hop, BIT_S, look=look, eyes=eyes, squash=sq, mood=mood, phase=t,
        blink=blink_at(t, [27.2, 34.0, 41.0, 49.5, 57.8]))

    hook = 'That last sliver of health is *bigger than it looks*.'
    caption(c, t, 'Why? Designers want you to feel like you *barely made it*.', 23.5, 31.0, cy=540)
    caption(c, t, 'Keep Talking and Nobody Explodes does it too: distractions change with *how well you\'re doing*.',
            31.0, 39.0, cy=540, size=58, sub='Developer Ben Kane, via PC Gamer')
    caption(c, t, 'Shadow of Mordor even *tops up an enemy\'s health* mid duel, to make the fight more epic.',
            39.0, 47.0, cy=540, size=58)
    caption(c, t, 'The developers\' advice? *Don\'t trust* your health bar.', 47.0, 55.0, cy=540,
            sub='From Jennifer Scheurle\'s 2017 thread on hidden mechanics, via PC Gamer')
    caption(c, t, 'Which game do you think *does this too*?', 55.0, 62.3, cy=540, panel=VIOLET, panel_a=1.0,
            color=NAVY, hl=WHITE)
    if t >= 62.3:
        caption(c, t, hook, 62.3, DUR + 1, cy=540, size=80, max_w=880, panel=None, reveal_time=0.01)


EVENTS = [e for e in V.EVENTS if e[0] < 23.4]
EVENTS += [(23.5, snd_pop()), (24.6, snd_buzz(0.1)), (31.0, snd_pop()), (32.5, snd_buzz(0.12)), (34.0, snd_buzz(0.12)),
           (35.5, snd_buzz(0.12)), (37.2, snd_ding(0.25, 1046)), (37.3, snd_sparkle()), (39.0, snd_pop()),
           (40.0, snd_thud(0.4)), (41.2, snd_thud(0.4)), (42.4, snd_thud(0.4)), (43.6, snd_ding(0.2, 660)),
           (47.0, snd_pop()), (55.0, snd_pop(560)), (62.2, snd_whoosh())]

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'frames':
        for tt in [10.5, 26.0, 33.0, 37.8, 41.5, 44.5, 50.0, 58.0, 62.6]:
            frame_png(draw, tt, f'/home/claude/vids/check/v4L_{tt:05.2f}.png')
    else:
        render(draw, DUR, sys.argv[1] if len(sys.argv) > 1 else '/home/claude/vids/out/tiktok/04 Health bar TikTok.mp4', EVENTS)
