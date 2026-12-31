"""Export the selected Summer prints and pack their shared diffuse atlas."""
import json
import sys
from pathlib import Path
from xml.etree import ElementTree

here = Path(__file__).resolve().parent
model = here.parents[3] / "keyboards/NUT65-CU/2d/source"
cap_art = here.parents[1] / "2d"
sys.path.insert(0, str(model))
from build_vectors import COLORS, color_of

def read(name):
    return json.loads(((model if name == "design.json" else cap_art) / name).read_text(encoding="utf-8-sig"))

keys = read("design.json")["keys"]
motifs, legends = read("motifs.json"), read("legends.json")
art_dir = cap_art / "art"
art_dir.mkdir(exist_ok=True)
if {key["cap"] for key in keys} != set(legends) or not motifs.keys() <= legends.keys():
    raise ValueError("The installed key selection and artwork do not agree")
novelties = {"Insert", "PageUp", "PageDown", "ShiftRight"}
selection = {
    "id": "nut65-cu-owner-set",
    "name": "U’re 夏日 · NUT65 CU",
    "keyCount": len(keys),
    "model": "3d/model/nut65-cu-owner-set.glb",
    "surface": "../stock_finish.js",
    "references": "originals/SOURCES.md",
    "palette": COLORS,
    "spaceSplit": {"left": "porcelain", "right": "mist", "position": 0.462},
    "keys": [],
}
width, padding = 2048, 7
x = y = 0
tiles, prints = [], []
for key in keys:
    cap = key["cap"]
    units = key["u"]
    tile_width, tile_height = round(100 * units), 100
    if x + tile_width + 2 * padding > width:
        y += tile_height + 2 * padding
        x = 0
    palette = color_of(cap, key["row"])
    color = COLORS["porcelain" if palette == "split" else palette]
    w = tile_width + 2 * padding
    h = tile_height + 2 * padding
    art = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>'
    if palette == "split":
        cut = x + padding + selection["spaceSplit"]["position"] * tile_width
        art += f'<rect x="{cut:.3f}" y="{y}" width="{x+w-cut:.3f}" height="{h}" fill="{COLORS["mist"]}"/>'
    layers = motifs.get(cap, "") + legends.get(cap, "")
    if not layers:
        raise ValueError("Missing print for " + cap)
    print_svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{tile_width}" height="{tile_height}" '
        f'viewBox="0 0 {tile_width} {tile_height}">{layers}</svg>\n'
    )
    ElementTree.fromstring(print_svg)
    (art_dir / f"{cap}.svg").write_text(print_svg, encoding="utf8")
    row = min(key["row"] + 1, 4)
    selection["keys"].append({
        "id": cap, "code": key["code"], "matrix": key["matrix"],
        "section": "NOVELTIES-2" if cap in novelties else "BASE-1",
        "row": f"R{5 - row}", "cherry": f"R{row}", "w": units, "h": 1,
        "shape": "convex" if cap == "Space" else "homing" if cap in {"KeyF", "KeyJ"} else "standard",
        "color": palette, "art": f"2d/art/{cap}.svg",
    })
    art += f'<g transform="translate({x+padding} {y+padding})">{layers}</g>'
    tile = [x+padding, y+padding, tile_width, tile_height]
    tiles.append({**{k:key[k] for k in ("code","u","x","w","row")}, "tile":tile})
    prints.append(art)
    x += w
height = y + 100 + 2 * padding
svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">' + ''.join(prints) + '</svg>'
out = {"keys":tiles, "svg":svg, "width":width,"height":height}
(here/"art-data.js").write_text("export default "+json.dumps(out,ensure_ascii=False,separators=(",",":"))+";\n",encoding="utf8")
(cap_art.parent / "assembly-source.json").write_text(
    json.dumps(selection, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
)
