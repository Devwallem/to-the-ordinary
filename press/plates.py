"""Vector drawings for the front cover, dedication and back cover."""

import random
from functools import lru_cache
from math import cos, hypot, pi, sin

from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

W, H = 440, 646
M = 45
CW = W - 2 * M
for f in ["Latin"]:
    fm.registerFont(TTFont(f, "fonts/latin.ttf"))
PAPER = "#FBF8EF"
SNOW = "#FFFCF4"
D = "#102C35"
DK = "#0C2530"
INK = "#192F35"
SEA = "#14605D"
LT = "#6B8780"
GRAY = "#526969"
R = "#A03E2A"
GOLD = "#91652D"
SUN = "#E3BE7D"
MILK = "#F6E7C6"
SILVER = "#BFCEC7"
HAIR = "#CCBEA1"
file = "tmp/pdfs/plates.pdf"
c = canvas.Canvas(
    file,
    pagesize=(W, H),
    pageCompression=1,
    initialFontName="Latin",
    initialFontSize=10,
)
c.setTitle("To Ordinary People")
c.setAuthor("Astra6.3")
c.setLineJoin(1)
c.setLineCap(1)
c.showOutline()


@lru_cache(None)
def co(k):
    return HexColor(k)


def paint(k):
    c.setFillColor(co(k))


def edge(k, w):
    c.setStrokeColor(co(k))
    c.setLineWidth(w)


def rect(x, y, w, h, f=None, s=None, th=0.5):
    if f:
        paint(f)
    if s:
        edge(s, th)
    c.rect(x, H - y - h, w, h, stroke=bool(s), fill=bool(f))


def line(x, y, u, v, k=HAIR, w=0.5):
    edge(k, w)
    c.line(x, H - y, u, H - v)


def path(points, k=HAIR, w=0.5, f=None, close=False):
    if k:
        edge(k, w)
    if f:
        paint(f)
    p = c.beginPath()
    for i, (x, y) in enumerate(points):
        (p.lineTo if i else p.moveTo)(x, H - y)
    if close:
        p.close()
    c.drawPath(p, stroke=bool(k), fill=bool(f))


def circle(x, y, r, k=None, w=0.5, f=None):
    if k:
        edge(k, w)
    if f:
        paint(f)
    c.circle(x, H - y, r, stroke=bool(k), fill=bool(f))


def pol(x, y, r, a):
    return x + r * cos(a), y + r * sin(a)


def star(x, y, r, k, rot=0, b=0.19):
    path(
        [pol(x, y, r * (b if i % 2 else 1), rot + pi * i / 4) for i in range(8)],
        None,
        0,
        k,
        True,
    )


def aster(x, y, r, k):
    star(x, y, r * 0.67, k, pi / 4, 0.18)
    star(x, y, r, k, b=0.135)


def arc(x, y, r, t1, t2, k, w=0.5, n=50):
    path([pol(x, y, r, t1 + (t2 - t1) * i / n) for i in range(n + 1)], k, w)


@lru_cache(None)
def wid(s, fo="Latin", fs=12):
    return fm.stringWidth(s, fo, fs)


miss = set()


def text(x, y, s, fo="Latin", fs=12, k=INK, align="l", space=0):
    s = str(s)
    for ch in s:
        if ord(ch) not in fm.getFont(fo).face.charWidths and ch != " ":
            miss.add((fo, ch))
    w = wid(s, fo, fs) + max(0, len(s) - 1) * space
    if align == "c":
        x -= w * 0.5
    if align == "r":
        x -= w
    if x < 0 or x + w > W:
        print("OUT", s, x, w)
    paint(k)
    t = c.beginText(x, H - y)
    t.setFont(fo, fs)
    t.setCharSpace(space)
    t.textOut(s)
    t.setCharSpace(0)
    c.drawText(t)
    return w


def center(y, s, fo="Latin", fs=12, k=INK, sp=0):
    text(W / 2, y, s, fo, fs, k, "c", sp)


def frame(m, sk, t=0.48):
    rect(m, m, W - 2 * m, H - 2 * m, None, sk, t)
    for x in (m, W - m):
        for y in (m, H - m):
            aster(x, y, 4.8, sk)


def fleuron(x, y, r, petals, k, light):
    for j in range(6):
        p = []
        for i in range(421):
            a = i * 2 * pi / 420
            rad = r * (0.69 + 0.27 * cos(petals * a)) * (1 - 0.06 * j)
            p.append(pol(x, y, rad, a + 0.035 * j))
        path(p, k if j in [0, 5] else light, 0.36)
    circle(x, y, r * 0.96, k, 0.27)
    circle(x, y, r * 0.985, light, 0.29)
    aster(x, y, r * 0.36, k)


def vignette(x, y, width, k=GOLD):
    line(x - width / 2, y, x - 12, y, k, 0.35)
    line(x + 12, y, x + width / 2, y, k, 0.35)
    aster(x, y, 6.2, k)


def plate(x, y, r):
    # Engraved celestial dial: two families of continuously linked hypocycloids.
    circle(x, y, r * 1.03, "#617A72", 0.34)
    for rr, k, w in [
        (1, SUN, 0.6),
        (0.985, SUN, 0.33),
        (0.92, SUN, 0.38),
        (0.895, "#AB9761", 0.36),
        (0.702, "#81978D", 0.29),
        (0.682, SUN, 0.38),
        (0.319, SUN, 0.39),
        (0.308, SUN, 0.3),
    ]:
        circle(x, y, r * rr, k, w)
    for i in range(240):
        a = 2 * pi * i / 240
        t = 0.922 if i % 10 == 0 else 0.942 if i % 5 == 0 else 0.966
        line(
            *pol(x, y, r * t, a),
            *pol(x, y, 0.984 * r, a),
            SUN,
            0.62 if i % 5 == 0 else 0.26,
        )
    for i in range(24):
        a = 2 * pi * i / 24
        if i % 3 == 0:
            star(*pol(x, y, r * 1.032, a), 5.6, MILK, a)
        else:
            circle(*pol(x, y, r * 1.03, a), 1.32, None, 0, SUN)
    for j in range(24):
        a = j * 2 * pi / 24
        line(*pol(x, y, r * 0.321, a), *pol(x, y, r * 0.89, a), "#51716D", 0.25)
    for j in range(2):
        for i in range(32):
            a = 2 * pi * i / 32 + j * 0.077
            p = []
            for q in range(141):
                t = 2 * pi * q / 140
                X = 0.57 + 0.315 * cos(t)
                Y = (0.32 if j == 0 else -0.32) * cos(t) + 0.185 * sin(t)
                p.append(
                    (
                        x + r * (X * cos(a) - Y * sin(a)),
                        y + r * (X * sin(a) + Y * cos(a)),
                    )
                )
            path(p, ("#98C2AC", "#DDB572")[j], 0.32)
    for j in range(8):
        a = j * pi / 4
        circle(*pol(x, y, r * 0.700, a), 4.1, SUN, 0.6, DK)
        circle(*pol(x, y, r * 0.700, a), 1.45, None, 0, MILK)
    circle(x, y, 0.307 * r, None, 0, DK)
    for i in range(96):
        a = i * pi / 48
        line(
            *pol(x, y, r * (0.225 if i % 4 else 0.195), a),
            *pol(x, y, r * 0.295, a),
            SUN,
            0.44 if i % 4 == 0 else 0.27,
        )
    for j in range(8):
        a = pi * j / 4
        tip = pol(x, y, r * (0.39 if j % 2 == 0 else 0.232), a)
        for b in [-1, 1]:
            path(
                [(x, y), pol(x, y, 0.073 * r, a + b * pi / 8), tip],
                SUN,
                0.43,
                MILK if b == 1 else D,
                True,
            )
    circle(x, y, r * 0.045, SUN, 0.52, DK)
    circle(x, y, r * 0.018, None, 0, MILK)


def end():
    c.showPage()
    c.setLineJoin(1)
    c.setLineCap(1)


def window():
    # The last piece of sky. A brass arched window looking west over water.
    rng = random.Random(211)
    x = 220
    y = 355
    w = 90
    bottom = 504
    c.saveState()
    cl = c.beginPath()
    cl.moveTo(x - w, H - bottom)
    cl.lineTo(x - w, H - y)
    cl.curveTo(x - w, H - y + 0.55228 * w, x - w * 0.55228, H - y + w, x, H - y + w)
    cl.curveTo(x + w * 0.55228, H - y + w, x + w, H - y + 0.55228 * w, x + w, H - y)
    cl.lineTo(x + w, H - bottom)
    cl.close()
    c.clipPath(cl, fill=0, stroke=0)
    rect(110, 256, 220, 250, "#123947")
    for j in range(76):
        q = j / 75
        f = "#" + "".join(
            f"{round(a + (b - a) * (q**1.55)):02x}"
            for a, b in zip([17, 52, 65], [66, 109, 107])
        )
        rect(112, 263 + j * 2, 215, 2.05, f)
    for j in range(111):
        u = rng.uniform(128, 315)
        v = rng.uniform(265, 365)
        star(u, v, rng.uniform(1.3, 2.7), MILK) if j % 11 == 0 else circle(
            u, v, rng.uniform(0.18, 0.62), f="#EBD6AB"
        )
    # A band of the zodiac on the upper pane.
    for dx, dy, r, col in [
        (x - 20, 435, 130, "#ACBA99"),
        (x - 20, 435, 134, SUN),
        (x + 35, 389, 111, "#BCC3A2"),
    ]:
        circle(dx, dy, r, col, 0.34)
    for j in range(15):
        a = 4.26 + j * 0.10
        circle(*pol(x - 20, 435, 132, a), 0.85, f=SUN)
    aster(238, 307, 8.4, MILK)
    for j in range(96):
        a = 2 * pi * j / 96
        rr = (55 if j % 4 else 78) + rng.uniform(-8, 5)
        line(*pol(220, 385, 31, a), *pol(220, 385, rr, a), "#B7B17F", 0.23)
    for r in [21, 23, 27, 29, 53, 83]:
        circle(220, 385, r, SUN, 0.44 if r < 32 else 0.28)
    circle(220, 385, 20, f=SUN)
    circle(220, 385, 19, f="#EAC582")
    circle(220, 385, 17.5, f="#F0D49C")
    for j in range(9):
        yy = 340 + 4.6 * j + rng.uniform(-2, 2)
        xx = rng.choice([-1, 1]) * (58 + rng.uniform(-12, 13)) + 220
        for k in range(6):
            d = rng.uniform(4, 35)
            line(
                xx - d,
                yy + 1.13 * k,
                xx + d * 0.8,
                yy + 1.13 * k,
                "#CDC197" if k < 4 else "#659285",
                0.34,
            )
    for r in range(4):
        xx = 184 + r * 6
        yy = 335 + sin(r) * 5
        path(
            [
                (xx - 2.6, yy - 0.9),
                (xx - 0.6, yy - 0.25),
                (xx, yy + 0.65),
                (xx + 1, yy - 0.4),
                (xx + 2.45, yy - 1.5),
            ],
            DK,
            0.65,
        )
    # Ridgelines with engraved hatching; a clear channel down the centre.
    for j, (st, xc, slope, pr, col) in enumerate(
        [
            (390, 226, 0.29, 5, "#366168"),
            (398, 229, 0.39, 3, "#224B55"),
            (409, 217, 0.44, 7, "#193F49"),
            (414, 218, 0.26, 2, "#112F3E"),
        ]
    ):
        pts = []
        for u in range(110, 336, 2):
            v = (
                st
                - abs(u - xc) * slope
                + pr * sin(u * 0.11 + j * 5)
                + 1.8 * sin(0.31 * u)
                + rng.uniform(-2, 2)
            )
            pts.append((u, v))
        path(pts + [(335, 433), (110, 433)], None, 0, col, True)
        path(pts, "#D8BA7B", 0.43)
        for u, v in pts[::2]:
            line(u, v + 1, u + 5, v + 6, rng.choice(["#627E75", "#5E827F"]), 0.29)
    rect(110, 413, 224, 100, "#224E56")
    line(110, 413, 335, 413, "#F3CF86", 0.83)
    for j in range(260):
        yy = 413 + rng.uniform(1, 95)
        xx = rng.uniform(130, 310)
        h = rng.uniform(1.4, 16)
        line(xx - h, yy, xx + h, yy, rng.choice(["#528984", "#366E6F", "#85A694"]), 0.3)
    for j in range(59):
        d = j / 59
        yy = 414 + d * 87
        centerx = x + rng.uniform(-6, 6) * (1 + 2 * d)
        h = rng.uniform(4, 16) * (1 + d * 0.45)
        line(
            centerx - h,
            yy,
            centerx + h,
            yy,
            rng.choice([MILK, SUN, "#C9AB70"]),
            rng.uniform(0.31, 0.93),
        )
    for side in [-1, 1]:
        for j in range(2):
            lst = []
            for u in range(0, 104, 2):
                xx = x + side * u
                yy = (
                    460
                    + j * 34
                    - u * (0.38 + j * 0.13)
                    + 3.7 * sin(u * 0.106 + side * 3)
                    + rng.uniform(-2, 1.6)
                )
                if u < (26 if side == 1 else 18) + j * 11:
                    continue
                lst.append((xx, yy))
                if j == 0:
                    if rng.random() < 0.38:
                        th = rng.uniform(8, 26)
                        path(
                            [(xx - 2.1, yy + 1), (xx, yy - th), (xx + 2.1, yy + 1)],
                            "#658479",
                            0.24,
                            DK,
                            True,
                        )
                    if u % 6 == 0:
                        ht = rng.uniform(4, 12)
                        rect(xx - 4, yy - ht, 8, ht + 4, DK, "#AFA16B", 0.35)
                        path(
                            [(xx - 5, yy - ht), (xx, yy - ht - 3.4), (xx + 5, yy - ht)],
                            "#DBB672",
                            0.52,
                            DK,
                            True,
                        )
                        for v in (-2, 1):
                            if rng.random() < 0.7:
                                rect(xx + v, yy - ht + 1.4, 1.4, 2.4, SUN)
            xx, yy = lst[0]
            bank = [
                (
                    xx
                    + side
                    * (
                        (bottom - yy) * (1 - t) * 0.72
                        + sin(t * 13) * 1.5
                        + sin(t * 6) * 4
                    ),
                    yy + (bottom - yy) * (1 - t),
                )
                for t in [a / 40 for a in range(41)]
            ]
            path(
                bank + lst + [(x + side * 104, bottom)],
                None,
                0,
                DK if j else "#103543",
                True,
            )
            path(bank + lst, "#D1AB6E", 0.5)
            for a in range(0, 40, 2):
                u, v = bank[a]
                h = min(rng.uniform(2, 14), 88 - abs(u - x))
                if h > 0:
                    line(u + side, v, u + side * h, v, "#407273", 0.3)
    c.restoreState()
    for r, k, th in [
        (w, SUN, 1.1),
        (w + 3, SUN, 0.43),
        (w + 10, "#789987", 0.44),
        (w + 17, SUN, 0.42),
        (w + 19, SUN, 0.61),
    ]:
        arc(x, y, r, pi, 2 * pi, k, th, 140)
        for b in [-1, 1]:
            line(x + b * r, y, x + b * r, bottom, k, th)
    for j in range(121):
        a = pi + j * pi / 120
        line(
            *pol(x, y, 94, a),
            *pol(x, y, 106 if j % 5 == 0 else 98.5, a),
            SUN,
            0.55 if j % 5 == 0 else 0.27,
        )
        if j % 10 == 0:
            circle(*pol(x, y, 110, a), 1.65, SUN, 0.47, DK)
    for b in [-1, 1]:
        for j in range(6):
            u = x + b * (100 + 4 * cos(j * pi))
            v = y + 24 * j
            v2 = v + 20
            line(x + b * 99, v, u, v + 9, "#A9996F", 0.51)
            line(u, v + 9, x + b * 99, v2, "#A9996F", 0.51)
            if j < 6:
                circle(x + b * 99, v + 22, 1.15, f=SUN)
        for v in [y, bottom - 4]:
            rect(x + b * 99 - 13, v - 2, 26, 5, DK, SUN, 0.52)
            rect(x + b * 99 - 12, v - 1, 24, 2, None, SUN, 0.33)
    rect(103, 504, 234, 3.4, DK, SUN, 0.68)
    rect(95, 509, 250, 2.8, DK, SUN, 0.54)
    line(85, 514, 355, 514, SUN, 0.36)
    aster(220, 246, 8, MILK)
    for b in [-1, 1]:
        aster(x + b * 139, 422, 5, SUN)
        line(x + b * 139, 355, x + b * 139, 412, "#967C50", 0.4)
        line(x + b * 139, 432, x + b * 139, 474, "#967C50", 0.4)


rect(0, 0, W, H, DK)
frame(18, SUN)
frame(22, "#786D4C", 0.32)
rng = random.Random(528)
for i in range(402):
    x, y = rng.uniform(30, W - 30), rng.uniform(229, 534)
    if abs(x - W / 2) > 113 or (y < 355 and hypot(x - W / 2, y - 355) > 120):
        if i % 16:
            circle(
                x,
                y,
                rng.uniform(0.16, 0.65),
                None,
                0,
                rng.choice(["#8CA997", "#C3B984", "#677D76"]),
            )
        else:
            star(x, y, rng.uniform(2, 4), SUN)
center(62, "Astra6.3", "Latin", 21, SUN, 1.15)
vignette(W / 2, 83, 85, SUN)
window()
center(602, "M M X X V I", "Latin", 11, SUN, 1.2)
end()
rect(0, 0, W, H, PAPER)
frame(23, HAIR, 0.36)
fleuron(220, 151, 36, 8, GOLD, "#BCAC88")
vignette(220, 407, 94)
center(511, "Astra6.3", "Latin", 22, GOLD, 0.8)
end()
rect(0, 0, W, H, DK)
frame(18, SUN)
frame(22, "#786D4C", 0.35)
plate(220, 253, 89)
vignette(220, 397, 94, SUN)
center(570, "Astra6.3", "Latin", 18, SUN, 0.95)
end()
c.save()
