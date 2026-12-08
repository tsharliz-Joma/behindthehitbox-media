"""Render one Instagram Story card (1080 x 1920 JPEG) in the current BTH_STYLE.

python3 story_card.py fact "Mario was first called *Jumpman*." "Source: Nintendo" out.jpg
python3 story_card.py question "Hardest boss you've *ever beaten*?" "" out.jpg
python3 story_card.py pick "Which would you *rather play*?" "Open world|Linear story" out.jpg
"""
import sys, math
from PIL import Image
from engine import *
from engine import _lum

# Instagram covers the top ~250 px (profile bar) and bottom ~340 px (reply bar)
TOP_SAFE, BOTTOM_SAFE = 270, 1560


def pick_card(c, text, sub):
    """This or that: a short question and two options people answer with A or B."""
    background(c, 0.0)
    handle(c)
    pill(c, 'THIS OR THAT', W / 2, TOP_SAFE + 90, 40, CORAL, NAVY)
    a_txt, b_txt = [x.strip() for x in sub.split('|')]
    L = balanced(text, 74, 820)
    pad = 48
    bw, bh = L['width'] + pad * 2, L['height'] + pad * 2
    top = 600 - bh / 2
    rrect(c, W / 2 - bw / 2, top + 14, bw, bh, 48, fill('#0B0C1F', 0.45))
    rrect(c, W / 2 - bw / 2, top, bw, bh, 48, fill(PANEL, 0.96))
    draw_layout(c, L, W / 2, top + pad, WHITE, YELLOW, 1.0, 1.0)
    for i, (letter, txt, badge) in enumerate([('A', a_txt, YELLOW), ('B', b_txt, MINT)]):
        y = 790 + i * 250
        rrect(c, 140, y + 12, 800, 170, 44, fill('#0B0C1F', 0.45))
        rrect(c, 140, y, 800, 170, 44, fill(PANEL2, 0.97))
        circle(c, 236, y + 85, 54, fill(badge))
        text_at(c, letter, 236, y + 85 + 22, 62, NAVY, 1.0, 'Fredoka-700')
        T = balanced(txt, 58, 560)
        draw_layout(c, T, 330, y + 85 - T['height'] / 2, WHITE, YELLOW, 1.0, 1.0, align='left')
    circle(c, W / 2, 1000, 46, fill(CORAL))
    text_at(c, 'OR', W / 2, 1016, 40, NAVY, 1.0, 'Fredoka-700')
    bit(c, W / 2, 1440, 150, look=(0.0, -0.7), mood='smile')
    for i, (dx, dy) in enumerate([(-170, -150), (180, -170), (-130, -40), (160, -30)]):
        star(c, W / 2 + dx, 1440 + dy - 30, 20 + 6 * (i % 2), fill(YELLOW, 0.9), i * 0.5)
    pill(c, 'Reply A or B', W / 2, BOTTOM_SAFE - 20, 36, MINT, NAVY)


def card(c, kind, text, sub):
    if kind == 'pick':
        return pick_card(c, text, sub)
    background(c, 0.0)
    handle(c)
    label = 'QUICK SECRET' if kind == 'fact' else 'BIT ASKS'
    lab_bg = YELLOW if kind == 'fact' else VIOLET
    pill(c, label, W / 2, TOP_SAFE + 90, 40, lab_bg, NAVY)
    # main text card
    L = balanced(text, 82, 840)
    S = layout(sub, 32, 840, 'Nunito-800') if sub else None
    pad = 56
    bw = max(L['width'], S['width'] if S else 0) + pad * 2
    bh = L['height'] + pad * 2 + (S['height'] + 24 if S else 0)
    cy = 820
    top = cy - bh / 2
    rrect(c, W / 2 - bw / 2, top + 14, bw, bh, 52, fill('#0B0C1F', 0.45))
    rrect(c, W / 2 - bw / 2, top, bw, bh, 52, fill(PANEL, 0.96))
    light = _lum(PANEL) > 150
    draw_layout(c, L, W / 2, top + pad, WHITE, YELLOW, 1.0, 1.0, bg_light=light)
    if S:
        draw_layout(c, S, W / 2, top + pad + L['height'] + 24, MUTED, MINT, 1.0, 1.0, bg_light=light)
    # Bit
    by = 1430
    bit(c, W / 2, by, 190, look=(0.0, -0.6 if kind == 'fact' else 0.0), mood='smile' if kind == 'fact' else 'o',
        eyes=1.0 if kind == 'fact' else 1.15)
    for i, (dx, dy) in enumerate([(-200, -230), (210, -260), (-150, -70), (190, -60)]):
        star(c, W / 2 + dx, by + dy - 60, 22 + 6 * (i % 2), fill(YELLOW, 0.9), i * 0.5)
    if kind == 'question':
        pill(c, 'Reply to this story', W / 2, BOTTOM_SAFE - 20, 36, MINT, NAVY)
    else:
        pill(c, 'New video Tue, Thu and Sat at 7 pm', W / 2, BOTTOM_SAFE - 20, 32, PANEL2, WHITE)


if __name__ == '__main__':
    kind, text, sub, out = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
    png = out.rsplit('.', 1)[0] + '.png'
    frame_png(lambda c, t: card(c, kind, text, sub), 0.0, png)
    Image.open(png).convert('RGB').save(out, 'JPEG', quality=90)
    os.remove(png)
