"""Measure a clip's frames: camera zoom, frame-edge touches, a clean background, and (optionally) the start image.

Usage:  python pipeline/check.py <char> <action> [--start IMAGE] [--ends-elsewhere] [--warn 1.15] [--fail 1.30]
Reads   characters/<char>/<action>/frames/frame_*.png   (run video_to_frames.py first)
Prints  one line of numbers and a verdict: PASS, WARN or FAIL. Exit code 1 on FAIL. Read-only.

The background colour is sampled at a frame corner (as export.py does), so any flat screen colour works.
The figure is everything further than --tolerance from it.

  zoom_end  the figure's size in the last frames against the first ones (square root of the silhouette area).
            A clip that starts and ends in the same pose should end near 1.00, so this is camera drift.
            Above --warn: WARN (fix it by scaling at export). Above --fail: FAIL (retake).
  zoom_p90  the 90th percentile of that ratio over the whole clip. Above --fail: FAIL (a close-up or a
            dolly-in in the middle of the clip).
  edge      sampled frames where the figure touches the frame edge. More than 1: WARN, more than 5: FAIL.
  border    the largest share of figure pixels in the outer 3 % strip. Above 0.02: WARN (the background is
            not flat, or something is cut off).
  --start   also compare the first and the last frame with the start image the clip was made from: body height
            within 4 %, feet within 3 % of the frame, and about the same aspect ratio (within 0.1:
            a provider may round the size, e.g. a 1792x1008 image gives a 1280x704 video). Use --ends-elsewhere for
            actions that end in a different pose on purpose (a knockdown, a victory): then only the first frame
            is compared.

The default thresholds were fitted to one project's finished clips (about 170 clips of 11 characters, made
image-to-video with one provider). They flagged every camera failure in that set. Tune them for yours.
Not checked: the character turning to the camera, a changed look, extra props, added effects. Look at
review.py's contact sheet for those.
"""
import argparse
import statistics
import sys

from PIL import Image, ImageChops

from paths import action_dir, raw_frames

SIZE_TOL, SPOT_TOL = 0.04, 0.03


def figure_mask(img: Image.Image, bg: tuple, tolerance: int) -> Image.Image:
    """255 where the pixel is further than tolerance (sum of channel differences) from the background."""
    img = img.convert("RGB")
    diff = ImageChops.difference(img, Image.new("RGB", img.size, bg))
    mean = diff.convert("L", (1 / 3, 1 / 3, 1 / 3, 0))  # the channel differences' sum, divided by 3
    return mean.point(lambda v: 255 if v * 3 > tolerance else 0)


def measure(path, bg: tuple, tolerance: int, shrink: int = 4) -> dict:
    img = Image.open(path).convert("RGB")
    img = img.resize((max(1, img.width // shrink), max(1, img.height // shrink)), Image.NEAREST)
    w, h = img.size
    mask = figure_mask(img, bg, tolerance)
    box = mask.getbbox()
    area = mask.histogram()[255] / (w * h)
    bw, bh = max(2, w * 3 // 100), max(2, h * 3 // 100)
    border = total = 0
    for strip in ((0, 0, w, bh), (0, h - bh, w, h), (0, 0, bw, h), (w - bw, 0, w, h)):
        hist = mask.crop(strip).histogram()
        border += hist[255]
        total += sum(hist)
    out = {"area": area, "edge": bool(box and (box[0] <= 0 or box[1] <= 0 or box[2] >= w or box[3] >= h)),
           "border": border / total, "aspect": round(w / h, 2), "height": None, "feet": None}
    if box:
        out["height"] = (box[3] - box[1]) / h
        low = mask.crop((0, max(0, box[3] - round(0.15 * (box[3] - box[1]))), w, box[3])).getbbox()
        out["feet"] = ((low[0] + low[2]) / 2 / w if low else (box[0] + box[2]) / 2 / w, box[3] / h)
    return out


def compare_start(start: dict, frames: dict) -> list:
    problems = []
    for name, m in frames.items():
        if m["height"] is None:
            problems.append(f"{name} frame: no figure found")
            continue
        if abs(m["aspect"] - start["aspect"]) > 0.1:  # providers round sizes: 1792x1008 in, 1280x704 out
            problems.append(f"{name} frame: aspect {m['aspect']} vs start image {start['aspect']}")
        d = m["height"] / start["height"] - 1
        if abs(d) > SIZE_TOL:
            problems.append(f"{name} frame: body height {d:+.1%} vs the start image")
        dx, dy = m["feet"][0] - start["feet"][0], m["feet"][1] - start["feet"][1]
        if abs(dx) > SPOT_TOL or abs(dy) > SPOT_TOL:
            problems.append(f"{name} frame: feet moved x {dx:+.1%}, y {dy:+.1%} of the frame")
    return problems


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("character")
    parser.add_argument("action")
    parser.add_argument("--start", help="the start image the clip was made from")
    parser.add_argument("--ends-elsewhere", action="store_true", help="the action ends in a different pose")
    parser.add_argument("--warn", type=float, default=1.15)
    parser.add_argument("--fail", type=float, default=1.30)
    parser.add_argument("--tolerance", type=int, default=90, help="distance from the background colour")
    parser.add_argument("--every", type=int, default=3, help="measure every Nth frame (first and last always)")
    args = parser.parse_args()

    frames = raw_frames(action_dir(args.character, args.action))
    if len(frames) < 6:
        sys.exit("Need at least 6 frames: run video_to_frames.py first.")
    bg = Image.open(frames[0]).convert("RGB").getpixel((2, 2))
    sample = frames[::max(1, args.every)]
    if sample[-1] != frames[-1]:
        sample.append(frames[-1])
    rows = [measure(f, bg, args.tolerance) for f in sample]
    first = statistics.median(r["area"] for r in rows[:3]) or 1e-9
    scale = [(r["area"] / first) ** 0.5 for r in rows]
    zoom_end = statistics.median(scale[-4:])
    zoom_p90 = sorted(scale)[int(0.9 * (len(scale) - 1))]
    edges = sum(r["edge"] for r in rows)
    border = max(r["border"] for r in rows)

    fail, warn = [], []
    if zoom_end > args.fail or zoom_p90 > args.fail:
        fail.append("zoom")
    elif zoom_end > args.warn:
        warn.append("zoom (scale it at export)")
    if edges > 5:
        fail.append("left the frame")
    elif edges > 1:
        warn.append("touches the edge")
    if border > 0.02:
        warn.append("background or edge not clean")
    problems = []
    if args.start:
        start = measure(args.start, Image.open(args.start).convert("RGB").getpixel((2, 2)), args.tolerance)
        ends = {"first": rows[0]} if args.ends_elsewhere else {"first": rows[0], "last": rows[-1]}
        problems = compare_start(start, ends)
        if problems:
            fail.append("does not match the start image")

    verdict = ("FAIL " + "; ".join(fail)) if fail else ("WARN " + "; ".join(warn)) if warn else "PASS"
    print(f"{len(frames)} frames  zoom_end {zoom_end:.2f}  zoom_p90 {zoom_p90:.2f}  edge {edges}/{len(rows)}  "
          f"border {border:.3f}  ->  {verdict}" + ("" if fail or warn else " (now look at the contact sheet)"))
    for p in problems:
        print("  " + p)
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()
