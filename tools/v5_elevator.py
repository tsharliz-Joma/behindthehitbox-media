import sys, math, random
from engine import *

DUR = 27.0
SX0, SX1 = 150, 560          # shaft
SY0, SY1 = 720, 1440
CAR_W, CAR_H = 300, 300
CAR_BOTTOM, CAR_TOP = 1110, 760   # car top y positions
CX = (SX0 + SX1) / 2
CARD = (610, 770, 310, 420)       # x, y, w, h of the loading card


def car_y(t):
    if t < 14.4:
        return lerp(CAR_BOTTOM, CAR_TOP, smooth(prog(t, 0.0, 14.4)))
    if t < 26.2:
        return CAR_TOP
    return lerp(CAR_TOP, CAR_BOTTOM, smooth(prog(t, 26.2, 26.9)))


def doors_open(t):
    return window(t, 14.6, 25.9, 0.5)


def load_level(t):
    return smooth(prog(t, 8.6, 14.4))


def shaft(c, t, xray):
    rrect(c, SX0, SY0, SX1 - SX0, SY1 - SY0, 40, fill('#191C3C'))
    rrect(c, SX0, SY0, SX1 - SX0, SY1 - SY0, 40, stroke(MINT if xray > 0 else PANEL3, 5, 0.6 + 0.4 * xray,
                                                        dash=[18, 14] if xray > 0 else None, phase=-t * 40))
    for k, fy in enumerate((1290, 1010, 830)):
        c.drawLine(SX0 + 20, fy + 150, SX1 - 20, fy + 150, stroke(PANEL3, 4, 0.6))
    c.drawLine(CX, SY0 + 10, CX, car_y(t), stroke(MUTED, 5, 0.6))


def car(c, t):
    y = car_y(t)
    x = CX - CAR_W / 2
    rrect(c, x, y, CAR_W, CAR_H, 36, fill(PANEL3))
    rrect(c, x + 18, y + 18, CAR_W - 36, CAR_H - 36, 26, fill('#2B3270'))
    # Bit inside
    bob = 0.0
    mood = 'flat' if t < 14.4 else 'smile'
    look = (math.sin(t * 1.3) * 0.8, 0) if t < 8.4 else (0.7, 0)
    if 19.2 < t < 23.4:
        mood, look = 'flat', (0, 0)
    c.save()
    c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x + 18, y + 18, CAR_W - 36, CAR_H - 36), 26, 26), True)
    bit(c, CX + 20 * doors_open(t), y + CAR_H - 30 + bob, 150, look=look, mood=mood, phase=t,
        blink=blink_at(t, [1.4, 4.9, 6.6, 11.8, 17.3, 24.1]))
    # doors
    o = doors_open(t)
    dw = (CAR_W - 36) / 2
    for dx in (x + 18 - dw * o, x + 18 + dw + 3 + dw * o):
        rrect(c, dx, y + 18, dw - 3, CAR_H - 36, 18, fill('#9FB4FF', 0.16))
        rrect(c, dx, y + 18, dw - 3, CAR_H - 36, 18, stroke('#C9D3FF', 5, 0.7))
        rrect(c, dx + 14, y + 34, 16, 70, 8, fill(WHITE, 0.25))
    c.restore()


def floor_display(c, t):
    p = prog(t, 0.0, 14.4)
    floor = (1 if p < 0.45 else (2 if p < 0.97 else 3)) if t < 26.2 else 1
    pill(c, f'FLOOR {floor}', CX, SY0 - 40, 32, YELLOW, NAVY, 1.0)


def loading_card(c, t, a):
    if a <= 0:
        return
    x, y, w, h = CARD
    k = ease_out_back(prog(t, 8.6, 9.0))
    c.save(); c.translate(x + w / 2, y + h / 2); c.scale(lerp(0.8, 1, k), lerp(0.8, 1, k)); c.translate(-(x + w / 2), -(y + h / 2))
    rrect(c, x, y + 10, w, h, 34, fill('#0B0C1F', 0.5 * a))
    rrect(c, x, y, w, h, 34, fill(PANEL2, a))
    lv = load_level(t)
    text_at(c, 'LOADING' if lv < 0.999 else 'READY', x + w / 2, y + 60, 40, MINT if lv >= 0.999 else WHITE, a,
            'Fredoka-700')
    text_at(c, 'next area', x + w / 2, y + 100, 28, MUTED, a, 'Nunito-800')
    rrect(c, x + 28, y + 128, w - 56, 34, 17, fill(NAVY, a))
    rrect(c, x + 28, y + 128, max(34, (w - 56) * lv), 34, 17, fill(MINT, a))
    text_at(c, f'{int(lv * 100)}%', x + w / 2, y + 205, 34, WHITE, a, 'Nunito-900')
    # map pieces popping in
    rng = random.Random(5)
    for i in range(12):
        col_i, row_i = i % 4, i // 4
        px, py = x + 34 + col_i * 63, y + 240 + row_i * 58
        th = (i + 1) / 13
        pk = prog(lv, th - 0.06, th)
        if pk > 0:
            s = ease_out_back(pk)
            colr = [VIOLET, CORAL, MINT_D, PANEL3][rng.randrange(4)]
            c.save(); c.translate(px + 25, py + 22); c.scale(s, s); c.translate(-(px + 25), -(py + 22))
            rrect(c, px, py, 50, 44, 12, fill(colr, a))
            c.restore()
        else:
            rng.randrange(4)
    c.restore()


def loading_screen(c, t, a):
    if a <= 0:
        return
    x, y, w, h = 160, 760, 760, 520
    k = ease_out_back(prog(t, 19.3, 19.7))
    c.save(); c.translate(540, y + h / 2); c.scale(lerp(0.85, 1, k), lerp(0.85, 1, k)); c.translate(-540, -(y + h / 2))
    rrect(c, x, y + 12, w, h, 40, fill('#0B0C1F', 0.6 * a))
    rrect(c, x, y, w, h, 40, fill('#0E1030', a))
    text_at(c, 'LOADING', 540, y + 230, 70, WHITE, a, 'Fredoka-700')
    for i in range(3):
        ph = (t * 2.5 - i * 0.25) % 1
        circle(c, 500 + i * 40, y + 300, 10 + 5 * math.sin(ph * math.pi), fill(MINT, a * (0.4 + 0.6 * math.sin(ph * math.pi))))
    pill(c, 'MASS EFFECT 2 AND 3', 540, y + 420, 30, PANEL3, MUTED, a)
    c.restore()


def draw(c, t):
    background(c, t)
    handle(c)
    xray = window(t, 8.6, 19.0, 0.4)
    shaft(c, t, xray)
    car(c, t)
    floor_display(c, t)
    if xray > 0:
        pill(c, 'X RAY', CX, SY1 + 40, 30, MINT, NAVY, xray)
    loading_card(c, t, window(t, 8.6, 19.0, 0.3))
    if 3.2 < t < 8.4:
        a = window(t, 3.2, 8.4, 0.3)
        cx, cy = 765, 960
        circle(c, cx, cy, 70, fill(PANEL2, a))
        circle(c, cx, cy, 70, stroke(WHITE, 6, a))
        ang = t * 4
        c.drawLine(cx, cy, cx + math.cos(ang) * 50, cy + math.sin(ang) * 50, stroke(YELLOW, 8, a))
        c.drawLine(cx, cy, cx + math.cos(ang / 12) * 32, cy + math.sin(ang / 12) * 32, stroke(WHITE, 8, a))
        text_at(c, 'still riding...', cx, cy + 120, 32, MUTED, a, 'Nunito-800')
    loading_screen(c, t, window(t, 19.3, 23.4, 0.3))
    pa = 1 - window(t, 3.0, 26.4, 0.3)
    if pa > 0:
        px, py = 700, 840
        rrect(c, px, py, 150, 330, 40, fill(PANEL2, pa))
        lit = 1 if car_y(t) > 1000 else 2
        for i, n in enumerate(('3', '2', '1')):
            by = py + 70 + i * 95
            on = (n == '3')
            circle(c, px + 75, by, 34, fill(YELLOW if on else PANEL3, pa))
            text_at(c, n, px + 75, by + 14, 38, NAVY if on else WHITE, pa, 'Fredoka-700')

    hook = 'Those slow elevator rides were *secretly loading screens*.'
    if t < 3.0:
        caption(c, t, hook, 0.0, 3.0, cy=500, size=80, max_w=880, panel=None)
    if t >= 26.3:
        caption(c, t, hook, 26.3, DUR + 1, cy=500, size=80, max_w=880, panel=None, reveal_time=0.01)
    caption(c, t, 'In the first Mass Effect, elevator rides took *forever*.', 3.0, 8.4, cy=500)
    caption(c, t, 'Because while you rode, the game was *loading the next area*.', 8.4, 14.0, cy=500)
    caption(c, t, 'BioWare used them so you\'d *never see a loading screen*.', 14.0, 19.0, cy=500,
            sub='BioWare\'s Thomas Roy, quoted by Engadget')
    caption(c, t, 'Players hated the wait, so the sequels went *back to loading screens*.', 19.0, 23.5, cy=500)
    caption(c, t, 'Team elevator or team *loading screen*?', 23.5, 26.3, cy=500, panel=VIOLET, panel_a=1.0,
            color=NAVY, hl=WHITE)


EVENTS = [(0.0, snd_whistle(14.0, 0.05, 90, 120)), (3.0, snd_pop()), (5.0, snd_tick()), (6.0, snd_tick()),
          (7.0, snd_tick()), (8.4, snd_pop()), (8.6, snd_whoosh(0.4)), (14.0, snd_pop()),
          (14.4, snd_ding(0.3, 1318)), (14.6, snd_whoosh(0.5, 0.2)), (19.0, snd_pop()), (19.3, snd_buzz(0.15)),
          (23.5, snd_pop(560)), (26.0, snd_whoosh())]

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'frames':
        for tt in [0.0, 5.0, 10.0, 13.0, 16.0, 20.5, 24.5, 26.6, 26.95]:
            frame_png(draw, tt, f'/home/claude/vids/check/v5_{tt:05.2f}.png')
    else:
        render(draw, DUR, '/home/claude/vids/out/05 Mass Effect elevators.mp4', EVENTS)
