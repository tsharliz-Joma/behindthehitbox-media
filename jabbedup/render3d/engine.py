"""Tiny 2D motion graphics engine for Behind the Hitbox drafts (Skia + ffmpeg)."""
import math, subprocess, wave, os
import numpy as np
import skia

W, H, FPS = 1080, 1920, 30
SR = 44100

NAVY = '#141633'; NAVY2 = '#1B1E42'; PANEL = '#232750'; PANEL2 = '#2E3366'; PANEL3 = '#3A4080'
MINT = '#5EF2C2'; MINT_D = '#2FBF94'; CORAL = '#FF7A6B'; CORAL_D = '#D9544A'
YELLOW = '#FFD166'; YELLOW_D = '#E0AE3C'; VIOLET = '#A78BFA'; WHITE = '#F7F7FB'; MUTED = '#8B8FB8'

# ---------- styles ----------
# BTH_STYLE picks the look: flat (default), pixel, doodle or chalk. Scenes stay the same.
STYLE = os.environ.get('BTH_STYLE', 'flat')
INK = '#2A2A3A'
REMAP = {
    'doodle': {NAVY: INK, NAVY2: '#F3ECDD', PANEL: '#FFFFFF', PANEL2: '#EFE6D2', PANEL3: '#E3D6BC',
               MINT: '#7FE3C4', MINT_D: '#4FC4A0', CORAL: '#FF8C7A', CORAL_D: '#E06A58', YELLOW: '#FFD36E',
               YELLOW_D: '#E7B54A', VIOLET: '#B9A6FF', WHITE: '#FFFFFF', MUTED: '#7A7488', '#0B0C1F': INK,
               '#191C3C': '#ECE3D0', '#0E1030': '#ECE3D0', '#2B3270': '#DCE8F5', '#5B54C9': '#B5A3F7',
               '#6A72A8': '#8D8699', '#9FB4FF': '#BFD4FF', '#C9D3FF': INK, '#4A43B0': '#8F80E3',
               '#7C63D9': '#9F88F2', '#2A2F6B': '#FFFFFF'},
    'chalk': {NAVY: '#1E2B26', NAVY2: '#2B3D35', PANEL: '#2F443B', PANEL2: '#3A5247', PANEL3: '#4A6457',
              MINT: '#9BE8C8', MINT_D: '#6FC7A5', CORAL: '#F6A190', CORAL_D: '#D9806F', YELLOW: '#F5E08A',
              YELLOW_D: '#D8C26A', VIOLET: '#C6B4F7', WHITE: '#F2F2EA', MUTED: '#A9B8AF', '#0B0C1F': '#141E1A',
              '#191C3C': '#2B3D35', '#0E1030': '#1E2B26', '#2B3270': '#355047', '#5B54C9': '#A99AE6',
              '#6A72A8': '#C9D3CB', '#9FB4FF': '#CFE3FF', '#C9D3FF': '#F2F2EA', '#4A43B0': '#8F80D8',
              '#7C63D9': '#A08BE6', '#2A2F6B': '#3E5A4E'},
    'pixel': {NAVY: '#0B0B1E', NAVY2: '#15153A', PANEL: '#1F1F4A', PANEL2: '#2A2A66', PANEL3: '#3B3B88',
              MINT: '#38F2A0', MINT_D: '#14B874', CORAL: '#FF4F6A', CORAL_D: '#C9304A', YELLOW: '#FFE14D',
              YELLOW_D: '#D9B624', VIOLET: '#9B7BFF', MUTED: '#8E8EC2', '#2A2F6B': '#24246A'},
}
REMAP = {k: {a.upper(): b for a, b in v.items()} for k, v in REMAP.items()}
# darker text colours so words stay readable on paper
TEXT_ON_LIGHT = {WHITE: INK, YELLOW: '#E0662E', MINT: '#23966F', CORAL: '#D64F3C', VIOLET: '#7A5CE0',
                 MUTED: '#7A7488', NAVY: INK}
FONT_MAP = {
    'pixel': {'Fredoka-600': 'Jersey10-400', 'Fredoka-700': 'Jersey10-400', 'Nunito-700': 'Jersey10-400',
              'Nunito-800': 'Jersey10-400', 'Nunito-900': 'Jersey10-400'},
    'doodle': {'Fredoka-600': 'PatrickHand-400', 'Fredoka-700': 'PatrickHand-400',
               'Nunito-700': 'PatrickHand-400', 'Nunito-800': 'PatrickHand-400', 'Nunito-900': 'PatrickHand-400'},
    'chalk': {'Fredoka-600': 'CabinSketch-700', 'Fredoka-700': 'CabinSketch-700',
              'Nunito-700': 'PatrickHand-400', 'Nunito-800': 'PatrickHand-400', 'Nunito-900': 'PatrickHand-400'},
}
FONT_SCALE = {'pixel': 1.25, 'doodle': 1.12, 'chalk': 1.0}
# ---------- brands ----------
# BTH_BRAND picks the page: hitbox (Behind the Hitbox, default) or boxing (the boxing page).
# BTH_HANDLE overrides the handle shown at the top of every frame.
BRAND = os.environ.get('BTH_BRAND', 'hitbox')
BRANDS = {
    'hitbox': {'handle': '@behindthehitbox', 'remap': {}},
    'boxing': {'handle': '@boxing', 'remap': {
        NAVY: '#1A1320', NAVY2: '#23192C', PANEL: '#2C2036', PANEL2: '#3B2B48', PANEL3: '#4C3A5C',
        MINT: '#52E0C4', MINT_D: '#2FB59C', CORAL: '#FF4D5E', CORAL_D: '#C9303F', YELLOW: '#FFC845',
        YELLOW_D: '#D9A22A', VIOLET: '#C59BFF', MUTED: '#A898B4', '#2A2F6B': '#3D2448',
        '#0B0C1F': '#0D0911', '#191C3C': '#241A2E', '#0E1030': '#160F1C', '#2B3270': '#3A2A4C'}},
}
BRAND_CFG = BRANDS.get(BRAND, BRANDS['hitbox'])
HANDLE = os.environ.get('BTH_HANDLE', BRAND_CFG['handle'])
BRAND_REMAP = {a.upper(): b for a, b in BRAND_CFG['remap'].items()}
FRAME = 0          # current frame, used for the hand drawn line boil
DEFER = []         # pixel style: text drawn crisp after the scene is pixelated
_FLUSH = False

FONTDIR = '/home/claude/fonts'
TF = {k: skia.Typeface.MakeFromFile(f'{FONTDIR}/{k}.ttf') for k in
      ['Fredoka-600', 'Fredoka-700', 'Nunito-700', 'Nunito-800', 'Nunito-900']}
for _k in ['Jersey10-400', 'PatrickHand-400', 'CabinSketch-700']:
    if os.path.exists(f'{FONTDIR}/{_k}.ttf'):
        TF[_k] = skia.Typeface.MakeFromFile(f'{FONTDIR}/{_k}.ttf')
TF['mono'] = skia.Typeface.MakeFromFile('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf')
_fonts = {}


def font(name, size):
    name = FONT_MAP.get(STYLE, {}).get(name, name)
    size = size * FONT_SCALE.get(STYLE, 1.0) if name != 'mono' else size
    key = (name, round(size, 1))
    if key not in _fonts:
        f = skia.Font(TF[name], size)
        f.setEdging(skia.Font.Edging.kAntiAlias)
        f.setSubpixel(True)
        _fonts[key] = f
    return _fonts[key]


# ---------- maths ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def prog(t, a, b):
    if b <= a:
        return 1.0 if t >= b else 0.0
    return clamp((t - a) / (b - a))


def lerp(a, b, x):
    return a + (b - a) * x


def ease_out(x):
    return 1 - (1 - x) ** 3


def ease_in(x):
    return x ** 3


def smooth(x):
    return x * x * (3 - 2 * x)


def ease_out_back(x, s=1.7):
    x -= 1
    return x * x * ((s + 1) * x + s) + 1


def window(t, a, b, fade=0.25):
    """Alpha for something visible between a and b with fades."""
    if t < a or t > b:
        return 0.0
    return min(prog(t, a, a + fade), 1 - prog(t, b - fade, b))


# ---------- paint ----------
def _map(h):
    """Style colours win; in the flat look the brand palette applies."""
    if STYLE in REMAP:
        return REMAP[STYLE].get(h.upper(), h)
    return BRAND_REMAP.get(h.upper(), h)


def col(h, a=1.0):
    h = _map(h)
    h = h.lstrip('#')
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(255 * clamp(a)))


def fill(h, a=1.0):
    return skia.Paint(Color=col(h, a), AntiAlias=True, Style=skia.Paint.kFill_Style)


def _lum(h):
    h = _map(h).lstrip('#')
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return 0.299 * r + 0.587 * g + 0.114 * b


def tcol(h, bg_light=None):
    """Text colour: on light paper (doodle), swap light text for darker ink tones."""
    if bg_light is None:
        bg_light = STYLE == 'doodle'
    if bg_light and STYLE == 'doodle':
        return TEXT_ON_LIGHT.get(h.upper() if h.startswith('#') else h, h)
    return h


def _defer(fn, c, *a, **k):
    """Pixel style: remember text calls with their transform, draw them after pixelating."""
    if STYLE == 'pixel' and not _FLUSH:
        DEFER.append((fn, c.getTotalMatrix(), a, k))
        return True
    return False


def stroke(h, w, a=1.0, dash=None, phase=0.0, cap=True):
    p = skia.Paint(Color=col(h, a), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w)
    if cap:
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    if dash:
        p.setPathEffect(skia.DashPathEffect.Make(dash, phase))
    return p


def _outline(paint):
    """Doodle and chalk styles: a wobbly hand drawn edge around solid fills."""
    if STYLE not in ('doodle', 'chalk') or paint.getStyle() != skia.Paint.kFill_Style:
        return None
    a = paint.getAlphaf()
    if a < 0.55:
        return None
    ink = INK if STYLE == 'doodle' else '#F2F2EA'
    o = skia.Paint(Color=col(ink, a * (1.0 if STYLE == 'doodle' else 0.85)),
                   AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5 if STYLE == 'doodle' else 4)
    o.setStrokeJoin(skia.Paint.kRound_Join)
    o.setPathEffect(skia.DiscretePathEffect.Make(14, 2.0 if STYLE == 'doodle' else 2.8, FRAME // 4))
    return o


def rrect(c, x, y, w, h, r, paint):
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)
    c.drawRRect(rr, paint)
    o = _outline(paint)
    if o is not None and w > 14 and h > 14:
        c.drawRRect(rr, o)


def circle(c, x, y, r, paint):
    c.drawCircle(x, y, r, paint)
    o = _outline(paint)
    if o is not None and r > 12:
        c.drawCircle(x, y, r, o)


def poly(c, pts, paint, close=True):
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if close:
        p.close()
    c.drawPath(p, paint)
    o = _outline(paint)
    if o is not None and close:
        c.drawPath(p, o)


def star(c, x, y, r, paint, rot=0.0):
    pts = []
    for i in range(8):
        a = rot + i * math.pi / 4
        rr = r if i % 2 == 0 else r * 0.32
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    poly(c, pts, paint)


def check(c, x, y, s, h, a=1.0, w=10):
    poly(c, [(x - s * 0.5, y), (x - s * 0.15, y + s * 0.35), (x + s * 0.5, y - s * 0.35)], stroke(h, w, a), close=False)


def cross(c, x, y, s, h, a=1.0, w=10):
    c.drawLine(x - s / 2, y - s / 2, x + s / 2, y + s / 2, stroke(h, w, a))
    c.drawLine(x + s / 2, y - s / 2, x - s / 2, y + s / 2, stroke(h, w, a))


# ---------- text ----------
def parse(markup):
    """'Your *jump* works' -> list of words, each a list of (text, highlighted)."""
    words, cur, hl = [], [], False
    buf = ''
    for ch in markup:
        if ch == '*':
            if buf:
                cur.append((buf, hl)); buf = ''
            hl = not hl
        elif ch == ' ':
            if buf:
                cur.append((buf, hl)); buf = ''
            if cur:
                words.append(cur); cur = []
        else:
            buf += ch
    if buf:
        cur.append((buf, hl))
    if cur:
        words.append(cur)
    return words


def layout(markup, size, max_w, fname='Fredoka-700', line_h=1.16):
    f = font(fname, size)
    space = f.measureText(' ')
    words = parse(markup)
    lines, line, lw = [], [], 0.0
    for wd in words:
        ww = sum(f.measureText(t) for t, _ in wd)
        add = ww if not line else ww + space
        if line and lw + add > max_w:
            lines.append((line, lw)); line, lw = [], 0.0
            add = ww
        line.append((wd, ww)); lw += add
    if line:
        lines.append((line, lw))
    return {'lines': lines, 'size': size, 'font': f, 'space': space, 'lh': size * line_h,
            'width': max(l[1] for l in lines) if lines else 0, 'height': len(lines) * size * line_h,
            'nwords': len(words)}


def balanced(markup, size, max_w, fname='Fredoka-700'):
    L = layout(markup, size, max_w, fname)
    n = len(L['lines'])
    if n < 2:
        return L
    w = max_w
    while w > 200:
        L2 = layout(markup, size, w - 20, fname)
        if len(L2['lines']) > n:
            break
        L, w = L2, w - 20
    return L


def draw_layout(c, L, cx, top, color=WHITE, hl=YELLOW, alpha=1.0, reveal=1.0, align='center', bg_light=None):
    color, hl = tcol(color, bg_light), tcol(hl, bg_light)
    f, sp, lh = L['font'], L['space'], L['lh']
    idx, n = 0, max(1, L['nwords'])
    asc = L['size'] * 0.80
    for li, (line, lw) in enumerate(L['lines']):
        x = cx - lw / 2 if align == 'center' else cx
        y = top + li * lh + asc
        for wd, ww in line:
            # each word pops in over its slice of the reveal
            k = clamp(reveal * n - idx) if reveal < 1 else 1.0
            if k > 0:
                c.save()
                s = lerp(0.6, 1.0, ease_out_back(k)) if k < 1 else 1.0
                c.translate(x + ww / 2, y - L['size'] * 0.3)
                c.scale(s, s)
                c.translate(-(x + ww / 2), -(y - L['size'] * 0.3))
                xx = x
                for t, h in wd:
                    c.drawString(t, xx, y, f, fill(hl if h else color, alpha * clamp(k * 1.5)))
                    xx += f.measureText(t)
                c.restore()
            x += ww + sp
            idx += 1


def caption(c, t, markup, t0, t1, cy=560, size=66, max_w=860, panel=PANEL, panel_a=0.92, color=WHITE,
            hl=YELLOW, reveal_time=0.45, fname='Fredoka-700', sub=None, sub_size=34, accent=None):
    """Caption card centred on cy, pops in at t0 and fades out at t1."""
    if t < t0 - 0.01 or t > t1:
        return
    if _defer(caption, c, t, markup, t0, t1, cy=cy, size=size, max_w=max_w, panel=panel, panel_a=panel_a,
              color=color, hl=hl, reveal_time=reveal_time, fname=fname, sub=sub, sub_size=sub_size, accent=accent):
        return
    light = (_lum(panel) > 150) if panel else (STYLE == 'doodle')
    a = window(t, t0, t1, 0.18)
    k = prog(t, t0, t0 + 0.32)
    if t0 <= 0.01:  # visible on the very first frame (cover)
        a, k = 1 - prog(t, t1 - 0.18, t1), 1.0
    s = lerp(0.86, 1.0, ease_out_back(k))
    L = balanced(markup, size, max_w, fname)
    S = layout(sub, sub_size, max_w, 'Nunito-800') if sub else None
    pad_x, pad_y = 46, 36
    bw = max(L['width'], S['width'] if S else 0) + pad_x * 2
    bh = L['height'] + pad_y * 2 + (S['height'] + 14 if S else 0)
    top = cy - bh / 2
    c.save()
    c.translate(W / 2, cy); c.scale(s, s); c.translate(-W / 2, -cy)
    if panel:
        rrect(c, W / 2 - bw / 2, top + 10, bw, bh, 44, fill('#0B0C1F', 0.45 * a))
        rrect(c, W / 2 - bw / 2, top, bw, bh, 44, fill(panel, panel_a * a))
        if accent:
            rrect(c, W / 2 - bw / 2, top, bw, bh, 44, stroke(accent, 5, a))
    rv = prog(t, t0 + 0.05, t0 + 0.05 + reveal_time) if t0 > 0.01 else 1.0
    draw_layout(c, L, W / 2, top + pad_y, color, hl, a, rv, bg_light=light)
    if S:
        draw_layout(c, S, W / 2, top + pad_y + L['height'] + 14, MUTED, MINT, a * prog(t, t0 + 0.3, t0 + 0.6),
                    bg_light=light)
    c.restore()


def pill(c, text, cx, cy, size=34, bg=PANEL2, fg=WHITE, a=1.0, fname='Nunito-900', pad=(26, 14), outline=None):
    if _defer(pill, c, text, cx, cy, size=size, bg=bg, fg=fg, a=a, fname=fname, pad=pad, outline=outline):
        return 0, 0
    fg = tcol(fg, _lum(bg) > 150)
    f = font(fname, size)
    w = f.measureText(text)
    bw, bh = w + pad[0] * 2, size + pad[1] * 2
    rrect(c, cx - bw / 2, cy - bh / 2, bw, bh, bh / 2, fill(bg, a))
    if outline:
        rrect(c, cx - bw / 2, cy - bh / 2, bw, bh, bh / 2, stroke(outline, 4, a))
    c.drawString(text, cx - w / 2, cy + size * 0.36, f, fill(fg, a))
    return bw, bh


def text_at(c, text, x, y, size, h=WHITE, a=1.0, fname='Nunito-800', align='center'):
    if _defer(text_at, c, text, x, y, size, h=h, a=a, fname=fname, align=align):
        return 0
    h = tcol(h)
    f = font(fname, size)
    w = f.measureText(text)
    xx = x - w / 2 if align == 'center' else (x - w if align == 'right' else x)
    c.drawString(text, xx, y, f, fill(h, a))
    return w


# ---------- scenery ----------
def background(c, t):
    if STYLE == 'doodle':
        c.clear(skia.Color(251, 247, 238))
        for y in range(150, H, 72):
            c.drawLine(0, y, W, y, stroke('#9FC3E6', 2.5, 0.45, cap=False))
        c.drawLine(92, 0, 92, H, stroke('#EE9A9A', 3, 0.6, cap=False))
        return
    if STYLE == 'chalk':
        c.clear(skia.Color(36, 51, 45))
        rng = np.random.RandomState(4)
        for _ in range(9):
            x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(160, 420)
            p = skia.Paint(AntiAlias=True)
            p.setShader(skia.GradientShader.MakeRadial(skia.Point(x, y), r, [skia.Color(255, 255, 255, 14),
                                                                             skia.Color(255, 255, 255, 0)]))
            c.drawCircle(x, y, r, p)
        return
    if STYLE == 'pixel':
        c.clear(skia.Color(11, 11, 30))
        rng = np.random.RandomState(9)
        for i in range(120):
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            tw = 0.5 + 0.5 * math.sin(t * rng.uniform(1, 4) + i)
            c.drawRect(skia.Rect.MakeXYWH(x, y, 6, 6), skia.Paint(Color=skia.Color(255, 255, 255, int(60 + 140 * tw))))
        return
    c.clear(col(NAVY))
    # soft glow at the top
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial(skia.Point(W / 2, 420), 900,
                                               [col('#2A2F6B', 0.55), col(NAVY, 0.0)]))
    c.drawRect(skia.Rect.MakeWH(W, H), p)
    dp = fill(MUTED, 0.10)
    for y in range(60, H, 64):
        for x in range(36, W, 64):
            c.drawCircle(x, y, 2.6, dp)


def handle(c, a=1.0):
    text_at(c, HANDLE, W / 2, 248, 30, MUTED, 0.75 * a, 'Nunito-800')


def bit(c, cx, by, s=150, look=(0.0, 0.0), blink=0.0, eyes=1.0, squash=0.0, rot=0.0, mood=None,
        body=MINT, shade=MINT_D, hitbox=True, phase=0.0, a=1.0, hb_color=YELLOW):
    """Bit the mascot. cx = centre x, by = bottom y of the body."""
    w = s * (1 + squash * 0.22)
    h = s * (1 - squash * 0.22)
    cy = by - h / 2
    c.save()
    c.translate(cx, cy)
    if rot:
        c.rotate(rot)
    if a < 1:
        c.saveLayerAlpha(None, int(255 * a))
    r = s * 0.28
    if STYLE == 'doodle' and hb_color == YELLOW:
        hb_color = '#E0A030'
    if hitbox:
        m = s * 0.17
        rrect(c, -w / 2 - m, -h / 2 - m, w + 2 * m, h + 2 * m, r + m * 0.7,
              stroke(hb_color, 5, 0.9, dash=[16, 12], phase=-phase * 60))
    rrect(c, -w / 2, -h / 2, w, h, r, fill(shade))
    rrect(c, -w / 2, -h / 2, w, h - s * 0.09, r, fill(body))
    rrect(c, -w / 2 + s * 0.1, -h / 2 + s * 0.08, w * 0.34, s * 0.09, s * 0.045, fill(WHITE, 0.30))
    ex, ey, er = s * 0.2, -s * 0.06, s * 0.12 * eyes
    eh = er * (1 - 0.9 * clamp(blink))
    for sx in (-1, 1):
        c.drawOval(skia.Rect.MakeXYWH(sx * ex - er, ey - eh, er * 2, eh * 2), fill(WHITE))
        if blink < 0.7:
            pr = s * 0.062 * min(eyes, 1.15)
            c.drawCircle(sx * ex + look[0] * er * 0.45, ey + look[1] * er * 0.45, pr, fill(NAVY))
    if mood == 'smile':
        pth = skia.Path(); pth.addArc(skia.Rect.MakeXYWH(-s * 0.11, s * 0.04, s * 0.22, s * 0.16), 10, 160)
        c.drawPath(pth, stroke(NAVY, s * 0.04))
    elif mood == 'o':
        c.drawOval(skia.Rect.MakeXYWH(-s * 0.05, s * 0.10, s * 0.10, s * 0.12), fill(NAVY))
    elif mood == 'flat':
        c.drawLine(-s * 0.07, s * 0.16, s * 0.07, s * 0.16, stroke(NAVY, s * 0.035))
    if a < 1:
        c.restore()
    c.restore()


CREAM = '#FFF4E2'


def mitt(c, cx, by, s=150, look=(0.0, 0.0), blink=0.0, eyes=1.0, squash=0.0, rot=0.0, mood=None,
         body=CORAL, shade=CORAL_D, a=1.0, phase=0.0, **_):
    """Mitt, the boxing page's mascot: a little boxing glove. cx = centre x, by = bottom y."""
    w = s * 0.95 * (1 + squash * 0.22)
    h = s * 1.15 * (1 - squash * 0.22)
    c.save()
    c.translate(cx, by - h / 2)
    if rot:
        c.rotate(rot)
    if a < 1:
        c.saveLayerAlpha(None, int(255 * a))
    # cuff: cream with a red band
    cw, ch = w * 0.74, h * 0.3
    cy0 = h / 2 - ch
    rrect(c, -cw / 2, cy0, cw, ch, s * 0.07, fill(CREAM))
    rrect(c, -cw / 2, cy0 + ch * 0.36, cw, ch * 0.26, s * 0.02, fill(shade))
    # fist
    fh = h * 0.76
    top = -h / 2
    rrect(c, -w / 2, top, w, fh, w * 0.42, fill(shade))
    rrect(c, -w / 2, top, w, fh - s * 0.07, w * 0.42, fill(body))
    rrect(c, -w / 2 + s * 0.13, top + s * 0.07, w * 0.32, s * 0.08, s * 0.04, fill(WHITE, 0.32))
    # thumb on the left
    c.save()
    c.translate(-w * 0.36, top + fh * 0.62)
    c.rotate(-24)
    tw, th = s * 0.26, s * 0.4
    rrect(c, -tw / 2, -th / 2, tw, th, tw * 0.5, fill(shade))
    rrect(c, -tw / 2 + s * 0.02, -th / 2, tw - s * 0.02, th - s * 0.04, tw * 0.5, fill(body))
    c.restore()
    # face
    fy = top + fh * 0.42
    ex, er = s * 0.17, s * 0.105 * eyes
    eh = er * (1 - 0.9 * clamp(blink))
    for sx in (-1, 1):
        c.drawOval(skia.Rect.MakeXYWH(sx * ex - er + s * 0.04, fy - eh, er * 2, eh * 2), fill(WHITE))
        if blink < 0.7:
            pr = s * 0.055 * min(eyes, 1.15)
            c.drawCircle(sx * ex + s * 0.04 + look[0] * er * 0.45, fy + look[1] * er * 0.45, pr, fill(NAVY))
    mx, my = s * 0.04, fy + s * 0.15
    if mood == 'smile':
        pth = skia.Path(); pth.addArc(skia.Rect.MakeXYWH(mx - s * 0.1, my - s * 0.07, s * 0.2, s * 0.14), 10, 160)
        c.drawPath(pth, stroke(NAVY, s * 0.035))
    elif mood == 'o':
        c.drawOval(skia.Rect.MakeXYWH(mx - s * 0.045, my - s * 0.03, s * 0.09, s * 0.11), fill(NAVY))
    elif mood == 'flat':
        c.drawLine(mx - s * 0.07, my + s * 0.01, mx + s * 0.07, my + s * 0.01, stroke(NAVY, s * 0.03))
    if a < 1:
        c.restore()
    c.restore()


def mascot(c, cx, by, s=150, **kw):
    """The page's mascot: Bit for Behind the Hitbox, Mitt for the boxing page."""
    if BRAND == 'boxing':
        return mitt(c, cx, by, s, **kw)
    return bit(c, cx, by, s, **kw)


def blink_at(t, times, d=0.14):
    for bt in times:
        if bt <= t <= bt + d:
            return math.sin(math.pi * (t - bt) / d)
    return 0.0


# ---------- audio ----------
def _env(n, att=0.004, dec=30.0):
    tt = np.arange(n) / SR
    return (1 - np.exp(-tt / att)) * np.exp(-tt * dec), tt


def snd_pop(freq=700, dur=0.10, gain=0.5):
    n = int(SR * dur); e, tt = _env(n, 0.002, 38)
    f = freq * (1 + 0.7 * np.exp(-tt * 45))
    return gain * np.sin(2 * np.pi * np.cumsum(f) / SR) * e


def snd_click(gain=0.35):
    n = int(SR * 0.035); e, tt = _env(n, 0.0005, 160)
    return gain * (np.random.RandomState(3).uniform(-1, 1, n) * 0.6 + np.sin(2 * np.pi * 1800 * tt) * 0.4) * e


def snd_tick(gain=0.25):
    n = int(SR * 0.03); e, tt = _env(n, 0.0005, 200)
    return gain * np.sin(2 * np.pi * 2400 * tt) * e


def snd_boing(dur=0.38, gain=0.45):
    n = int(SR * dur); e, tt = _env(n, 0.003, 7)
    f = 260 + 520 * (1 - np.exp(-tt * 9)) + 30 * np.sin(2 * np.pi * 18 * tt)
    return gain * np.sin(2 * np.pi * np.cumsum(f) / SR) * e


def snd_thud(gain=0.6):
    n = int(SR * 0.22); e, tt = _env(n, 0.002, 18)
    f = 150 * np.exp(-tt * 6) + 50
    return gain * np.sin(2 * np.pi * np.cumsum(f) / SR) * e


def snd_whoosh(dur=0.42, gain=0.35, up=True):
    n = int(SR * dur); tt = np.arange(n) / SR
    noise = np.random.RandomState(7).normal(0, 1, n)
    out = np.zeros(n); y = 0.0
    for i in range(n):
        x = i / n
        a = 0.02 + 0.25 * (x if up else 1 - x)
        y += a * (noise[i] - y); out[i] = y
    env = np.sin(np.pi * tt / dur) ** 2
    return gain * out / (np.abs(out).max() + 1e-9) * env


def snd_whistle(dur=0.8, gain=0.25, f0=1100, f1=300):
    n = int(SR * dur); tt = np.arange(n) / SR
    f = f0 + (f1 - f0) * (tt / dur)
    env = np.minimum(1, tt / 0.03) * (1 - tt / dur) ** 0.5
    return gain * np.sin(2 * np.pi * np.cumsum(f) / SR) * env


def snd_buzz(gain=0.28):
    n = int(SR * 0.28); e, tt = _env(n, 0.003, 6)
    sq = np.sign(np.sin(2 * np.pi * 110 * tt)) * 0.5 + np.sin(2 * np.pi * 220 * tt) * 0.5
    return gain * sq * e


def snd_ding(gain=0.30, f=1320):
    n = int(SR * 0.6); e, tt = _env(n, 0.002, 6)
    return gain * (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.5 * tt)) * e / 1.5


def snd_sparkle(gain=0.22):
    parts = [snd_ding(gain, f) for f in (1568, 2093, 2637)]
    out = np.zeros(int(SR * 0.9))
    for i, p in enumerate(parts):
        o = int(SR * 0.07 * i); out[o:o + len(p)] += p[:len(out) - o]
    return out


def write_audio(events, dur, path):
    buf = np.zeros(int(SR * dur) + SR)
    for t, s in events:
        o = int(t * SR)
        if o >= len(buf):
            continue
        n = min(len(s), len(buf) - o)
        buf[o:o + n] += s[:n]
    buf = buf[:int(SR * dur)]
    peak = np.abs(buf).max()
    if peak > 0.89:
        buf *= 0.89 / peak
    pcm = (buf * 32767).astype(np.int16)
    st = np.stack([pcm, pcm], axis=1).reshape(-1)
    with wave.open(path, 'wb') as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes(st.tobytes())


# ---------- render ----------
def _finish(surf):
    """After a frame is drawn: pixel style pixelates the scene, then draws text crisp on top."""
    global _FLUSH
    if STYLE != 'pixel':
        return
    c = surf.getCanvas()
    c.resetMatrix()
    img = surf.makeImageSnapshot()
    q = 6
    small = skia.Surface(W // q, H // q)
    small.getCanvas().drawImageRect(img, skia.Rect.MakeWH(W, H), skia.Rect.MakeWH(W // q, H // q),
                                    skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), None)
    c.drawImageRect(small.makeImageSnapshot(), skia.Rect.MakeWH(W // q, H // q), skia.Rect.MakeWH(W, H),
                    skia.SamplingOptions(skia.FilterMode.kNearest), None)
    sl = skia.Paint(Color=skia.Color(0, 0, 0, 34))
    for y in range(0, H, 8):
        c.drawRect(skia.Rect.MakeXYWH(0, y + 6, W, 2), sl)
    _FLUSH = True
    try:
        for fn, m, a, k in DEFER:
            c.save(); c.setMatrix(m); fn(c, *a, **k); c.restore()
    finally:
        _FLUSH = False
        DEFER.clear()


def frame_png(draw, t, path):
    global FRAME
    FRAME = int(round(t * FPS))
    surf = skia.Surface(W, H)
    draw(surf.getCanvas(), t)
    _finish(surf)
    surf.makeImageSnapshot().save(path, skia.kPNG)


def render(draw, dur, out, events=None):
    tmp = out.replace('.mp4', '.video.tmp.mp4')
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}',
           '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
           '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    surf = skia.Surface(W, H)
    info = skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    nframes = int(round(dur * FPS))
    global FRAME
    for i in range(nframes):
        FRAME = i
        c = surf.getCanvas()
        draw(c, i / FPS)
        _finish(surf)
        surf.readPixels(info, arr)
        pr.stdin.write(arr.tobytes())
    pr.stdin.close()
    if pr.wait() != 0:
        raise RuntimeError('ffmpeg video failed')
    if events is not None:
        wav = out.replace('.mp4', '.wav')
        write_audio(events, dur, wav)
        tmp2 = out.replace('.mp4', '.tmp.mp4')
        r = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-i', wav, '-map', '0:v', '-map', '1:a',
                            '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart',
                            tmp2])
        if r.returncode != 0:
            raise RuntimeError('ffmpeg mux failed')
        os.replace(tmp2, out)
        os.remove(tmp); os.remove(wav)
    else:
        os.replace(tmp, out)
