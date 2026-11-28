"""Build the profile's code-native pixel art; frame a Platane/snk animation.

No third-party Python packages are needed. The shared pixel font is read from
build-pixel-ui.cjs so all profile headings use the same glyphs.
"""

import argparse
import ast
import html
import re
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets' / 'pixel'
FONT_SOURCE = (ROOT / 'scripts' / 'build-pixel-ui.cjs').read_text(encoding='utf-8')
FONT = ast.literal_eval('{' + FONT_SOURCE.split('const font = {', 1)[1].split('\n};', 1)[0] + '}')
NAVY, CYAN, LIME, WHITE = '#0f172a', '#22d3ee', '#a3e635', '#f4f4f0'


def pixels(label, x, y, scale=2, color=WHITE):
    d = []
    for i, char in enumerate(label.upper()):
        for row, bits in enumerate(FONT[char]):
            for col, bit in enumerate(bits):
                if bit == '1':
                    d.append(f'M{x+(i*6+col)*scale} {y+row*scale}h{scale}v{scale}h-{scale}z')
    return f'<path fill="{color}" d="{"".join(d)}"/>'


def rect(x, y, w, h, color, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" {extra}/>'


def svg(w, h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(title)}" '
            f'shape-rendering="crispEdges"><title>{html.escape(title)}</title>{body}</svg>\n')


def move(body, values, seconds):
    return (f'<g class="motion">{body}<animateTransform attributeName="transform" type="translate" '
            f'values="{values}" dur="{seconds}s" calcMode="discrete" repeatCount="indefinite"/></g>')


def pulse(body, seconds=2):
    return (f'<g class="motion">{body}<animate attributeName="opacity" values="1;1;0;1" '
            f'dur="{seconds}s" calcMode="discrete" repeatCount="indefinite"/></g>')


def build_scene():
    b = ['<desc>A pixel-art developer at two monitors: animated code, a small platform game, '
         'typing hands, and a glowing computer. Navy, cyan and lime match the profile banner.</desc>',
         '<style>@media(prefers-reduced-motion:reduce){.motion{display:none}}</style>',
         rect(0, 0, 1000, 420, NAVY), rect(0, 0, 1000, 4, CYAN),
         pixels('EGORIK / DEV ROOM', 32, 24, 2),
         pixels('BUILD / DEBUG / PLAY', 736, 24, 2, LIME),
         rect(32, 52, 936, 2, '#263750')]
    # Perspective floor and wall panels, all aligned to the pixel grid.
    for y in [312, 336, 368, 412]:
        b.append(rect(28, y, 944, 2, '#1b2b43'))
    for x in range(-400, 1500, 180):
        b.append(f'<path d="M500 272L{x} 420" stroke="#1b2b43" stroke-width="2"/>')
    b += [rect(80, 60, 720, 212, '#101c30'), rect(852, 72, 84, 4, '#30425b'),
          pixels('C++', 864, 88, 2, CYAN), pixels('C#', 864, 112, 2, LIME),
          pixels('PYTHON', 852, 136, 2, '#7f91ad')]
    # Monitors with independent code and game scenes.
    for x, width, title in [(96, 304, 'CODE EDITOR'), (424, 372, 'PLAY MODE')]:
        b += [rect(x-4, 68, width+8, 184, '#31455f'), rect(x, 72, width, 176, '#060e1c'),
              rect(x+8, 80, width-16, 22, '#1c2c43'), pixels(title, x+16, 84, 2, CYAN),
              rect(x+width//2-12, 252, 24, 16, '#354962'),
              rect(x+width//2-44, 264, 88, 8, '#5b6d84')]
    # Tiny editor tokens suggest code without pretending to be a real source file.
    code = [(120, 116, 44, CYAN), (172, 116, 104, WHITE), (132, 136, 72, LIME),
            (212, 136, 112, '#7189aa'), (132, 156, 38, '#bb9af7'), (178, 156, 132, CYAN),
            (144, 176, 84, WHITE), (236, 176, 56, LIME), (132, 196, 48, CYAN),
            (188, 196, 116, '#7189aa'), (120, 220, 60, LIME)]
    for x,y,w,c in code:
        b.append(rect(x,y,w,4,c))
    b += [pulse(rect(188, 216, 8, 12, CYAN), 1.2),
          move(rect(320, 154, 4, 8, LIME), '0 0;8 0;16 0;24 0;0 0', 2.4)]
    # Game preview: stars, stepped terrain, coin and jumping player sprite.
    b.append(rect(436, 108, 348, 132, '#111f37'))
    for x,y in [(456,120),(524,128),(572,116),(660,128),(740,116),(764,148)]:
        b.append(rect(x,y,4,4,'#496381'))
    b += [rect(704, 116, 28, 20, '#b9e7e7'), rect(700, 120, 36, 12, '#b9e7e7')]
    b.append('<path d="M436 200h28v-16h24v-16h28v-20h24v20h28v16h28v16h32v-20h24v-20h28v-20h24v20h24v20h28v20h28v40H436Z" fill="#1d3850"/>')
    b += [rect(436, 224, 348, 16, '#23432f'), rect(436, 220, 348, 4, LIME),
          rect(484, 192, 68, 8, '#547b3e'), rect(484, 188, 68, 4, LIME),
          rect(652, 164, 76, 8, '#547b3e'), rect(652, 160, 76, 4, LIME)]
    player = rect(596, 196, 16, 12, CYAN)+rect(592,208,24,12,CYAN)+rect(608,200,4,4,NAVY)
    b += [move(player, '0 0;0 -8;0 -20;0 -28;0 -20;0 -8;0 0;0 0', 2.4),
          move(rect(684,136,8,12,LIME)+rect(680,140,16,4,LIME), '0 0;0 -4;0 0;0 4', 1.6)]
    # Desktop, keyboard, mug and computer tower.
    b += [rect(64, 272, 760, 12, '#61768f'), rect(64, 284, 760, 12, '#293b53'),
          rect(84, 296, 16, 72, '#354962'), rect(788, 296, 16, 72, '#354962'),
          rect(292, 260, 284, 8, '#0b1221'), rect(296, 256, 276, 4, '#4b6682'),
          rect(636, 248, 28, 24, CYAN), rect(664,252,8,16,CYAN), rect(664,256,4,8,NAVY),
          rect(852, 180, 80, 172, '#344760'), rect(860,188,64,156,'#0b1221'),
          rect(868,200,48,4,CYAN), rect(872,216,40,4,'#293e59')]
    for y in [240, 296]:
        b.append(f'<path d="M880 {y}h24v4h8v24h-8v4h-24v-4h-8v-24h8Z" fill="#1c3048"/>')
        fan = rect(884,y+8,16,16,CYAN)+rect(888,y+12,8,8,NAVY)
        b.append(pulse(fan, 3))
    b.append(move(rect(640,236,4,8,'#5c8d9e')+rect(652,228,4,8,'#5c8d9e'), '0 0;0 -4;0 -8;0 0', 3.2))
    # Developer viewed from behind: silhouette, headphones and small typing motions.
    b += [rect(396, 272, 100, 64, '#16475a'), rect(384,284,124,40,'#16475a'),
          rect(384,284,16,36,CYAN), rect(492,284,16,36,CYAN),
          rect(420, 260, 52, 28, '#c99b7a'), rect(412,208,68,56,'#cfaa8e'),
          rect(404, 204, 84, 48, '#162337'), rect(412,196,68,12,'#162337'),
          rect(416,200,12,8,'#30455d'), rect(432,196,32,4,'#30455d'),
          rect(400,224,12,28,CYAN), rect(480,224,12,28,CYAN),
          rect(404,208,4,20,CYAN), rect(484,208,4,20,CYAN), rect(408,204,76,4,CYAN),
          rect(404,232,4,12,LIME), rect(484,232,4,12,LIME),
          rect(368,268,32,16,'#16475a'), rect(492,268,36,16,'#16475a')]
    b += [move(rect(356,260,24,12,'#cfaa8e'), '0 0;0 -4;0 0;0 0', .8),
          move(rect(520,260,24,12,'#cfaa8e'), '0 -4;0 0;0 0;0 -4', 1.2)]
    b += [rect(400,300,96,52,'#0a1120'), rect(408,296,80,8,'#426079'),
          rect(408,304,8,44,CYAN), rect(480,304,8,44,CYAN),
          rect(436,352,24,24,'#53687f'), rect(400,376,96,8,'#53687f'),
          rect(396,380,16,8,'#0a1120'), rect(484,380,16,8,'#0a1120')]
    b += [rect(0,400,1000,20,NAVY), pixels('STILL LEARNING. ALWAYS BUILDING.', 315, 402, 2, '#a8b8ce'),
          rect(0,416,1000,4,CYAN)]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT/'dev-room-animated.svg').write_text(svg(1000,420,'Egorik - build, debug, play', ''.join(b)), encoding='utf-8')
    label = '07 / COMMIT QUEST'
    w = (len(label)*6-1)*3+16
    (OUT/'heading-quest.svg').write_text(svg(w,29,label,rect(0,0,w,29,'#191919')+pixels(label,8,4,3)),encoding='utf-8')


def frame_snake(source):
    data = Path(source).read_text(encoding='utf-8')
    doc = ET.fromstring(data)
    if doc.tag != '{http://www.w3.org/2000/svg}svg':
        raise ValueError('Expected an SVG from Platane/snk')
    if '@keyframes' not in data or 'class="c' not in data:
        raise ValueError('Missing contribution cells or animation')
    viewbox = doc.attrib['viewBox']
    raw = data[data.index('>')+1:data.rindex('</svg>')]
    raw = re.sub(r'\s+r[xy]="[^"]*"', '', raw)
    raw = raw.replace('shape-rendering:geometricPrecision', 'shape-rendering:crispEdges')
    # Keep the upstream animation and attribution; only change its presentation.
    body = [rect(0,0,1000,320,NAVY), rect(0,0,1000,4,CYAN),
            rect(0,316,1000,4,'#253b54'),
            pixels('COLLECT. BUILD. REPEAT.',28,24,2,LIME),
            pixels('LAST 12 MONTHS',804,24,2,'#a8b8ce'),
            f'<svg x="24" y="58" width="952" height="208" viewBox="{viewbox}">{raw}</svg>',
            '<style>.c{shape-rendering:crispEdges;stroke:#263750} '
            '@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>',
            pixels('MR-FRIENDLY-SPY',28,288,2,CYAN),
            pixels('LOW',744,288,2,'#a8b8ce'), pixels('HIGH',928,288,2,'#a8b8ce')]
    for i,color in enumerate(['#1e293b','#164e63','#0891b2',CYAN,LIME]):
        body.append(rect(792+i*24,286,16,16,color))
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'contribution-snake.svg').write_text(svg(1000,320,
        'Commit Quest - a pixel snake collecting Mr-friendly-Spy GitHub contributions', ''.join(body)), encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snake', help='Frame an SVG generated by Platane/snk')
    args = parser.parse_args()
    if args.snake:
        frame_snake(args.snake)
    else:
        build_scene()
