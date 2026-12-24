#!/usr/bin/env python3
"""Build the API 2 appearance plugin; --check verifies the checked-in output.

--font regenerates Manrope's native API 2 atlases (requires Pillow).
--art regenerates the cached recorded artwork (requires Pillow).
The recording and source font remain byte-identical to the supplied client.
"""
from pathlib import Path
import argparse
import json

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / 'plugins/modern-ui'


def lua(value):
    if value is None:
        return 'nil'
    if isinstance(value, str):
        return '"' + ''.join(chr(c) if 32 <= c < 127 and c not in (34, 92)
                             else f'\\{c:03}' for c in value.encode('latin-1')) + '"'
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, list):
        return '{' + ','.join(map(lua, value)) + '}'
    if isinstance(value, dict):
        return '{' + ','.join('['+lua(k)+']='+lua(v) for k,v in value.items()) + '}'
    return json.dumps(value, allow_nan=False)


def recording():
    return json.loads((PLUGIN / 'data/replay.json').read_text())


def font():
    # The standard Rust host's 16-column, eight-row atlas format.
    from PIL import Image, ImageDraw, ImageFont
    size, width, height, em = 1024, 64, 128, 200
    while em > 4:
        face = ImageFont.truetype(str(PLUGIN/'fonts/manrope.ttf'), em)
        up, down = face.getmetrics()
        if up+down <= height and max(face.getlength(c) for c in 'MW@m') <= width*1.02:
            break
        em -= 1
    for first,name in [(0,'font'),(128,'font_extra')]:
        alpha=Image.new('L',(size,size))
        for n in range(128):
            code=first+n
            if code < 32 or 127 <= code < 160:
                continue
            glyph=Image.new('L',(width,height))
            ImageDraw.Draw(glyph).text(((width-face.getlength(chr(code)))/2,(height-up-down)/2),chr(code),255,face)
            alpha.paste(glyph,(n%16*width,n//16*height))
        image=Image.new('RGBA',(size,size),(255,255,255,0))
        image.putalpha(alpha)
        image.save(PLUGIN/f'textures/{name}.png')


def ring():
    """Rasterize the replay's decorative dashed circle once, not 72 host calls/frame."""
    import math
    from PIL import Image, ImageDraw
    side, scale = 512, 4
    image=Image.new('RGBA',(side*scale,side*scale),(133,139,141,0))
    brush=ImageDraw.Draw(image)
    centre,radius=side*scale/2,(side/2-2)*scale
    for i in range(72):
        a,b=i*math.pi/36,(i+.28)*math.pi/36
        brush.line((centre+math.cos(a)*radius,centre+math.sin(a)*radius,
                    centre+math.cos(b)*radius,centre+math.sin(b)*radius),
                   fill=(133,139,141,255),width=scale)
    (PLUGIN/'images').mkdir(exist_ok=True)
    image.resize((side,side),Image.Resampling.LANCZOS).save(PLUGIN/'images/replay-ring.png')


def replay_frames():
    """Cache the supplied trajectory plot within API 2's image-pixel budget.

    Two cross-faded wall frames replace hundreds of per-frame script calls;
    rider positions still use the original samples.
    """
    import bisect
    from PIL import Image, ImageDraw
    data=recording()
    side,aa,count=448,4,128
    colours=[(124,131,139),(176,180,140),(152,159,161),(238,255,65)]
    centre=data['zone']
    def point(p):
        return ((.5+(p[0]-centre['x'])/100)*side*aa,
                (.5-(p[1]-centre['y'])/100)*side*aa)
    for frame in range(count):
        time=min(frame*(data['duration']+3)/count,data['duration'])
        image=Image.new('RGBA',(side*aa,side*aa))
        pen=ImageDraw.Draw(image)
        for rider in data['riders']:
            points,death=rider['points'],rider.get('death')
            if not points or time<points[0][0] or death is not None and time>=death+data['wallsStayUp']:
                continue
            at=min(time,death) if death is not None else time
            index=bisect.bisect_right([p[0] for p in points],at)-1
            newer=points[index][:]
            if index+1<len(points) and points[index+1][3]==0 and points[index+1][0]>newer[0]:
                after=points[index+1]
                f=(at-newer[0])/(after[0]-newer[0])
                newer=[at,newer[1]+(after[1]-newer[1])*f,newer[2]+(after[2]-newer[2])*f,0]
            left=data['wallsLength']
            colour=colours[rider['team']]+(round(255*(.23 if rider['team']==3 else .17)),)
            width=max(1,round((1.35 if rider['team']==3 else 1.05)*side/864*aa))
            def segment(a,b):
                nonlocal left
                length=abs(a[1]-b[1])+abs(a[2]-b[2])
                if length>0 and left>0:
                    f=min(1,left/length)
                    end=(a[1]+(b[1]-a[1])*f,a[2]+(b[2]-a[2])*f)
                    pen.line((*point(a[1:3]),*point(end)),fill=colour,width=width)
                    left-=length
            if newer[3]==0: segment(newer,points[index])
            while index>0 and left>0:
                if points[index][3]==0: segment(points[index],points[index-1])
                index-=1
        image.resize((side,side),Image.Resampling.LANCZOS).save(PLUGIN/f'images/replay-{frame:03}.png')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--font',action='store_true')
    parser.add_argument('--art',action='store_true',help='rebuild cached replay artwork from its supplied data (Pillow)')
    args=parser.parse_args()
    if args.font:
        font()
        ring()
    if args.art:
        ring()
        replay_frames()
    parts=[(ROOT/f'src/modern-ui/{name}.lua').read_text() for name in ['hud','replay']]
    parts[1]=parts[1].replace('REPLAY_DATA',lua(recording()))
    result='-- Generated by tools/build_modern_ui.py from src/modern-ui/*.lua.\n'+'\n'.join(parts)
    target=PLUGIN/'main.lua'
    if args.check:
        if not target.is_file() or target.read_text()!=result:
            raise SystemExit('main.lua is stale; run python tools/build_modern_ui.py')
    else:
        target.write_text(result)


if __name__=='__main__':
    main()
