from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math
from pathlib import Path

W, H = 1200, 360
FRAMES, DURATION = 48, 90
OUT = Path("assets/readme/header.gif")
OUT.parent.mkdir(parents=True, exist_ok=True)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
name_font = ImageFont.truetype(FONT_BOLD, 78)
role_font = ImageFont.truetype(FONT, 25)
eyebrow_font = ImageFont.truetype(FONT_BOLD, 15)

stars = [
    (55,34,1,.55),(115,178,1,.48),(190,76,1,.45),(268,205,1,.45),
    (350,45,1,.55),(425,160,1,.4),(505,27,1,.5),(584,205,1,.45),
    (680,53,1,.48),(755,190,1,.5),(835,34,1,.5),(925,174,1,.5),
    (1015,55,1,.5),(1110,192,1,.45),(1160,80,1,.45),(220,145,1,.4),
    (475,95,1,.4),(790,105,1,.4),(1045,130,1,.4),(70,112,1,.4)
]

def ease(v):
    v = max(0.0, min(1.0, v))
    return 1 - (1-v)**3

def centered(draw, y, text, font, fill, tracking=0):
    widths = [draw.textlength(ch, font=font) for ch in text]
    total = sum(widths) + tracking * max(0, len(text)-1)
    x = (W-total)/2
    for ch, width in zip(text, widths):
        draw.text((int(x), y), ch, font=font, fill=fill)
        x += width + tracking

frames = []
for frame in range(FRAMES):
    t = frame * DURATION / 1000
    base = Image.new("RGBA", (W,H), (10,13,18,255))

    glow = Image.new("RGBA", (W,H), (0,0,0,0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((220,-190,980,390), fill=(23,62,104,48))
    gd.ellipse((820,20,1400,420), fill=(18,45,76,28))
    glow = glow.filter(ImageFilter.GaussianBlur(85))
    base = Image.alpha_composite(base, glow)

    grid = Image.new("RGBA", (W,H), (0,0,0,0))
    g = ImageDraw.Draw(grid)
    for x in range(40,W,80):
        g.line((x,0,x,H), fill=(150,170,195,8), width=1)
    for y in range(24,H,48):
        g.line((0,y,W,y), fill=(150,170,195,7), width=1)
    base = Image.alpha_composite(base, grid)
    d = ImageDraw.Draw(base)

    for i,(sx,sy,rad,peak) in enumerate(stars):
        a = int(255 * peak * ease((t-(i%9)*.035)/.8) *
                (.78+.22*math.sin(t*2+i*1.37)))
        d.ellipse((sx-rad,sy-rad,sx+rad,sy+rad), fill=(190,210,232,a))

    d.line((72,180,250,180), fill=(88,135,183,70), width=1)
    d.line((950,180,1128,180), fill=(88,135,183,70), width=1)

    p = ease((t-.12)/.72)
    if p:
        layer = Image.new("RGBA",(W,H),(0,0,0,0))
        centered(ImageDraw.Draw(layer), int(112+18*(1-p)), "Reda Heddad",
                 name_font, (246,248,251,int(255*p)))
        base = Image.alpha_composite(base, layer)

    p = ease((t-.58)/.72)
    if p:
        layer = Image.new("RGBA",(W,H),(0,0,0,0))
        centered(ImageDraw.Draw(layer), int(210+9*(1-p)),
                 "SOFTWARE ENGINEERING  ·  APPLIED AI  ·  DATA SYSTEMS",
                 role_font, (190,204,220,int(255*p)))
        base = Image.alpha_composite(base, layer)

    p = ease((t-.95)/.65)
    if p:
        layer = Image.new("RGBA",(W,H),(0,0,0,0))
        centered(ImageDraw.Draw(layer), 30,
                 "ENGINEERING  /  RESEARCH  /  BUILDING IN PUBLIC",
                 eyebrow_font, (117,166,211,int(255*p)), 1.2)
        base = Image.alpha_composite(base, layer)

    p = ease((t-1.35)/.7)
    if p:
        d = ImageDraw.Draw(base)
        half = int(110*p)
        d.rounded_rectangle((W//2-half,276,W//2+half,279),
                            radius=1, fill=(91,157,220,230))

    d = ImageDraw.Draw(base)
    d.rounded_rectangle((1,1,W-2,H-2), radius=12,
                        outline=(55,68,84,210), width=1)
    d.line((42,H-18,W-42,H-18), fill=(85,102,123,35), width=1)
    frames.append(base.convert("RGB").convert("P",
                  palette=Image.Palette.ADAPTIVE, colors=128))

frames[0].save(OUT, save_all=True, append_images=frames[1:],
               duration=DURATION, loop=0, optimize=True, disposal=2)
print(f"Generated {OUT} ({W}x{H}, {len(frames)} frames)")
