"""Write the seven-step desktop layouts in the same order as the 03 browser model."""
import json
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
PITCH = 19.05
PPMM = 4
WIDTH, HEIGHT = 415.05, 130.81


def convert(key):
    # The CAD source gives centre coordinates in millimetres. Desktop hit
    # rectangles include both rows for the keypad + and Enter keys.
    x, y = key['x'], key['y']
    w, h = [PITCH * key[dim] - .95 for dim in ('u', 'v')]
    return dict(code=key['code'], row=key['row'], u=key['u'], v=key['v'],
                centerXmm=round(x - WIDTH / 2, 4), centerZmm=round(y - HEIGHT / 2, 4),
                x=round((x - w / 2) * PPMM), y=round((y - h / 2) * PPMM),
                w=round(w * PPMM), h=round(h * PPMM))


def main(staging=None):
    source = json.loads((HERE / 'studio/layout.json').read_text('utf8'))['keys']
    keys = [convert(k) for k in source]
    width, height = round(WIDTH * PPMM), round(HEIGHT * PPMM)
    assert len({k['code'] for k in keys}) == len(keys) == 100
    for k in keys:
        assert 0 <= k['x'] <= width - k['w'] and 0 <= k['y'] <= height - k['h'], k
    layout = dict(width=width, height=height, frames=7, pitchMm=PITCH, keys=keys)
    catalog = json.loads((HERE.parent / 'assemblies.json').read_text('utf8'))
    for item in catalog['assemblies']:
        target = HERE / 'builds' / item['combination'] / 'layout.json'
        assert target == HERE.parent / item['layout'] and item['keyCount'] == len(keys)
        if staging is not None:
            target = staging / target.relative_to(HERE)
        target.parent.mkdir(exist_ok=True, parents=True)
        target.write_text(json.dumps(layout, ensure_ascii=False, indent=2) + '\n', encoding='utf8')


if __name__ == '__main__':
    main(Path(sys.argv[1]) if len(sys.argv)>1 else None)
