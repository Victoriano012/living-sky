#!/usr/bin/env python3
"""Cambridge, Massachusetts: the painted day skyline (assets/skylines/cambridge_day.svg) and its night twin
(cambridge_night.svg), drawn from photos of the real place. There was no hand-drawn Cambridge before, so this one
script holds the geometry and draws both: the night skyline is the same buildings, unlit or floodlit, with the lights on.

The view (cambridge.json): a composed panorama of the Charles, as one calm picture, left to right:
  * left, under the clock (the guide keeps this side under y = 74): Boston's Copley Square. The Boston Public Library
    (McKim Building) in front: red tile roof with its copper cresting, granite front, the row of thirteen arched
    windows over the square ground-floor ones, three arched doors, the two seated bronzes. Behind it, in the haze, the
    glass slab of 200 Clarendon, 111 Huntington's crown, the Prudential with its mast, and Old South Church's campanile
  * the river and the John W. Weeks Footbridge side-on: three brick arches, limestone rings, balustrade, lamp posts
  * MIT at the water: the Great Dome on Building 10 (ten-column Ionic portico, attic, stepped drum, saucer dome)
  * Harvard, the hero: the river houses in red brick with slate roofs and chimneys along Memorial Drive, with Eliot
    House's green-domed cupola, Lowell House's blue-domed bell tower and Dunster House's red-domed clock tower; behind
    them the white spire of Memorial Church and the polychrome roof and tower of Memorial Hall
  * far right, against the timeline: MIT's Stata Center (Building 32, Frank Gehry): two brushed-steel drums, the
    white shell, the yellow fin, the tilted steel boxes and the tall orange brick tower
  * in front: Memorial Drive's trees, the river wall, the Charles with an eight and the MIT sailing dinghies.
The groups were first drawn at their own scale (dp per metre: S_H river houses, S_Y Harvard Yard, S_M the Great Dome)
and are placed and enlarged as groups with at(): Harvard x 1.36 (K_H), the Great Dome x 1.20 (K_M), the Stata Center
x 1.08 (K_S), the footbridge mapped onto BX0..BX1. All stand on the far bank at y ~ 134.4. Memorial Hall's tower is
the tallest thing (62 dp, top at y = 72.5, x = 225), under the feels-like line (its baseline is at y = 69); nothing is drawn right of x = 270.

Light. The sun is behind the camera, on the left in the afternoon, so fronts and left-hand sides are lit and
right-hand sides and slopes are in shade. At night the library, the Great Dome, Memorial Hall's tower, the spire and
the three house towers are floodlit from below and the library's arches are lit from inside; the Stata Center has its
lit windows and the floodlit shell and fin; the Prudential carries its lit crown and red beacon; lamps stand along
Memorial Drive, in front of the library and on the footbridge.

usage: tools/daypaint/cambridge.py day raw.svg [seed]
       tools/daypaint/svgpack.py raw.svg assets/skylines/cambridge_day.svg
       tools/daypaint/cambridge.py night raw.svg [seed]
       tools/daypaint/svgpack.py raw.svg assets/skylines/cambridge_night.svg
References (Wikimedia Commons): see "credits" in assets/skylines/cambridge.json.
"""
import math
import random
import sys

MODE, OUT = sys.argv[1], sys.argv[2]
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 7
N = MODE == 'night'
BOATS = True              # the eight and the sailing dinghies (day only)
BX0, BX1 = 60.0, 123.5    # the footbridge: its near (Boston) and far (Cambridge) ends
KB = (BX1 - BX0) / 66.0

GY = 134.4                # the far bank: buildings stand here (the horizon is at y = 134)
S_H, S_Y, S_M = 0.88, 0.84, 0.70   # dp per metre as first drawn: river houses, Harvard Yard behind them, MIT
# The groups were first drawn side by side at those scales. Each is now placed as a whole: scaled by K about the
# bank, with its first-drawing x (first number) landing on the second.
K_H, HX = 1.36, (162.0, 170.3)     # Harvard, the hero: 1.20 and 1.14 dp per metre; its top has to clear "Feels 3°"
K_M, MX = 1.20, (235.0, 148.0)     # the Great Dome, by its centre: 0.84 dp per metre
K_S, SX = 1.08, (270.0, 270.0)     # the Stata Center, against the timeline


def U(x):
    """Up the river, through the footbridge: from the first drawing's x."""
    return BX0 + (x - 91.5) * KB


def V(x):
    """Along the near bank, which is shorter than it was first drawn."""
    return -6 + (x + 6) * (BX0 + 6) / 97.5


def rg(*key):
    """One generator per object, so day and night share every shape."""
    return random.Random('%d:%s' % (SEED, ':'.join(str(k) for k in key)))


# ------------------------------------------------------------------ colour
def hexrgb(h):
    h = h.lstrip('#')
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def rgbhex(c):
    return '#%02x%02x%02x' % tuple(max(0, min(255, int(round(v)))) for v in c)


def mix(a, b, t):
    a, b = hexrgb(a), hexrgb(b)
    return rgbhex([a[i] + (b[i] - a[i]) * t for i in range(3)])


def mul(a, k):
    return rgbhex([v * k for v in hexrgb(a)])


HAZE = '#b7c5d3'          # day: the sky at the horizon, distant things fade into it
NB = '#1c1a21'            # night: an unlit wall
NFAR = '#3b3035'          # night: the glow distant things fade into
LAMP = (1.0, 0.8, 0.55)   # warm floodlight
WARM = ['#ffc978', '#ffcb7c', '#ffd796', '#ffcf86']


def col(day, k=0.0, h=0.0):
    """Day: the material, hazed by h. Night: unlit (a dark trace of its tone, lifted by distance) or floodlit by k."""
    if not N:
        return mix(day, HAZE, h) if h else day
    dark = mix(mix(NB, day, 0.07), NFAR, min(1.0, h * 2.2))
    if k <= 0:
        return dark
    r, g, b = hexrgb(day)
    return mix(dark, rgbhex([r * LAMP[0], g * LAMP[1], b * LAMP[2]]), min(1.0, k))


def flood(ytop, ybot, lo, hi):
    """Floodlight from below: hi at the foot, lo at the top."""
    def k(y, m=1.0):
        t = max(0.0, min(1.0, (y - ytop) / (ybot - ytop)))
        return m * (lo + (hi - lo) * t)
    return k


# ------------------------------------------------------------------ shapes
TF = [1.0, 0.0, 0.0]      # the group being drawn: X = x * k + dx, Y = y * k + dy


class at:
    """with at(k, x0, x1): what is drawn inside is scaled by k about the bank, x0 landing on x1."""

    def __init__(self, k, x0, x1):
        self.tf = [k, x1 - x0 * k, GY - GY * k]

    def __enter__(self):
        self.old = TF[:]
        TF[:] = self.tf

    def __exit__(self, *a):
        TF[:] = self.old


def R(x0, y0, x1, y1, fill, op=None):
    if x1 - x0 <= 0.01 or y1 - y0 <= 0.01:
        return ''
    k, dx, dy = TF
    x0, x1, y0, y1 = x0 * k + dx, x1 * k + dx, y0 * k + dy, y1 * k + dy
    o = ' opacity="%.2f"' % op if op is not None else ''
    return '<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s"%s/>' % (x0, y0, x1 - x0, y1 - y0, fill, o)


def P(pts, fill, op=None):
    o = ' opacity="%.2f"' % op if op is not None else ''
    k, dx, dy = TF
    return '<path d="M%sZ" fill="%s"%s/>' % ('L'.join('%.2f,%.2f' % (x * k + dx, y * k + dy) for x, y in pts), fill, o)


def C(cx, cy, r, fill, op=None):
    o = ' opacity="%.2f"' % op if op is not None else ''
    k, dx, dy = TF
    return '<circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s"%s/>' % (cx * k + dx, cy * k + dy, r * k, fill, o)


def arc(cx, cy, rx, ry, a0, a1, n=10):
    """Points on an ellipse from angle a0 to a1 (degrees, anticlockwise, 0 = right, 90 = up)."""
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy - ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


DEFS = []


def grad(stops, y0, y1, kind='y'):
    i = 'g%d' % len(DEFS)
    st = ''.join('<stop offset="%s" stop-color="%s"%s/>' % (s[0], s[1], ' stop-opacity="%s"' % s[2] if len(s) > 2 else '')
                 for s in stops)
    if kind == 'r':
        DEFS.append('<radialGradient id="%s">%s</radialGradient>' % (i, st))
    else:
        DEFS.append('<linearGradient id="%s" gradientUnits="userSpaceOnUse" x1="0" y1="%.2f" x2="0" y2="%.2f">%s'
                    '</linearGradient>' % (i, y0 * TF[0] + TF[2], y1 * TF[0] + TF[2], st))
    return 'url(#%s)' % i


def glow(g, cx, cy, r, c='#ffd9a0', core=0.45, a=0.5):
    """A lamp: a soft halo and a bright core (night only)."""
    key = (c, a)
    if key not in glow.ids:
        glow.ids[key] = grad([(0, c, a), (1, c, 0)], 0, 0, 'r')
    g.append(C(cx, cy, r, glow.ids[key]))
    g.append(C(cx, cy, core, c))


glow.ids = {}

GLASS = '#3a4250'


def win(g, x, y, w, h, lr, p=0.3, hz=0.0, frame=None):
    """A window: dark glass by day (with its white frame), lit or dark at night."""
    if N:
        if lr.random() < p:
            g.append(R(x, y, x + w, y + h, lr.choice(WARM), round(lr.uniform(0.55, 0.95), 2)))
        return
    if frame:
        g.append(R(x - 0.16, y - 0.16, x + w + 0.16, y + h + 0.16, frame))
    g.append(R(x, y, x + w, y + h, mix(GLASS, HAZE, hz)))


def cyl(g, x0, x1, y0, y1, lit, mid, sh):
    """A round wall, sun from the front left."""
    w = x1 - x0
    g.append(R(x0, y0, x1, y1, mid))
    g.append(R(x0 + w * 0.10, y0, x0 + w * 0.40, y1, lit))
    g.append(R(x0 + w * 0.72, y0, x1, y1, sh))


# ------------------------------------------------------------------ trees
TREES = [('#3f5e33', '#55793d', '#7c9b4f'), ('#446431', '#5e8140', '#88a556'), ('#3b5b35', '#4f7341', '#719352'),
         ('#4a6a34', '#668843', '#93ad5c')]


def blob(cx, cy, rx, ry, r, n=9):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n + r.uniform(-0.16, 0.16)
        k = r.uniform(0.86, 1.08)
        pts.append((cx + math.cos(a) * rx * k, cy + math.sin(a) * ry * k))
    return pts


def tree(g, cx, base, h, w, key, hz=0.0, trunk=True):
    """A broadleaf crown of blobs: shade, then mid, then sunlit ones up on the left."""
    r = rg('tree', key)
    sh, mid, lit = r.choice(TREES)
    ch = h * r.uniform(0.64, 0.76)
    cy = base - h + ch * 0.52
    if trunk:
        tw = max(0.26, w * 0.06)
        g.append(R(cx - tw / 2, cy, cx + tw / 2, base, col('#5d4c3c', h=hz) if not N else '#131217'))
    parts = []
    for _ in range(6):
        parts.append((0, blob(cx + r.uniform(-0.40, 0.40) * w, cy + r.uniform(-0.22, 0.30) * ch + ch * 0.06,
                              w * r.uniform(0.20, 0.30), ch * r.uniform(0.24, 0.34), r)))
    for _ in range(5):
        parts.append((1, blob(cx + r.uniform(-0.42, 0.24) * w, cy + r.uniform(-0.34, 0.12) * ch,
                              w * r.uniform(0.17, 0.26), ch * r.uniform(0.20, 0.28), r)))
    for _ in range(3):
        parts.append((2, blob(cx + r.uniform(-0.40, 0.04) * w, cy + r.uniform(-0.40, -0.10) * ch,
                              w * r.uniform(0.11, 0.17), ch * r.uniform(0.12, 0.18), r)))
    for tone, pts in parts:
        if N:
            if tone < 2:
                g.append(P(pts, mix(mix('#121217', sh, 0.06), NFAR, min(1.0, hz * 1.6))))
        else:
            g.append(P(pts, col((sh, mid, lit)[tone], h=hz)))


# ------------------------------------------------------------------ the far distance
def far_layer(g):
    r = rg('far')
    # the heights up the river (Belmont, Arlington) and Cambridge's roofs and trees behind everything
    pts = [(-6, 137)]
    x = -6.0
    while x < 392:
        pts.append((x, 131.9 - 1.7 * max(0.0, math.sin(x / 47.0 + 1.0)) - r.uniform(0, 0.5)))
        x += r.uniform(3, 7)
    pts += [(392, 132), (392, 137)]
    g.append(P(pts, col('#9eb0c3', h=0.35)))
    pts = [(U(120), 137)]
    x = U(120)
    while x < 392:
        y = 129.6 - r.uniform(0, 1.6) - (1.6 if 150 < x < 262 else 0)
        pts += [(x, y), (x + r.uniform(2, 5), y)]
        x = pts[-1][0]
    pts += [(392, 137)]
    g.append(P(pts, col('#8ea1b4', h=0.25)))


# ------------------------------------------------------------------ the water
def water(g):
    if N:
        g.append(R(-6, 134.3, 392, 170, grad([(0, '#25222a'), (0.3, '#1a191f'), (1, '#131217')], 134.3, 150)))
    else:
        g.append(R(-6, 134.3, 392, 170, grad([(0, '#8fb3cf'), (0.12, '#6f9cc0'), (0.45, '#4c7ca7'), (1, '#33618d')],
                                             134.3, 150)))


EDGE = [(-6, 154), (V(22), 148.8), (V(38), 145.6), (V(54), 142.8), (V(70), 140.5), (V(82), 138.9), (BX0, 137.7), (U(107), 136.1),
        (U(127), 134.5)]


def banks(g):
    """The land: the near (Boston) bank wedge on the left and the Cambridge bank across the river."""
    grass, grass2 = '#7d9c4e', '#6d8c45'
    # Cambridge bank up the river (behind the footbridge), then straight across
    g.append(P([(U(128), 134.0), (U(128), 134.5), (U(146), 135.3), (BX1, 135.9), (392, 135.9), (392, 133.8)], col(grass2, h=0.05)))
    # the near bank: from the apex up the river down to the viewer's feet on the left
    g.append(P([(-6, 133.9), (U(125), 134.1), (U(127), 134.5)] + EDGE[::-1], col(grass)))
    if not N:   # the riverside path
        xs = (22, 38, 54, 70, 82, 90)
        g.append(P([(V(x), edge_y(V(x)) - 1.0 - (96 - x) * 0.004) for x in xs[::-1]] +
                   [(V(x), edge_y(V(x)) - 1.5 - (96 - x) * 0.012) for x in xs], '#cfc6ad'))


def edge_y(x):
    """The near bank's water edge."""
    for (ax, ay), (bx, by) in zip(EDGE, EDGE[1:]):
        if ax <= x <= bx:
            return ay + (by - ay) * (x - ax) / (bx - ax)
    return 134.5


def upriver(g):
    """Up the Charles through the footbridge: the Anderson Bridge and both banks' trees, small and hazy."""
    brick = '#a8604a'
    g.append(R(U(116.5), 133.05, U(136.5), 134.45, col(brick, h=0.35)))
    g.append(R(U(116.5), 132.85, U(136.5), 133.1, col('#ddd3bf', h=0.35)))
    for cx in (120.5, 126.5, 132.5):
        g.append(P(arc(U(cx), 134.5, 2.2 * KB, 1.0, 0, 180, 6), col('#5d7da0', h=0.2) if not N else '#18171d'))
    i = 0
    x = 95.0
    while x < 159:            # trees on both banks, growing towards the viewer
        d = abs(x - 127) / 32.0
        h = 1.6 + 6.2 * d ** 1.3
        base = 134.3 + 1.2 * d if x > 127 else 134.3 + 0.5 * d
        tree(g, U(x), base, h, 2.2 + 3.4 * d, ('up', i), hz=0.32 * (1 - d) + 0.06, trunk=False)
        x += 1.5 + 2.6 * d
        i += 1
    # Weld Boathouse on the Cambridge bank: red tile roofs
    g.append(R(U(137.5), 132.7, U(145.5), 135.0, col('#b59b7a', h=0.2)))
    g.append(P([(U(136.9), 132.8), (U(138.6), 131.3), (U(144.4), 131.3), (U(146.1), 132.8)], col('#b2583c', h=0.2)))
    g.append(P([(U(140.2), 131.4), (U(141.5), 130.5), (U(142.8), 131.4)], col('#a04e36', h=0.2)))


# ------------------------------------------------------------------ Harvard: the Yard row (behind the river houses)
def harvard_back(g):
    r = rg('hback')
    pts = [(162.3, 137)]
    x = 162.3
    while x < 218:            # the Yard's and the Square's tree canopy and roofs
        pts.append((x, GY - 12.4 - r.uniform(0, 2.6)))
        x += r.uniform(1.5, 3.2)
    pts += [(218.3, 137)]
    g.append(P(pts, col('#6f8b5c', h=0.34)))
    lr = rg('hback', 'lights')
    for x0, w, h, c in ((175.0, 5.5, 17.4, '#b9b2a4'), (196.0, 6, 16.6, '#a8644f')):
        g.append(R(x0, GY - h, x0 + w, 134, col(c, h=0.3)))
        g.append(R(x0, GY - h, x0 + w, GY - h + 0.5, col(mul(c, 1.12), h=0.3)))
        for i in range(int(w / 1.7)):
            win(g, x0 + 0.6 + i * 1.7, GY - h + 1.3, 0.7, 0.9, lr, 0.35, hz=0.3)


def memorial_church(g, cx):
    s, hz = S_Y, 0.07
    Y = lambda m: GY - m * s
    fl = flood(Y(52), Y(16), 0.42, 0.9)
    c = lambda day, y, m=1.0: col(day, fl(y, m), hz)
    brick, brick_s, white, white_s = '#a7553f', '#8a4334', '#f5f2e9', '#cfd2d4'
    # the nave roof and the brick tower
    g.append(P([(cx - 11, Y(12)), (cx - 8, Y(17.5)), (cx + 6, Y(17.5)), (cx + 8, Y(12))], col('#5c646e', h=hz)))
    w = 6.6 * s / 2
    g.append(R(cx - w, Y(27), cx + w, Y(9), c(brick, Y(20), 0.62)))
    g.append(R(cx + w * 0.35, Y(27), cx + w, Y(9), c(brick_s, Y(20), 0.62)))
    g.append(R(cx - 0.55, Y(24.8), cx + 0.55, Y(21.4), c(white, Y(23))))            # arched window
    g.append(P(arc(cx, Y(24.8), 0.55, 0.55, 0, 180, 6), c(white, Y(25))))
    g.append(R(cx - w - 0.35, Y(27.8), cx + w + 0.35, Y(27), c(white, Y(27.4))))     # cornice
    # first white stage with its louvred arch and corner urns
    w1 = 5.2 * s / 2
    g.append(R(cx - w1, Y(32.6), cx + w1, Y(27.8), c(white, Y(30))))
    g.append(R(cx + w1 * 0.4, Y(32.6), cx + w1, Y(27.8), c(white_s, Y(30))))
    g.append(R(cx - 0.42, Y(31.4), cx + 0.42, Y(28.8), c('#4a4f58', Y(30), 0.5)))
    g.append(P(arc(cx, Y(31.4), 0.42, 0.42, 0, 180, 5), c('#4a4f58', Y(31.5), 0.5)))
    for sx in (-1, 1):
        g.append(P([(cx + sx * w1 - 0.22, Y(32.6)), (cx + sx * w1, Y(34.6)), (cx + sx * w1 + 0.22, Y(32.6))], c(white, Y(33.5))))
    g.append(R(cx - w1 - 0.25, Y(33.0), cx + w1 + 0.25, Y(32.5), c(white, Y(32.8))))
    # second stage (octagon)
    w2 = 3.5 * s / 2
    g.append(R(cx - w2, Y(36.6), cx + w2, Y(33.0), c(white, Y(35))))
    g.append(R(cx + w2 * 0.4, Y(36.6), cx + w2, Y(33.0), c(white_s, Y(35))))
    g.append(R(cx - 0.3, Y(35.8), cx + 0.3, Y(33.8), c('#4a4f58', Y(35), 0.5)))
    g.append(R(cx - w2 - 0.2, Y(37.0), cx + w2 + 0.2, Y(36.6), c(white, Y(36.8))))
    # the spire, its gold ball and vane
    g.append(P([(cx - 1.0, Y(37.0)), (cx - 0.1, Y(50.2)), (cx + 0.1, Y(50.2)), (cx + 1.0, Y(37.0))], c(white, Y(43))))
    g.append(P([(cx + 0.25, Y(37.0)), (cx + 0.02, Y(50.2)), (cx + 0.1, Y(50.2)), (cx + 1.0, Y(37.0))], c(white_s, Y(43))))
    g.append(C(cx, Y(50.6), 0.32, c('#d8a83a', Y(50), 1.1)))
    g.append(R(cx - 0.09, Y(52.2), cx + 0.09, Y(50.6), c('#d8a83a', Y(51), 1.1)))
    g.append(R(cx - 0.75, Y(52.0), cx + 0.55, Y(51.75), c('#d8a83a', Y(51), 1.1)))


def trap(x0, x1, yb, xt0, xt1, yt, f0, f1):
    """A horizontal band (f0..f1 of the height) of a roof that tapers from x0..x1 at yb to xt0..xt1 at yt."""
    def e(f):
        return x0 + (xt0 - x0) * f, x1 + (xt1 - x1) * f, yb + (yt - yb) * f
    a0, b0, y0 = e(f0)
    a1, b1, y1 = e(f1)
    return [(a0, y0), (b0, y0), (b1, y1), (a1, y1)]


def memorial_hall(g, cx):
    s, hz = S_Y, 0.07
    Y = lambda m: GY - m * s
    fl = flood(Y(59), Y(16), 0.22, 0.72)
    c = lambda day, y, m=1.0: col(day, fl(y, m), hz)
    brick, brick_s, buff = '#974636', '#7a372d', '#d2b283'
    slate, slate_s, red, pale = '#59636f', '#465059', '#a65440', '#8f9a9c'
    w = 12.5 * s / 2
    # the nave (Annenberg Hall) on the left and Sanders Theatre on the right: striped slate roofs with iron cresting
    nx0, nx1 = cx - w - 11.5, cx - w + 0.5
    g.append(R(nx0, Y(15), nx1, Y(9), c(brick, Y(12), 0.5)))
    roof = (nx0 - 0.3, nx1, Y(15), nx0 + 1.6, nx1, Y(26))
    g.append(P(trap(*roof, 0, 1), col(slate, h=hz)))
    for f0, f1, cc in ((0.22, 0.34, red), (0.5, 0.58, pale), (0.72, 0.82, red)):
        g.append(P(trap(*roof, f0, f1), col(cc, h=hz)))
    g.append(R(nx0 + 1.6, Y(26.6), nx1, Y(26), col('#3c4149', h=hz)))
    sx0, sx1 = cx + w - 0.5, cx + w + 8.5
    g.append(R(sx0, Y(15), sx1, Y(9), c(brick_s, Y(12), 0.5)))
    roof = (sx0, sx1 + 0.3, Y(15), sx0, sx1 - 4.6, Y(25))
    g.append(P(trap(*roof, 0, 1), col(slate_s, h=hz)))
    for f0, f1, cc in ((0.25, 0.38, red), (0.55, 0.63, pale), (0.78, 0.88, red)):
        g.append(P(trap(*roof, f0, f1), col(mul(cc, 0.88), h=hz)))
    g.append(R(sx0, Y(25.6), sx1 - 4.6, Y(25), col('#3c4149', h=hz)))
    # the tower shaft: dark red brick, buff stone bands, the arcaded belfry
    ytop, ybot = Y(33), Y(9)
    if N:
        g.append(R(cx - w, ytop, cx + w, ybot, grad([(0, c(brick, ytop)), (1, c(brick, Y(14)))], ytop, Y(14))))
    else:
        g.append(R(cx - w, ytop, cx + w, ybot, c(brick, 0)))
        g.append(R(cx + w * 0.3, ytop, cx + w, ybot, c(brick_s, 0)))
    for m in (21.5, 26.2):
        g.append(R(cx - w, Y(m + 0.5), cx + w, Y(m), c(buff, Y(m), 0.9)))
    for i in range(5):
        ax = cx - w + 0.75 + i * (2 * w - 1.5) / 4
        g.append(R(ax - 0.4, Y(31.0), ax + 0.4, Y(27.3), c('#3a2a2a', Y(29), 0.35)))
        g.append(P([(ax - 0.4, Y(31.0)), (ax, Y(32.0)), (ax + 0.4, Y(31.0))], c('#3a2a2a', Y(31), 0.35)))
    g.append(R(cx - w - 0.35, Y(34.1), cx + w + 0.35, Y(33), c(buff, Y(33.5), 0.9)))
    # corner pinnacles
    for sx in (-1, 1):
        px = cx + sx * (w - 0.15)
        g.append(R(px - 0.6, Y(37), px + 0.6, Y(34.1), c(brick if sx < 0 else brick_s, Y(35.5))))
        g.append(P([(px - 0.75, Y(37)), (px, Y(41.2)), (px + 0.75, Y(37))], c(slate if sx < 0 else slate_s, Y(39), 0.8)))
    # the steep pyramid roof in banded slate, cut off under its iron cresting
    roof = (cx - w + 0.3, cx + w - 0.3, Y(34.1), cx - w * 0.44, cx + w * 0.44, Y(50.2))
    g.append(P(trap(*roof, 0, 1), c(slate, Y(42), 0.75)))
    for f0, f1, cc in ((0.16, 0.26, red), (0.40, 0.46, pale), (0.58, 0.68, red), (0.82, 0.88, pale)):
        g.append(P(trap(*roof, f0, f1), c(cc, Y(34.1 + 16.1 * f0), 0.75)))
    g.append(P([(cx + w * 0.25, Y(34.1)), (cx + w - 0.3, Y(34.1)), (cx + w * 0.44, Y(50.2)), (cx + w * 0.22, Y(50.2))],
               '#20242c' if not N else '#141318', 0.30))
    # the dormer on the face
    g.append(P([(cx - 1.25, Y(36.2)), (cx, Y(41.6)), (cx + 1.25, Y(36.2))], c(buff, Y(38), 0.8)))
    g.append(P([(cx - 0.75, Y(36.2)), (cx, Y(39.8)), (cx + 0.75, Y(36.2))], c('#33282a', Y(38), 0.3)))
    # cresting and the three finials
    g.append(R(cx - w * 0.5, Y(51.0), cx + w * 0.5, Y(50.2), c('#3a3f47', Y(50.5), 0.6)))
    for i in range(7):
        fx = cx - w * 0.46 + i * w * 0.92 / 6
        g.append(R(fx - 0.09, Y(52.2), fx + 0.09, Y(51.0), c('#3a3f47', Y(51.5), 0.6)))
    for dx, top in ((-w * 0.44, 52.8), (0, 54.0), (w * 0.44, 52.8)):
        g.append(R(cx + dx - 0.11, Y(top), cx + dx + 0.11, Y(51.0), c('#3a3f47', Y(54), 0.6)))
        g.append(C(cx + dx, Y(top), 0.24, c('#c9a24a', Y(54), 0.8)))


# ------------------------------------------------------------------ Harvard: the river houses
BRICK, BRICK_S, BRICK_L = '#a4523d', '#86402f', '#b05c45'
TRIM, TRIM_S = '#f3efe4', '#cdd0d2'
SLATE, SLATE_S = '#5f6872', '#4a525c'


def house(g, x0, x1, eave, ridge, key, hips=(1, 1), chimneys=3, p=0.3):
    """A neo-Georgian range: brick, white cornice and sash windows, slate hip roof with dormers, brick chimneys."""
    s = S_H
    r, lr = rg('house', key), rg('house', key, 'lights')
    ye, yr = GY - eave * s, GY - ridge * s
    ins = (ye - yr) * 1.1
    # chimneys first (they stand behind the ridge)
    for i in range(chimneys):
        cxm = x0 + (i + 0.5) * (x1 - x0) / chimneys + r.uniform(-1.0, 1.0)
        ct = yr - r.uniform(1.5, 2.4)
        g.append(R(cxm - 0.6, ct, cxm + 0.6, yr + 1.0, col(BRICK_L)))
        g.append(R(cxm + 0.15, ct, cxm + 0.6, yr + 1.0, col(BRICK_S)))
        g.append(R(cxm - 0.7, ct - 0.25, cxm + 0.7, ct, col('#c9b9a0')))
    g.append(R(x0, ye, x1, 135.4, col(BRICK)))
    roof = [(x0 - 0.3, ye - 0.3), (x0 + ins * hips[0], yr), (x1 - ins * hips[1], yr), (x1 + 0.3, ye - 0.3)]
    g.append(P(roof, col(SLATE)))
    if hips[1]:
        g.append(P([(x1 - ins, yr), (x1 + 0.3, ye - 0.3), (x1 - ins * 0.3, ye - 0.3)], col(SLATE_S)))
    g.append(R(x0 - 0.3, ye - 0.3, x1 + 0.3, ye + 0.12, col(TRIM)))
    g.append(R(x0, ye + 0.12, x1, ye + 0.5, col(BRICK_S)))
    # dormers on the roof
    n = max(2, int((x1 - x0 - 2 * ins) / 2.6))
    for i in range(n):
        dx = x0 + ins + 0.6 + (i + 0.5) * (x1 - x0 - 2 * ins - 1.2) / n
        dy = ye - 0.3 - (ye - yr) * 0.42
        g.append(R(dx - 0.48, dy - 0.95, dx + 0.48, dy + 0.1, col(TRIM)))
        g.append(P([(dx - 0.62, dy - 0.95), (dx, dy - 1.5), (dx + 0.62, dy - 0.95)], col(SLATE_S)))
        win(g, dx - 0.27, dy - 0.75, 0.54, 0.7, lr, p)
    # sash windows, a white band over the ground floor
    storey = 3.3 * s
    cols = max(2, int((x1 - x0) / 2.15))
    gap = (x1 - x0) / cols
    y = ye + 0.95
    while y < 133.6:
        for i in range(cols):
            win(g, x0 + (i + 0.5) * gap - 0.38, y, 0.76, 1.45, lr, p, frame=TRIM)
        y += storey
    if not N:
        g.append(R(x0, ye + 0.95 + 2 * storey - 0.75, x1, ye + 0.95 + 2 * storey - 0.5, col(TRIM), 0.8))


def pediment(g, cx, w, eave, top, key):
    """A brick pavilion under a white-framed pediment with its carved cartouche."""
    s = S_H
    ye, yt = GY - eave * s, GY - top * s
    g.append(R(cx - w / 2, ye, cx + w / 2, 135.4, col(BRICK_L)))
    g.append(P([(cx - w / 2 - 0.35, ye), (cx, yt), (cx + w / 2 + 0.35, ye)], col(TRIM)))
    g.append(P([(cx - w / 2 + 0.55, ye - 0.25), (cx, yt + 0.6), (cx + w / 2 - 0.55, ye - 0.25)], col(BRICK)))
    g.append(C(cx, ye - (ye - yt) * 0.36, 0.55, col(TRIM)))
    lr = rg('ped', key)
    y = ye + 0.95
    while y < 133.6:
        for dx in (-w / 4, w / 4):
            win(g, cx + dx - 0.38, y, 0.76, 1.45, lr, 0.35, frame=TRIM)
        y += 3.3 * s


def balustrade(g, x0, x1, ytop, ybot, c):
    g.append(R(x0, ytop, x1, ytop + 0.22, c))
    g.append(R(x0, ybot - 0.2, x1, ybot, c))
    n = max(3, int((x1 - x0) / 0.55))
    for i in range(n + 1):
        bx = x0 + i * (x1 - x0) / n
        g.append(R(bx - 0.09, ytop, bx + 0.09, ybot, c))


def gold_vane(g, cx, y, c):
    """The gilded ball and weathervane on a cupola: y is the ball's foot."""
    g.append(C(cx, y - 0.45, 0.45, c))
    g.append(R(cx - 0.09, y - 2.3, cx + 0.09, y - 0.45, c))
    g.append(R(cx - 0.8, y - 2.05, cx + 0.6, y - 1.8, c))


def eliot_tower(g, cx):
    """Eliot House: the white cupola with corner columns, an arched opening and a green dome."""
    s = S_H
    Y = lambda m: GY - m * s
    fl = flood(Y(34), Y(17), 0.5, 0.92)
    c = lambda day, y, m=1.0: col(day, fl(y, m))
    g.append(R(cx - 3.2 * s, Y(20.6), cx + 3.2 * s, Y(16.4), c(TRIM, Y(18.5))))
    g.append(R(cx + 1.2 * s, Y(20.6), cx + 3.2 * s, Y(16.4), c(TRIM_S, Y(18.5))))
    balustrade(g, cx - 3.5 * s, cx + 3.5 * s, Y(21.6), Y(20.6), c(TRIM, Y(21)))
    g.append(R(cx - 2.2 * s, Y(28.0), cx + 2.2 * s, Y(20.6), c(TRIM, Y(24))))
    g.append(R(cx + 1.0 * s, Y(28.0), cx + 2.2 * s, Y(20.6), c(TRIM_S, Y(24))))
    g.append(R(cx - 0.75 * s, Y(26.4), cx + 0.75 * s, Y(22.2), c('#3d4450', Y(24), 0.3)))
    g.append(P(arc(cx, Y(26.4), 0.75 * s, 0.75 * s, 0, 180, 6), c('#3d4450', Y(26.5), 0.3)))
    for sx in (-1, 1):                                   # corner columns
        g.append(R(cx + sx * 2.5 * s - 0.2, Y(27.6), cx + sx * 2.5 * s + 0.2, Y(21.2), c(TRIM if sx < 0 else TRIM_S, Y(24))))
    g.append(R(cx - 2.9 * s, Y(28.6), cx + 2.9 * s, Y(27.9), c(TRIM, Y(28.2))))
    g.append(R(cx - 1.9 * s, Y(30.0), cx + 1.9 * s, Y(28.6), c(TRIM, Y(29.3))))
    g.append(R(cx + 0.8 * s, Y(30.0), cx + 1.9 * s, Y(28.6), c(TRIM_S, Y(29.3))))
    green, green_l, green_s = '#2f8a66', '#49a57e', '#226a4f'
    g.append(P(arc(cx, Y(30.0), 1.95 * s, 2.6 * s, 0, 180, 12), c(green, Y(31), 0.75)))
    g.append(P(arc(cx, Y(30.0), 1.95 * s, 2.6 * s, 0, 85, 8) + arc(cx, Y(30.0), 0.8 * s, 2.6 * s, 85, 0, 8), c(green_s, Y(31), 0.75)))
    g.append(P(arc(cx, Y(30.0), 1.95 * s, 2.6 * s, 180, 105, 8) + arc(cx, Y(30.0), 1.2 * s, 2.6 * s, 105, 180, 8), c(green_l, Y(31), 0.75)))
    gold_vane(g, cx, Y(32.5), c('#d8a83a', Y(33), 1.1))


def lowell_tower(g, cx):
    """Lowell House: brick shaft, two white belfry stages with balustrades, the blue dome, lantern and spirelet."""
    s = S_H
    Y = lambda m: GY - m * s
    fl = flood(Y(42), Y(17), 0.5, 0.92)
    c = lambda day, y, m=1.0: col(day, fl(y, m))
    w = 3.6 * s
    g.append(R(cx - w, Y(21.5), cx + w, Y(12), c(BRICK, Y(18), 0.55)))
    g.append(R(cx + w * 0.35, Y(21.5), cx + w, Y(12), c(BRICK_S, Y(18), 0.55)))
    g.append(R(cx - 0.5, Y(19.4), cx + 0.5, Y(16.2), c(TRIM, Y(18))))
    g.append(P(arc(cx, Y(19.4), 0.5, 0.5, 0, 180, 6), c(TRIM, Y(19.5))))
    g.append(R(cx - w - 0.3, Y(22.2), cx + w + 0.3, Y(21.5), c(TRIM, Y(21.8))))
    balustrade(g, cx - w - 0.1, cx + w + 0.1, Y(23.3), Y(22.2), c(TRIM, Y(22.8)))
    w1 = 2.95 * s
    g.append(R(cx - w1, Y(28.7), cx + w1, Y(22.2), c(TRIM, Y(25.5))))
    g.append(R(cx + w1 * 0.45, Y(28.7), cx + w1, Y(22.2), c(TRIM_S, Y(25.5))))
    for dx in (-1.55 * s, 0, 1.55 * s):
        g.append(R(cx + dx - 0.36, Y(26.6), cx + dx + 0.36, Y(23.8), c('#3d4450', Y(25), 0.3)))
        g.append(P(arc(cx + dx, Y(26.6), 0.36, 0.36, 0, 180, 5), c('#3d4450', Y(26.7), 0.3)))
    g.append(R(cx - w1 - 0.3, Y(29.3), cx + w1 + 0.3, Y(28.7), c(TRIM, Y(29))))
    balustrade(g, cx - w1 + 0.1, cx + w1 - 0.1, Y(30.3), Y(29.3), c(TRIM, Y(29.8)))
    w2 = 2.0 * s
    g.append(R(cx - w2, Y(34.3), cx + w2, Y(29.3), c(TRIM, Y(32))))
    g.append(R(cx + w2 * 0.45, Y(34.3), cx + w2, Y(29.3), c(TRIM_S, Y(32))))
    for dx in (-0.95 * s, 0.95 * s):
        g.append(R(cx + dx - 0.28, Y(33.1), cx + dx + 0.28, Y(30.9), c('#3d4450', Y(32), 0.3)))
        g.append(P(arc(cx + dx, Y(33.1), 0.28, 0.28, 0, 180, 5), c('#3d4450', Y(33.2), 0.3)))
    g.append(R(cx - w2 - 0.25, Y(34.8), cx + w2 + 0.25, Y(34.3), c(TRIM, Y(34.5))))
    blue, blue_l, blue_s = '#2f61a6', '#4a80c4', '#234a82'
    g.append(P(arc(cx, Y(34.8), 2.05 * s, 2.5 * s, 0, 180, 12), c(blue, Y(36), 0.75)))
    g.append(P(arc(cx, Y(34.8), 2.05 * s, 2.5 * s, 0, 85, 8) + arc(cx, Y(34.8), 0.85 * s, 2.5 * s, 85, 0, 8), c(blue_s, Y(36), 0.75)))
    g.append(P(arc(cx, Y(34.8), 2.05 * s, 2.5 * s, 180, 105, 8) + arc(cx, Y(34.8), 1.25 * s, 2.5 * s, 105, 180, 8), c(blue_l, Y(36), 0.75)))
    g.append(R(cx - 0.55, Y(38.5), cx + 0.55, Y(37.0), c(TRIM, Y(37.7))))
    g.append(R(cx - 0.7, Y(39.0), cx + 0.7, Y(38.5), c('#d8a83a', Y(38.7), 1.1)))
    g.append(P([(cx - 0.3, Y(39.0)), (cx - 0.05, Y(41.6)), (cx + 0.05, Y(41.6)), (cx + 0.3, Y(39.0))], c(TRIM, Y(40))))
    g.append(R(cx - 0.8, Y(42.0), cx + 0.6, Y(41.7), c('#d8a83a', Y(41.8), 1.1)))
    g.append(C(cx, Y(41.45), 0.28, c('#d8a83a', Y(41.5), 1.1)))


def dunster_tower(g, cx):
    """Dunster House: the white clock stage with its red dials, the tall arched belfry and the red dome."""
    s = S_H
    Y = lambda m: GY - m * s
    fl = flood(Y(37.5), Y(16), 0.5, 0.92)
    c = lambda day, y, m=1.0: col(day, fl(y, m))
    w = 3.3 * s
    g.append(R(cx - w, Y(22.0), cx + w, Y(15.6), c(TRIM, Y(19))))
    g.append(R(cx + w * 0.45, Y(22.0), cx + w, Y(15.6), c(TRIM_S, Y(19))))
    g.append(C(cx, Y(19.2), 1.05, c('#d8a83a', Y(19.2))))
    g.append(C(cx, Y(19.2), 0.82, c('#a82a2c', Y(19.2))))
    g.append(R(cx - w - 0.3, Y(22.6), cx + w + 0.3, Y(22.0), c(TRIM, Y(22.3))))
    balustrade(g, cx - w - 0.1, cx + w + 0.1, Y(23.7), Y(22.6), c(TRIM, Y(23.1)))
    w1 = 2.3 * s
    g.append(R(cx - w1, Y(30.6), cx + w1, Y(22.6), c(TRIM, Y(26.5))))
    g.append(R(cx + w1 * 0.45, Y(30.6), cx + w1, Y(22.6), c(TRIM_S, Y(26.5))))
    for dx in (-0.95 * s, 0.95 * s):
        g.append(R(cx + dx - 0.34, Y(28.6), cx + dx + 0.34, Y(24.6), c('#3d4450', Y(26.5), 0.3)))
        g.append(P(arc(cx + dx, Y(28.6), 0.34, 0.34, 0, 180, 5), c('#3d4450', Y(28.7), 0.3)))
    g.append(R(cx - w1 - 0.3, Y(31.2), cx + w1 + 0.3, Y(30.6), c(TRIM, Y(30.9))))
    red, red_l, red_s = '#b22c2c', '#cf4a40', '#8a2024'
    yb = Y(31.2)
    ogee = [(cx - 2.35 * s, yb), (cx - 2.5 * s, yb - 1.0 * s), (cx - 2.2 * s, yb - 2.2 * s), (cx - 1.3 * s, yb - 3.3 * s),
            (cx - 0.45 * s, yb - 4.0 * s), (cx, yb - 4.9 * s)]
    g.append(P(ogee + [(2 * cx - x, y) for x, y in reversed(ogee[:-1])], c(red, Y(33), 0.75)))
    g.append(P([(cx + 0.6 * s, yb)] + [(2 * cx - x, y) for x, y in ogee[:-1]] + [(cx, yb - 4.9 * s), (cx + 0.3 * s, yb - 3.0 * s)],
               c(red_s, Y(33), 0.75)))
    g.append(P([ogee[0], ogee[1], ogee[2], ogee[3], (cx - 1.0 * s, yb - 2.4 * s), (cx - 1.5 * s, yb)], c(red_l, Y(33), 0.75)))
    gold_vane(g, cx, yb - 4.7 * s, c('#d8a83a', Y(36), 1.1))


def river_houses(g):
    # Lowell House stands a block back: only its tower clears the roofs in front
    lowell_tower(g, 183.5)
    house(g, 162.0, 182.0, 13.0, 17.0, 'eliot', chimneys=3)
    pediment(g, 171.0, 7.0, 13.0, 18.6, 'eliot')
    eliot_tower(g, 171.0)
    house(g, 182.0, 191.5, 11.6, 15.2, 'winthrop', hips=(0, 1), chimneys=2)
    house(g, 191.5, 204.5, 12.2, 15.8, 'leverett', chimneys=3)
    house(g, 204.5, 218.5, 12.6, 16.2, 'dunster', chimneys=3)
    pediment(g, 212.0, 7.0, 12.6, 17.8, 'dunster')
    dunster_tower(g, 212.0)


# ------------------------------------------------------------------ MIT
LS = dict(lit='#e8dfcc', mid='#d9cfba', sh='#b9ae9b', dk='#8e8676')
CONC = dict(lit='#dccfb6', mid='#c6b9a1', sh='#a99d88')


METAL = dict(lit='#f3f5f6', mid='#d0d8e0', sh='#93a0b0', dk='#6f7c8c')
NMETAL = dict(lit='#727a88', mid='#575e6b', sh='#3e434e', dk='#2b2e37')


def quad(g, bl, tl, tr, br, fill, side=None, f=0.74):
    """A tilted box face; side: the shaded strip along its right edge (from f of the width)."""
    g.append(P([bl, tl, tr, br], fill))
    if side:
        m = lambda a, b: (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
        g.append(P([m(bl, br), m(tl, tr), tr, br], side))


def stata(g, x0):
    """Building 32, the Stata Center (Frank Gehry, 2004), its south side as from the North Court, pushed together:
    the two brushed-steel drums, the white shell and the yellow fin in front of the colliding steel boxes, and the
    tall orange brick tower on the right (it runs on behind the timeline). v: dp above the bank."""
    Y = lambda v: GY - v
    fl = flood(Y(36), Y(0), 0.10, 0.48)
    c = lambda day, y, m=1.0: col(day, fl(y, m))
    lr = rg('stata', 'lights')
    mt = lambda k: NMETAL[k] if N else METAL[k]     # steel takes the night sky, not the lamps
    brick, brick_s, brick_l = '#d8915a', '#b3723f', '#e6a970'
    frame = None if N else '#f6f3ea'
    foot = 135.3

    def box_win(x, v, w=1.1, h=1.7, p=0.55):
        """A window in its projecting steel box."""
        if not N:
            g.append(R(x - 0.28, Y(v) + h - 0.1, x + w + 0.28, Y(v) + h + 0.3, METAL['sh']))
        win(g, x, Y(v), w, h, lr, p, frame=frame)

    # the brick tower
    tx = x0 + 11.3
    g.append(R(tx, Y(36.0), 272, foot, c(brick, Y(14), 0.5)))
    g.append(R(tx, Y(36.0), tx + 0.55, foot, c(brick_s, Y(14), 0.5)))
    g.append(R(tx - 0.12, Y(36.35), 272, Y(36.0), c(brick_l, Y(30), 0.5)))
    g.append(R(tx + 0.55, Y(17.9), 272, Y(17.7), c(brick_s, Y(14), 0.5), 0.6))
    for row in range(9):
        for i in range(4):
            win(g, tx + 1.2 + i * 2.3, Y(33.4 - row * 3.45), 1.15, 1.95, lr, 0.5, frame=frame)
    # the two brushed-steel drums on the left
    for a, b, ta, tb, top in ((0.15, 2.5, -0.05, 2.65, 22.5), (1.9, 4.2, 1.75, 4.5, 25.5)):
        f = lambda t, v: x0 + (a + (b - a) * t) + ((ta + (tb - ta) * t) - (a + (b - a) * t)) * v
        band = lambda t0, t1, fill: g.append(P([(f(t0, 0), foot), (f(t0, 1), Y(top)), (f(t1, 1), Y(top)), (f(t1, 0), foot)], fill))
        g.append(P(arc((f(0, 1) + f(1, 1)) / 2, Y(top), (f(1, 1) - f(0, 1)) / 2, 0.45, 0, 180, 8), mt('mid')))
        band(0, 1, mt('mid'))
        band(0, 0.07, mt('sh'))
        band(0.14, 0.40, mt('lit'))
        band(0.62, 1, mt('sh'))
        band(0.86, 1, mt('dk'))
        for v in (top - 5.0, top - 11.0):
            box_win(f(0.5, 0.6) - 0.55, v, 0.95, 1.5)
    # the steel boxes leaning on the tower: the upper one behind, the lower one tipping out to the left
    quad(g, (x0 + 8.7, Y(11.8)), (x0 + 6.8, Y(33.8)), (x0 + 11.3, Y(31.4)), (x0 + 11.9, Y(11.8)),
         mt('mid'), mt('sh'), 0.78)
    for v in (29.0, 24.2, 19.4, 14.8):
        box_win(x0 + 9.3 - (v - 11.8) * 0.07, v)
    g.append(P([(x0 + 7.7, Y(10.8)), (x0 + 5.9, Y(23.8)), (x0 + 9.0, Y(26.4)), (x0 + 10.8, Y(11.4))], mt('dk'), 0.7))
    quad(g, (x0 + 7.3, Y(11.0)), (x0 + 5.0, Y(24.2)), (x0 + 8.3, Y(27.2)), (x0 + 10.3, Y(11.6)),
         mt('lit'), mt('mid'), 0.80)
    for v in (22.0, 17.2):
        box_win(x0 + 7.9 - (v - 11.0) * 0.16, v)
    quad(g, (x0 + 8.1, foot), (x0 + 8.3, Y(11.6)), (x0 + 11.7, Y(12.0)), (x0 + 11.7, foot),
         c('#f3f4f1', Y(6)), c('#d0d6db', Y(6)), 0.74)
    g.append(P([(x0 + 8.3, Y(11.6)), (x0 + 11.7, Y(12.0)), (x0 + 11.7, Y(11.3)), (x0 + 8.3, Y(10.9))], mt('sh'), 0.75))
    box_win(x0 + 9.7, 8.6)
    # a tilted brick block under the drums
    g.append(P([(x0 + 0.6, foot), (x0 + 0.3, Y(7.6)), (x0 + 3.4, Y(8.4)), (x0 + 3.9, foot)], c(brick, Y(4), 0.8)))
    g.append(P([(x0 + 3.0, foot), (x0 + 3.4, Y(8.4)), (x0 + 3.9, foot)], c(brick_s, Y(4), 0.8)))
    # the white shell
    sx = x0 + 6.0
    g.append(P(arc(sx, foot, 4.0, 16.0, 180, 90, 12) + [(sx, foot)], c('#f7f7f4', Y(7), 1.5)))
    g.append(P(arc(sx, foot, 1.5, 16.0, 90, 0, 8) + [(sx, foot)], c('#c6ced6', Y(7), 1.5)))
    g.append(P(arc(sx, foot, 4.0, 16.0, 180, 90, 12) + arc(sx, foot, 3.15, 15.5, 90, 180, 12), c('#dde3e8', Y(7), 1.5)))
    # the yellow fin, leaning to the right
    yel, yel_l, yel_s = '#f0c21a', '#fad732', '#c6960e'
    quad(g, (x0 + 5.7, foot), (x0 + 6.6, Y(9.6)), (x0 + 9.4, Y(9.6)), (x0 + 8.7, foot), c(yel, Y(5), 2.0), c(yel_s, Y(5), 2.0), 0.76)
    quad(g, (x0 + 6.8, Y(9.0)), (x0 + 7.8, Y(16.6)), (x0 + 10.2, Y(17.0)), (x0 + 9.6, Y(9.0)), c(yel_l, Y(12), 2.0), c(yel, Y(12), 2.0), 0.78)
    # the brick terrace in front
    g.append(R(x0 + 0.4, Y(2.3), 272, foot, c(brick_s, Y(1), 0.9)))
    g.append(R(x0 + 0.4, Y(2.6), 272, Y(2.3), c(brick_l, Y(1), 0.9)))
    if N:       # the floodlights under the shell and the fin
        for x in (x0 + 4.4, x0 + 7.4):
            glow(g, x, Y(2.0), 1.2, '#ffe1a6', 0.3, 0.5)


def great_dome(g, cx, wings=(7.5, 0.0)):
    """Building 10: the Pantheon dome on its stepped drum and the ten-column portico with its attic; of the long wings
    only a piece of the left one is drawn (the Stata Center takes the right one's place)."""
    s = S_M
    Y = lambda m: GY - m * s
    fl = flood(Y(44), Y(2), 0.26, 0.95)
    c = lambda day, y, m=1.0: col(day, fl(y, m))
    lr = rg('mit', 'lights')
    pw = 44 * s
    x0 = cx - pw / 2
    # the wings (Killian Court's trees stand in front of them)
    for xa, xb in ((x0 - wings[0], x0), (x0 + pw, x0 + pw + wings[1])):
        if xb - xa < 0.1:
            continue
        g.append(R(xa, Y(20.5), xb, 135.2, col(LS['mid'], 0.10)))
        g.append(R(xa, Y(21.3), xb, Y(20.2), col(LS['lit'], 0.10)))
        g.append(R(xa, Y(20.2), xb, Y(19.8), col(LS['sh'], 0.06)))
        n = max(2, int((xb - xa) / 2.1))
        for i in range(n):
            bx = xa + (i + 0.5) * (xb - xa) / n
            for m0, m1 in ((17.6, 13.4), (12.2, 8.2), (7.0, 3.4)):
                win(g, bx - 0.42, Y(m0), 0.84, Y(m1) - Y(m0), lr, 0.4)
    # the drum and the dome
    rx = 16.5 * s
    g.append(R(cx - rx - 0.9, Y(27.2), cx + rx + 0.9, Y(23.5), c(LS['mid'], Y(26))))
    g.append(R(cx + rx * 0.55, Y(27.2), cx + rx + 0.9, Y(23.5), c(LS['sh'], Y(26))))
    cyl(g, cx - rx, cx + rx, Y(31.6), Y(27.2), c(LS['lit'], Y(29.5)), c(LS['mid'], Y(29.5)), c(LS['sh'], Y(29.5)))
    g.append(R(cx - rx - 0.45, Y(32.4), cx + rx + 0.45, Y(31.6), c(LS['lit'], Y(32))))
    g.append(R(cx - rx - 0.45, Y(31.6), cx + rx + 0.45, Y(31.3), c(LS['dk'], Y(31.5)), 0.6))
    for i, f in enumerate((0.965, 0.925, 0.885)):
        ya, yb = Y(32.4 + (i + 1) * 0.95), Y(32.4 + i * 0.95)
        cyl(g, cx - rx * f, cx + rx * f, ya, yb, c(LS['lit'], ya), c(LS['mid'], ya), c(LS['sh'], ya))
        g.append(R(cx - rx * f, yb - 0.12, cx + rx * f, yb, c(LS['dk'], yb), 0.45))
    yd = Y(35.25)
    drx, dry = rx * 0.86, (43.3 - 35.25) * s
    g.append(P(arc(cx, yd, drx, dry, 0, 180, 18), c('#d3cab6', Y(39))))
    g.append(P(arc(cx, yd, drx, dry, 0, 90, 10) + arc(cx, yd, drx * 0.38, dry, 90, 0, 10), c('#beb5a1', Y(39))))
    g.append(P(arc(cx, yd, drx, dry, 0, 90, 10) + arc(cx, yd, drx * 0.72, dry, 90, 0, 10), c('#a89f8c', Y(39))))
    g.append(P(arc(cx, yd, drx * 0.9, dry * 0.94, 172, 100, 10) + arc(cx, yd, drx * 0.5, dry * 0.94, 100, 172, 10), c('#e3dbc7', Y(39))))
    g.append(R(cx - 2.7, Y(44.0), cx + 2.7, Y(42.9), c(LS['lit'], Y(43.5))))
    g.append(R(cx + 1.0, Y(44.0), cx + 2.7, Y(42.9), c(LS['sh'], Y(43.5))))
    # the portico: steps, the shaded wall and its tall windows, ten Ionic columns, entablature and attic
    g.append(R(x0 - 1.6, Y(2.0), x0 + pw + 1.6, 135.2, c('#cfc5b0', Y(1))))
    g.append(R(x0 - 1.6, Y(1.0), x0 + pw + 1.6, Y(0.8), c(LS['sh'], Y(1)), 0.7))
    g.append(R(x0, Y(16.8), x0 + pw, Y(2.0), c('#6d665b', Y(9), 0.42)))
    cw = 1.05
    step = (pw - cw) / 9
    for i in range(9):
        gx = x0 + cw + i * step
        if N:
            g.append(R(gx + 0.3, Y(15.5), gx + step - cw - 0.3, Y(3.0), '#ffd796', 0.5))
        else:
            g.append(R(gx + 0.3, Y(15.5), gx + step - cw - 0.3, Y(3.0), '#454d5a'))
    for i in range(10):
        px = x0 + i * step
        g.append(R(px, Y(16.8), px + cw, Y(2.0), c(LS['lit'], Y(9))))
        g.append(R(px + cw * 0.62, Y(16.8), px + cw, Y(2.0), c(LS['sh'], Y(9))))
        g.append(R(px - 0.15, Y(16.8), px + cw + 0.15, Y(16.1), c(LS['lit'], Y(16.5))))
    g.append(R(x0 - 0.5, Y(19.4), x0 + pw + 0.5, Y(16.8), c(LS['mid'], Y(18))))
    g.append(R(x0 - 0.8, Y(19.9), x0 + pw + 0.8, Y(19.2), c(LS['lit'], Y(19.5))))
    g.append(R(x0 - 0.5, Y(17.25), x0 + pw + 0.5, Y(16.95), c(LS['dk'], Y(17)), 0.5))
    g.append(R(x0, Y(24.6), x0 + pw, Y(19.9), c(LS['mid'], Y(22))))
    g.append(R(x0, Y(24.6), x0 + 2.0, Y(19.9), c(LS['lit'], Y(22))))
    g.append(R(x0 + pw - 2.0, Y(24.6), x0 + pw, Y(19.9), c(LS['sh'], Y(22))))
    g.append(R(cx - 9.5, Y(22.7), cx + 9.5, Y(22.1), c(LS['dk'], Y(22.4)), 0.42))      # the inscription
    g.append(R(x0 - 0.35, Y(25.1), x0 + pw + 0.35, Y(24.5), c(LS['lit'], Y(24.8))))


def harvard(g):
    """Harvard, the hero: the whole group K_H times the size it was first drawn at, its left end at HX[1]."""
    with at(K_H, *HX):
        harvard_back(g)
        memorial_hall(g, 202.0)
        memorial_church(g, 192.5)
        river_houses(g)
        r = rg('drive')                 # Memorial Drive's old plane trees
        x, i = 164.0, 0
        while x < 217.5:
            h, w, stepx = r.uniform(7.4, 10.0), r.uniform(5.4, 7.0), r.uniform(5.0, 7.0)
            tree(g, x, 135.5, h, w, ('drive', i))
            x += stepx
            i += 1


def mit(g):
    """MIT at the water: the Great Dome across Killian Court, K_M times the size it was first drawn at."""
    with at(K_M, *MX):
        great_dome(g, 235.0, wings=(1.8, 1.8))
        for i, (x, h, w) in enumerate(((217.4, 11.5, 6.2), (252.7, 11.0, 6.0))):     # the court's big oaks
            tree(g, x, 135.0, h, w, ('court', i))
        g.append(R(221, 134.1, 249, 135.3, col('#86a552')))                         # the lawn in front of the steps
        r = rg('killian')
        x, i = 224.0, 0
        while x < 247:                                                               # young trees, kept low
            tree(g, x, 135.5, r.uniform(2.4, 3.0), r.uniform(2.6, 3.2), ('killian', i))
            x += r.uniform(5.0, 6.0)
            i += 1


def stata_group(g):
    with at(K_S, *SX):
        stata(g, 250.7)
        tree(g, 251.3, 135.0, 8.5, 4.6, ('court', 9))
        r = rg('vassar')
        x, i = 255.0, 0
        while x < 272:
            tree(g, x, 135.5, r.uniform(2.6, 3.6), r.uniform(2.6, 3.4), ('vassar', i))
            x += r.uniform(4.6, 6.0)
            i += 1


# ------------------------------------------------------------------ Memorial Drive and the river's edge
DOME_X = (MX[1] + (219.6 - MX[0]) * K_M, MX[1] + (250.4 - MX[0]) * K_M)       # the portico's ends


def riverside(g):
    # the grassy bank, MIT's granite river wall in front of the dome and on to the Stata Center
    g.append(P([(U(146), 135.2), (BX1, 135.7), (392, 135.7), (392, 136.35), (BX1, 136.35), (U(146), 135.6)], col('#6f8f47')))
    for x0, x1 in ((DOME_X[0] - 1.5, DOME_X[1] + 1.5), (249.0, 392)):
        g.append(R(x0, 135.3, x1, 136.3, col('#b9b3a6')))
        g.append(R(x0, 136.05, x1, 136.4, col('#7d7a74')))
    if N:                      # Memorial Drive's lamps and their reflections
        lr = rg('lamps')
        x = BX1 + 3.5
        while x < 392:
            glow(g, x, 133.7, 1.3, '#ffd9a0', 0.36, 0.5)
            g.append(R(x - 0.35, 136.6, x + 0.35, 136.6 + lr.uniform(3.5, 7), REFL[0]))
            x += lr.uniform(5.5, 7.5)


REFL = []


def reflections(g):
    r = rg('water')
    if N:
        REFL.append(grad([(0, '#ffc978', 0.5), (1, '#ffc978', 0)], 136.6, 143.5))
        # the floodlit portico and dome on the water
        for i in range(10):
            x = DOME_X[0] + i * (DOME_X[1] - DOME_X[0] - 1.3) / 9
            g.append(R(x, 136.6, x + 1.3, 136.6 + r.uniform(4, 7.5), REFL[0]))
        for _ in range(26):
            x, y = r.uniform(BX1, 392), r.uniform(137.2, 146)
            g.append(R(x, y, x + r.uniform(3, 10), y + 0.25, '#e8a970', round(r.uniform(0.12, 0.3), 2)))
        return
    # the far bank's trees and walls mirrored in the river, then sun glints
    g.append(R(BX1, 136.3, 392, 139.2, grad([(0, '#34502f', 0.55), (1, '#34502f', 0)], 136.3, 139.2)))
    g.append(R(DOME_X[0], 136.4, DOME_X[1], 142.0, grad([(0, '#efe6d2', 0.38), (1, '#efe6d2', 0)], 136.4, 142.0)))
    g.append(R(HX[1] + 2, 137.0, 248, 142.5, grad([(0, '#a4523d', 0.22), (1, '#a4523d', 0)], 137.0, 142.5)))
    g.append(R(262.4, 136.4, 272, 142.5, grad([(0, '#d9a473', 0.30), (1, '#d9a473', 0)], 136.4, 142.5)))
    g.append(R(258.0, 136.4, 261.6, 140.5, grad([(0, '#f3d04a', 0.32), (1, '#f3d04a', 0)], 136.4, 140.5)))
    for _ in range(46):
        x, y = r.uniform(-6, 392), r.uniform(137.0, 147)
        if (y < edge_y(x) + 0.6 and x < U(127)) or (BX0 - 2 < x < BX1 and y < 140.5):
            continue
        g.append(R(x, y, x + r.uniform(2.5, 11), y + 0.26, '#eaf2f8', round(r.uniform(0.25, 0.5), 2)))


# ------------------------------------------------------------------ the John W. Weeks Footbridge
def weeks_bridge(g):
    L = 94.0
    xa, xb = BX0, BX1
    sL, sR = 0.80, 0.60                 # the near (Boston) end is larger than the far one
    ywL, ywR = 137.6, 136.0

    def X(u):
        t = u / L
        return xa + (xb - xa) * (sL * t + (sR - sL) * t * t / 2) / ((sL + sR) / 2)

    def pt(u, v):
        t = u / L
        return X(u), ywL + (ywR - ywL) * t - v * (sL + (sR - sL) * t)

    deck = lambda u: 4.7 + 3.5 * (1 - ((u - L / 2) / (L / 2)) ** 2)
    spans = ((5.0, 30.0), (33.6, 60.4), (64.0, 89.0))

    def arch(u, a, b):
        um, half = (a + b) / 2, (b - a) / 2
        rise = deck(um) - 1.5 - 0.9
        rr = (half * half + rise * rise) / (2 * rise)
        return 0.9 + math.sqrt(max(0.0, rr * rr - (u - um) ** 2)) - (rr - rise)

    brick, brick_s, stone, stone_s = '#ad654c', '#8a4c3a', '#e4dac5', '#bdb29d'
    k = 0.30 if N else 0
    n = 40
    top = [pt(L * i / n, deck(L * i / n) + 1.1) for i in range(n + 1)]
    under = [pt(L, 0)]
    for a, b in reversed(spans):
        under += [pt(b, 0)] + [pt(b + (a - b) * i / 14, arch(b + (a - b) * i / 14, a, b)) for i in range(15)] + [pt(a, 0)]
    under += [pt(0, 0)]
    body = top + under
    if not N:   # its reflection: a soft band, darker under the abutments and piers
        g.append(P([pt(0, 0), pt(L, 0), (xb, ywR + 1.7), (xa, ywL + 2.4)], '#6a4a44', 0.16))
        for a, b in ((0, 5.0), (30.0, 33.6), (60.4, 64.0), (89.0, 94.0)):
            g.append(P([pt(a, 0), pt(b, 0), (pt(b, 0)[0], pt(b, 0)[1] + 3.0), (pt(a, 0)[0], pt(a, 0)[1] + 3.0)], '#6a4a44', 0.28))
    g.append(P(body, col(brick, k)))
    for a, b in spans:                   # the shaded soffit under each arch, then the limestone arch rings
        pts = [(b + (a - b) * i / 14) for i in range(15)]
        g.append(P([pt(u, arch(u, a, b)) for u in pts] + [pt(u, arch(u, a, b) - 0.9) for u in reversed(pts)], col(brick_s, k * 0.5)))
        g.append(P([pt(u, arch(u, a, b) + 0.75) for u in pts] + [pt(u, arch(u, a, b)) for u in reversed(pts)], col(stone, k)))
    for a, b in ((0, 5.0), (30.0, 33.6), (60.4, 64.0), (89.0, 94.0)):     # abutments and piers in limestone
        g.append(P([pt(a, 0), pt(a, 1.6), pt(b, 1.6), pt(b, 0)], col(stone_s, k)))
    for um in (31.8, 62.2):              # the medallions over the piers
        x, y = pt(um, deck(um) - 2.3)
        g.append(C(x, y, 0.8, col(stone, k)))
        g.append(C(x, y, 0.42, col(stone_s, k)))
    # deck cornice and balustrade
    g.append(P([pt(L * i / n, deck(L * i / n) + 1.1) for i in range(n + 1)] +
               [pt(L * i / n, deck(L * i / n)) for i in range(n, -1, -1)], col(stone, k)))
    g.append(P([pt(L * i / n, deck(L * i / n)) for i in range(n + 1)] +
               [pt(L * i / n, deck(L * i / n) - 0.35) for i in range(n, -1, -1)], col(brick_s, k)))
    for i in range(1, 47):
        x, y = pt(i * 2.0, deck(i * 2.0) + 0.15)
        g.append(R(x - 0.1, y - 0.55, x + 0.1, y, col(stone_s, k)))
    # lamp posts
    for u in (2.5, 31.8, 62.2, 91.5):
        x, y = pt(u, deck(u) + 1.1)
        sc = sL + (sR - sL) * u / L
        g.append(R(x - 0.13, y - 3.4 * sc, x + 0.13, y, col('#3b4048')))
        if N:
            glow(g, x, y - 3.7 * sc, 1.9, '#ffd9a0', 0.42, 0.55)
            g.append(R(x - 0.35, pt(u, 0)[1] + 0.6, x + 0.35, pt(u, 0)[1] + 6.0, REFL[0]))
        else:
            g.append(C(x, y - 3.7 * sc, 0.42 * sc / 0.7, '#f1efe6'))


# ------------------------------------------------------------------ the near left: Boston, Copley Square
S_L = 0.82                # dp per metre: the Boston Public Library
S_B = 0.16                # the Back Bay towers behind it
S_O = 0.42                # Old South Church's campanile


def bpl(g, x0):
    """The Boston Public Library's McKim Building (1895), its Copley Square front: the granite palazzo with thirteen
    arched windows over a plain ground storey, three arched doors with their iron lanterns, the two seated bronzes,
    the inscribed frieze, the copper cresting and the red tile roof. 68.6 m long, 21.3 m to the cornice."""
    s, hz = S_L, 0.03
    B = 134.6
    Y = lambda m: B - m * s
    W = 68.6 * s
    x1, cx = x0 + W, x0 + W / 2
    fl = flood(Y(22), Y(0), 0.40, 0.88)
    c = lambda day, m, k=1.0: col(day, fl(Y(m), k), hz)
    gran, gran_l, gran_s, gran_d = '#d5cbba', '#e6ddce', '#b9af9f', '#8f877a'
    copper = '#6fae9c'
    lr = rg('bpl', 'lights')
    # the tile roof with its copper ridge and the flagpole
    rt, ct = Y(26.4), Y(21.9)
    g.append(P([(x0 - 0.3, ct), (x0 + 5.2, rt), (x1 - 5.2, rt), (x1 + 0.3, ct)], col('#aa6249', h=hz)))
    g.append(P([(x1 - 5.2, rt), (x1 + 0.3, ct), (x1 - 2.4, ct)], col('#8a4e3c', h=hz)))
    g.append(P([(x0 - 0.3, ct), (x0 + 5.2, rt), (x0 + 6.4, rt), (x0 + 2.4, ct)], col('#bb7358', h=hz)))
    if not N:
        for f in (0.35, 0.68):
            y = ct + (rt - ct) * f
            g.append(R(x0 + 5.2 * f, y, x1 - 5.2 * f, y + 0.14, '#8a4e3c', 0.5))
    g.append(R(x0 + 5.0, rt - 0.32, x1 - 5.0, rt + 0.1, col(copper, h=hz)))
    g.append(R(cx - 0.09, rt - 2.6, cx + 0.09, rt - 0.3, col('#5b6068', h=hz)))
    # the wall: ground storey, main storey, frieze
    g.append(R(x0, Y(7.4), x1, B, c(gran, 3.5)))
    g.append(R(x0, Y(18.6), x1, Y(7.4), c(gran, 13)))
    g.append(R(x0, Y(20.5), x1, Y(18.6), c(gran, 19.5)))
    g.append(R(x1 - 0.55, Y(20.5), x1, B, c(gran_s, 10)))                     # the corner turning into the shade
    if not N:
        for m in (2.9, 4.4, 5.9):                                             # rusticated courses
            g.append(R(x0, Y(m), x1, Y(m) + 0.12, gran_s, 0.55))
    g.append(R(x0 - 0.2, Y(7.9), x1 + 0.2, Y(7.4), c(gran_l, 7.6)))
    g.append(R(x0, Y(18.95), x1, Y(18.6), c(gran_l, 18.8)))
    g.append(R(x0 + 2.6, Y(19.95), x1 - 2.6, Y(19.55), c(gran_d, 19.7), 0.5))   # the inscription
    # cornice and copper cresting
    g.append(R(x0 - 0.3, Y(20.55), x1 + 0.3, Y(20.25), c(gran_d, 20.4), 0.6))
    g.append(R(x0 - 0.55, Y(21.4), x1 + 0.55, Y(20.55), c(gran_l, 21)))
    g.append(R(x0 - 0.55, Y(21.95), x1 + 0.55, Y(21.4), col(copper, h=hz)))
    # the arcade: thirteen arched windows with their tablets
    m0 = 2.5 * s
    pitch = (W - 2 * m0) / 13
    hw = 1.58 * s
    glass = '#3c4d66'
    for i in range(13):
        bx = x0 + m0 + (i + 0.5) * pitch
        g.append(R(bx - hw - 0.3, Y(16.0), bx + hw + 0.3, Y(10.5), c(gran_l, 13)))
        g.append(P(arc(bx, Y(16.0), hw + 0.3, hw + 0.3, 0, 180, 10), c(gran_l, 16.5)))
        if N:
            lit = lr.choice(WARM)
            g.append(R(bx - hw, Y(16.0), bx + hw, Y(10.8), lit, 0.92))
            g.append(P(arc(bx, Y(16.0), hw, hw, 0, 180, 10), lit, 0.92))
            bar = '#7d6238'
        else:
            g.append(R(bx - hw, Y(16.0), bx + hw, Y(10.8), glass))
            g.append(P(arc(bx, Y(16.0), hw, hw, 0, 180, 10), glass))
            g.append(P(arc(bx, Y(16.0), hw, hw, 95, 180, 6) + arc(bx + 0.5, Y(16.0), hw, hw, 180, 100, 6), '#6f86a6', 0.8))
            bar = '#93a3b6'
        g.append(R(bx - 0.08, Y(16.0) - hw, bx + 0.08, Y(10.8), bar))
        for m in (16.0, 13.3):
            g.append(R(bx - hw, Y(m) - 0.07, bx + hw, Y(m) + 0.07, bar))
        g.append(R(bx - hw, Y(10.2), bx + hw, Y(8.4), c(gran_s, 9.3), 0.6))          # the memorial tablet
    # ground storey: square windows, and the three doors in the middle with their lanterns
    hp = 1.45 * s
    for i in range(13):
        bx = x0 + m0 + (i + 0.5) * pitch
        if i in (5, 6, 7):
            g.append(R(bx - hp - 0.28, Y(4.9), bx + hp + 0.28, Y(1.2), c(gran_l, 3)))
            g.append(P(arc(bx, Y(4.9), hp + 0.28, hp + 0.28, 0, 180, 10), c(gran_l, 5.5)))
            door = lr.choice(WARM) if N else '#2c3038'
            g.append(R(bx - hp, Y(4.9), bx + hp, Y(1.2), door, 0.95 if N else None))
            g.append(P(arc(bx, Y(4.9), hp, hp, 0, 180, 10), door, 0.95 if N else None))
            g.append(R(bx - 0.07, Y(4.9) - hp, bx + 0.07, Y(1.2), '#6a5a3e' if N else '#555b66'))
        else:
            if N:
                win(g, bx - 0.75, Y(5.6), 1.5, 1.7, lr, 0.45)
            else:
                g.append(R(bx - 0.9, Y(5.8), bx + 0.9, Y(3.4), gran_l))
                g.append(R(bx - 0.7, Y(5.6), bx + 0.7, Y(3.6), '#3a4250'))
    for i in (4.5, 5.5, 6.5, 7.5):                                            # the iron lanterns between the doors
        bx = x0 + m0 + (i + 0.5) * pitch
        if N:
            glow(g, bx, Y(4.6), 1.5, '#ffe2ad', 0.36, 0.6)
        else:
            g.append(R(bx - 0.08, Y(5.3), bx + 0.08, Y(3.4), '#2f3238'))
            for dx in (-0.45, 0, 0.45):
                g.append(C(bx + dx, Y(5.0 if dx else 5.5), 0.26, '#f3efe2'))
    # the platform and steps, the two bronzes on their pedestals, the lamp standards
    g.append(R(x0 - 1.8, Y(1.2), x1 + 1.8, B + 0.25, c(gran_l, 0.6)))
    g.append(R(x0 + m0 + 4.2 * pitch, Y(0.62), x0 + m0 + 8.8 * pitch, Y(0.5), c(gran_s, 0.5), 0.7))
    for i in (4.15, 8.85):
        bx = x0 + m0 + i * pitch
        g.append(R(bx - 0.85, Y(2.7), bx + 0.85, Y(0.0), c(gran_l, 1.5)))
        g.append(R(bx + 0.35, Y(2.7), bx + 0.85, Y(0.0), c(gran_s, 1.5)))
        bronze = col('#46564f', 0.25 if N else 0, hz)
        g.append(P([(bx - 0.75, Y(2.7)), (bx - 0.55, Y(4.3)), (bx + 0.1, Y(4.9)), (bx + 0.6, Y(4.1)), (bx + 0.75, Y(2.7))], bronze))
        g.append(C(bx + 0.05, Y(5.2), 0.36, bronze))
    for bx in (x0 + 1.2, x1 - 1.2):
        g.append(R(bx - 0.1, Y(5.4), bx + 0.1, Y(1.2), '#2f3238' if not N else '#131217'))
        if N:
            glow(g, bx, Y(5.8), 1.6, '#ffe2ad', 0.4, 0.55)
        else:
            for dx, m in ((-0.5, 5.3), (0.5, 5.3), (0, 5.9)):
                g.append(C(bx + dx, Y(m), 0.3, '#f5f2e6'))


def old_south(g, cx):
    """Old South Church's campanile at the library's corner: banded puddingstone, the open belfry, the pyramid roof."""
    hz = 0.10
    Y = lambda m: 134.6 - m * S_O
    k = 0.28 if N else 0
    st, st_s, band = '#b79c78', '#98805f', '#d9c9a8'
    w = 1.75
    g.append(R(cx - w, Y(52), cx + w, 134.6, col(st, k, hz)))
    g.append(R(cx + w * 0.3, Y(52), cx + w, 134.6, col(st_s, k, hz)))
    for m in (30, 40, 52):
        g.append(R(cx - w - 0.15, Y(m + 1.2), cx + w + 0.15, Y(m), col(band, k, hz)))
    for dx in (-0.8, 0.8):                                                   # the belfry's paired arches
        g.append(R(cx + dx - 0.38, Y(49.5), cx + dx + 0.38, Y(42.5), col('#4b4036', h=hz)))
        g.append(P(arc(cx + dx, Y(49.5), 0.38, 0.38, 0, 180, 5), col('#4b4036', h=hz)))
    g.append(R(cx - w - 0.3, Y(56), cx + w + 0.3, Y(53.2), col(band, k, hz)))
    g.append(P([(cx - w - 0.1, Y(56)), (cx, Y(71)), (cx + w + 0.1, Y(56))], col('#8f6f5c', k, hz)))
    g.append(P([(cx + 0.35, Y(56)), (cx, Y(71)), (cx + w + 0.1, Y(56))], col('#735746', k, hz)))
    g.append(R(cx - 0.07, Y(75), cx + 0.07, Y(70), col('#6fae9c', k, hz)))


def boston(g):
    """Left, under the clock: Boston's Copley Square. The Boston Public Library in front; behind it Back Bay's towers
    in the haze (the glass slab of 200 Clarendon, 111 Huntington's crown, the Prudential with its mast) and Old South
    Church's campanile."""
    hz = 0.24
    B = 134.6
    Y = lambda m: 134.2 - m * S_B
    lr = rg('boston', 'lights')

    def box(x0, x1, ytop, cc, side=0.38, p=0.24, lines=True):
        g.append(R(x0, ytop, x1, B, col(cc, h=hz)))
        g.append(R(x1 - (x1 - x0) * side, ytop, x1, B, col(mul(cc, 0.86), h=hz)))
        if N:
            y = ytop + 1.0
            while y < 116:
                x = x0 + 0.5
                while x < x1 - 0.9:
                    win(g, x, y, 0.62, 0.7, lr, p)
                    x += 1.15
                y += 1.5
        elif lines:
            y = ytop + 1.2
            while y < 118:
                g.append(R(x0, y, x1, y + 0.28, col(mul(cc, 0.84), h=hz)))
                y += 1.45

    # lower Back Bay blocks in the haze
    for x0, w, h, cc in ((-6, 7.5, 16.5, '#a3a9af'), (13.5, 6.5, 25.0, '#b3aa9c'), (47.0, 5.5, 24.5, '#9ea8b2'),
                         (57.5, 5.5, 9.0, '#b0a697'), (62.5, 6.0, 6.5, '#a65e48')):
        box(x0, x0 + w, 134.2 - h, cc)
    # 200 Clarendon (the John Hancock Tower): the narrow end with its notch, the long mirror face
    hx, ht = 3.6, Y(241)
    if N:
        g.append(P([(hx, ht + 0.6), (hx + 2.4, ht), (hx + 2.4, B), (hx, B)], '#2a3444'))
        g.append(P([(hx + 2.4, ht), (hx + 9.4, ht + 1.1), (hx + 9.4, B), (hx + 2.4, B)], '#1b2330'))
        y = ht + 2.2
        while y < 116:
            x = hx + 2.9
            while x < hx + 8.8:
                win(g, x, y, 0.62, 0.62, lr, 0.3)
                x += 0.98
            y += 1.3
    else:
        g.append(P([(hx, ht + 0.6), (hx + 2.4, ht), (hx + 2.4, B), (hx, B)], '#c6ddf0'))
        g.append(R(hx + 1.0, ht + 0.45, hx + 1.4, B, '#7aa4cf'))
        g.append(P([(hx + 2.4, ht), (hx + 9.4, ht + 1.1), (hx + 9.4, B), (hx + 2.4, B)],
                   grad([(0, '#4a7dba'), (0.65, '#7ba5d1'), (1, '#a3c0dc')], ht, B)))
        for y, hh, o in ((ht + 6.5, 2.2, 0.28), (ht + 14.0, 1.2, 0.20)):      # clouds in the glass
            g.append(R(hx + 2.4, y, hx + 9.4, y + hh, '#e4eef7', o))
    # 111 Huntington Avenue: the glass tower under its open crown
    cx = 27.2
    box(cx - 3.1, cx + 3.1, Y(150), '#8ea6bd', lines=False)
    g.append(P(arc(cx, Y(150), 3.1, 19 * S_B, 0, 180, 12), col('#d5dde5', 0.9 if N else 0, hz)))
    g.append(P(arc(cx, Y(150), 2.2, 13 * S_B, 0, 180, 10), col('#8ea6bd', 0.35 if N else 0, hz)))
    # the Prudential Tower: grey grid, the dark crown, the mast
    px, pt = 36.6, Y(228)
    box(px, px + 8.6, pt, '#b5b1a6', side=0.42, p=0.3)
    g.append(R(px - 0.3, pt, px + 8.9, pt + 3.0, col('#5d6168', h=hz)))
    g.append(R(px - 0.3, pt, px + 8.9, pt + 0.6, col('#e2dfd5', 0.9 if N else 0, hz)))
    g.append(R(px - 0.3, pt + 1.9, px + 8.9, pt + 2.45, '#ffdf9e' if N else col('#d8d4c8', h=hz)))
    g.append(R(px + 2.8, pt - 1.3, px + 5.8, pt, col('#8e8d88', h=hz)))
    g.append(R(px + 4.1, Y(276), px + 4.5, pt - 1.3, col('#7a7f86', h=hz)))
    if N:
        glow(g, px + 4.3, Y(276) + 0.3, 1.6, '#ff5a46', 0.36, 0.55)
    else:
        g.append(R(px + 4.1, Y(276), px + 4.5, Y(276) + 1.3, '#c8452f'))
    old_south(g, 56.2)
    bpl(g, 2.0)


def boston_near(g):
    """Copley Square's trees on the near bank, low enough to leave the library's front clear; lamps at night."""
    for i, (x, h, w) in enumerate(((54.5, 3.8, 3.6), (40, 6.5, 5.6), (24, 9.5, 7.6), (7, 12.5, 9.8), (-6, 14.5, 11.5))):
        tree(g, x, edge_y(x) - 1.7, h, w, ('near', i))
    if N:
        for x in (50, 38, 26, 13):
            glow(g, x, edge_y(x) - 3.2, 1.3, '#ffd9a0', 0.34, 0.45)


# ------------------------------------------------------------------ on the river
def boats(g):
    if N or not BOATS:
        return
    # an eight off the river houses
    bx, by = 196.0, 141.6
    g.append(P([(bx - 0.6, by), (bx + 11.6, by), (bx + 12.4, by + 0.14), (bx + 11.6, by + 0.3), (bx - 0.6, by + 0.3),
                (bx - 1.3, by + 0.14)], '#f2ecdc'))
    for i in range(8):
        rx = bx + 1.2 + i * 1.25
        g.append(R(rx - 0.18, by - 0.75, rx + 0.18, by, '#8c2332'))
        g.append(C(rx, by - 0.95, 0.24, '#d9b08c'))
        g.append(P([(rx, by - 0.3), (rx - 1.5, by + 0.95), (rx - 1.38, by + 1.05), (rx + 0.1, by - 0.2)], '#f5f0e2', 0.9))
    g.append(R(bx - 1.0, by + 0.55, bx + 12.0, by + 0.75, '#eaf2f8', 0.4))
    # MIT's sailing dinghies out on the basin
    for x, y, h in ((133.0, 140.2, 3.2), (142.5, 143.8, 4.2), (152.0, 139.6, 2.9), (162.0, 142.0, 3.7), (257.0, 140.2, 3.0)):
        g.append(P([(x - h * 0.34, y), (x + h * 0.36, y), (x + h * 0.27, y + h * 0.1), (x - h * 0.27, y + h * 0.1)], '#f4f4f0'))
        g.append(R(x - 0.06, y - h, x + 0.06, y, '#6a6f76'))
        g.append(P([(x + 0.08, y - h * 0.97), (x + h * 0.36, y - h * 0.12), (x + 0.08, y - h * 0.12)], '#ffffff'))
        g.append(P([(x - 0.08, y - h * 0.72), (x - h * 0.26, y - h * 0.12), (x - 0.08, y - h * 0.12)], '#e6ebf0'))
        g.append(R(x - h * 0.2, y + h * 0.18, x + h * 0.25, y + h * 0.18 + 0.22, '#ffffff', 0.35))


def build():
    g = []
    far_layer(g)
    water(g)
    banks(g)
    upriver(g)
    boston(g)
    mit(g)
    harvard(g)
    stata_group(g)
    reflections(g)
    riverside(g)
    weeks_bridge(g)
    boston_near(g)
    boats(g)
    what = ('night: the same view, floodlit landmarks, lit windows, lamps on Memorial Drive and the footbridge'
            if N else 'day, painted')
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 379.4 192.4" width="379.4" height="192.4">',
           '<!-- Cambridge, Massachusetts (%s): the Boston Public Library and Back Bay towers, the Weeks Footbridge, '
           'MIT (Great Dome), Harvard (Eliot, Lowell and Dunster towers, Memorial Church, Memorial Hall) and the '
           'Stata Center. Generated by tools/daypaint/cambridge.py -->' % what,
           '<defs>%s</defs>' % ''.join(DEFS)]
    out += [e for e in g if e]
    out.append('</svg>')
    open(OUT, 'w').write('\n'.join(out) + '\n')


build()
print('ok', OUT)
