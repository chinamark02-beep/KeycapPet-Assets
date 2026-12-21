"""Pack the existing vector prints into a diffuse-only texture in cap coordinates."""
import json
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
model = here.parents[3] / "keyboards/NUT65-CU/2d/source"
cap_art = here.parents[1] / "2d"
sys.path.insert(0, str(model))
from build_vectors import COLORS, color_of

def read(name):
    return json.loads(((model if name == "design.json" else cap_art) / name).read_text(encoding="utf-8-sig"))

keys = read("design.json")["keys"]
motifs, legends = read("motifs.json"), read("legends.json")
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
        cut = x + padding + .462 * tile_width
        art += f'<rect x="{cut:.3f}" y="{y}" width="{x+w-cut:.3f}" height="{h}" fill="{COLORS["mist"]}"/>'
    layers = motifs.get(cap, "") + legends.get(cap, "")
    art += f'<g transform="translate({x+padding} {y+padding})">{layers}</g>'
    tile = [x+padding, y+padding, tile_width, tile_height]
    tiles.append({**{k:key[k] for k in ("code","u","x","w","row")}, "tile":tile})
    prints.append(art)
    x += w
height = y + 100 + 2 * padding
svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">' + ''.join(prints) + '</svg>'
out = {"keys":tiles, "svg":svg, "width":width,"height":height}
(here/"art-data.js").write_text("export default "+json.dumps(out,ensure_ascii=False,separators=(",",":"))+";\n",encoding="utf8")
