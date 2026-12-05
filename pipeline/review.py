"""Numbered contact sheet + preview GIF, so a human can point at frames.

Usage:  python pipeline/review.py <char> <action> [--all] [--from N] [--to N] [--step N] [--crop]
Default shows the current selection (selection.json); --all shows every raw frame.
--from / --to / --step pick a range of raw frames (implies --all), so a long clip (a 15 s clip at
12 fps has 181 frames) can be looked at in parts. --crop cuts every thumbnail to the box around the
figure in all the shown frames, so the figure is bigger on the sheet.
Writes <action>/review/sheet.png (labels = raw frame numbers) and preview.gif (plays at the
selection's fps, loops if "loop" is true). A range writes sheet_<from>-<to>.png and keeps sheet.png.
"""
import argparse

from PIL import Image, ImageChops, ImageDraw, ImageFont

from paths import action_dir, frame_number, load_selection, raw_frames, selected_frames

THUMB_W = 220
COLUMNS = 8
GIF_W = 360
LABEL_SIZE = 22
CROP_PAD = 0.06
CROP_TOLERANCE = 90


def figure_box(paths: list) -> tuple:
    """Union box of everything that differs from the background colour (sampled at a corner)."""
    box = None
    for path in paths:
        img = Image.open(path).convert("RGB")
        diff = ImageChops.difference(img, Image.new("RGB", img.size, img.getpixel((2, 2))))
        b = diff.convert("L", (1 / 3, 1 / 3, 1 / 3, 0)).point(lambda v: 255 if v * 3 > CROP_TOLERANCE else 0).getbbox()
        if b:
            box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    if box is None:
        return None
    w, h = Image.open(paths[0]).size
    px, py = round(w * CROP_PAD), round(h * CROP_PAD)
    return (max(0, box[0] - px), max(0, box[1] - py), min(w, box[2] + px), min(h, box[3] + py))


def contact_sheet(paths: list, out, crop=None) -> None:
    first = Image.open(paths[0])
    if crop:
        first = first.crop(crop)
    thumb_h = round(first.height * THUMB_W / first.width)
    rows = (len(paths) + COLUMNS - 1) // COLUMNS
    sheet = Image.new("RGB", (COLUMNS * THUMB_W, rows * thumb_h), "black")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=LABEL_SIZE)
    for i, path in enumerate(paths):
        x, y = (i % COLUMNS) * THUMB_W, (i // COLUMNS) * thumb_h
        img = Image.open(path).convert("RGB")
        if crop:
            img = img.crop(crop)
        sheet.paste(img.resize((THUMB_W, thumb_h)), (x, y))
        draw.rectangle((x, y, x + 52, y + LABEL_SIZE + 6), fill="black")
        draw.text((x + 4, y + 2), str(frame_number(path)), fill="white", font=font)
    sheet.save(out)


def preview_gif(paths: list, fps: int, loop: bool, out) -> None:
    images = []
    for path in paths:
        img = Image.open(path).convert("RGB")
        images.append(img.resize((GIF_W, round(img.height * GIF_W / img.width))))
    extra = {"loop": 0} if loop else {}
    images[0].save(out, save_all=True, append_images=images[1:],
                   duration=round(1000 / fps), **extra)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("character")
    parser.add_argument("action")
    parser.add_argument("--all", action="store_true", help="every raw frame, not the selection")
    parser.add_argument("--from", dest="first", type=int, help="first raw frame (implies --all)")
    parser.add_argument("--to", dest="last", type=int, help="last raw frame (implies --all)")
    parser.add_argument("--step", type=int, default=1, help="show every Nth frame of the range")
    parser.add_argument("--crop", action="store_true", help="crop to the figure so it is bigger")
    args = parser.parse_args()

    folder = action_dir(args.character, args.action)
    ranged = args.first is not None or args.last is not None
    if args.all or ranged or args.step > 1:
        raw = raw_frames(folder)
        lo, hi = args.first or 1, args.last or len(raw)
        paths = [p for p in raw if lo <= frame_number(p) <= hi][::max(1, args.step)]
    else:
        paths = selected_frames(folder)
    if not paths:
        raise SystemExit("No frames: run video_to_frames.py first (or check --from and --to).")
    sel = load_selection(folder)
    review = folder / "review"
    review.mkdir(exist_ok=True)
    sheet = review / (f"sheet_{frame_number(paths[0])}-{frame_number(paths[-1])}.png" if ranged else "sheet.png")
    contact_sheet(paths, sheet, figure_box(paths) if args.crop else None)
    preview_gif(paths, sel["fps"], sel["loop"], review / "preview.gif")
    print(f"{len(paths)} frames -> {sheet} and preview.gif")


if __name__ == "__main__":
    main()
