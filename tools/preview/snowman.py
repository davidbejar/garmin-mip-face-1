"""Snowman proposals: every '8' in the time becomes a snowman drawn in the 8's own box.

Option S4 was chosen (2026-11-26) and is built in TimeDisplay.buildSnowman(); this
script keeps its geometry, including the two port adjustments (hat band on whole
pixel rows, 2 px LCD buttons). Unlike duck.py, the time is drawn the way source/TimeDisplay.mc draws it: the
shipped bitmap fonts from resources/fonts (Kalam narrowed to 83.8 %, 1.0.1),
and the LCD and dot-matrix styles with the code's own constants. Rubber ducks
use the shipped shape (duck.tall_body, option B), so 22:28 shows both jokes.

    tools/preview/.venv/bin/python tools/preview/snowman.py          # fit check + snowman_sheet.png
    tools/preview/.venv/bin/python tools/preview/snowman.py S4       # fit check of the chosen design only
    tools/preview/.venv/bin/python tools/preview/snowman.py check    # compare with simulator screenshots
"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import duck as D
from render import BASE, BG, snap, OUT, REPO, all_times

# ---------------------------------------------------------------- canvas
# The band covers the time, week number and seconds: face x 0..176, y 84..148.
BX1, BY0, BY1 = 176, 84, 148
D.BAND_W, D.BAND_H = BX1, BY1 - BY0
# TimeDisplay's BASELINE is 141.0, but the simulator screenshots put every style's ink
# 1 px lower (render.py found the same: BASELINE = 142), so the band uses 142.
D.BASE_ROW = 142 - BY0
K = D.K
WHITE = BG.astype(float)

TEXT_COLOURS = {"black": (0x00, 0x00, 0x00), "navy": (0x00, 0x00, 0x55), "purple": (0x55, 0x00, 0x55)}
ORANGE = np.array([0xFF, 0x55, 0x00], float)     # carrot: the duck's beak colour
RED = np.array([0xFF, 0x00, 0x00], float)
DARK_RED = np.array([0xAA, 0x00, 0x00], float)
ICY = np.array([0xAA, 0xFF, 0xFF], float)

# ---------------------------------------------------------------- TimeDisplay constants
TIME_X = 16.0
TRACKING = {"0": -1.25, "A6": -1.2, "D2": 0.0}
DIGIT_H = {"0": 47.0, "A6": 41.0, "B4": 47.0, "C7": 45.4, "D2": 44.0}
DUCK_INSET = {"0": 1.0, "A6": 1.0, "B4": 1.0, "C7": 1.0, "D2": 2.0}
FNT = {"0": "time", "A6": "time_saira", "D2": "time_kalam"}
SEG_W, SEG_T, SEG_GAP, SEG_SLANT, SEG_PITCH, SEG_COLON_W = 23.0, 5.0, 1.0, 0.10, 28.0, 12.0
SEG_MASK = [63, 6, 91, 79, 102, 109, 125, 7, 127, 111]
DOT_PX, DOT_PY, DOT_D, DOT_GAP_COLS, DOT_COLON_GAP, DOT_COLON_D = 5.5, 6.6, 5.8, 0.5, 0.6, 3.6
DOT_GLYPHS = [14, 17, 19, 21, 25, 17, 14, 4, 12, 4, 4, 4, 4, 31, 14, 17, 1, 2, 4, 8, 31,
              31, 2, 4, 2, 1, 17, 14, 2, 6, 10, 18, 31, 2, 2, 31, 16, 30, 1, 1, 17, 14,
              6, 8, 16, 30, 17, 17, 14, 31, 1, 2, 4, 8, 8, 8, 14, 17, 17, 14, 17, 17, 14,
              14, 17, 17, 15, 1, 2, 12]
STYLE_NAME = {"0": "Classic", "A6": "Bold", "B4": "LCD", "C7": "Dot matrix", "D2": "Handwritten"}
STYLES = ["0", "A6", "B4", "C7", "D2"]


class Fnt:
    """An AngelCode .fnt bitmap font as Connect IQ draws it (TEXT_JUSTIFY_LEFT)."""
    def __init__(self, name):
        txt = open(os.path.join(REPO, "resources/fonts", name + ".fnt")).read()
        self.base = int(re.search(r"base=(\d+)", txt).group(1))
        sheet = np.array(Image.open(os.path.join(REPO, "resources/fonts", name + ".png")))[..., 3] / 255.0
        self.ch = {}
        for m in re.finditer(r"char id=(\d+) x=(\d+) y=(\d+) width=(\d+) height=(\d+) xoffset=(-?\d+) yoffset=(-?\d+) xadvance=(\d+)", txt):
            cid, x, y, w, h, xo, yo, adv = map(int, m.groups())
            self.ch[chr(cid)] = dict(a=sheet[y:y + h, x:x + w], xo=xo, yo=yo, w=w, h=h, adv=adv)


FONTS = {k: Fnt(v) for k, v in FNT.items()}


def layout(style, text):
    """Per digit (char, x) and the colon x, as TimeDisplay.layout(); returns (digits, colon_x, end_x)."""
    x, out = TIME_X, []
    digits = text.replace(":", "")
    if style == "B4":
        for i, ch in enumerate(digits):
            if i == 2:
                colon = x; x += SEG_COLON_W
            out.append((ch, x)); x += SEG_PITCH
        end = out[3][1] + SEG_W + DIGIT_H[style] * SEG_SLANT + 1.0
    elif style == "C7":
        half = DOT_D / 2; c = x + half
        for i, ch in enumerate(digits):
            if i == 2:
                c += (DOT_COLON_GAP - 1) * DOT_PX; colon = c; c += (DOT_COLON_GAP + 1) * DOT_PX
            out.append((ch, c - half)); c += (5 + DOT_GAP_COLS) * DOT_PX
        end = out[3][1] + 4 * DOT_PX + DOT_D + 1.0
    else:
        f, tr = FONTS[style], TRACKING[style]
        for i, ch in enumerate(digits):
            if i == 2:
                colon = x; x += f.ch[":"]["adv"] + tr
            out.append((ch, x)); x += f.ch[ch]["adv"] + tr
        end = x
    return out, colon, end


def box(style, ch):
    """(x offset from the glyph origin or cell left, width) of a digit's ink box, and the inset used."""
    inset = DUCK_INSET[style]
    if style == "B4":
        return inset, SEG_W - inset
    if style == "C7":
        return inset, 4 * DOT_PX + DOT_D - inset
    g = FONTS[style].ch[ch]
    return g["xo"] + inset, g["w"] - inset


# ---------------------------------------------------------------- the time, without the replaced digits
def seg_polys(h):
    t, g = SEG_T, SEG_GAP; h2 = t / 2; mid = h / 2; top, bot, l, r = h2, h - h2, h2, SEG_W - h2
    def hs(y): return [(l + g, y), (l + h2 + g, y - h2), (r - h2 - g, y - h2), (r - g, y), (r - h2 - g, y + h2), (l + h2 + g, y + h2)]
    def vs(x, y0, y1): return [(x, y0 + g), (x + h2, y0 + h2 + g), (x + h2, y1 - h2 - g), (x, y1 - g), (x - h2, y1 - h2 - g), (x - h2, y0 + h2 + g)]
    return [hs(top), vs(r, top, mid), vs(r, mid, bot), hs(bot), vs(l, mid, bot), vs(l, top, mid), hs(mid)]


def seg_px(pts, x0, h):
    """Cell coords (y down from the top) to band px, slanted like TimeDisplay.segPoints()."""
    return [((x0 + x + (h - y) * SEG_SLANT) * K, (D.BASE_ROW + (y - h)) * K) for x, y in pts]


def draw_time(style, text, skip):
    """Alpha of the time's ink in the band, leaving out digits in `skip`. Returns (alpha, cells)."""
    digits, colon, end = layout(style, text)
    cells = []
    for ch, x in digits:
        if ch in skip:
            dx, w = box(style, ch)
            cells.append((ch, x + dx, w))
    if style in FONTS:
        f = FONTS[style]
        a = np.zeros((D.BAND_H, D.BAND_W))
        top = int(141.0 + 0.5) - f.base - BY0 + 1     # + 1: see BASE_ROW
        def blit(ch, x):
            g = f.ch[ch]; x0, y0 = round(x) + g["xo"], top + g["yo"]
            a[y0:y0 + g["h"], x0:x0 + g["w"]] = np.maximum(a[y0:y0 + g["h"], x0:x0 + g["w"]], g["a"])
        for ch, x in digits:
            if ch not in skip:
                blit(ch, x)
        blit(":", colon)
        return a, cells, end
    im = Image.new("L", (D.BAND_W * K, D.BAND_H * K), 0); d = ImageDraw.Draw(im)
    h = DIGIT_H[style]
    if style == "B4":
        polys = seg_polys(h)
        for ch, x in digits:
            if ch in skip:
                continue
            for s in range(7):
                if SEG_MASK[int(ch)] & (1 << s):
                    d.polygon(seg_px(polys[s], x, h), fill=255)
        cs = SEG_T + 1; cx = (SEG_COLON_W - cs) / 2
        for cy in (h * 0.30, h * 0.70):
            d.polygon(seg_px([(cx, cy - cs / 2), (cx + cs, cy - cs / 2), (cx + cs, cy + cs / 2), (cx, cy + cs / 2)], colon, h), fill=255)
        a = np.array(im.resize((D.BAND_W, D.BAND_H), Image.BOX)) / 255.0
        return (a >= 0.5).astype(float), cells, end
    r = DOT_D / 2; top = D.BASE_ROW - h + r
    def dot(cx, cy, rr):
        d.ellipse([(cx - rr) * K, (cy - rr) * K, (cx + rr) * K - 1, (cy + rr) * K - 1], fill=255)
    for ch, x in digits:
        if ch in skip:
            continue
        for row in range(7):
            bits = DOT_GLYPHS[7 * int(ch) + row]
            for col in range(5):
                if bits & (16 >> col):
                    dot(x + r + col * DOT_PX, top + row * DOT_PY, r)
    cr = DOT_COLON_D / 2
    dot(colon, top + 2.2 * DOT_PY, cr); dot(colon, top + 4.8 * DOT_PY, cr)
    return np.array(im.resize((D.BAND_W, D.BAND_H), Image.BOX)) / 255.0, cells, end


# ---------------------------------------------------------------- snowmen
# Unit coordinates as for the duck: x runs 0..1 across the 8's box, y runs up from the
# baseline in the same unit. Every part is a circle, an ellipse or a polygon, so on the
# watch each is one fillCircle / fillEllipse / fillPolygon call.
OUTLINE_PX = 2.0      # the duck's 1.3 px is too faint here: the white body leaves the outline as the only edge

DESIGNS = {
    "S1": dict(title="Top hat", rt=0.30, hat="top", hat_max=0.46, scarf=False, buttons=3, fill="white",
               blurb="Two balls, a top hat in the text colour with a red band, a carrot nose, eyes and three buttons."),
    "S2": dict(title="Red scarf", rt=0.36, hat=None, scarf=True, buttons=2, fill="white",
               blurb="No hat, so the head is bigger. A red scarf with a hanging end, carrot nose, eyes and two buttons."),
    "S3": dict(title="Beanie and scarf", rt=0.31, hat="beanie", hat_max=0.42, scarf=True, buttons=0, fill="white",
               blurb="A red bobble hat and a red scarf: the most dressed-up and colourful one."),
    "S4": dict(title="Icy top hat", rt=0.30, hat="top", hat_max=0.46, scarf=False, buttons=3, fill="icy",
               blurb="Option S1 with pale ice-blue snow (#AAFFFF), so the body stands out from the white background the way the duck's yellow does."),
    "S5": dict(title="Plain", rt=0.40, hat=None, scarf=False, buttons=2, fill="white",
               blurb="Just the two balls, carrot nose, eyes and buttons. The closest to the shape of an 8."),
}


def geometry(R, m, spec):
    """Sizes in unit coords so that the snowman, outline included, is exactly the digit height."""
    avail = R - 2 * m
    rx = 0.5 - m
    rt = spec["rt"]
    ov = 0.10
    hat_h = 0.0
    for _ in range(40):
        if spec["hat"]:
            hat_h = min(spec["hat_max"], max(0.20, avail - (2 * rx + 2 * rt - ov)))
        ry = (avail - hat_h - 2 * rt + ov) / 2
        if ry >= 0.85 * rx or rt <= 0.24:
            break
        rt -= 0.01
    if not spec["hat"] and ry > 1.25 * rx:       # very tall cells: a bigger head, not a taller egg
        rt = min(rx * 0.92, (avail - 2 * 1.25 * rx + ov) / 2)
        ry = (avail - 2 * rt + ov) / 2
    cy_b = m + ry
    cy_h = m + 2 * ry - ov + rt
    return dict(rx=rx, ry=ry, rt=rt, cy_b=cy_b, cy_h=cy_h, head_top=cy_h + rt, top=R - m, neck=m + 2 * ry - ov / 2)


def ellipse_pts(cx, cy, rx, ry, n=48, a0=0.0, a1=2 * np.pi):
    return [(cx + rx * np.cos(t), cy + ry * np.sin(t)) for t in np.linspace(a0, a1, n, endpoint=(a1 - a0 < 2 * np.pi))]


def grow_rect(x0, y0, x1, y1, m):
    return [(x0 - m, y0 - m), (x1 + m, y0 - m), (x1 + m, y1 + m), (x0 - m, y1 + m)]


def draw_snowman(p, cell, slant, H, spec, fg):
    x0, w = cell
    R, m = H / w, OUTLINE_PX / w
    G = geometry(R, m, spec)
    body = ICY if spec["fill"] == "icy" else WHITE

    def fill(pts, colour):
        im = p.blank(); ImageDraw.Draw(im).polygon(D.to_px(cell, slant, pts), fill=255); p.blend(im, colour)

    def part(pts_out, pts_in, colour):
        fill(pts_out, fg); fill(pts_in, colour)

    cx = 0.5
    # bottom ball, then head over it (the head's outline shows the join)
    part(ellipse_pts(cx, G["cy_b"], G["rx"] + m, G["ry"] + m), ellipse_pts(cx, G["cy_b"], G["rx"], G["ry"]), body)
    part(ellipse_pts(cx, G["cy_h"], G["rt"] + m, G["rt"] + m), ellipse_pts(cx, G["cy_h"], G["rt"], G["rt"]), body)

    if spec["scarf"]:
        y = G["neck"]; hw = G["rt"] + 0.05; t = 0.075
        band = [(cx - hw, y + t * 0.6), (cx, y + t), (cx + hw, y + t * 0.6), (cx + hw, y - t * 1.1), (cx, y - t * 1.2), (cx - hw, y - t * 1.1)]
        tail = [(cx + 0.06, y - t), (cx + 0.10, y - 0.42), (cx + 0.26, y - 0.38), (cx + 0.22, y - t)]
        for poly in (tail, band):
            c = np.mean(poly, axis=0)
            grown = [tuple(c + (np.array(q) - c) * 1.0 + np.sign(np.array(q) - c) * m) for q in poly]
            part(grown, poly, RED)

    ht = G["head_top"]
    if spec["hat"] == "top":
        crown = (cx - 0.22, ht, cx + 0.22, G["top"])
        brim = (max(m, cx - G["rt"] - 0.10), ht - 0.04, min(1 - m, cx + G["rt"] + 0.10), ht + 0.03)
        bandr = (crown[0], ht + 0.03, crown[2], ht + 0.11)
        fill(grow_rect(*crown, m), fg); fill(grow_rect(*brim, m), fg)
        fill(grow_rect(*crown, 0), fg); fill(grow_rect(*brim, 0), fg)
        # As in TimeDisplay.buildSnowman(): the band sits on two whole pixel rows,
        # or anti-aliasing blends it into the black hat.
        pts = D.to_px(cell, slant, grow_rect(*bandr, 0))
        yb = (D.BASE_ROW + np.floor(-bandr[1] * w + 0.5)) * K
        pts = [(pts[0][0], yb), (pts[1][0], yb), (pts[2][0], yb - 2 * K), (pts[3][0], yb - 2 * K)]
        im = p.blank(); ImageDraw.Draw(im).polygon(pts, fill=255); p.blend(im, RED)
    elif spec["hat"] == "beanie":
        pr = 0.10
        y0 = ht - 0.08
        dome_top = G["top"] - 2 * pr + 0.04
        hw = G["rt"] + 0.04
        dome = ellipse_pts(cx, y0, hw, dome_top - y0, 32, 0, np.pi) + [(cx - hw, y0)]
        dome_o = ellipse_pts(cx, y0, hw + m, dome_top - y0 + m, 32, 0, np.pi) + [(cx - hw - m, y0 - m)]
        part(dome_o, dome, RED)
        py = G["top"] - pr
        part(ellipse_pts(cx, py, pr + m, pr + m, 24), ellipse_pts(cx, py, pr, pr, 24), WHITE)

    # carrot nose pointing left, eyes, buttons
    cy, rt = G["cy_h"], G["rt"]
    er = max(0.06, 1.3 / w)        # at least a 2.6 px dot, so it survives snapping
    ey = cy + rt * 0.38
    if spec["hat"]:                # keep the eyes clear of the brim and its outline
        ey = min(ey, ht - 0.08 - m - er - 0.03)
    ny = min(cy + 0.03, ey - er - 0.05)   # nose top, just under the eyes
    tip = max(0.02, cx - rt - 0.07)
    nose = [(cx + 0.02, ny), (tip, ny - 0.09), (cx + 0.02, ny - 0.14)]
    c = np.mean(nose, axis=0)
    part([tuple(c + (np.array(q) - c) * 1.25) for q in nose], nose, ORANGE)
    for ex in (cx - rt * 0.42, cx + rt * 0.22):
        fill(ellipse_pts(ex, ey, er, er, 16), fg)
    n = spec["buttons"]
    bx = cx - 0.08 if spec["scarf"] else cx
    for k in range(n):
        by = G["cy_b"] + G["ry"] * (0.45 - 0.9 * k / max(1, n - 1)) if n > 1 else G["cy_b"]
        if n == 2:
            by = G["cy_b"] + G["ry"] * (0.30 - 0.60 * k)
        # Without anti-aliasing (LCD) the watch draws the buttons at 2 px.
        br = er if p.smooth else max(er, 2.0 / w)
        fill(ellipse_pts(bx, by, br, br, 16), fg)


# ---------------------------------------------------------------- one face
WK = BASE[96:104, 133:162].copy()
SEC = BASE[129:143, 133:148].copy()


def render(style, text, design=None, duck=False, colour="black"):
    """Full 260 px face (snapped to the 64 colours) with the snowman `design` (None = no snowman)."""
    fg = np.array(TEXT_COLOURS[colour], float)
    skip = ("8" if design else "") + ("2" if duck else "")
    a, cells, end = draw_time(style, text, skip)
    band = np.tile(WHITE, (D.BAND_H, D.BAND_W, 1)).astype(float)
    band = band * (1 - a[..., None]) + fg * a[..., None]
    smooth = style != "B4"
    slant = SEG_SLANT if style == "B4" else 0.0
    p = D.Painter(band, smooth)
    H = DIGIT_H[style]
    for ch, x, w in cells:
        if ch == "2":
            D.draw_duck(p, (x, w), slant, D.tall_body(H / w, w), "yellow", fg)
        else:
            draw_snowman(p, (x, w), slant, H, DESIGNS[design], fg)
    img = BASE.astype(float).copy()
    img[86:147, 10:BX1] = BG
    img[BY0:BY1, 0:BX1] = np.where((np.abs(p.band - WHITE).sum(-1) > 1)[..., None], p.band, img[BY0:BY1, 0:BX1])
    out = snap(img).astype(np.uint8)
    ys, xs = np.mgrid[0:260, 0:260]
    outside = (xs - 129.5) ** 2 + (ys - 129.5) ** 2 > 129 ** 2
    out[outside] = BASE[outside]
    sx = round(end + 3.0)
    wt = 96 + round(47.0 - H)
    wk, sec = WK.copy(), SEC.copy()
    if colour != "black":
        for arr in (wk, sec):
            dark = arr.sum(-1) < 200
            arr[dark] = TEXT_COLOURS[colour]
    out[wt:wt + 8, sx:sx + WK.shape[1]] = wk
    out[129:143, sx:sx + SEC.shape[1]] = sec
    return out


def ink_box(mask):
    ys, xs = np.where(mask)
    return (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None


def _diff(a, b):
    return np.abs(a.astype(int) - b.astype(int)).sum(-1) > 30


def _erased(st, text, duck):
    """The face with the 8s left out and no snowman drawn."""
    real = globals()["draw_snowman"]
    globals()["draw_snowman"] = lambda *a, **k: None
    try:
        return render(st, text, "S1", duck)
    finally:
        globals()["draw_snowman"] = real


def fit_check(designs=None):
    """Prints, per style and design: how far the snowman's ink goes past the 8's own
    ink box (px left, right, top, bottom; anti-aliased edge pixels count), and whether it
    touches a neighbouring digit or duck (1 px apart or less) at any time with an 8."""
    designs = designs or list(DESIGNS)
    times = [f"{h}8:{m}8" for h in "01" for m in "012345"]
    duck_times = ["22:28", "08:28", "18:28", "12:28"]
    def box(m):
        ys, xs = np.where(m); return xs.min(), xs.max(), ys.min(), ys.max()
    def dil(m):
        o = m.copy()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                o |= np.roll(np.roll(m, dy, 0), dx, 1)
        return o
    for st in STYLES:
        er = _erased(st, "08:08", False)
        e8 = _diff(render(st, "08:08"), er)
        x0 = int(layout(st, "08:08")[0][1][1])
        lo, hi = x0 - 3, x0 + 40
        eb = box(e8[:, lo:hi])
        line = f"{STYLE_NAME[st]:11s}"
        for dz in designs:
            sb = box(_diff(render(st, "08:08", dz), er)[:, lo:hi])
            over = (max(0, eb[0] - sb[0]), max(0, sb[1] - eb[1]), max(0, eb[2] - sb[2]), max(0, sb[3] - eb[3]))
            touch = 0
            for dk, ts in ((False, times), (True, duck_times)):
                for t in ts:
                    e = _erased(st, t, dk)
                    other = (np.abs(e.astype(int) - 255).sum(-1) > 30)[88:146, 10:150]
                    snow = _diff(render(st, t, dz, dk), e)[88:146, 10:150]
                    touch += bool((dil(snow) & other).any())
            line += f"  {dz}: past box {over}, touches {touch}/{len(times) + len(duck_times)}"
        print(line)


def sheet(texts, designs, styles, duck, colour="black", name="snowman_sheet.png"):
    rows = []
    for dz in designs:
        row = [render(st, t, dz, duck, colour)[82:150, 0:180] for st in styles for t in texts]
        rows.append(row)
    W = max(len(r) for r in rows)
    sh = Image.new("RGB", (W * 180, len(rows) * 68), "white")
    for i, r in enumerate(rows):
        for j, c in enumerate(r):
            sh.paste(Image.fromarray(c), (j * 180, i * 68))
    sh = sh.resize((sh.width * 2, sh.height * 2), Image.NEAREST)
    sh.save(os.path.join(OUT, name))
    return os.path.join(OUT, name)


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        shots = {("0", True): "duck-classic.png", ("A6", False): "font-bold.png", ("B4", True): "font-lcd-duck.png",
                 ("C7", False): "font-dots.png"}
        for (st, dk), fn in shots.items():
            real = np.array(Image.open(os.path.join(REPO, "store/screenshots", fn)).convert("RGB"))
            mine = render(st, "12:25", None, dk)
            a, b = real[86:147, 10:BX1].astype(int), mine[86:147, 10:BX1].astype(int)
            dif = np.abs(a - b).sum(-1) > 120
            print(f"{STYLE_NAME[st]:12s} duck={dk}: {dif.sum():4d} px differ of {dif.size}")
            Image.fromarray(np.concatenate([real[80:152, 0:180], mine[80:152, 0:180]], 1)).resize((720, 144), Image.NEAREST).save(os.path.join(OUT, f"check_{st}.png"))
        hand = os.path.join(REPO, "docs/assets/screens/font-hand-duck.png")
        real = np.array(Image.open(hand).convert("RGB"))
        if real.shape[0] != 260:
            real = np.array(Image.fromarray(real).resize((260, 260), Image.BOX))
        mine = render("D2", "12:25", None, True)
        Image.fromarray(np.concatenate([real[80:152, 0:180], mine[80:152, 0:180]], 1)).resize((720, 144), Image.NEAREST).save(os.path.join(OUT, "check_D2.png"))
        print("Handwritten: see check_D2.png")
        sys.exit()
    fit_check(["S4"] if sys.argv[1:] == ["S4"] else None)
    print(sheet(["18:08", "22:28"], list(DESIGNS), STYLES, duck=True))


def cell_crop(style, text, design, duck=False, colour="black", which=-1, pad=3):
    """The face cropped to one replaced digit's box (default: the last 8), for close-ups."""
    out = render(style, text, design, duck, colour)
    digits, _, _ = layout(style, text)
    ch, x = [d for d in digits if d[0] == "8"][which]
    dx, w = box(style, ch)
    x0 = int(x + dx) - pad
    x1 = int(np.ceil(x + dx + w + (DIGIT_H[style] * SEG_SLANT if style == "B4" else 0))) + pad
    return out[142 - int(DIGIT_H[style]) - pad:142 + pad, x0:x1]
