from PIL import Image, ImageDraw, ImageFont
import math
from pathlib import Path

W, H = 1200, 64
FRAMES = 36
DURATION = 100
OUT = Path("assets/readme/header.gif")
OUT.parent.mkdir(parents=True, exist_ok=True)

font_regular = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
font_bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
name_font = ImageFont.truetype(font_bold, 26)
label_font = ImageFont.truetype(font_bold, 9)

stars = [
    (48,13,1.1,.55),(126,43,.8,.6),(211,19,1,.45),(302,47,.8,.6),
    (390,10,.9,.45),(478,43,1,.5),(563,8,.8,.55),(651,48,1,.45),
    (741,13,.9,.6),(829,45,1,.45),(916,9,.8,.55),(1004,46,1,.5),
    (1093,15,.9,.6),(1152,43,.8,.5),(168,8,.6,.5),(352,31,.6,.45),
    (852,28,.6,.5),(1050,7,.6,.45)
]

frames = []
for frame in range(FRAMES):
    t = frame * DURATION / 1000
    base = Image.new("RGB", (W, H))
    px = base.load()
    for y in range(H):
        for x in range(W):
            # Subtle charcoal night-sky gradient.
            glow = max(0.0, 1.0 - math.sqrt(((x-W*.5)/(W*.85))**2 + (y/(H*1.8))**2))
            k = glow * .12
            px[x,y] = (int(9+23*k), int(11+25*k), int(14+28*k))

    mask = Image.new("L", (W,H), 0)
    ImageDraw.Draw(mask).rounded_rectangle((1,1,W-2,H-2), radius=9, fill=255)
    layer = Image.new("RGB", (W,H), (9,11,14))
    layer.paste(base, (0,0), mask)
    draw = ImageDraw.Draw(layer)

    # Stars fade in during the opening second, then gently twinkle.
    for i,(sx,sy,r,peak) in enumerate(stars):
        appear = min(1.0, max(0.0, (t - (i % 7)*.055) / .65))
        twinkle = .82 + .18 * math.sin(t*2.2 + i*1.7)
        alpha = int(255 * peak * appear * twinkle)
        c = (alpha, alpha, alpha)
        rr = max(1, int(r))
        draw.ellipse((sx-rr,sy-rr,sx+rr,sy+rr), fill=c)

    # Name rises and fades in.
    name_p = min(1.0, max(0.0, (t-.25)/.55))
    if name_p > 0:
        bbox = draw.textbbox((0,0), "Reda Heddad", font=name_font)
        tw = bbox[2]-bbox[0]
        th = bbox[3]-bbox[1]
        y = int(31 + 8*(1-name_p))
        overlay = Image.new("RGBA", (W,H), (0,0,0,0))
        od = ImageDraw.Draw(overlay)
        od.text(((W-tw)//2, y), "Reda Heddad", font=name_font,
                fill=(245,246,247,int(255*name_p)))
        layer = Image.alpha_composite(layer.convert("RGBA"), overlay).convert("RGB")
        draw = ImageDraw.Draw(layer)

    # Small descriptor appears above the name.
    label_p = min(1.0, max(0.0, (t-.75)/.55))
    if label_p > 0:
        label = "SOFTWARE ENGINEERING  ·  APPLIED AI"
        bbox = draw.textbbox((0,0), label, font=label_font)
        tw = bbox[2]-bbox[0]
        overlay = Image.new("RGBA", (W,H), (0,0,0,0))
        ImageDraw.Draw(overlay).text(((W-tw)//2, int(8+4*(1-label_p))),
            label, font=label_font, fill=(196,203,210,int(255*label_p)),
            stroke_width=0)
        layer = Image.alpha_composite(layer.convert("RGBA"), overlay).convert("RGB")
        draw = ImageDraw.Draw(layer)

    # Underline draws from the center outwards.
    line_p = min(1.0, max(0.0, (t-1.25)/.65))
    if line_p > 0:
        half = int(56*line_p)
        draw.rounded_rectangle((W//2-half, 52, W//2+half, 54),
                               radius=1, fill=(170,181,189))

    draw.rounded_rectangle((1,1,W-2,H-2), radius=9, outline=(53,60,68), width=1)
    frames.append(layer.convert("P", palette=Image.Palette.ADAPTIVE, colors=128))

frames[0].save(OUT, save_all=True, append_images=frames[1:],
               duration=DURATION, loop=0, optimize=True, disposal=2)
print(f"Generated {OUT} ({W}x{H}, {len(frames)} frames)")
