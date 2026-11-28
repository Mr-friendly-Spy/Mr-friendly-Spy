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
    def shape(d, color, extra=''):
        return f'<path d="{d}" fill="{color}" {extra}/>'

    def polygon(points, color):
        return f'<polygon points="{points}" fill="{color}"/>'

    def animate(body, values, duration, kind='translate'):
        # CSS animations keep the complete still illustration in reduced motion.
        name = f'move{len(motions)}'
        frames = values.split(';')
        rules = []
        for i, value in enumerate(frames):
            val = value.split()
            transform = f'translate({val[0]}px,{val[1]}px)' if kind == 'translate' else f'opacity:{value}'
            property_value = f'transform:{transform}' if kind == 'translate' else transform
            rules.append(f'{100*i/(len(frames)-1):.3f}%{{{property_value}}}')
        motions.append(f'@keyframes {name}{{{"".join(rules)}}}.{name}{{animation:{name} {duration}s steps(1,end) infinite}}')
        return f'<g class="animated {name}">{body}</g>'

    motions = []
    b = ['<desc>A human developer in three-quarter view with tousled hair, glasses, '
         'headphones, a visible face, bent arms and articulated hands. One hand types '
         'on a keyboard while the other uses a mouse. Two angled monitors show animated '
         'code and a jumping human game character. Navy, cyan and lime pixel art.</desc>',
         rect(0,0,1000,580,NAVY), rect(0,0,1000,4,CYAN),
         pixels('EGORIK / DEV ROOM',32,24,2),
         pixels('BUILD / DEBUG / PLAY',736,24,2,LIME), rect(32,52,936,2,'#263750')]
    # Sparse room details leave space for the human silhouette.
    b += [rect(76,98,252,2,'#23354e'), pixels('CODE / CREATE / REPEAT',80,112,1,'#7c94b1')]
    for y in [462,494,534]:
        b.append(rect(32,y,936,2,'#182a42'))
    for x in range(-200,1300,180):
        b.append(shape(f'M520 384L{x} 550','none', 'stroke="#182a42" stroke-width="2"'))
    b += [pixels('C++',876,96,2,CYAN), pixels('C#',876,120,2,LIME), pixels('PYTHON',852,144,2,'#a8b8ce'),
          shape('M870 192l28-14 28 14v32l-28 14-28-14Z','none','stroke="#35516a" stroke-width="2"'),
          shape('M870 192l28 14 28-14M898 206v32','none','stroke="#35516a" stroke-width="2"')]
    # Desk legs and the shaded front edge sit behind the developer.
    b += [polygon('92,370 106,374 106,474 92,470','#31475f'),
          polygon('434,476 452,478 452,548 434,542','#31475f'),
          polygon('866,370 882,370 882,454 866,460','#31475f'),
          polygon('74,360 600,242 906,370 442,494','#293e56'),
          polygon('74,360 442,480 906,356 906,370 442,494 74,374','#112035'),
          polygon('74,360 600,242 906,356 442,480','#466078'),
          polygon('82,360 600,250 890,356 442,472','#3c546c'),
          polygon('74,360 442,480 442,484 74,364','#7891a5')]
    # Displays share a shallow viewing angle, matching the desk perspective.
    for x,y,w,title,game in [(128,166,246,'CODE EDITOR',False),(398,118,272,'PLAY MODE',True)]:
        body = [polygon(f'{w/2-10},184 {w/2+12},184 {w/2+12},212 {w/2-10},212','#14253a'),
                polygon(f'{w/2-40},214 {w/2},204 {w/2+48},216 {w/2+4},228','#0a1728'),
                rect(-6,-6,w+12,196,'#0a1322'), rect(-2,-2,w+4,188,'#4a657d'),
                rect(2,2,w-4,180,'#0a1425'), rect(10,10,w-20,20,'#1c3048'),
                pixels(title,18,14,1,CYAN), rect(w-24,18,4,4,LIME)]
        if not game:
            body += [rect(10,38,24,134,'#142137'), rect(40,38,w-50,134,'#101d31')]
            for i in range(9):
                body.append(pixels(str(i+1),18,44+i*14,1,'#607a99'))
            for xx,yy,ww,cc in [(46,46,30,CYAN),(82,46,64,WHITE),(58,60,44,LIME),
                    (108,60,72,'#788eac'),(58,74,26,'#bb9af7'),(90,74,104,CYAN),
                    (70,88,52,WHITE),(128,88,42,LIME),(70,102,92,'#7c95b1'),
                    (58,116,28,CYAN),(92,116,82,WHITE),(46,144,46,LIME)]:
                body.append(rect(xx,yy,ww,3,cc))
            body.append(animate(rect(100,140,5,10,CYAN),'1;1;0;1',1.2,'opacity'))
            body.append(animate(rect(180,114,4,7,LIME),'0 0;6 0;12 0;18 0;0 0',2.8))
            body += [rect(10,176,w-20,3,'#1f4256')]
        else:
            body.append(rect(10,38,w-20,134,'#13243c'))
            for xx,yy in [(26,54),(68,70),(112,48),(166,68),(226,50),(244,82)]:
                body.append(rect(xx,yy,2,2,'#7c94ac'))
            body += [shape('M10 136h18v-18h18v-12h18v-20h16v20h20v16h20v12h18v-18h20v-24h18v-16h18v16h18v20h20v20h30v40H10Z','#264059'),
                     rect(216,50,18,14,'#c1e7dd'),rect(212,54,26,6,'#c1e7dd'),
                     rect(10,158,w-20,14,'#2a483b'),rect(10,156,w-20,3,LIME),
                     rect(36,130,48,6,'#5c803d'),rect(36,127,48,3,LIME),
                     rect(190,112,50,6,'#5c803d'),rect(190,109,50,3,LIME)]
            # A miniature person: hair, face, shirt, two arms, trousers and shoes.
            sprite = (rect(132,120,10,10,'#ddb093')+rect(130,117,12,5,'#293144')+
                      rect(140,123,2,2,'#182236')+rect(134,130,5,3,'#b77c61')+
                      rect(130,133,14,11,CYAN)+rect(127,135,3,8,'#ddb093')+
                      rect(144,135,3,8,'#ddb093')+rect(132,144,4,10,'#82a6bf')+
                      rect(140,144,4,10,'#82a6bf')+rect(130,153,6,3,WHITE)+rect(140,153,6,3,WHITE))
            body.append(animate(sprite,'0 0;0 0;2 -8;4 -18;6 -24;8 -18;10 -8;12 0;12 0;0 0',3.6))
            body.append(animate(rect(210,88,6,10,LIME)+rect(208,90,10,6,LIME),'0 0;0 -3;0 0;0 3;0 0',1.8))
        b.append(f'<g transform="matrix(1 -0.18 0 1 {x} {y})">{"".join(body)}</g>')
    # Keyboard in perspective, individual keys, mouse pad and coffee.
    b += [polygon('418,382 558,348 650,380 510,420','#0a1728'),
          polygon('426,380 558,354 640,380 510,412','#152c40')]
    for row in range(4):
        for col in range(11):
            xx=438+col*11+row*15
            yy=379-col*2.4+row*6
            b.append(polygon(f'{xx},{yy} {xx+8},{yy-1.6} {xx+15},{yy+1.4} {xx+7},{yy+3}','#4c7085'))
    b += [polygon('486,401 555,386 568,391 500,407',CYAN),
          polygon('594,334 640,322 688,340 638,354','#1b3449'),
          shape('M625 326h14v3h6v8h-6v3h-14v-3h-6v-8h6Z','#7b9da9'),
          rect(631,327,2,6,CYAN),
          polygon('288,374 314,368 326,374 300,382','#13263b'),
          shape('M290 344h24v6h8v18h-8v8h-24Z',CYAN),
          rect(314,354,4,10,'#3c546c'),rect(294,344,16,4,'#0a1728')]
    b.append(animate(rect(296,328,3,10,'#7aa3b3')+rect(305,320,3,10,'#7aa3b3'),'0 0;0 -3;0 -6;0 0',3.6))
    # Chair and trousers are behind the torso. The chair never replaces the body.
    b += [shape('M794 350h50v6h20v12h12v100h-8v16h-24v18h-60v-18h-16V374h10v-16h16Z','#081322'),
          shape('M808 358h30v6h18v12h8v88h-8v12h-18v10h-30Z','#1b3046'),
          rect(858,378,4,76,CYAN),
          shape('M688 468h56v10h40v20h-20v16h-26v24h-24v-40h-20v-12h-6Z','#26364e'),
          shape('M752 490h38v14h-16v34h-24Z','#1d2d44'),
          shape('M710 532h28v12h-8v4h-34v-8h14Z','#080f1c'),
          shape('M748 532h28v12h-8v4h-36v-8h16Z','#080f1c'),
          rect(798,496,12,34,'#526a80'),rect(772,530,70,6,'#526a80'),
          rect(768,534,12,8,'#080f1c'),rect(834,534,12,8,'#080f1c')]
    # Human anatomy is drawn in one coherent three-quarter seated pose.
    human = []
    # Far arm reaches toward the mouse, with forearm and hand connected to the sleeve.
    human += [shape('M709 341l-28 18-42-17-12-4-12-2-4-5 3-5 10 2-2-5 4-3 9 7 11 6 31 8 17-20Z','#c68e70'),
              shape('M678 349l-34-14-9-8-7-3-2 4 11 8 40 18Z','#edbc95')]
    # Neck and visible shoulder transition; a shirt collar wraps around the neck.
    human += [shape('M724 294h28v18l20 18-22 21-44-14 8-20Z','#b47c60'),
              shape('M726 298h18v18l14 13-15 9-26-10Z','#dfaa83'),
              shape('M710 326l24 9 26-13 25 11 18 17 13 25 12 38 4 42-10 30-34 16-50-4-42-17-20-22-10-32-2-40 12-36 16-19Z','#116073'),
              shape('M762 334l20 8 16 20 11 30 9 61-8 23-24 14-30-4 12-46-5-52Z','#0a4459'),
              shape('M710 330l22 11 16-3 10-10 7 4-13 17-20 3-27-13Z','#092f44'),
              shape('M704 346l-16 22-8 27 7 26 21-9 12-38-3-21Z','#1b7d87'),
              shape('M705 354l-8 12-8 25 3 8 7-28 11-13Z','#48b3b2'),
              shape('M742 402l4 33-8 18 4 3 9-20-3-34Z','#268392'),
              shape('M722 472l31 12 29 3 2-4-31-2-30-13Z','#0c3d51')]
    # Near arm: sleeve, bare upper arm, elbow, forearm and a separate articulated hand.
    human += [shape('M687 395l22 7-7 25-8 22-11 12-14 2-16-5-84-43-13-10 12-15 91 46 10 2 5-8Z','#c68e70'),
              shape('M691 402l11 4-7 24-12 20-12 3-16-6-77-38 4-8 82 40 11 1 7-12Z','#edbc95'),
              shape('M664 451l12 4 10-5 7-10 4 2-10 15-12 3-13-5Z','#a56752'),
              shape('M682 389l30 10-5 12-28-10Z','#0a4358')]
    hand = (shape('M574 392l-15-5-7-12-5-4-4 3 7 13-13-6-8-11-5-1-2 4 8 13-10-2-10-8-5 1-1 4 12 11 12 4-13-2-9-5-4 2 1 5 14 8 20 4 19 9 13-9Z','#edbc95')+
            shape('M527 394l20 8 13 2 8 6-7 4-19-8-15-5Z','#c68e70')+
            shape('M540 386l8 5M529 389l8 5M525 398l10 3','none','stroke="#ab775e" stroke-width="2"'))
    human.append(animate(hand,'0 0;0 1;1 1;0 0;0 0',.9))
    # Head: a cheek, brow, nose, chin, ear and swept hair instead of a square helmet.
    human += [shape('M710 228h28l22 12 10 22-8 25-13 17-20 7-22-6-16-14-7-12-10-5 2-7 10-8 4-18Z','#dba584'),
              shape('M709 236h17l7 15-8 18 1 15 11 13-12 6-19-6-12-13-4-13 7-18Z','#efbd98'),
              shape('M737 255l24-8 5 18-9 23-15 14-16 3 11-12-8-14Z','#b77a61'),
              shape('M688 258l-12 10-2 6 13 3 8-4-7-2 7-9Z','#e8b28f'),
              shape('M691 285h13v3h-11Z','#875445'),
              shape('M700 292h11v3h-9Z','#f3c9a8')]
    # Tousled hair has a stepped contour, shaded strands and a short sideburn.
    human += [shape('M698 225v-10h8v-8h16v-6h-3v-5h18v6h14v-4h12v6h12v6h10v9h7v12h4v22h-4v20h-8v14h-12v9h-12v-15h-10v-18h-10v-16h-12v-9h-11v6h-11v9h-9v-17Z','#202535'),
              shape('M709 216h14v-6h25v4h17v6h10v6h-17v-5h-24v5h-25Z','#424052'),
              shape('M729 204h16v5h-9v5h-13v-4h6Z','#5d5360'),
              shape('M755 228h17v7h8v18h-7v-13h-10v-7h-8Z','#363548'),
              shape('M740 244h7v12h6v16h-7v-12h-6Z','#202535')]
    # Visible eye and glasses make the profile readable even at README size.
    human += [shape('M690 249h21v3h-21Z','#4d3d39'),
              shape('M687 253h30v3h-4v17h-22v-4h-4Zm6 3v12h16v-12Z','#122234', 'fill-rule="evenodd"'),
              shape('M717 255l24-3 1 4-25 3Z','#122234'),
              rect(699,259,4,4,'#192237'),rect(699,258,2,2,WHITE)]
    # A narrow headphone band follows the skull; the near earcup has a pixel rim.
    human += [shape('M726 207h17v4h17v6h12v9h7v14h-5v-12h-8v-8h-12v-6h-28Z','#7fbdc5'),
              shape('M748 247h16v5h8v26h-7v7h-17v-5h-6v-26h6Z','#062235'),
              shape('M750 251h12v4h6v20h-6v6h-12v-4h-5v-20h5Z',CYAN),
              shape('M752 256h9v4h3v12h-4v5h-8v-4h-3v-13h3Z','#1a5368'),
              rect(754,261,3,10,LIME)]
    b.append('<g id="developer">'+''.join(human)+'</g>')
    b += [rect(0,554,1000,26,NAVY), pixels('STILL LEARNING. ALWAYS BUILDING.',315,558,2,'#a8b8ce'),rect(0,576,1000,4,CYAN)]
    style = '<style>'+''.join(motions)+'@media(prefers-reduced-motion:reduce){.animated{animation:none!important}}</style>'
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'dev-room-human-animated.svg').write_text(svg(1000,580,'Egorik - a human developer at work',style+''.join(b)),encoding='utf-8')
    label='07 / COMMIT QUEST'
    w=(len(label)*6-1)*3+16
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
