import sys, math
from engine import *

DUR = 27.0
COLS, ROWS = 6, 4
N = COLS * ROWS
GX0, GY0, GDX, GDY = 240, 780, 120, 96
ALIEN = 66
BIT_BY, BIT_S = 1400, 110

# kill order: bottom rows first, alternating sides
ORDER = []
for r in range(ROWS - 1, -1, -1):
    cols = [0, 5, 1, 4, 2, 3] if r % 2 else [5, 0, 4, 1, 3, 2]
    for cc in cols:
        ORDER.append(r * COLS + cc)
KILLS = [3.4 + i * (13.0 - 3.4) / 19 for i in range(20)] + [15.0, 17.0, 19.5, 21.8]
KILL_AT = {idx: KILLS[i] for i, idx in enumerate(ORDER)}
RESPAWN = 26.3


def alive_at(idx, t):
    return t < KILL_AT[idx] or t >= RESPAWN


def alive_count(t):
    return sum(1 for i in range(N) if alive_at(i, t))


def speed(t):
    n = max(1, alive_count(t))
    return min(800.0, 110.0 * (N / n) ** 0.85)


def amp(t):
    n = max(1, alive_count(t))
    return lerp(70, 150, 1 - n / N)


_ph = [0.0]


def phase(t):
    k = int(t * FPS)
    while len(_ph) <= k:
        i = len(_ph) - 1
        tt = i / FPS
        _ph.append(_ph[-1] + speed(tt) / (4 * amp(tt)) / FPS)
    return _ph[k] + speed(t) / (4 * amp(t)) * (t - k / FPS)


def tri(p):
    return 2 * abs(2 * (p - math.floor(p + 0.5))) - 1


def offset(t):
    return amp(t) * tri(phase(t) + 0.25)


_off = {}


def safe_offset(t):
    key = round(t, 4)
    if key not in _off:
        xs = [GX0 + (i % COLS) * GDX for i in range(N) if alive_at(i, t)] or [540]
        _off[key] = clamp(offset(t), 140 - min(xs), 900 - max(xs))
    return _off[key]


def alien_pos(idx, t):
    r, cc = divmod(idx, COLS)
    return GX0 + cc * GDX + safe_offset(t), GY0 + r * GDY


def alien(c, x, y, idx, t, a=1.0):
    r = idx // COLS
    body = CORAL if r % 2 == 0 else VIOLET
    shade = CORAL_D if r % 2 == 0 else '#7C63D9'
    bob = 4 * math.sin(t * 6 + idx)
    s = ALIEN
    rrect(c, x - s / 2, y - s / 2 + bob, s, s, s * 0.34, fill(shade, a))
    rrect(c, x - s / 2, y - s / 2 + bob, s, s - 7, s * 0.34, fill(body, a))
    for sx in (-1, 1):
        circle(c, x + sx * 13, y - 6 + bob, 9, fill(WHITE, a))
        circle(c, x + sx * 13 + 2, y - 4 + bob, 4.5, fill(NAVY, a))
    c.drawLine(x - 8, y + 16 + bob, x + 8, y + 16 + bob, stroke(NAVY, 4, a))


def next_victim(t):
    for idx in ORDER:
        if KILL_AT[idx] > t:
            return idx
    return None


def bit_x(t):
    if t < 3.3:
        return lerp(540, alien_pos(ORDER[0], 3.3)[0], smooth(prog(t, 2.6, 3.3)))
    v = next_victim(t)
    if v is None or t >= 22.2:
        return lerp(alien_pos(ORDER[-1], 21.8)[0], 540, smooth(prog(t, 22.2, 23.0))) if t < 26.2 else \
            lerp(540, 540, 1)
    return alien_pos(v, t)[0]


def draw(c, t):
    background(c, t)
    handle(c)
    card_a = window(t, 8.6, 14.2, 0.35)
    dim = 1 - 0.85 * card_a
    for idx in range(N):
        if alive_at(idx, t):
            x, y = alien_pos(idx, t)
            k = prog(t, RESPAWN, RESPAWN + 0.4) if t >= RESPAWN else 1.0
            alien(c, x, y, idx, t, dim * k)
        kt = KILL_AT[idx]
        if kt <= t < kt + 0.35:
            x, y = alien_pos(idx, kt)
            k = prog(t, kt, kt + 0.35)
            for i in range(6):
                ang = i * math.pi / 3
                star(c, x + math.cos(ang) * 50 * k, y + math.sin(ang) * 50 * k, 18 * (1 - k) + 3,
                     fill(YELLOW, (1 - k) * dim), ang)
        if kt - 0.25 <= t < kt:
            x, y = alien_pos(idx, kt)
            p = prog(t, kt - 0.25, kt)
            py = lerp(BIT_BY - BIT_S - 20, y, p)
            rrect(c, x - 7, py - 22, 14, 44, 7, fill(MINT, dim))

    bx = bit_x(t)
    mood = 'o' if 14.0 < t < 21.8 else ('smile' if 21.8 <= t < 26.2 else None)
    bit(c, bx, BIT_BY, BIT_S, look=(0, -1), mood=mood, phase=t, eyes=1.2 if mood == 'o' else 1.0,
        blink=blink_at(t, [2.0, 9.9, 24.3]))
    if 21.8 < t < 25.0:
        a = window(t, 21.8, 25.0, 0.2)
        for i, (dx, dy) in enumerate([(-120, -200), (110, -230), (-40, -280), (140, -110), (-150, -100)]):
            ph = t * 3 + i
            star(c, bx + dx, BIT_BY + dy + 10 * math.sin(ph), 20 + 7 * math.sin(ph * 1.3), fill(YELLOW, a), ph * 0.4)

    # speed meter
    sp_a = window(t, 3.4, 21.9, 0.3)
    if sp_a > 0 and card_a < 0.5:
        frac = clamp((speed(t) - 110) / (800 - 110))
        text_at(c, 'ALIEN SPEED', 150, 704, 28, MUTED, sp_a * (1 - card_a), 'Nunito-900', align='left')
        rrect(c, 370, 684, 400, 26, 13, fill(PANEL2, sp_a * (1 - card_a)))
        rrect(c, 370, 684, max(26, 400 * frac), 26, 13, fill(YELLOW if frac < 0.6 else CORAL, sp_a * (1 - card_a)))

    # processor card
    if card_a > 0:
        n = alive_count(t)
        x, y, w, h = 170, 840, 740, 330
        k = ease_out_back(prog(t, 8.6, 9.0))
        c.save(); c.translate(540, y + h / 2); c.scale(lerp(0.85, 1, k), lerp(0.85, 1, k)); c.translate(-540, -(y + h / 2))
        rrect(c, x, y + 10, w, h, 40, fill('#0B0C1F', 0.5 * card_a))
        rrect(c, x, y, w, h, 40, fill(PANEL2, card_a))
        text_at(c, 'THE PROCESSOR, EVERY FRAME', 540, y + 60, 32, MUTED, card_a, 'Nunito-900')
        text_at(c, 'Aliens to draw', x + 40, y + 130, 40, WHITE, card_a, 'Fredoka-700', align='left')
        rrect(c, x + 40, y + 150, w - 80, 34, 17, fill(NAVY, card_a))
        rrect(c, x + 40, y + 150, max(34, (w - 80) * n / N), 34, 17, fill(VIOLET, card_a))
        text_at(c, 'Time per frame', x + 40, y + 240, 40, WHITE, card_a, 'Fredoka-700', align='left')
        rrect(c, x + 40, y + 260, w - 80, 34, 17, fill(NAVY, card_a))
        rrect(c, x + 40, y + 260, max(34, (w - 80) * (0.15 + 0.85 * n / N)), 34, 17, fill(MINT, card_a))
        c.restore()

    hook = 'The hardest part of Space Invaders was a *hardware accident*.'
    if t < 3.0:
        caption(c, t, hook, 0.0, 3.0, cy=480, size=78, max_w=900, panel=None)
    if t >= 26.3:
        caption(c, t, hook, 26.3, DUR + 1, cy=480, size=78, max_w=900, panel=None, reveal_time=0.01)
    caption(c, t, 'In 1978, the aliens *sped up* as you shot them down.', 3.0, 8.4, cy=480)
    caption(c, t, 'Nobody planned it. Fewer aliens to draw meant the processor ran *faster*.', 8.4, 14.0, cy=480)
    caption(c, t, 'Instead of fixing it, the team *kept it*.', 14.0, 19.0, cy=480,
            sub='Space Invaders history: IEEE Spectrum and Wikipedia')
    caption(c, t, 'That accident made the last alien the *scariest one*.', 19.0, 23.5, cy=480)
    caption(c, t, 'What\'s your favourite *happy accident* in games?', 23.5, 26.3, cy=480, panel=VIOLET,
            panel_a=1.0, color=NAVY, hl=WHITE)


def build_events():
    ev = []
    # marching thumps, faster as aliens fall
    p_prev = 0.0
    t = 0.0
    step = 0
    while t < 22.0:
        p = phase(t)
        if int(p * 4) != int(p_prev * 4):
            ev.append((t, snd_thud(0.28 if step % 2 else 0.22)))
            step += 1
        p_prev = p
        t += 1 / 240
    for kt in KILLS:
        ev.append((kt - 0.25, snd_pop(1400, 0.08, 0.18)))
        ev.append((kt, snd_click(0.3)))
    ev += [(3.0, snd_pop()), (8.4, snd_pop()), (8.6, snd_whoosh(0.4)), (14.0, snd_pop()), (19.0, snd_pop()),
           (21.85, snd_sparkle()), (23.5, snd_pop(560)), (26.2, snd_whoosh())]
    return ev


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'frames':
        for tt in [0.0, 5.0, 7.9, 10.5, 13.0, 16.0, 20.0, 23.0, 26.8]:
            frame_png(draw, tt, f'/home/claude/vids/check/v6_{tt:05.2f}.png')
    else:
        render(draw, DUR, '/home/claude/vids/out/06 Space Invaders accident.mp4', build_events())
