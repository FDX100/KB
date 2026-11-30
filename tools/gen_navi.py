#!/usr/bin/env python3
"""Generates apps/kurdbimmer_themes/hud/layouts/navi.json (the Navi theme), after a concept cluster (14.jpg): the map on the left (BMW's Waze map in a rounded window
while "Show Waze map inside the theme" is on; else the music that is playing, with a square for the song's picture, title, artist and a progress bar), a big thin
speed in the middle inside a red arc that fills with the speed, and two cards on the right: the fuel (a ring, the percentage and the range) and the trip (average
speed and distance, where the concept shows the consumption: the car does not send that). The concept's header icons (alarm, car, music, leaf) are left out. Edit this
and regenerate."""
import json, os, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(ROOT, 'apps', 'kurdbimmer_themes', 'hud', 'layouts', 'navi.json')
STRIP = os.path.join(ROOT, 'apps', 'kurdbimmer_themes', 'hud', 'layouts', 'night.json')
FONT_DIR = os.path.join(ROOT, 'apps', 'kurdbimmer_themes', 'hud', 'fonts')


def cell(font): return json.load(open(os.path.join(FONT_DIR, font + '.json')))['cellHeight']


def text(i, x, y, w, font, t, color, align='left', **kw):
    h = cell(font)
    x0 = x - w / 2 if align == 'center' else (x - w if align == 'right' else x)
    d = {'id': i, 'type': 'text', 'z': 5, 'x': round(x0), 'y': round(y - h / 2), 'w': w, 'h': h, 'text': t, 'font': font, 'color': color, 'align': align}
    d.update(kw)
    return d


WHITE = [244, 246, 250, 255]
DIM = [138, 142, 150, 255]
ORANGE = [255, 168, 40, 255]
NOMAP = {'toggle': '!mapUp'}
MAP = [416, 120, 500, 480]                          # BMW's map window: it can only start at x 416
W = [{'id': 'bg', 'type': 'fill', 'class': 'content', 'z': 0, 'x': 0, 'y': 0, 'w': 1920, 'h': 660, 'color': 'bg',
      'hole': MAP, 'holeWhen': 'mapUp', 'holeInset': 0, 'holeRadius': 30}]
# ---- the music panel (shown while the map is not): the picture's square, the title, the artist, the progress
MX, MY, MW, MH = 70, 120, 480, 480              # the music card, well left of the speed; BMW's map window itself can only start at x 416
W.append({'id': 'art_note', 'type': 'icon', 'icon': 'note', 'z': 5, 'x': MX + 190, 'y': MY + 120, 'w': 100, 'h': 100, 'color': DIM, **NOMAP})
W.append(text('title', MX + MW / 2, MY + 330, 420, 'bd_title', '{{mediaTitle}}', WHITE, 'center', showWhen='media', ellipsis=True, **NOMAP))
W.append(text('artist', MX + MW / 2, MY + 376, 420, 'bd_sub', '{{mediaArtist}}', DIM, 'center', showWhen='media', ellipsis=True, **NOMAP))
W.append(text('nomusic', MX + MW / 2, MY + 350, 440, 'bd_sub', 'No music playing', DIM, 'center', showWhen='!media', **NOMAP))
W.append({'id': 'prog_track', 'type': 'fill', 'class': 'content', 'z': 2, 'x': MX + 50, 'y': MY + 424, 'w': 380, 'h': 4, 'color': [52, 54, 58, 255], 'conn': 1, **NOMAP})
W.append({'id': 'prog', 'type': 'meter', 'class': 'content', 'z': 3, 'x': MX + 50, 'y': MY + 424, 'w': 380, 'h': 4, 'signal': 'mediaPct', 'min': 0, 'max': 100, 'segments': 95, 'gap': 0,
          'colors': [WHITE, WHITE, WHITE], 'at': [1.0, 1.0], 'conn': 1, **NOMAP})
# ---- the speed: a red arc on the left that fills with it, the big number, the unit above
CX, CY, R = 910, 330, 268                 # the speed number (at CX + 50) sits on the screen's middle, x 960
AS = 2 * (R + 12)
SPEED_MAX = {'metric': 240, 'us': 150}
# the red wedge: a broad dark red band that fills with the speed, a bright red edge on its outside, and a thin white line outside that, as on the concept
for i, (rr, wd, col, trk) in enumerate(((R - 18, 40, [118, 8, 12], [34, 6, 8, 255]), (R, 14, [214, 26, 30], [60, 12, 14, 255]))):
    sz = 2 * (rr + wd // 2 + 4)
    W.append({'id': 'speed_arc%d' % i, 'type': 'arc', 'class': 'content', 'z': 2 + i, 'x': CX - sz // 2, 'y': CY - sz // 2, 'w': sz, 'h': sz, 'conn': 2, 'signal': 'speed', 'min': 0,
              'max': SPEED_MAX, 'width': wd, 'color': col, 'trackColor': trk, 'start': 205, 'sweep': 170, 'glide': 0.35})
sz = 2 * (R + 24)
W.append({'id': 'speed_edge', 'type': 'arc', 'class': 'content', 'z': 4, 'x': CX - sz // 2, 'y': CY - sz // 2, 'w': sz, 'h': sz, 'conn': 2, 'signal': 'speed', 'min': -1000000, 'max': 0.001,
          'width': 3, 'color': WHITE, 'trackColor': [60, 60, 60, 255], 'start': 205, 'sweep': 170})
W.append(text('unit', CX + 50, CY - 80, 160, 'bd_sub', '{{u:speedLc}}', DIM, 'center'))
W.append(text('speed', CX + 50, CY + 20, 440, 'nv_speed', '{{speed}}', WHITE, 'center'))
# ---- the right cards: fuel and trip
RX, RW = 1424, 430
W.append(text('fuel_h', RX, 150, 200, 'bd_title', 'Fuel', WHITE, 'left'))
W.append(text('trip_h', RX, 340, 240, 'bd_title', 'Trip', WHITE, 'left'))
W.append({'id': 'cards', 'type': 'boxes', 'class': 'content', 'z': 1, 'x': 0, 'y': 0, 'w': 1920, 'h': 660, 'color': 'bg', 'conn': 1,
          'hole': MAP, 'holeWhen': 'mapUp', 'holeInset': 0, 'holeRadius': 30,
          'boxes': [{'id': 'music_b', 'x': MX, 'y': MY, 'w': MW, 'h': MH, 'head': 0, 'radius': 30, 'border': 0},
                    {'id': 'art_b', 'x': MX + 150, 'y': MY + 70, 'w': 200, 'h': 200, 'head': 0, 'radius': 26, 'border': 0},
                    {'id': 'fuel_b', 'x': RX, 'y': 190, 'w': RW, 'h': 120, 'head': 0, 'radius': 22, 'border': 0},
                    {'id': 'trip_b', 'x': RX, 'y': 370, 'w': RW, 'h': 120, 'head': 0, 'radius': 22, 'border': 0}]})
W.append({'id': 'fuel_ring', 'type': 'arc', 'class': 'content', 'z': 3, 'x': RX + 20, 'y': 200, 'w': 100, 'h': 100, 'conn': 2, 'signal': 'fuel', 'min': 0, 'max': 1,
          'width': 6, 'color': ORANGE, 'trackColor': [44, 44, 46, 255], 'start': 20, 'sweep': 320})
W.append({'id': 'pump', 'type': 'icon', 'icon': 'fuel', 'z': 5, 'x': RX + 48, 'y': 228, 'w': 44, 'h': 44, 'color': WHITE})
W.append(text('fuel_pct', RX + 140, 236, 120, 'bd_num', '{{fuelPct}}', ORANGE, 'left'))
W.append(text('fuel_pct_u', RX + 205, 242, 40, 'bd_lab', '%', ORANGE, 'left'))
W.append(text('fuel_km', RX + 140, 284, 120, 'bd_num', '{{range}}', WHITE, 'left'))
W.append(text('fuel_km_u', RX + 235, 290, 60, 'bd_sub', '{{u:distLc}}', DIM, 'left'))
W.append(text('avg_l', RX + 30, 410, 120, 'bd_lab', 'AVG', DIM, 'left'))
W.append(text('avg_v', RX + RW - 90, 408, 140, 'bd_num', '{{avgSpeed}}', WHITE, 'right'))
W.append(text('avg_u', RX + RW - 84, 414, 80, 'bd_sub', '{{u:speedLc}}', DIM, 'left'))
W.append(text('dist_l', RX + 30, 456, 120, 'bd_lab', 'DIST', DIM, 'left'))
W.append(text('dist_v', RX + RW - 90, 454, 140, 'bd_num', '{{tripDist}}', WHITE, 'right'))
W.append(text('dist_u', RX + RW - 84, 460, 80, 'bd_sub', '{{u:distLc}}', DIM, 'left'))
# the page dots
for i, (dy, dh, dw) in enumerate(((280, 26, 12), (328, 10, 8), (358, 10, 8), (388, 10, 8))):
    W.append({'id': 'dot%d' % i, 'type': 'fill', 'class': 'content', 'z': 3, 'x': 1880 - dw // 2, 'y': dy, 'w': dw, 'h': dh, 'color': [200, 202, 206, 255] if i == 0 else [90, 92, 96, 255], 'conn': 1})
for w in json.load(open(STRIP))['widgets']:
    if str(w['id']).startswith('strip_'):
        W.append(w)

LAY = {'schemaVersion': 2, 'name': 'Navi', 'theme': 'navi', 'packWaste': 1.5,
       '_about': "Navi cluster, generated by tools/gen_navi.py (edit that and regenerate), after a concept cluster (14.jpg): the Waze map on the left in a rounded window while 'Show Waze map inside the theme' is on, else the music playing (a square for the picture, title, artist, progress); a big thin speed in a red arc that fills with it; a fuel card (ring, percentage, range) and a trip card (average speed, distance) on the right. Black covers BMW's gauges. Widget reference: shared/hud.js header.",
       'widgets': W}
with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(LAY, f, indent=2, ensure_ascii=False)
    f.write('\n')
print('navi.json:', len(W), 'widgets')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badge_spot; badge_spot.apply(OUT)
