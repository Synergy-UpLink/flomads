# Moment QR generator

`generate_moment_qr.py` makes the "WERE YOU IN THE FRAME?" pages for the Flomads **Moment** project: a Kindle-sized PNG and print-ready A5 and A4 PDFs, each with a QR code that opens an email to `moment@flomads.com`.

## Requirements

- Python 3.8+
- The packages in `requirements.txt` (`qrcode` and `Pillow`)

The fonts are bundled in `fonts/`, so nothing else needs to be installed on the system. From a fresh clone:

```bash
cd _tools/moment
python3 -m venv .venv            # optional, keeps packages out of your system Python
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python3 generate_moment_qr.py
```

The folder's `.gitignore` covers both `output/` and `.venv/`.

## Usage

```bash
python3 generate_moment_qr.py                      # generic + vietnam
python3 generate_moment_qr.py thailand france      # generic + thailand + france
python3 generate_moment_qr.py --kindle 1072x1448 vietnam   # different Kindle screen size
```

A generic (untagged) page is always generated. Each tag you list adds a tagged page.

Tags must be lowercase with no spaces (for example `vietnam`, `new-zealand`).

The script can be run from any directory. Files are written to `output/` next to the script, which is git-ignored.

## What it produces

For the generic page and each tag:

| File | Use |
| --- | --- |
| `moment-<name>-kindle.png` | Grayscale, 758×1024 by default, for the Kindle |
| `moment-<name>-a5.pdf` | A5 portrait at 300 dpi |
| `moment-<name>-a4.pdf` | A4 portrait at 300 dpi (bigger code, easier to scan from far away) |

`<name>` is `generic` or the tag.

## What the QR contains

- Generic: `mailto:moment@flomads.com`
- Tagged: `mailto:moment+<tag>@flomads.com` (for example `mailto:moment+vietnam@flomads.com`)

The payload is deliberately just the address, with no subject or body. A shorter payload makes a smaller code (25×25 modules generic, 29×29 for `vietnam`), which stays scannable when it only takes up a small part of someone's photo. The instructions are printed on the page instead.

The tagged address needs plus-addressing to work on the mail server. Send a test to `moment+vietnam@flomads.com` before printing.

## Design choices

- Pure black on white, no styled or rounded modules, and a 4-module white margin around the code. The code itself is pixel-exact black and white. Text is anti-aliased, which keeps Playfair's thin strokes from breaking up on the Kindle.
- Fonts match the site: Playfair Display (ExtraBold) for the headline and DM Sans (Medium and Bold) for everything else.
- Error correction level M. Higher levels make the code denser, which hurts scanning from a distance.
- Each module is a whole number of pixels, so the edges stay sharp on the Kindle and in print.
- The plain address and `flomads.com/moment` are printed large under the code, in case the QR can't be scanned.

## Fonts

`fonts/` holds the two variable fonts used on the site, taken from the Google Fonts repository, with their licenses (`OFL-*.txt`, SIL Open Font License 1.1). The script sets each font's weight axis at load time, so changing a weight just means changing the number in the constant. To use a different font, drop a `.ttf` in `fonts/` and point a constant at it. Static fonts work too, and the weight is then fixed by the file.

## Changing things

Edit the constants at the top of the script:

- `DOMAIN`, `PLAIN_ADDRESS`, `SHORT_URL`: the address and URL printed on the page
- `HEADLINE`: the headline lines
- `INSTRUCTION`: the lines under the code
- `FONT_HEADLINE`, `FONT_BODY`, `FONT_STRONG`: a font file in `fonts/` and a weight for each

Layout proportions (code size, spacing, text sizes) are inside `render()`. If the text no longer fits the page, the script stops with a "content overflows page" error.

## Kindle notes

- 758×1024 is the screen size I assumed for a second-generation Kindle Paperwhite. Check your model and use `--kindle WIDTHxHEIGHT` if it differs.
- A Kindle only keeps an image visible without power as its screensaver. Whether you can set a custom screensaver depends on your model and firmware.

## Checking a code

Scan the PNG or PDF with a phone before printing. To simulate a small code in a far-away photo, shrink the image and try again. In my tests the generic code stayed readable at a smaller size than the tagged `vietnam` code, so the generic one is the safer choice if you're unsure.
