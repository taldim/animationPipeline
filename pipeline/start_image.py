"""Put a character on one flat background, at a set size, as the start image for image-to-video.

Usage:  python pipeline/start_image.py <source image> <out.jpg> [--body 0.57] [--feet 0.80]
                                       [--size 1792x1008] [--background 43,174,62]
The source is any picture of the character on a plain green or other flat screen (best: the largest original,
not a shrunk copy). The figure is keyed out with a soft edge (green spill on its edge is removed), scaled so
its silhouette is --body of the frame height, placed with its feet at --feet of the height and centred, on a
canvas of one flat colour. Also writes <out>-check.png: the background channel stretched, so any box or
seam around the figure shows up. The background must be one flat tone.

Why: a start image whose figure sits inside a pasted box of a slightly different green (a crop of an
earlier image, for example) went with the video model zooming in toward that box in many clips of one
project (16 of 45 such clips, against 0 of 98 clips from seamless images). One flat canvas, in the
provider's own output size and background colour, removes the box. The exact cause is not proven.

Defaults for --size and --background come from the provider file (`start_size`, `background_rgb`) when
config.json names a provider that has them; otherwise from the values above (seen on Grok, 2026-12).
"""
import argparse
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter, ImageOps

from paths import CONFIG, load_config, load_provider

FALLBACK_SIZE, FALLBACK_BG = (1792, 1008), (43, 174, 62)


def key(im: Image.Image, lo: int = 30, hi: int = 90) -> Image.Image:
    """Alpha from green dominance g - max(r, b): <= lo is the figure, >= hi is background, soft between."""
    r, g, b = im.split()
    dom = ImageChops.subtract(g, ImageChops.lighter(r, b))
    a = dom.point(lambda d: 255 if d <= lo else 0 if d >= hi else round(255 * (hi - d) / (hi - lo)))
    # drop specks: keep the alpha only where the area around it is mostly figure
    solid = a.point(lambda v: 255 if v > 127 else 0).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(9))
    a = ImageChops.multiply(a, solid.filter(ImageFilter.MaxFilter(9)))
    # de-spill: on semi-transparent edge pixels, green may not exceed the larger of red and blue
    edge = a.point(lambda v: 255 if 0 < v < 250 else 0)
    g = Image.composite(ImageChops.darker(g, ImageChops.lighter(r, b)), g, edge)
    return Image.merge("RGBA", (r, g, b, a))


def provider_defaults() -> tuple:
    if CONFIG.exists():
        provider = load_provider(load_config())
        return tuple(provider.get("start_size", FALLBACK_SIZE)), tuple(provider.get("background_rgb", FALLBACK_BG))
    return FALLBACK_SIZE, FALLBACK_BG


def main() -> None:
    size, bg = provider_defaults()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("src")
    parser.add_argument("out")
    parser.add_argument("--body", type=float, default=0.57, help="figure height / frame height")
    parser.add_argument("--feet", type=float, default=0.80, help="feet line / frame height")
    parser.add_argument("--size", default=f"{size[0]}x{size[1]}", help="WxH of the canvas")
    parser.add_argument("--background", default=",".join(map(str, bg)), help="R,G,B of the flat canvas")
    o = parser.parse_args()
    W, H = (int(v) for v in o.size.lower().split("x"))
    colour = tuple(int(v) for v in o.background.split(","))

    fig = key(Image.open(o.src).convert("RGB"))
    box = fig.getchannel("A").point(lambda v: 255 if v > 127 else 0).getbbox()
    if box is None:
        raise SystemExit("No figure found: is the source on a green screen?")
    fig = fig.crop(box)
    s = o.body * H / fig.height
    fig = fig.resize((round(fig.width * s), round(fig.height * s)), Image.LANCZOS)
    canvas = Image.new("RGB", (W, H), colour)
    x, y = (W - fig.width) // 2, round(o.feet * H) - fig.height
    canvas.paste(fig, (x, y), fig)
    canvas.save(o.out, quality=95)
    # the check image: stretch the channel the background is strongest in, so a box or seam shows
    ch = max(range(3), key=lambda i: colour[i])
    lo = max(0, colour[ch] - 25)
    stretched = canvas.getchannel(ch).point(lambda v: max(0, min(255, (v - lo) * 255 // 65)))
    ImageOps.equalize(stretched).resize((W // 2, H // 2)).save(str(Path(o.out).with_suffix("")) + "-check.png")
    print(f"{o.out}: {W}x{H}, figure {fig.width}x{fig.height} at x{x} y{y} "
          f"(body {fig.height / H:.3f}, feet {(y + fig.height) / H:.3f}), scale {s:.3f} from {Path(o.src).name}")


if __name__ == "__main__":
    main()
