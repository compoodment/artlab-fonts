"""Draw a family's specimen for Artlab's font browser: its name in its own face, white on transparent, 56 px tall
with the baseline at 38 (the list draws it at half size, one row tall on the list's baseline). Colour faces keep
their own colours. Shaping goes through RAQM, so joined and Indic scripts draw as Artlab shapes them.

usage: specimen.py FONT OUT.png [TEXT] [--size PX]
  TEXT defaults to the font's family name; give it in the font's own script when it has no Latin.
Kept here so later batches draw the same way (the earlier generator was lost, Artlab report 2026-12-13)."""
import sys
from PIL import Image, ImageDraw, ImageFont, features

HEIGHT, BASELINE, SIZE, PAD = 56, 38, 34, 1


def family_name(path):
    font = ImageFont.truetype(path, SIZE)
    return font.getname()[0]


def draw(path, out, text=None, size=SIZE):
    assert features.check("raqm"), "Pillow needs RAQM for complex scripts"
    font = ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)
    text = text or family_name(path)
    left, _, right, _ = font.getbbox(text, anchor="ls")
    width = max(1, right - min(left, 0) + 2 * PAD)
    image = Image.new("RGBA", (width, HEIGHT), (255, 255, 255, 0))
    ImageDraw.Draw(image).text((PAD - min(left, 0), BASELINE), text, font=font, anchor="ls",
                               fill=(255, 255, 255, 255), embedded_color=True)
    if image.getchannel("A").getbbox() is None:
        raise ValueError(f"{path}: nothing drawn for {text!r}")
    image.save(out, optimize=True)
    return image.size


if __name__ == "__main__":
    args = sys.argv[1:]
    size = SIZE
    if "--size" in args:
        at = args.index("--size")
        size = int(args[at + 1])
        del args[at:at + 2]
    print(draw(args[0], args[1], args[2] if len(args) > 2 else None, size))
