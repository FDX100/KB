#!/usr/bin/env python3
"""Generates apps/kurdbimmer_themes/hud/layouts/m5.json (the M Dials theme), after a photo of the BMW M5's cluster (13.jpg): two big round dials on black, a thin white
bezel line with long white ticks at the numbers, bold square numbers inside, a long red needle with a ring hub (speed 0..330 km/h or 0..200 mph on the left, revs 0..8 with a
red zone on the right), the drive-mode icons with their words across the top of the middle, the gear (P R N D) big in the middle, the range at the far left and a bottom row with
the clock, the trip and the temperature. The dials are the ADIAL shader. Photo px (2000 wide) -> cluster px: x' = x * 0.85 + 110, y' = (y - 190) * 0.85. Edit this and regenerate."""
import json, math, os, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(ROOT, 'apps', 'kurdbimmer_themes', 'hud', 'layouts', 'm5.json')
STRIP = os.path.join(ROOT, 'apps', 'kurdbimmer_themes', 'hud', 'layouts', 'night.json')
FONT_DIR = os.path.join(ROOT, 'apps', 'kurdbimmer_themes', 'hud', 'fonts')
K = 0.85


def X(x): return round(x * K + 110, 1)
def Y(y): return round((y - 190) * K, 1)
def cell(font): return json.load(open(os.path.join(FONT_DIR, font + '.json')))['cellHeight']


def pos(center, radius, deg):
    a = math.radians(deg)
    return (center[0] + radius * math.sin(a), center[1] - radius * math.cos(a))


def text(i, c, w, font, t, color='fg', align='center', **kw):
    h = cell(font)
    x0 = c[0] - w / 2 if align == 'center' else (c[0] - w if align == 'right' else c[0])
    d = {'id': i, 'type': 'text', 'z': 5, 'x': round(x0), 'y': round(c[1] - h / 2), 'w': w, 'h': h, 'text': t, 'font': font, 'color': color, 'align': align}
    d.update(kw)
    return d


def icon(i, name, c, size, color='fg', **kw):
    d = {'id': i, 'type': 'icon', 'icon': name, 'z': 5, 'x': round(c[0] - size / 2), 'y': round(c[1] - size / 2), 'w': size, 'h': size, 'color': color}
    d.update(kw)
    return d


WHITE = [244, 245, 250]
NEEDLE = [255, 28, 40]
R = 292.0
LC, RC = (X(450), Y(570) + 30), (X(1550), Y(590) + 30)       # the dials stand clear of the hood


def dial(i, center, signal, mn, mx, start, sweep, majors, minors, red=None, **kw):
    s = int(2 * (R + 6))
    d = {'id': i, 'type': 'adial', 'class': 'content', 'z': 2, 'x': round(center[0] - s / 2), 'y': round(center[1] - s / 2), 'w': s, 'h': s,
         'signal': signal, 'min': mn, 'max': mx, 'radius': R, 'hub': 38, 'start': start, 'sweep': sweep, 'majors': majors, 'minors': minors, 'tickLen': [30, 11],
         'needle': [0.97, 140, 14, 7], 'redFrom': red, 'tickColor': WHITE, 'needleColor': NEEDLE, 'redColor': [255, 96, 40],
         'faceColor': [4, 4, 7], 'faceEdge': [0, 0, 0], 'ring': [0.67, 6.5, 5, 0], 'bezelColor': [250, 251, 255], 'finish': [0.0, 0.0, 0.0, 0.0], 'shadow': [0.0, 0.0, 5.0, 1.0]}
    d.update(kw)
    return d


W = [{'id': 'bg', 'type': 'fill', 'class': 'content', 'z': 0, 'x': 0, 'y': 0, 'w': 1920, 'h': 660, 'color': 'bg',
      'hole': [745, 140, 430, 440], 'holeWhen': 'mapUp', 'holeInset': 0, 'holeRadius': 30}]
hide = {'toggle': '!mapUp'}
SS, SW = 213.0, 237.0
W.append(dial('spd', LC, 'speed', 0, {'us': 321.87, 'metric': 330}, SS, SW, {'us': 10, 'metric': 11}, 2, ring=[0.61, 4.0, 4, {'us': 10, 'metric': 11}]))
W.append(dial('rev', RC, 'rpm', 0, 8000, 268.0, 232.0, 8, 4, red=7.0 / 8.0, conn=2, ring=[0.61, 4.0, 4, 8]))
LAB_R = R - 30 - 38
for v in range(20, 201, 20):
    W.append(text('mph%d' % v, pos(LC, LAB_R, SS + SW * v / 200.0), 80, 'h_scale', str(v), 'fg', 'center', toggle='units=us'))
for v in range(30, 331, 30):
    W.append(text('kmh%d' % v, pos(LC, LAB_R, SS + SW * v / 330.0), 80, 'h_scale', str(v), 'fg', 'center', toggle='!units=us'))
for v in range(1, 9):
    W.append(text('rpm%d' % v, pos(RC, LAB_R, 268.0 + 232.0 * v / 8.0), 50, 'h_scale', str(v), 'fg', 'center'))
W.append(text('spd_u', (LC[0], LC[1] - 134), 100, 'h_unit', '{{u:speedLc}}', 'fg', 'center'))
W.append(text('speed', (LC[0], LC[1] - 102), 140, 'h_kw', '{{speed}}', 'fg', 'center'))
W.append(text('rpm_u', (RC[0] - 130, RC[1] - 24), 120, 'h_small', 'x1000', 'dim', 'center'))
W.append(text('ready', (RC[0] - 220, RC[1] - 4), 120, 'h_mode2', '{{ready}}', 'fg', 'center'))
# the middle: the gear and the drive mode
# the lines of the middle and the footer: the line across the top of the middle, the two slanted lines that meet above the footer and the footer's curved top edge
def seg(a, b, half, color):
    return {'seg': [X(a[0]), Y(a[1]), X(b[0]), Y(b[1])], 'color': color, 'half': half}


LN = [seg((840, 311), (1210, 311), 0.9, [210, 214, 226]),
      seg((555, 872), (915, 672), 0.9, [150, 160, 215]), seg((1500, 884), (1108, 672), 0.9, [150, 160, 215]),
      seg((561, 872), (918, 674), 0.7, [110, 100, 190]), seg((1494, 884), (1102, 674), 0.7, [110, 100, 190]),
      seg((520, 894), (672, 892), 1.0, [200, 204, 216]), seg((672, 892), (700, 886), 1.0, [200, 204, 216]), seg((700, 886), (1300, 886), 1.0, [200, 204, 216]),
      seg((1300, 886), (1328, 892), 1.0, [200, 204, 216]), seg((1328, 892), (1500, 895), 1.0, [200, 204, 216]),
      seg((590, 668), (915, 666), 0.6, [90, 98, 130]), seg((1108, 666), (1440, 668), 0.6, [90, 98, 130])]
W.append({'id': 'frame', 'type': 'neon', 'class': 'content', 'z': 1, 'x': 0, 'y': 0, 'w': 1920, 'h': 660, 'conn': 3, 'lines': LN,
          'strip': {'rect': [0, 0, 0, 0], 'cells': 1, 'slant': 0, 'gap': 0, 'orange': 1, 'magenta': 1, 'max': 8000}, **hide})
W.append(text('gear', (X(1002), Y(553)), 130, 'm5_gear', '{{gearN}}', 'fg', 'center', **hide))
W.append(text('mode_w', (X(1015), Y(405)), 160, 'h_small', '{{mode}}', 'fg', 'center', **hide))
# the range at the far left, the bottom row
W.append(text('range', (X(52), Y(884)), 110, 'h_kw', '{{range}}', 'fg', 'center'))
W.append(text('range_u', (X(64), Y(916)), 60, 'h_small', '{{u:distLc}}', 'dim', 'center'))
W += [
    {'id': 'strip_cover_l', 'type': 'fill', 'class': 'content', 'z': 0, 'x': 0, 'y': 660, 'w': 1380, 'h': 60, 'color': 'bg', 'stripRow': 'l'},
    {'id': 'strip_cover_r', 'type': 'fill', 'class': 'content', 'z': 0, 'x': 1460, 'y': 660, 'w': 460, 'h': 60, 'color': 'bg', 'stripRow': 'r'},
    text('strip_time', (X(545), 626.0), 130, 'g_unit', '{{time}}', 'fg', 'center', stripRow='l'),
    text('strip_total_l', (X(722), 626.0), 90, 'h_small', 'TOTAL', 'dim', 'left', stripRow='l'),
    text('strip_total', (X(955), 626.0), 140, 'g_unit', '{{odo}}', 'fg', 'right', stripRow='l'),
    text('strip_total_u', (X(968), 626.0), 40, 'h_small', '{{u:distLc}}', 'dim', 'left', stripRow='l'),
    text('strip_trip_l', (X(1050), 626.0), 70, 'h_small', 'TRIP', 'dim', 'left', stripRow='l'),
    text('strip_trip', (X(1265), 626.0), 130, 'g_unit', '{{tripDist}}', 'fg', 'right', stripRow='l'),
    text('strip_trip_u', (X(1278), 626.0), 40, 'h_small', '{{u:distLc}}', 'dim', 'left', stripRow='l'),
    text('strip_out', (X(1395), 626.0), 110, 'g_unit', '{{ambient}}', 'fg', 'left', stripRow='l'),
    text('strip_out_u', (X(1462), 626.0), 40, 'h_small', '{{u:temp}}', 'fg', 'left', stripRow='l'),
]
L = {'schemaVersion': 2, 'name': 'M Dials', 'theme': 'm5', 'packWaste': 1.5,
     '_about': "M Dials cluster, generated by tools/gen_m5.py (edit that and regenerate), after a photo of the BMW M5's cluster (13.jpg): two big round dials on black with a thin white bezel, long ticks at the bold square numbers and a long red needle with a ring hub (speed on the left, revs 0 to 8 with a red zone on the right), the drive-mode icons across the top of the middle, the gear, the range at the far left and a row with the clock, the trip and the temperature. Black covers BMW's gauges. Widget reference: shared/hud.js header.",
     'widgets': W}
with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(L, f, indent=2, ensure_ascii=False)
    f.write('\n')
print('m5.json:', len(W), 'widgets')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badge_spot; badge_spot.apply(OUT)
