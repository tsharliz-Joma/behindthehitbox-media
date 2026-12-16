"""Shared drawings for the boxing page: gloves and top down fighters."""
import math
from engine import *


def glove(c, x, y, s, rot=0.0, body=CORAL, shade=CORAL_D, a=1.0):
    """A boxing glove seen from the side, knuckles pointing along +x before rotation."""
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    rrect(c, -s * 0.98, -s * 0.36, s * 0.52, s * 0.72, s * 0.12, fill(CREAM, a))
    rrect(c, -s * 0.8, -s * 0.36, s * 0.12, s * 0.72, s * 0.03, fill(shade, a))
    rrect(c, -s * 0.56, -s * 0.55, s * 1.12, s * 1.1, s * 0.5, fill(shade, a))
    rrect(c, -s * 0.56, -s * 0.55, s * 1.12, s * 1.03, s * 0.5, fill(body, a))
    rrect(c, -s * 0.36, -s * 0.74, s * 0.64, s * 0.36, s * 0.18, fill(shade, a))
    rrect(c, -s * 0.34, -s * 0.74, s * 0.6, s * 0.31, s * 0.15, fill(body, a))
    rrect(c, s * 0.02, -s * 0.38, s * 0.32, s * 0.1, s * 0.05, fill(WHITE, 0.35 * a))
    c.restore()


def fighter_top(c, x, y, facing, lead_ext=0.0, rear_ext=0.0, gloves=CORAL, gloves_d=CORAL_D,
                body=PANEL3, head='#8B7BA0', a=1.0, lean=0.0, size=1.5):
    """A fighter from above. facing = +1 (right) or -1 (left). *_ext = punch distance in local units."""
    c.save()
    c.translate(x + lean * facing, y)
    c.scale(facing * size, size)
    c.drawOval(skia.Rect.MakeXYWH(-46, -88, 92, 176), fill('#0B0C1F', 0.35 * a))
    lx, ly = 70 + lead_ext, -44
    rx, ry = 56 + rear_ext, 40
    c.drawLine(0, -56, lx - 20, ly, stroke(body, 26, a))
    c.drawLine(0, 56, rx - 20, ry, stroke(body, 26, a))
    c.drawOval(skia.Rect.MakeXYWH(-40, -84, 80, 168), fill(body, a))
    circle(c, 10, 0, 38, fill(head, a))
    poly(c, [(44, -10), (60, 0), (44, 10)], fill(head, a))
    circle(c, 2, -12, 9, fill(WHITE, 0.25 * a))
    circle(c, lx, ly, 30, fill(gloves_d, a))
    circle(c, lx - 3, ly - 3, 27, fill(gloves, a))
    circle(c, rx, ry, 30, fill(gloves_d, a))
    circle(c, rx - 3, ry - 3, 27, fill(gloves, a))
    c.restore()


def burst(c, x, y, k, size=1.0, colour=YELLOW):
    """Impact stars spreading out as k goes 0 to 1."""
    if k <= 0 or k >= 1:
        return
    for i in range(7):
        ang = i * 2 * math.pi / 7 + 0.4
        r = (30 + 110 * k) * size
        star(c, x + math.cos(ang) * r, y + math.sin(ang) * r, (24 * (1 - k) + 5) * size, fill(colour, 1 - k), ang)


def punch_ext(t, start, out=0.11, back=0.2, reach=1.0):
    """0 to 1 to 0 shape of a snappy punch thrown at `start`."""
    if t < start or t > start + out + back:
        return 0.0
    if t < start + out:
        return reach * ease_out(prog(t, start, start + out))
    return reach * (1 - ease_in(prog(t, start + out, start + out + back)))
