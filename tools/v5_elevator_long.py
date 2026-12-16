"""Behind the Hitbox: the Mass Effect elevators video, 63 second TikTok cut. The first 23.5 s are the original."""
import sys, math
from engine import *
import v5_elevator as V

DUR = 63.0


def bubble(c, x, y, text, a, colr=PANEL2, fg=WHITE, size=30):
    if a <= 0:
        return
    w = 30 + len(text) * size * 0.52
    rrect(c, x - w / 2, y - 40, w, 80, 34, fill(colr, a))
    p = skia.Path(); p.moveTo(x - 14, y + 38); p.lineTo(x - 34, y + 70); p.lineTo(x + 8, y + 38); p.close()
    c.drawPath(p, fill(colr, a))
    text_at(c, text, x, y + 11, size, fg, a, 'Nunito-900')


def timeline(c, t, a):
    """52 seconds against 14 seconds, as two bars filling at the same rate."""
    if a <= 0:
        return
    x, w = 140, 800
    for i, (label, secs, colr) in enumerate((('ORIGINAL', 52, CORAL), ('LEGENDARY EDITION', 14, MINT))):
        y = 820 + i * 230
        text_at(c, label, x, y - 24, 30, MUTED, a, 'Nunito-900', align='left')
        rrect(c, x, y, w, 70, 35, fill(PANEL2, a))
        run = min(secs, 52 * smooth(prog(t, 31.6, 37.0)))
        rrect(c, x, y, max(70, w * run / 52), 70, 35, fill(colr, a))
        if run >= secs - 0.01:
            pill(c, f'{secs} seconds', x + max(70, w * secs / 52) - (90 if secs == 52 else -110), y + 35, 32, YELLOW, NAVY, a)


def draw(c, t):
    if t < 23.5:
        V.draw(c, t)
        return
    background(c, t)
    handle(c)
    # 23.5 to 31: the rides had banter and the news
    a1 = window(t, 23.5, 31.0, 0.3)
    if a1 > 0:
        V.shaft(c, 9.0, 0); V.car(c, 9.0); V.floor_display(c, 9.0)
        bubble(c, 760, 860, 'so... nice weather', a1 * window(t, 24.4, 27.6, 0.2))
        bubble(c, 790, 1010, 'squad banter', a1 * window(t, 27.8, 30.8, 0.2), MINT, NAVY)
        if t > 25.0:
            rrect(c, 650, 1180, 290, 110, 30, fill(PANEL3, a1))
            text_at(c, 'NEWS', 795, 1222, 30, YELLOW, a1, 'Nunito-900')
            for i in range(3):
                h = 14 + 22 * abs(math.sin(t * 7 + i))
                rrect(c, 735 + i * 46, 1262 - h, 26, h, 8, fill(WHITE, 0.7 * a1))
    # 31 to 39: 52 seconds down to 14
    timeline(c, t, window(t, 31.0, 39.0, 0.3))
    # 39 to 47: skip once it has loaded
    a3 = window(t, 39.0, 47.0, 0.3)
    if a3 > 0:
        tt = lerp(0.0, 14.4, smooth(prog(t, 39.4, 43.0)))
        V.shaft(c, tt, 0); V.car(c, tt); V.floor_display(c, tt)
        sa = a3 * window(t, 41.0, 46.6, 0.2)
        if sa > 0:
            s = 1 + 0.06 * math.sin(t * 8)
            rrect(c, 640, 1150, 300 * s, 96 * s, 48, fill(YELLOW, sa))
            text_at(c, 'SKIP  >', 640 + 150 * s, 1150 + 62 * s, 40 * s, NAVY, sa, 'Fredoka-700')
    # 47 to 55: banter kept, just sooner
    a4 = window(t, 47.0, 55.0, 0.3)
    if a4 > 0:
        V.shaft(c, 9.0, 0); V.car(c, 9.0); V.floor_display(c, 9.0)
        bubble(c, 760, 880, 'still here!', a4 * window(t, 47.6, 54.6, 0.2), MINT, NAVY)
        pill(c, 'starts sooner', 790, 1060, 32, YELLOW, NAVY, a4 * window(t, 48.6, 54.6, 0.2))
    # 55 to 63: question, then back to the opening
    if t >= 55.0:
        V.shaft(c, 0.0, 0); V.car(c, 0.0); V.floor_display(c, 0.0)

    hook = 'Those slow elevator rides were *secretly loading screens*.'
    caption(c, t, 'On the way up, your squad would *chat* and news reports played.', 23.5, 31.0, cy=500,
            sub='Game Informer')
    caption(c, t, 'In the 2021 Legendary Edition, one Citadel ride went from *52 seconds to 14*.', 31.0, 39.0,
            cy=500, size=60, sub='BioWare\'s side by side demo, via RPG Site')
    caption(c, t, 'And once the next area has loaded, you can *skip* the rest.', 39.0, 47.0, cy=500)
    caption(c, t, 'BioWare kept the banter. It just *starts sooner* now.', 47.0, 55.0, cy=500)
    caption(c, t, 'Team elevator or team *loading screen*?', 55.0, 62.3, cy=500, panel=VIOLET, panel_a=1.0,
            color=NAVY, hl=WHITE)
    if t >= 62.3:
        caption(c, t, hook, 62.3, DUR + 1, cy=500, size=80, max_w=880, panel=None, reveal_time=0.01)


EVENTS = [e for e in V.EVENTS if e[0] < 23.4]
EVENTS += [(23.5, snd_pop()), (24.4, snd_pop(900, gain=0.25)), (27.8, snd_pop(900, gain=0.25)), (31.0, snd_pop()),
           (37.0, snd_ding(0.25, 1046)), (39.0, snd_pop()), (41.0, snd_click(0.4)), (43.0, snd_ding(0.3, 1318)),
           (47.0, snd_pop()), (55.0, snd_pop(560)), (62.2, snd_whoosh())]

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'frames':
        for tt in [26.0, 29.5, 36.0, 38.0, 44.0, 51.0, 58.0, 62.6]:
            frame_png(draw, tt, f'/home/claude/vids/check/v5L_{tt:05.2f}.png')
    else:
        render(draw, DUR, sys.argv[1], EVENTS)
