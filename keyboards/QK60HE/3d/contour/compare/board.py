"""Pair the registered 3D captures with their owner-photo crops."""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
INPUT = None
DEFAULT = ("esc", "rear", "ctrl", "fn")
INK = "#242826"
ACCENT = "#146f64"
SUBTLE = "#56645e"
PAPER = "#f7f6f3"
MARGIN, GAP, COLUMN = 44, 24, 968
WIDTH = MARGIN * 2 + GAP + 2 * COLUMN
RIGHT = MARGIN + COLUMN + GAP


def load_views(ids):
    metadata = json.loads((INPUT / "views.json").read_text(encoding="utf-8-sig"))
    views = {row["id"]: row for row in metadata}
    if len(views) != len(metadata):
        raise ValueError("Duplicate id in views.json")
    if len(set(ids)) != 4:
        raise ValueError("Choose four distinct camera ids")
    for key in ids:
        if Path(key).name != key or key not in views:
            raise ValueError(f"Unknown camera {key!r}. Available: {' '.join(views)}")
        row = views[key]
        pair = []
        for source in ("photo", "C"):
            path = INPUT / source / (key + ".png")
            with Image.open(path) as im:
                if im.getexif().get(274, 1) != 1:
                    raise ValueError(f"Unapplied rotation in {path}")
                pair.append(im.convert("RGBA"))
        if pair[0].size != pair[1].size:
            raise ValueError(f"{key}: mismatched frames {pair[0].size} vs {pair[1].size}")
        w, h = pair[0].size
        yield row, pair, round(COLUMN * h / w)


def sheet(views, title):
    top, line, gap = 204, 75, 20
    height = top + sum(h + line + gap for _, _, h in views) + MARGIN - gap
    paper = Image.new("RGB", (WIDTH, height), PAPER)
    draw = ImageDraw.Draw(paper)
    fonts = {}

    def label(s, x, y, size, color=INK, bold=False, room=None, right=False):
        while True:
            key = (size, bold)
            if key not in fonts:
                fonts[key] = ImageFont.truetype("msyhbd.ttc" if bold else "msyh.ttc", size)
            face = fonts[key]
            l, t, r, b = draw.textbbox((0, 0), s, font=face)
            if not room or r - l <= room:
                break
            if size <= 18:
                raise ValueError(f"Shorten the caption {s!r}")
            size -= 1
        draw.text((x - (r if right else l), y - (t + b) // 2), s, font=face, fill=color)

    label("QK60 HE", MARGIN, 69, 56, bold=True)
    draw.line((MARGIN + 282, 46, MARGIN + 282, 92), fill="#c8ccc6", width=2)
    label(title, MARGIN + 315, 69, 44, bold=True, room=WIDTH - 705)
    label("超淡粉   /   同机位对照", WIDTH - MARGIN, 71, 27, SUBTLE, right=True)

    for left, caption, color in [(MARGIN, "机主实拍", INK), (RIGHT, "三维模型 C", ACCENT)]:
        label(caption, left, 158, 36, color, True)
        draw.rectangle((left, top - 8, left + COLUMN - 1, top - 5), fill=color)

    y = top
    for index, (row, pair, h) in enumerate(views, 1):
        label(f"{index:02d}", MARGIN, y + 38, 28, ACCENT, True)
        label(row["title"], MARGIN + 66, y + 38, 32, bold=True, room=COLUMN - 80)
        label(row.get("focus") or "", RIGHT, y + 38, 26, SUBTLE, room=COLUMN)
        y += line
        for x, image in zip((MARGIN, RIGHT), pair):
            if image.size != (COLUMN, h):
                image = image.resize((COLUMN, h), Image.Resampling.LANCZOS)
            paper.paste(image, (x, y), mask=image)
        y += h + gap
    return paper


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--ids", nargs=4, default=DEFAULT, metavar="VIEW")
    arg.add_argument("--title", default="四角细节")
    arg.add_argument("--output", default=None, help="Output filename, JPG or PNG")
    global INPUT
    arg.add_argument("folder", type=Path)
    opts = arg.parse_args()
    INPUT=opts.folder
    name = opts.output or ("corners.jpg" if tuple(opts.ids) == DEFAULT else "extra.jpg")
    if Path(name).suffix.lower() not in (".jpg", ".jpeg", ".png"):
        arg.error("--output must be a JPG or PNG filename")
    image = sheet(list(load_views(opts.ids)), opts.title)
    out = Path(name)
    if out.suffix.lower() == ".png":
        image.save(out)
    else:
        image.save(out, quality=97, subsampling=0, optimize=True)
    print(out, image.size, *opts.ids)


if __name__ == "__main__":
    main()
