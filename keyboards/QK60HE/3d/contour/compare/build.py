"""Publish a self-contained comparison from a single set of matched-camera PNGs.

python build.py <views-folder> <review.html> <highlights.jpg>
The input folder holds views.json and photo/, B/ and C/ with matching id.png.
"""
import argparse
import base64
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


SOURCES = ("photo", "A", "B")
LABELS = ("机主实拍", "上一版 B", "线稿重建 C")
INK = "#282927"
ACCENT = "#1d7067"
GREY = "#606461"
PAPER = "#f6f5f1"


def prepare(folder):
    rows = json.loads((folder / "views.json").read_text(encoding="utf-8-sig"))
    if not isinstance(rows, list) or not rows:
        raise ValueError("views.json must be a nonempty list")
    seen = set()
    for row in rows:
        key = row["id"]
        if not key or key in seen or Path(key).name != key:
            raise ValueError(f"Invalid or duplicate id: {key!r}")
        seen.add(key)
        row.setdefault("title", key)
        row["focus"] = row.get("focus") or ""
        images = {}
        size = None
        for src in SOURCES:
            raw = (folder / {"A":"B","B":"C"}.get(src,src) / (key + ".png")).read_bytes()
            with Image.open(BytesIO(raw)) as im:
                if im.format != "PNG" or im.getexif().get(274, 1) != 1:
                    raise ValueError(f"{key} {src}: supply an upright PNG")
                if size is None:
                    size = im.size
                elif size != im.size:
                    raise ValueError(f"{key}: mismatched image sizes, check camera framing")
                im.load()
            images[src] = "data:image/png;base64," + base64.b64encode(raw).decode("ascii")
        row.update(width=size[0], height=size[1], pictures=images)
    return rows


def highlights(rows, out, regular, bold):
    selected = [row for row in rows if row.get("featured")] or rows[:4]
    width = 684
    margin, gap = 36, 16
    heights = [min(610, round(width * row["height"] / row["width"])) for row in selected]
    total = 3 * width + 2 * (margin + gap)
    page = Image.new("RGB", (total, 175 + sum(h + 98 for h in heights) + 15), PAPER)
    draw = ImageDraw.Draw(page)
    fonts = {}

    def text(x, y, value, points, color=INK, weight=False, max_width=None):
        while True:
            key = weight, points
            if key not in fonts:
                fonts[key] = ImageFont.truetype(bold if weight else regular, points)
            face = fonts[key]
            if not max_width or draw.textlength(value, font=face) <= max_width:
                break
            if points <= 18:
                raise ValueError(f"Caption too long for highlights: {value!r}")
            points -= 1
        draw.text((x, y), value, font=face, fill=color)

    text(margin, 24, "QK60 HE", 48, weight=True)
    text(margin + 287, 30, "同机位对照", 38, weight=True)
    text(total - 265, 45, "超淡粉   /   结构复核", 24, GREY)
    for i, title in enumerate(LABELS):
        x = margin + i * (width + gap)
        color = ACCENT if i == 2 else INK
        text(x, 104, title, 29, color, True)
        draw.rectangle((x, 158, x + width - 1, 160), fill=color)
    y = 175
    for k, (row, height) in enumerate(zip(selected, heights), 1):
        text(margin, y + 13, f"{k:02d}", 26, ACCENT, True)
        text(margin + 63, y + 8, row["title"], 32, INK, True, width - 65)
        text(margin + width + gap, y + 14, row["focus"], 25, GREY, False, 2 * width + gap)
        for col, src in enumerate(SOURCES):
            payload = row["pictures"][src].split(",", 1)[1]
            box = (margin + col * (width + gap), y + 65)
            with Image.open(BytesIO(base64.b64decode(payload))) as im:
                w = min(width, round(height * im.width / im.height))
                resized = im.convert("RGBA").resize((w, height), Image.Resampling.LANCZOS)
                page.paste(resized, (box[0] + (width - w) // 2, box[1]), resized)
        y += height + 98
    page.save(out, quality=96, subsampling=0, optimize=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("html", type=Path)
    parser.add_argument("jpg", type=Path)
    parser.add_argument("--font", default="msyh.ttc")
    parser.add_argument("--bold", default="msyhbd.ttc")
    args = parser.parse_args()
    rows = prepare(args.source)
    template = Path(__file__).with_name("viewer.html").read_text(encoding="utf-8")
    payload = json.dumps(rows, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    for target in (args.html, args.jpg):
        target.parent.mkdir(parents=True, exist_ok=True)
    highlights(rows, args.jpg, args.font, args.bold)
    args.html.write_text(template.replace("@@MATCHED_VIEWS@@", payload), encoding="utf-8")
    print(f"{len(rows)} views, {len(rows)*3} PNGs. {args.html.stat().st_size/1e6:.2f} MB HTML.")


if __name__ == "__main__":
    main()
