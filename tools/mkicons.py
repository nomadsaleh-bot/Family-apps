"""Starter app icons: black background, glowing accent letter, small football."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def icon(kid, accent, letter, size=1024):
    im = Image.new("RGB", (size, size), (0, 0, 0))
    glow = Image.new("RGB", (size, size), (0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.ellipse([size*.15, size*.1, size*.85, size*.8], fill=tuple(int(c*.35) for c in accent))
    im = Image.blend(im, glow.filter(ImageFilter.GaussianBlur(size*.12)), 1)
    f = ImageFont.truetype(F, int(size*.58))
    layer = Image.new("L", (size, size), 0); ld = ImageDraw.Draw(layer)
    b = ld.textbbox((0, 0), letter, font=f); w, h = b[2]-b[0], b[3]-b[1]
    pos = ((size-w)/2-b[0], (size-h)/2-b[1]-size*.04)
    ld.text(pos, letter, font=f, fill=255)
    im.paste(Image.new("RGB", (size, size), accent), (0, 0), layer.filter(ImageFilter.GaussianBlur(size*.03)))
    im.paste(Image.new("RGB", (size, size), accent), (0, 0), layer)
    d = ImageDraw.Draw(im)
    r = size*.1; cx, cy = size*.73, size*.74
    d.ellipse([cx-r, cy-r, cx+r, cy+r], fill="white", outline=(0, 0, 0), width=int(size*.018))
    pts = [(cx+r*.45*math.cos(math.radians(a)), cy+r*.45*math.sin(math.radians(a))) for a in range(-90, 270, 72)]
    d.polygon(pts, fill=(0, 0, 0))
    out = os.path.join(ROOT, kid); os.makedirs(out, exist_ok=True)
    im.save(os.path.join(out, "icon-1024.png"))
    for s in (512, 192, 180): im.resize((s, s), Image.LANCZOS).save(os.path.join(out, f"icon-{s}.png"))
icon("rasheed", (137, 207, 240), "R")
icon("soleiman", (255, 0, 0), "S")

def maskable(kid, accent, letter, size=512):
    """Full-bleed icon with the letter inside Android's 80% safe circle."""
    im = Image.new("RGB", (size, size), (0, 0, 0))
    glow = Image.new("RGB", (size, size), (0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.ellipse([size*.2, size*.2, size*.8, size*.8], fill=tuple(int(c*.4) for c in accent))
    im = Image.blend(im, glow.filter(ImageFilter.GaussianBlur(size*.1)), 1)
    f = ImageFont.truetype(F, int(size*.40))
    layer = Image.new("L", (size, size), 0); ld = ImageDraw.Draw(layer)
    b = ld.textbbox((0, 0), letter, font=f); w, h = b[2]-b[0], b[3]-b[1]
    ld.text(((size-w)/2-b[0], (size-h)/2-b[1]), letter, font=f, fill=255)
    im.paste(Image.new("RGB", (size, size), accent), (0, 0), layer.filter(ImageFilter.GaussianBlur(size*.025)))
    im.paste(Image.new("RGB", (size, size), accent), (0, 0), layer)
    im.save(os.path.join(ROOT, kid, "icon-maskable-512.png"))
    im.resize((192, 192), Image.LANCZOS).save(os.path.join(ROOT, kid, "icon-maskable-192.png"))
maskable("rasheed", (137, 207, 240), "R")
maskable("soleiman", (255, 0, 0), "S")

def house(size=1024, accent=(47, 134, 214), name="family"):
    """Parent app icon: glowing house outline with an F, on black."""
    def draw(sz, scale):
        im = Image.new("RGB", (sz, sz), (0, 0, 0))
        glow = Image.new("RGB", (sz, sz), (0, 0, 0)); ImageDraw.Draw(glow).ellipse([sz*.15, sz*.15, sz*.85, sz*.85], fill=tuple(int(c*.45) for c in accent))
        im = Image.blend(im, glow.filter(ImageFilter.GaussianBlur(sz*.12)), 1)
        m = Image.new("L", (sz, sz), 0); d = ImageDraw.Draw(m); c = sz/2; s = sz*scale
        roof = [(c - s*.42, c - s*.02), (c, c - s*.40), (c + s*.42, c - s*.02)]
        d.line(roof, fill=255, width=int(s*.07), joint="curve")
        d.rectangle([c - s*.30, c - s*.06, c + s*.30, c + s*.36], outline=255, width=int(s*.07))
        f = ImageFont.truetype(F, int(s*.30)); b = d.textbbox((0, 0), "F", font=f)
        d.text((c - (b[2]-b[0])/2 - b[0], c + s*.15 - (b[3]-b[1])/2 - b[1]), "F", font=f, fill=255)
        im.paste(Image.new("RGB", (sz, sz), accent), (0, 0), m.filter(ImageFilter.GaussianBlur(sz*.02)))
        im.paste(Image.new("RGB", (sz, sz), accent), (0, 0), m)
        return im
    out = os.path.join(ROOT, name); os.makedirs(out, exist_ok=True)
    im = draw(size, 1.0); im.save(os.path.join(out, "icon-1024.png"))
    for s in (512, 192, 180): im.resize((s, s), Image.LANCZOS).save(os.path.join(out, f"icon-{s}.png"))
    mk = draw(512, .78); mk.save(os.path.join(out, "icon-maskable-512.png")); mk.resize((192, 192), Image.LANCZOS).save(os.path.join(out, "icon-maskable-192.png"))
house()
