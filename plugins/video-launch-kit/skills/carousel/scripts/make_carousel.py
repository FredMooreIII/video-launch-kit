#!/usr/bin/env python3
"""Starter carousel renderer: turns a JSON spec into 1080x1350 Instagram/Facebook carousel slides.

Usage:  python3 make_carousel.py spec.json OUTPUT_FOLDER [--preview-only]
Needs Pillow, installed in the kit environment by the setup skill.
Paths in the spec may start with ~.

Slide types:  cover (kicker, title, subtitle, optional image), point (number, title, body), cta (title, body, button)
See references/example-spec.json.
"""
import json, sys
from pathlib import Path
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("Needs Pillow. Say 'check my video launch tools' in Claude.")

W, H = 1080, 1350
FALLBACK = {"bold": ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/Library/Fonts/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"],
            "regular": ["/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial.ttf", "C:/Windows/Fonts/arial.ttf"]}

def X(p):
    return Path(str(p)).expanduser()

_WARNED = set()
def warn(msg):
    if msg not in _WARNED:
        _WARNED.add(msg); print(msg)

def font(brand, kind, size):
    if brand.get(f"font_{kind}") and not X(brand[f"font_{kind}"]).exists():
        warn(f"Font not found: {brand[f'font_{kind}']} (using the default font)")
    for p in [brand.get(f"font_{kind}")] + FALLBACK[kind]:
        if p and X(p).exists():
            return ImageFont.truetype(str(X(p)), size)
    return ImageFont.load_default()

def wrap(d, text, f, width):
    out = []
    for para in str(text).split("\n"):
        cur = ""
        for w in para.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= width: cur = t
            else: out.append(cur); cur = w
        out.append(cur)
    return out

def block(d, xy, text, f, fill, width, spacing=1.18):
    x, y = xy
    for ln in wrap(d, text, f, width):
        d.text((x, y), ln, font=f, fill=fill); y += int(f.size * spacing)
    return y

def fit(d, text, brand, kind, start, width, max_lines):
    size = start
    while size > 30:
        f = font(brand, kind, size)
        if len(wrap(d, text, f, width)) <= max_lines: return f
        size -= 4
    return font(brand, kind, size)

def chrome(d, brand, i, n):
    """Shared frame: top accent strip, slide counter, footer line."""
    acc, txt = brand["accent"], brand["text"]
    d.rectangle([0, 0, W, 14], fill=acc)
    f = font(brand, "bold", 30)
    c = f"{i}/{n}"; d.text((W - 70 - d.textlength(c, font=f), 54), c, font=f, fill=txt)
    if brand.get("handle"):
        d.text((70, 54), brand["handle"], font=font(brand, "bold", 30), fill=txt)
    fy = H - 110
    d.line([(70, fy), (W - 70, fy)], fill=brand.get("muted", "#8A93A0"), width=2)
    if brand.get("footer"):
        d.text((70, fy + 24), brand["footer"], font=font(brand, "regular", 26), fill=brand.get("muted", "#8A93A0"))

def add_logo(im, brand):
    p = brand.get("logo")
    if p and not X(p).exists():
        warn(f"Logo not found: {p} (skipped)")
    if p and X(p).exists():
        lg = Image.open(X(p)).convert("RGBA"); h = 56
        lg = lg.resize((int(lg.width * h / lg.height), h))
        im.paste(lg, (W - 70 - lg.width, H - 110 + 18), lg)

def slide(brand, s, i, n):
    im = Image.new("RGB", (W, H), brand["bg"]); d = ImageDraw.Draw(im)
    acc, txt, mut = brand["accent"], brand["text"], brand.get("muted", "#8A93A0")
    t = s.get("type", "point")
    if t == "cover":
        if s.get("image") and not X(s["image"]).exists():
            warn(f"Cover image not found: {s['image']} (text-only cover)")
        has_photo = bool(s.get("image")) and X(s["image"]).exists()
        text_bottom = H - 110 - 520 - 60 if has_photo else H - 220  # leave at least a 520px photo band
        y = 170
        if s.get("kicker"):
            d.text((70, y), s["kicker"].upper(), font=font(brand, "bold", 34), fill=acc); y += 70
        tf = fit(d, s["title"], brand, "bold", 104, W - 140, 2 if s.get("image") else 4)  # a photo leaves room for 2 lines
        y = block(d, (70, y), s["title"], tf, txt, W - 140, 1.05) + 24
        if s.get("subtitle") and y < text_bottom - 60:
            y = block(d, (70, y), s["subtitle"], font(brand, "regular", 40), mut, W - 140)
        elif s.get("subtitle"):
            warn("Cover subtitle left off: the title filled the space. Shorten the title to keep it.")
        if has_photo:
            # The photo starts just under the text and runs to the footer, so there's no empty gap.
            top_y = int(max(y + 40, 560)); bot_y = H - 130; bh = bot_y - top_y
            ph = Image.open(X(s["image"])).convert("RGB")
            if ph.height > ph.width:
                # Vertical video frame: show about half its height (head and shoulders), inset if narrower than the slide
                sc = bh / (ph.height * 0.5)
                if ph.width * sc > W: sc = max(W / ph.width, bh / ph.height)
            else:
                sc = max(W / ph.width, bh / ph.height)
            ph = ph.resize((max(1, int(ph.width * sc)), max(1, int(ph.height * sc))), Image.LANCZOS)
            cw = min(W, ph.width)
            top = int(min(max(ph.height * s.get("image_focus", 0.42) - bh * 0.5, 0), ph.height - bh))
            left = (ph.width - cw) // 2
            ph = ph.crop((left, top, left + cw, top + bh))
            im.paste(ph, ((W - cw) // 2, top_y)); d = ImageDraw.Draw(im)
        d.text((W - 70 - 150, text_bottom + 10 if not has_photo else 120), "SWIPE \u2192", font=font(brand, "bold", 32), fill=acc)
    elif t == "point":
        num = str(s.get("number", i - 1))
        nf = font(brand, "bold", 240)
        tf = fit(d, s["title"], brand, "bold", 88, W - 140, 3)
        bf = fit(d, s.get("body", ""), brand, "regular", 54, W - 140, 7)
        tl, bl = wrap(d, s["title"], tf, W - 140), wrap(d, s.get("body", ""), bf, W - 140)
        total = 270 + len(tl) * int(tf.size * 1.08) + 88 + len(bl) * int(bf.size * 1.3)
        y = 130 + max(0, (H - 110 - 130 - total) // 2)  # center the content between header and footer
        d.text((60, y - 40), num, font=nf, fill=acc); y += 270
        y = block(d, (70, y), s["title"], tf, txt, W - 140, 1.08) + 30
        d.rectangle([70, y, 190, y + 8], fill=acc); y += 58
        block(d, (70, y), s.get("body", ""), bf, txt, W - 140, 1.3)
    else:  # cta
        d.rectangle([0, 0, W, H], fill=acc)
        dark = brand.get("cta_text", brand["bg"])
        y = 260
        tf = fit(d, s["title"], brand, "bold", 96, W - 140, 4)
        y = block(d, (70, y), s["title"], tf, dark, W - 140, 1.05) + 40
        if s.get("body"):
            y = block(d, (70, y), s["body"], font(brand, "regular", 44), dark, W - 140, 1.3) + 50
        if s.get("button"):
            bf = font(brand, "bold", 42); bw = d.textlength(s["button"], font=bf) + 80
            d.rounded_rectangle([70, y, 70 + bw, y + 100], radius=50, fill=dark)
            d.text((110, y + 26), s["button"], font=bf, fill=acc)
    if t != "cta":
        chrome(d, brand, i, n); add_logo(im, brand)
    else:
        chrome(ImageDraw.Draw(im), {**brand, "text": brand.get("cta_text", brand["bg"]), "accent": brand.get("cta_text", brand["bg"]), "muted": brand.get("cta_text", brand["bg"])}, i, n)
        add_logo(im, brand)
    return im

def main():
    if len(sys.argv) < 3: sys.exit(__doc__)
    spec = json.loads(X(sys.argv[1]).read_text(encoding="utf-8"))
    out = X(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    brand = {"bg": "#1E2A38", "accent": "#F2A541", "text": "#FFFFFF", "muted": "#8A93A0", **spec.get("brand", {})}
    name = spec.get("name", "Carousel"); slides = spec["slides"]; n = len(slides)
    ims = [slide(brand, s, i + 1, n) for i, s in enumerate(slides)]
    if "--preview-only" not in sys.argv:
        for i, im in enumerate(ims, 1):
            im.save(out / f"{name} - slide {i} of {n}.jpg", quality=93)
    # one strip of all slides, for reviewing the flow at a glance
    th = [im.resize((W // 3, H // 3)) for im in ims]
    strip = Image.new("RGB", (sum(t.width for t in th) + 20 * (n + 1), H // 3 + 40), "#DDDDDD")
    x = 20
    for t in th: strip.paste(t, (x, 20)); x += t.width + 20
    strip.save(out / f"{name} - preview (not for posting).jpg", quality=88)
    print(f"{n} slides -> {out}")

if __name__ == "__main__":
    main()
