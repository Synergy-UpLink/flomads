#!/usr/bin/env python3
"""Generate Moment QR pages (Kindle PNG + print-ready A5 and A4 PDFs).

Run from anywhere; fonts are read from ./fonts next to this script and
files are written to ./output. Needs: pip install -r requirements.txt

Usage:
  python3 generate_moment_qr.py                 # generic + vietnam
  python3 generate_moment_qr.py thailand france  # generic + those countries
  python3 generate_moment_qr.py --kindle 1072x1448 vietnam   # other Kindle size

Tags are lowercase, no spaces. The QR encodes only mailto:moment[+tag]@flomads.com
(no subject/body) to keep the code small and easy to scan from a distance.
"""
import sys, os
import qrcode
from qrcode.constants import ERROR_CORRECT_M
from PIL import Image, ImageDraw, ImageFont

DOMAIN = "flomads.com"
PLAIN_ADDRESS = f"moment@{DOMAIN}"
SHORT_URL = f"{DOMAIN}/moment"
HEADLINE = ["WERE YOU", "IN THE FRAME?"]
INSTRUCTION = ["Scan to email us the date,", "time, and place. If we caught you,", "we'll send your photo free."]
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "fonts")
OUT_DIR = os.path.join(HERE, "output")

# (font file, weight). Both are variable fonts; the weight axis is set at load time.
FONT_HEADLINE = (os.path.join(FONT_DIR, "PlayfairDisplay-Variable.ttf"), 800)
FONT_BODY = (os.path.join(FONT_DIR, "DMSans-Variable.ttf"), 500)
FONT_STRONG = (os.path.join(FONT_DIR, "DMSans-Variable.ttf"), 700)

def qr_matrix(payload):
    qr = qrcode.QRCode(version=None, error_correction=ERROR_CORRECT_M, border=0)
    qr.add_data(payload)
    qr.make(fit=True)
    return qr.get_matrix()  # list of rows of bool, no border

def load_font(spec, size):
    path, weight = spec
    font = ImageFont.truetype(path, size)
    axes = font.get_variation_axes()
    values = []
    for axis in axes:
        name = axis["name"]
        name = name.decode() if isinstance(name, bytes) else name
        if name.lower() == "weight":
            values.append(max(axis["minimum"], min(axis["maximum"], weight)))
        else:
            values.append(axis["default"])
    font.set_variation_by_axes(values)
    return font

def fit_font(spec, text, max_w, start):
    size = start
    while size > 8:
        f = load_font(spec, size)
        if f.getlength(text) <= max_w:
            return f
        size -= 2
    return load_font(spec, 8)

def render(W, H, payload):
    img = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(img)
    margin = int(W * 0.08)
    y = int(H * 0.04)

    # Headline
    for line in HEADLINE:
        f = fit_font(FONT_HEADLINE, line, W - 2 * margin, int(H * 0.068))
        d.text((W // 2, y), line, font=f, fill=0, anchor="mt")
        y += int(f.size * 1.1)
    y += int(H * 0.012)

    # QR with integer module size and quiet zone of 4 modules (kept white)
    m = qr_matrix(payload)
    n = len(m)
    target = min(int(W * 0.82), int(H * 0.46))
    mod = max(1, target // (n + 8))
    qsize = mod * (n + 8)
    x0 = (W - qsize) // 2
    d.rectangle([x0, y, x0 + qsize - 1, y + qsize - 1], fill=255)
    for r, row in enumerate(m):
        for c, v in enumerate(row):
            if v:
                px = x0 + (c + 4) * mod
                py = y + (r + 4) * mod
                d.rectangle([px, py, px + mod - 1, py + mod - 1], fill=0)
    y += qsize + int(H * 0.015)

    # Instructions
    fi = fit_font(FONT_BODY, max(INSTRUCTION, key=len), W - 2 * margin, int(H * 0.030))
    for line in INSTRUCTION:
        d.text((W // 2, y), line, font=fi, fill=0, anchor="mt")
        y += int(fi.size * 1.25)
    y += int(H * 0.012)

    # Plain address and short URL
    for line in (PLAIN_ADDRESS, SHORT_URL):
        f = fit_font(FONT_STRONG, line, W - 2 * margin, int(H * 0.042))
        d.text((W // 2, y), line, font=f, fill=0, anchor="mt")
        y += int(f.size * 1.2)
    assert y <= H, f"content overflows page ({y} > {H}); adjust sizes"
    return img, n, mod

def main(argv):
    kindle = (758, 1024)
    args = list(argv)
    if "--kindle" in args:
        i = args.index("--kindle")
        kindle = tuple(int(v) for v in args[i + 1].lower().split("x"))
        del args[i:i + 2]
    tags = args or ["vietnam"]
    out = OUT_DIR
    os.makedirs(out, exist_ok=True)
    for tag in [None] + tags:
        name = tag or "generic"
        addr = f"moment+{tag}@{DOMAIN}" if tag else PLAIN_ADDRESS
        payload = f"mailto:{addr}"
        kimg, n, kmod = render(*kindle, payload)
        kimg.save(os.path.join(out, f"moment-{name}-kindle.png"))
        # Portrait print pages at 300 dpi: A5 (1748x2480) and A4 (2480x3508)
        for label, size in (("a5", (1748, 2480)), ("a4", (2480, 3508))):
            pimg, _, pmod = render(*size, payload)
            pimg.save(os.path.join(out, f"moment-{name}-{label}.pdf"), resolution=300.0)
        print(f"{name:10s} {payload}  modules={n}x{n}  kindle px/module={kmod}")

if __name__ == "__main__":
    main(sys.argv[1:])
