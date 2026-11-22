#!/usr/bin/env python3
"""Generates apps/kurdbimmer_themes/hud/layouts/livehyb.json (the Live Hybrid theme), after a photo of BMW's Live Cockpit Professional in a plug-in hybrid
(2.jpeg): two chevron scales (the speed 0..330 km/h on the left, the revs 0..8 on the right) with a grey glossy panel, a white outline with its thin inner
line, tapered leaders and ticks, and a red hatched glow at the foot; a red needle at the value; the dark middle display where the Waze map opens; the big speed,
ELECTRIC / HYBRID with the drive mode, the kW power meter, the electric range, the battery gauge and the fuel gauge, READY. Every shape is drawn by shaders
(shaders.js LCSIDE, LCMID, LCBAND, PNEEDLE), no pictures; the numbers and words are the bitmap fonts. The numbers below are positions measured off the photo
(its 2000 px wide frame); L() puts them on the cluster. Edit this and regenerate."""
import json, math, os, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(ROOT, 'apps', 'kurdbimmer_themes', 'hud', 'layouts', 'livehyb.json')
FONT_DIR = os.path.join(ROOT, 'apps', 'kurdbimmer_themes', 'hud', 'fonts')
S = 1.245
DY = -2.6                                  # the sharp photo (2.jpeg) sits this far above the first one the numbers below were read from


def L(px, py): return (round(960 + (px - 1060) * S, 1), round((py + DY - 322) * S, 1))
def cell(font): return json.load(open(os.path.join(FONT_DIR, font + '.json')))['cellHeight']


def text(i, p, w, font, t, color='fg', align='center', **kw):
    """A text centred (or, left / right, starting / ending) at photo point p."""
    x, y = L(*p)
    h = cell(font)
    x0 = x - w / 2 if align == 'center' else (x - w if align == 'right' else x)
    d = {'id': i, 'type': 'text', 'z': 5, 'x': round(x0), 'y': round(y - h / 2), 'w': w, 'h': h, 'text': t, 'font': font, 'color': color, 'align': align}
    d.update(kw)
    return d


def icon(i, name, p, size, color, **kw):
    x, y = L(*p)
    d = {'id': i, 'type': 'icon', 'icon': name, 'z': 5, 'x': round(x - size / 2), 'y': round(y - size / 2), 'w': size, 'h': size, 'color': color}
    d.update(kw)
    return d


WHITE = [236, 238, 240, 255]
CYAN = [24, 208, 232, 255]
DIM = [150, 154, 158, 255]

L_OUT = [(877.8, 337.7), (845.0, 336.6), (769.7, 342.6), (699.8, 354.6), (618.6, 360.7), (576.9, 369.7), (526.5, 394.0), (486.9, 420.0), (452.2, 446.1), (418.3, 475.7), (395.8, 505.2), (368.3, 531.5), (355.3, 563.7), (356.0, 602.5), (367.6, 637.1), (387.8, 675.3), (404.7, 707.4), (430.8, 747.0), (461.9, 786.0), (492.1, 814.8), (523.4, 832.0)]
R_OUT = [(1286.7, 339.1), (1345.0, 341.6), (1430.1, 349.6), (1504.9, 360.1), (1549.9, 368.6), (1594.7, 385.0), (1631.1, 407.9), (1663.9, 433.1), (1699.0, 463.1), (1726.8, 490.9), (1750.8, 522.1), (1768.0, 557.3), (1769.0, 583.2), (1764.1, 606.2), (1751.5, 639.1), (1751.3, 678.3), (1718.3, 703.4), (1693.4, 742.2), (1669.9, 772.9), (1648.3, 795.7), (1627.6, 809.7), (1603.1, 815.8)]


POWER_O = [(1465.5, 474.9), (1482.9, 495.8), (1498.8, 515.9), (1514.0, 533.8), (1525.5, 552.4), (1529.8, 573.1), (1524.6, 594.6), (1514.3, 617.5), (1494.5, 641.8), (1478.8, 673.1)]
B_OUT = [(1792.9, 676.2), (1802.9, 693.7), (1808.6, 714.7), (1809.0, 737.8), (1803.8, 760.7), (1792.5, 781.3), (1779.7, 801.0), (1763.5, 818.5), (1744.6, 831.9), (1722.7, 836.6), (1700.5, 831.7)]
F_O = [(303.4, 677.5), (289.1, 695.3), (285.1, 718.0), (291.3, 740.9), (302.2, 763.2), (316.3, 786.3), (333.5, 809.8), (357.3, 827.3), (388.8, 825.8), (409.7, 844.4), (434.8, 845.6)]
LEFT_BOTTOM = [(522.1, 831.6), (545.2, 835.6), (600.1, 832.6), (700.0, 832.6), (789.9, 831.6), (872.2, 829.6), (893.4, 823.5), (911.4, 809.8), (949.8, 808.6), (996.9, 807.6)]
RIGHT_BOTTOM = [(1177.1, 804.6), (1230.1, 803.6), (1259.7, 804.8), (1278.6, 817.2), (1294.9, 826.8), (1340.3, 830.6), (1450.0, 839.6), (1560.0, 836.6), (1598.6, 821.7)]




def relax(P, times=1):
    """Evens a measured polyline out (the ends stay)."""
    P = [tuple(q) for q in P]
    for _ in range(times):
        P = [P[0]] + [((P[i - 1][0] + 2 * P[i][0] + P[i + 1][0]) / 4, (P[i - 1][1] + 2 * P[i][1] + P[i + 1][1]) / 4) for i in range(1, len(P) - 1)] + [P[-1]]
    return P


def thin(pts, n):
    """At most n points of a polyline, evenly picked (the ends stay)."""
    pts = list(pts)
    if len(pts) <= n: return pts
    return [pts[round(i * (len(pts) - 1) / (n - 1))] for i in range(n)]


def inner(pts, d, toward):
    """The polyline pushed d px towards a point (the inside of the chevron)."""
    out = []
    for i, p in enumerate(pts):
        a = pts[max(0, i - 1)]; b = pts[min(len(pts) - 1, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        n = (-ty, tx); ln = math.hypot(*n) or 1
        n = (n[0] / ln, n[1] / ln)
        if (toward[0] - p[0]) * n[0] + (toward[1] - p[1]) * n[1] < 0:
            n = (-n[0], -n[1])
        out.append((p[0] + n[0] * d, p[1] + n[1] * d))
    return out


def nearest_on(path, p):
    best = None
    for a, b in zip(path[:-1], path[1:]):
        ab = (b[0] - a[0], b[1] - a[1])
        u = max(0, min(1, ((p[0] - a[0]) * ab[0] + (p[1] - a[1]) * ab[1]) / max(ab[0] ** 2 + ab[1] ** 2, 1e-9)))
        q = (a[0] + u * ab[0], a[1] + u * ab[1])
        d = math.hypot(p[0] - q[0], p[1] - q[1])
        if best is None or d < best[0]: best = (d, q)
    return best[1]


MID = (1060, 600)
li = inner(L_OUT, 80, MID)
ri = inner(R_OUT, 72, MID)
# the grey panels: the inside of each outline, closed along the middle display's edge
PANEL_L = thin(li[1:], 9) + [(790, 778), (716, 612), (760, 500), (830, 415), (905, 395)]
PANEL_R = thin(ri[1:], 9) + [(1560, 790), (1372, 772), (1385, 690), (1392, 600), (1350, 500), (1300, 425), (1262, 392)]
CENTER = [(905, 400), (1010, 392), (1250, 392), (1330, 415), (1375, 470), (1388, 560), (1383, 650), (1358, 728), (1318, 774), (1250, 792), (1000, 792), (900, 782), (836, 742), (796, 662), (786, 572), (800, 482)]
SPEED = [(0, (658, 781)), (30, (573, 782)), (60, (514, 726)), (90, (467, 652)), (120, (440, 580)), (150, (478, 512)), (180, (538, 462)), (210, (590, 421)), (240, (658, 400)), (270, (734, 386)), (300, (807, 382)), (330, (879, 378))]
REV = [(1, (1600, 749)), (2, (1654, 665)), (3, (1690, 574)), (4, (1648, 498)), (5, (1575, 440)), (6, (1486, 404)), (7, (1392, 386)), (8, (1290, 382))]

SPD_MARKS = [(0, (523.4, 832.0)), (1, (502.3, 820.4)), (2, (438.1, 756.1)), (3, (390.5, 680.4)), (4, (355.7, 587.6)), (5, (395.2, 505.8)), (6, (452.1, 446.2)), (7, (525.9, 394.4)), (8, (618.2, 360.8)), (9, (699.6, 354.6)), (10, (789.6, 341.0)), (11, (877.3, 337.7))]
REV_MARKS = [(0, (1603.1, 815.8)), (1, (1649.6, 794.3)), (2, (1717.3, 704.9)), (3, (1768.9, 583.6)), (4, (1698.6, 462.7)), (5, (1630.8, 407.7)), (6, (1550.4, 368.8)), (7, (1430.6, 349.7)), (8, (1345.4, 341.6))]

# ---------------------------------------------------------------- the layout
W = [{'id': 'bg', 'type': 'fill', 'class': 'content', 'z': 0, 'x': 0, 'y': 0, 'w': 1920, 'h': 660, 'color': 'bg'}]
HOLE = {'hole': [668, 128, 628, 436], 'holeWhen': 'mapUp', 'holeInset': 0, 'holeRadius': 56}


def box(pts, pad):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, y0 = max(0, int(min(xs) - pad)), max(0, int(min(ys) - pad))
    return x0, y0, min(1920, int(max(xs) + pad)) - x0, min(660, int(max(ys) + pad)) - y0


def lay(pts): return [L(*q) for q in pts]


def side(i, out_ph, panel_ph, marks, nums, focus_ph, glow_ph, conn):
    out, panel = lay(out_ph), lay(panel_ph)
    path = lay(relax(out_ph, 2))
    leaders = []
    for (m, rp), (_, npos) in zip(marks, nums):
        r, n = L(*rp), L(*npos)
        d = (n[0] - r[0], n[1] - r[1]); ln = math.hypot(*d) or 1
        u = (d[0] / ln, d[1] / ln)
        leaders.append([round(r[0] + u[0] * 4, 1), round(r[1] + u[1] * 4, 1), round(n[0] - u[0] * 34, 1), round(n[1] - u[1] * 28, 1)])
    x0, y0, w, h = box(out + panel + [L(*glow_ph[:2]), L(*glow_ph[2:])], 40)
    return {'id': i, 'type': 'lcside', 'class': 'content', 'z': 2, 'x': x0, 'y': y0, 'w': w, 'h': h, 'conn': conn,
            'outline': [list(q) for q in (path if len(path) <= 24 else thin(path, 24))], 'panel': [list(q) for q in panel], 'leaders': leaders[:12],
            'focus': list(L(*focus_ph)), 'lead': 1.0, 'width': 3.8, 'tickStep': 33, 'glow': 1.5,
            'glowBox': list(L(*glow_ph[:2])) + list(L(*glow_ph[2:])), 'panelColor': [44, 47, 53]}


MX0, MY0, MW, MH = box(lay(CENTER), 6)
W.append({'id': 'middle', 'type': 'lcmid', 'class': 'content', 'z': 1, 'x': MX0, 'y': MY0, 'w': MW, 'h': MH, 'conn': 3, 'poly': [list(q) for q in lay(CENTER)],
          'color': [58, 66, 78], 'light': 1.0, **HOLE})
W.append(side('side_l', thin(L_OUT, 14) + thin(LEFT_BOTTOM, 10)[1:], PANEL_L, SPD_MARKS, SPEED, (880, 590), (548, 730, 720, 790), 1))
W.append(side('side_r', thin(R_OUT, 14) + thin(RIGHT_BOTTOM[::-1], 10)[1:], PANEL_R, REV_MARKS[1:], REV, (1290, 590), (1400, 726, 1590, 794), 2))
# ---- the scale numbers
for k, (v, p) in enumerate(SPEED):
    W.append(text('sk%d' % v, p, 100, 'h_scale', str(v), WHITE, 'center', toggle='!units=us'))
    W.append(text('sm%d' % (k * 20), p, 100, 'h_scale', str(k * 20), WHITE, 'center', toggle='units=us'))
for v, p in REV:
    W.append(text('rv%d' % v, p, 60, 'h_scale', str(v), WHITE, 'center'))
# ---- the needles: where each scale's ticks meet its outline
W.append({'id': 'spd_needle', 'type': 'pneedle', 'class': 'content', 'z': 3, 'x': 0, 'y': 0, 'w': 960, 'h': 660, 'conn': 3, 'signal': 'speed',
          'marks': [[30 * i, *L(*p)] for i, p in SPD_MARKS], 'marksUs': [[20 * i, *L(*p)] for i, p in SPD_MARKS], 'length': 78, 'width': 3.4, 'glow': 12, 'color': 'hot'})
W.append({'id': 'rev_needle', 'type': 'pneedle', 'class': 'content', 'z': 3, 'x': 960, 'y': 0, 'w': 960, 'h': 660, 'conn': 3, 'signal': 'rpm',
          'marks': [[v, *L(*p)] for v, p in REV_MARKS], 'length': 78, 'width': 3.4, 'glow': 12, 'color': 'hot'})
# ---- the mode, the speed
W.append(text('evmode', (668, 526), 300, 'h_mode', '{{evmode}}', CYAN, 'left'))
W.append(text('mode', (668, 553), 260, 'h_mode2', '{{mode}}', WHITE, 'left'))
W.append(icon('drive_icon', 'gauge', (636, 546), 46, WHITE))
W.append(text('speed', (808, 632), 200, 'm_speed', '{{speed}}', WHITE, 'right'))
W.append(text('speed_u', (818, 608), 100, 'h_unit', '{{u:speedLc}}', WHITE, 'left'))


# ---- the gauge bands (power meter, battery, fuel gauge)
def band(i, poly_ph, axis_ph, sig, mn, mx, color, track, z=2, **kw):
    """A gauge band (shaders.js LCBAND); every point is in the photo's 2000 px frame."""
    poly = lay(poly_ph)
    x0, y0, w, h = box(poly, 14)
    d = {'id': i, 'type': 'lcband', 'class': 'content', 'z': z, 'x': x0, 'y': y0, 'w': w, 'h': h, 'conn': 3, 'poly': [list(q) for q in poly[:32]],
         'axis': list(L(*axis_ph[:2])) + list(L(*axis_ph[2:])), 'signal': sig, 'min': mn, 'max': mx, 'color': color, 'track': track}
    for k, v in kw.items():
        if k == 'marks':
            d['marks'] = [list(L(m[0], m[1])) + list(L(m[2], m[3])) + [round(m[4] * 1.25, 2), m[5]] for m in v]
        else:
            d[k] = v
    return d


def smooth(pts, n):
    """A Catmull-Rom curve through the points, n steps a span."""
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    out.append(pts[-1])
    return out


def sh(pts, dx): return [(x + dx, y) for x, y in pts]


# ---- the power meter: a chevron band, its white edge on the right with caps at the top and the bottom, two dark dividers, a white mark at the 0 end, a cyan fill
P_OUTER = smooth([(1458, 470), (1470, 479), (1484, 498), (1500, 521), (1514, 543), (1524, 563), (1527, 580), (1523, 598), (1514, 620), (1503, 642), (1492, 660), (1482, 671)], 1)
P_INNER = smooth([(1457, 671), (1465, 654), (1477, 633), (1490, 611), (1500, 590), (1506, 572), (1503, 555), (1489, 537), (1468, 514), (1446, 489), (1430, 471)], 1)
POWER = [(1428, 470)] + P_OUTER + [(1452, 671)] + P_INNER[:-1]
NP = len(P_OUTER) + 2
W.append(band('power_band', POWER, (1470, 671, 1470, 470), 'powerPct', 0, 100, 'accent', [104, 106, 109, 1.0], lines=[[0, NP]], lineW=[3.6, 1.0], edgeDark=0.0,
              marks=[(1488, 537, 1516, 537, 1.2, 1), (1487, 604, 1516, 604, 1.2, 1), (1463, 637, 1499, 637, 3.0, 0)]))
# ---- the battery: the hook at the 100, the thick outer curve round the bowl with a thin line outside it, the thin inner curve, and the cyan bowl (a crescent
# inside the outer curve, a gap between them); a red tick where the fill ends, the white tail at the bottom left
B_OUTER = smooth([(1775, 671), (1790, 671), (1799, 680), (1806, 700), (1810, 725), (1808, 750), (1802, 775), (1793, 795), (1780, 812), (1765, 826), (1745, 836), (1722, 840), (1710, 838)], 1)
B_THIN = smooth([(1788, 776), (1795, 752), (1797, 725), (1792, 700), (1783, 684)], 1)
BATT = B_OUTER + B_THIN
NB1 = len(B_OUTER) - 1
BOWL = [(1705, 822), (1717, 802), (1730, 785), (1747, 770), (1770, 763), (1786, 764), (1790, 775), (1785, 792), (1770, 810), (1755, 821), (1737, 825), (1717, 825)]
W.append(band('batt_band', BATT, (1745, 826, 1745, 706), 'hvSoc', 0, 100, [20, 205, 236], [10, 16, 19, 1.0], lines=[[0, NB1], [len(B_OUTER) + 0, len(BATT) - 1]], lineW=[3.8, 1.6], double=4.8, edgeDark=0.0,
              marks=[(1775, 757, 1795, 767, 3.2, 2), (1678, 822, 1700, 833, 3.4, 0), (1700, 833, 1718, 838, 3.4, 0)]))
W.append(band('batt_bowl', BOWL, (1745, 826, 1745, 706), 'hvSoc', 0, 100, [18, 200, 232], [10, 40, 48, 1.0], z=3, edgeDark=0.5))
# ---- the fuel gauge: the double white frame, a narrow grey band round the bend, the inner white curve, a lighter plate that fades inwards with two dividers, red at both ends
FX = 17                                    # the photo's fuel gauge reaches past the screen's left edge: moved in
F_OUT = smooth([(303, 668), (293, 677), (285, 691), (280, 706), (279, 720), (282, 736), (289, 753), (299, 769), (311, 785), (325, 800), (341, 814), (358, 826), (378, 836), (400, 843), (425, 846), (446, 846)], 1)
F_EDGE = inner(F_OUT, 5, (420, 700))
F_IN = smooth([(446, 833), (425, 823), (400, 821), (378, 814), (358, 803), (341, 788), (327, 772), (315, 754), (306, 736), (302, 718), (303, 704), (306, 690)], 1)
FUEL = sh(F_EDGE + F_IN, FX)
NF = len(F_OUT)
PLATE = sh(F_IN[::-1] + [(425, 823), (410, 800), (388, 770), (362, 730), (334, 704)][::-1][::-1], FX)
W.append(band('fuel_plate', PLATE, (425 + FX, 823, 306 + FX, 690), 'fuel', 0, 1, [176, 180, 186], [96, 100, 104, 0.5], z=1, lines=[[0, len(F_IN) - 1]], lineW=[0.01, 0.01], fade=44, edgeDark=0.0,
              marks=[(322 + FX, 774, 388 + FX, 757, 1.2, 1), (356 + FX, 813, 410 + FX, 799, 1.2, 1)]))
W.append(band('fuel_band', FUEL, (446 + FX, 840, 303 + FX, 672), 'fuel', 0, 1, [78, 80, 84], [70, 72, 76, 1.0], lines=[[0, NF - 1], [NF, NF + len(F_IN) - 1]], lineW=[3.4, 2.2], double=5.2,
              marks=[(311 + FX, 687, 372 + FX, 684, 7.0, 2), (385 + FX, 834, 414 + FX, 834, 11.0, 2), (414 + FX, 829, 446 + FX, 823, 11.0, 2)]))
for v, p in ((60, (1409, 471)), (40, (1454, 533)), (20, (1475, 595)), (0, (1432, 660))):
    W.append(text('pk%d' % v, p, 50, 'h_tick', str(v), DIM, 'center'))
W.append(text('power', (1415, 565), 110, 'h_kw', '{{powerKw}}', WHITE, 'center'))
W.append(text('power_u', (1415, 597), 60, 'h_small', 'kW', DIM, 'center'))
W.append(text('avg', (1562, 642), 130, 'h_small', 'Ø{{avgSpeed}}', DIM, 'center'))
W.append(icon('evcar', 'evcar', (1381, 706), 70, CYAN))
W.append(text('evrange', (1428, 706), 130, 'h_kw', '{{evRange}}', CYAN, 'left'))
W.append(text('evrange_u', (1520, 712), 60, 'h_small', '{{u:distLc}}', CYAN, 'left'))
W.append(text('ready', (1504, 771), 170, 'z_unit', '{{ready}}', WHITE, 'center'))
W.append(text('revs_lbl', (1450, 803), 190, 'h_small', '1/min x1000', DIM, 'center'))
W.append(text('batt_pct', (1748, 758), 90, 'z_unit', '{{hvSoc}}%', WHITE, 'center'))
W.append(text('batt_100', (1756, 680), 90, 'h_tick2', '100', WHITE, 'center'))
W.append(text('batt_0', (1699, 810), 40, 'h_tick2', '0', WHITE, 'center'))
W.append(icon('batt_icon', 'battery', (1795, 819), 44, WHITE))
W.append(text('fuel_1', (322 + FX, 689), 40, 'h_tick2', '1', WHITE, 'center'))
W.append(text('fuel_half', (360 + FX, 751), 70, 'h_tick2', '1/2', WHITE, 'center'))
W.append(text('fuel_0', (413 + FX, 802), 40, 'h_tick2', '0', WHITE, 'center'))
W.append(icon('pump', 'fuel', (284 + FX, 802), 30, DIM))
# ---- the bottom row: the range and the time on the left, the temperature and the electric range on the right
STRIP = os.path.join(ROOT, 'apps', 'kurdbimmer_themes', 'hud', 'layouts', 'night.json')
for w in json.load(open(STRIP))['widgets']:
    if str(w['id']).startswith('strip_cover'):
        W.append(w)
W += [
    {'id': 'strip_icon', 'type': 'icon', 'icon': 'fuel', 'z': 3, 'x': 168, 'y': 673, 'w': 34, 'h': 34, 'color': WHITE, 'stripRow': 'l'},
    {'id': 'strip_range', 'type': 'text', 'z': 3, 'x': 212, 'y': 672, 'w': 110, 'h': 37, 'text': '{{range}}', 'font': 'e_unit', 'color': 'fg', 'align': 'right', 'stripRow': 'l'},
    {'id': 'strip_range_u', 'type': 'text', 'z': 3, 'x': 330, 'y': 678, 'w': 60, 'h': 27, 'text': '{{u:dist}}', 'font': 'e_head', 'color': 'dim', 'align': 'left', 'stripRow': 'l'},
    {'id': 'strip_time', 'type': 'text', 'z': 3, 'x': 420, 'y': 672, 'w': 120, 'h': 37, 'text': '{{time}}', 'font': 'e_unit', 'color': 'fg', 'align': 'right', 'stripRow': 'l'},
    {'id': 'strip_ampm', 'type': 'text', 'z': 3, 'x': 546, 'y': 678, 'w': 60, 'h': 27, 'text': '{{ampm}}', 'font': 'e_head', 'color': 'dim', 'align': 'left', 'stripRow': 'l'},
    {'id': 'strip_out', 'type': 'text', 'z': 3, 'x': 1520, 'y': 672, 'w': 150, 'h': 37, 'text': '{{ambient}}', 'font': 'e_unit', 'color': 'fg', 'align': 'right', 'stripRow': 'r'},
    {'id': 'strip_out_u', 'type': 'text', 'z': 3, 'x': 1678, 'y': 678, 'w': 50, 'h': 27, 'text': '{{u:temp}}', 'font': 'e_head', 'color': 'dim', 'align': 'left', 'stripRow': 'r'},
    {'id': 'strip_ev', 'type': 'text', 'z': 3, 'x': 1752, 'y': 672, 'w': 100, 'h': 37, 'text': '{{evRange}}', 'font': 'e_unit', 'color': CYAN, 'align': 'right', 'stripRow': 'r'},
    {'id': 'strip_ev_u', 'type': 'text', 'z': 3, 'x': 1858, 'y': 678, 'w': 50, 'h': 27, 'text': '{{u:dist}}', 'font': 'e_head', 'color': CYAN, 'align': 'left', 'stripRow': 'r'},
]
LAY = {'schemaVersion': 2, 'name': 'Live Hybrid', 'theme': 'livehyb', 'packWaste': 1.5, 'mapLive': False,
       '_about': "Live Hybrid cluster, generated by tools/gen_livehybrid.py (edit that and regenerate), after a photo of BMW's Live Cockpit Professional in a plug-in hybrid (2.jpeg): two chevron scales (the speed 0 to 330 km/h, the revs 0 to 8) with a grey glossy panel, a white outline, tapered leaders and a red hatched glow, a red needle at the value, the dark middle display where the Waze map opens, the speed, ELECTRIC / HYBRID with the drive mode, the kW power meter, the electric range, the battery and fuel gauges and READY. Every shape is drawn by shaders. Black covers BMW's gauges. Widget reference: shared/hud.js header.",
       'widgets': W}
with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(LAY, f, indent=2, ensure_ascii=False)
    f.write('\n')
print('livehyb.json:', len(W), 'widgets')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badge_spot; badge_spot.apply(OUT)
