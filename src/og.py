# Share images (Open Graph, 1200x630) for prepcenters.co.uk and blog.prepcenters.co.uk.
import hashlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = Path(__file__).parent
FB = str(HERE / "fonts" / "InterDisplay-ExtraBold.otf"); FM = str(HERE / "fonts" / "Inter-Medium.otf"); FX = str(HERE / "fonts" / "DejaVuSansMono.ttf")
W, H = 1200, 630
NIGHT, FOREST, LIME, MINT = (7, 17, 13), (16, 38, 29), (132, 223, 92), (201, 247, 179)

def _wrap(d, text, font, width):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width: cur = t
        else: out.append(cur); cur = w
    if cur: out.append(cur)
    return out

def make(root, out, title, kicker, glyph, site="prepcenters.co.uk"):
    out = Path(out); key = hashlib.md5(f"{title}|{kicker}|{glyph}|{site}|v2".encode()).hexdigest()[:10]
    stamp = out.with_suffix(".key")
    if out.exists() and stamp.exists() and stamp.read_text() == key: return
    im = Image.new("RGB", (W, H), NIGHT); d = ImageDraw.Draw(im)
    glow = Image.new("RGB", (W, H), NIGHT); gd = ImageDraw.Draw(glow)
    gd.ellipse((760, -260, 1460, 380), fill=(40, 90, 40)); glow = glow.filter(ImageFilter.GaussianBlur(120))
    im = Image.blend(im, glow, 0.9); d = ImageDraw.Draw(im)
    for x in range(0, W, 40): d.line([(x, 0), (x, H)], fill=(14, 30, 22))
    for y in range(0, H, 40): d.line([(0, y), (W, y)], fill=(14, 30, 22))
    gf = ImageFont.truetype(FB, 230)
    gw = d.textlength(glyph, font=gf)
    d.text((W - gw - 50, H - 270), glyph, font=gf, fill=(12, 28, 20), stroke_width=3, stroke_fill=(48, 92, 44))
    logo = Image.open(Path(root) / "assets" / "logo.png").convert("RGBA").crop((0, 20, 160, 98)); logo = logo.crop(logo.getbbox()); logo.thumbnail((60, 60))
    im.paste(logo, (70, 62), logo)
    bf = ImageFont.truetype(FB, 34)
    d.text((148, 72), "PREP", font=bf, fill=LIME); d.text((148 + d.textlength("PREP", font=bf), 72), "CENTERS", font=bf, fill=(255, 255, 255))
    kf = ImageFont.truetype(FX, 22)
    d.text((72, 190), kicker.upper(), font=kf, fill=LIME)
    im2 = im; tf = ImageFont.truetype(FB, 66); lines = _wrap(d, title, tf, 980)
    if len(lines) > 3: tf = ImageFont.truetype(FB, 54); lines = _wrap(d, title, tf, 1000)[:4]
    y = 236
    for ln in lines: d.text((70, y), ln, font=tf, fill=(255, 255, 255)); y += int(tf.size * 1.12)
    mf = ImageFont.truetype(FM, 24)
    d.rounded_rectangle((70, H - 92, 70 + d.textlength(site, font=mf) + 44, H - 46), 23, fill=FOREST, outline=(40, 70, 50))
    d.text((92, H - 84), site, font=mf, fill=MINT)
    out.parent.mkdir(parents=True, exist_ok=True); im.save(out, "PNG"); stamp.write_text(key)
