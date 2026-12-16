import sys, math
from engine import *

DUR = 27.0
BX, BW, BH = 150, 780, 64
BAR1_Y, BAR2_Y = 800, 1010
BIT_X, BIT_BY, BIT_S = 540, 1290, 150
HITS = [2.3, 4.6, 5.6, 6.6, 15.0, 16.2]


def shown_hp(t):
    if t < 3.0:
        return 0.15 - 0.03 * prog(t, 2.3, 2.45)
    if t < 3.6:
        return lerp(0.12, 1.0, smooth(prog(t, 3.0, 3.6)))
    if t < 8.6:
        hp = 1.0
        for h in (4.6, 5.6, 6.6):
            hp -= 0.1 * prog(t, h, h + 0.15)
        return hp
    if t < 9.2:
        return lerp(0.7, 0.15, smooth(prog(t, 8.6, 9.2)))
    if t < 19.0:
        hp = 0.15
        for h, d in ((15.0, 0.04), (16.2, 0.04)):
            hp -= d * prog(t, h, h + 0.15)
        return hp
    if t < 26.3:
        return 0.07 + 0.02 * math.sin(t * 6)
    return lerp(0.07, 0.15, smooth(prog(t, 26.3, 26.8)))


def bar_color(hp):
    return MINT if hp > 0.5 else (YELLOW if hp > 0.25 else CORAL)


def bar(c, y, hp, a, label, real=False, t=0.0):
    if a <= 0:
        return
    text_at(c, label, BX, y - 22, 30, MUTED, a, 'Nunito-900', align='left')
    rrect(c, BX, y, BW, BH, BH / 2, fill(PANEL2, a))
    fw = max(BH, BW * hp)
    colr = MINT if real else bar_color(hp)
    pulse = 1.0 if hp > 0.25 or real else 0.75 + 0.25 * math.sin(t * 10)
    rrect(c, BX, y, fw, BH, BH / 2, fill(colr, a * pulse))
    rrect(c, BX + 16, y + 10, max(0, fw - 32) * 0.6, 12, 6, fill(WHITE, 0.3 * a))
    if not real:
        for i in range(1, 10):
            x = BX + BW * i / 10
            c.drawLine(x, y + 12, x, y + BH - 12, stroke(NAVY, 4, 0.45 * a))


def orb_and_impact(c, t):
    for h in HITS:
        if h - 0.5 < t < h:
            p = prog(t, h - 0.5, h)
            x = lerp(1000, BIT_X + 70, p)
            y = BIT_BY - 80 - 40 * math.sin(math.pi * p)
            circle(c, x, y, 26, fill(CORAL))
            circle(c, x + 14, y, 14, fill(CORAL, 0.4))
        if h <= t < h + 0.35:
            k = prog(t, h, h + 0.35)
            for i in range(6):
                ang = i * math.pi / 3 + 0.3
                r = 40 + 90 * k
                star(c, BIT_X + 70 + math.cos(ang) * r * 0.6, BIT_BY - 80 + math.sin(ang) * r * 0.6,
                     20 * (1 - k) + 4, fill(YELLOW, 1 - k), ang)


def draw(c, t):
    shake = 0.0
    for h in HITS:
        if h <= t < h + 0.2:
            shake = 10 * math.sin((t - h) * 90) * (1 - prog(t, h, h + 0.2))
    background(c, t)
    handle(c)
    c.save(); c.translate(shake, 0)

    hp = shown_hp(t)
    real_a = window(t, 9.4, 14.3, 0.35)
    bar(c, BAR1_Y, hp, 1.0, 'WHAT YOU SEE' if real_a > 0 else 'HEALTH', t=t)
    if real_a > 0:
        bar(c, BAR2_Y, 0.15 + 0.17 * ease_out(prog(t, 10.2, 11.2)), real_a, 'WHAT YOU REALLY HAVE', real=True, t=t)
        # bracket on the extra part
        ex = window(t, 11.2, 14.3, 0.3)
        if ex > 0:
            x0, x1 = BX + BW * 0.15, BX + BW * 0.32
            rrect(c, x0 - 4, BAR2_Y - 10, x1 - x0 + 8, BH + 20, 22, stroke(YELLOW, 5, ex, dash=[14, 10], phase=-t * 40))
            pill(c, 'hidden extra health', 690, BAR2_Y + BH / 2, 30, YELLOW, NAVY, ex)
    # equal chunks marker during setup
    eq = window(t, 3.8, 8.3, 0.3)
    if eq > 0:
        pill(c, 'every chunk looks the same', W / 2, BAR1_Y + BH + 60, 32, PANEL3, WHITE, eq)

    # Bit
    mood, eyes, look, sq = None, 1.0, (0.6, 0.0), 0.0
    if t < 3.0 or t > 26.3:
        mood, eyes, look = 'o', 1.2, (math.sin(t * 5), 0)
    for h in HITS:
        if h <= t < h + 0.4:
            sq = 0.35 * math.sin(math.pi * prog(t, h, h + 0.4))
            mood, eyes = 'o', 1.25
    if 16.7 < t < 19.0:
        mood, look = 'smile', (0, -0.2)
    hop = 0.0
    if 19.2 < t < 22.8:
        hop = abs(math.sin((t - 19.2) * math.pi * 1.7)) * 70
        mood = 'smile'
    bit(c, BIT_X, BIT_BY - hop, BIT_S, look=look, eyes=eyes, squash=sq if not hop else -0.08, mood=mood,
        phase=t, blink=blink_at(t, [1.2, 7.4, 12.5, 18.1, 24.6]))
    orb_and_impact(c, t)
    if 16.6 < t < 18.6:
        text_at(c, 'phew', BIT_X + 140, BIT_BY - 190, 44, MINT, window(t, 16.6, 18.6, 0.2), 'Fredoka-700')
    if 19.2 < t < 22.8:
        a = window(t, 19.2, 22.8, 0.2)
        for i, (dx, dy) in enumerate([(-150, -220), (140, -250), (-60, -320), (160, -120), (-170, -110)]):
            ph = t * 3 + i
            star(c, BIT_X + dx, BIT_BY + dy - hop * 0.3 + 10 * math.sin(ph), 22 + 8 * math.sin(ph * 1.3),
                 fill(YELLOW, a), ph * 0.4)
    c.restore()

    hook = 'That last sliver of health is *bigger than it looks*.'
    if t < 3.0:
        caption(c, t, hook, 0.0, 3.0, cy=540, size=80, max_w=880, panel=None)
    if t >= 26.3:
        caption(c, t, hook, 26.3, DUR + 1, cy=540, size=80, max_w=880, panel=None, reveal_time=0.01)
    caption(c, t, 'You\'d think every chunk of the bar is worth the *same*.', 3.0, 8.4, cy=540)
    caption(c, t, 'But in Assassin\'s Creed and Doom, the last chunk holds *extra health*.', 8.4, 14.0, cy=540)
    caption(c, t, 'So you *scrape through* fights you should have lost.', 14.0, 19.0, cy=540,
            sub='Shared by game developers in a 2017 thread on hidden mechanics')
    caption(c, t, 'Those clutch wins? The game was *quietly helping*.', 19.0, 23.5, cy=540)
    caption(c, t, 'Which game do you think *does this too*?', 23.5, 26.3, cy=540, panel=VIOLET, panel_a=1.0,
            color=NAVY, hl=WHITE)


EVENTS = [(h - 0.5, snd_whoosh(0.45, 0.25)) for h in HITS] + [(h, snd_thud(0.55)) for h in HITS]
EVENTS += [(3.0, snd_pop()), (3.1, snd_ding(0.2, 880)), (8.4, snd_pop()), (9.4, snd_whoosh(0.4)),
           (11.2, snd_ding(0.25, 1046)), (14.0, snd_pop()), (16.6, snd_pop(900, gain=0.3)), (19.0, snd_pop()),
           (19.25, snd_sparkle()), (23.5, snd_pop(560)), (26.2, snd_whoosh())]

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'frames':
        for tt in [0.0, 2.35, 5.0, 10.5, 12.5, 15.1, 17.5, 20.5, 24.5]:
            frame_png(draw, tt, f'/home/claude/vids/check/v4_{tt:05.2f}.png')
    else:
        render(draw, DUR, '/home/claude/vids/out/04 Health bar.mp4', EVENTS)
