"""Rebuild three EVO75 keycap previews without reapplying the previous purple finish.
Run from the workspace root. The common fit/reader requires Python 3.10+ with NumPy.
"""
import json
import sys
from pathlib import Path
from itertools import combinations
from collections import Counter
import numpy as np

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder.parents[1] / 'spray-white' / 'caps'))
import fit
from audit import get, material, read

fit.base = Path('outputs/EVO75-Tyrian05/models/EVO75-Tyrian.glb')
fit.out = Path('work/tyrian05/caps')


def select_taro():
    """The stock Alpha-A plus Mod variant. Use the deeper purple Alpha-A arrows."""
    kit = json.loads((fit.caps / 'TUT-Taro' / 'kit.json').read_text('utf8'))
    ids = {k['id'] for k in kit['keys']}
    pick = {}
    for key in fit.mounts(fit.unpack(fit.base)[0]):
        code = key['name']
        pick[code] = ('alpha-a-' if 'alpha-a-' + code in ids else 'mod-') + code
    pick.update(Delete='mod-DeleteR4', PageUp='mod-PageUpR3',
                PageDown='mod-PageDownR2', ShiftRight='mod-Shift175')
    assert set(pick.values()) <= ids and len(set(pick.values())) == 80
    return pick


def configure():
    # Reuse the regular version of the older EVO75 Polatute assembly. The camera
    # icons are the native-row alternatives to the full-size navigation column.
    fit.sources = {
        'taro': ('TUT-Taro', select_taro()),
        'polatute': ('TUT-Polatute', dict(Delete='Sun', PageUp='Exposure',
                                            PageDown='Focus', ShiftRight='Shift175')),
        'hose': ('Monster-Rubber-Hose', dict(Escape='NovelFist', ShiftRight='Shift175')),
    }


def verify(slug):
    directory, mapping = fit.sources[slug]
    kit = next((fit.caps / directory / '3d/model').glob('*.glb'))
    out = fit.out / (slug + '.glb')
    d, buf = read(out)
    a, old = read(fit.base)
    src, parts = read(kit)
    donor = {n['name']: n for n in src['nodes'] if 'mesh' in n}
    row_fit = {'Delete': 'F1', 'PageUp': 'KeyQ', 'PageDown': 'KeyA'} if slug == 'hose' else {}
    report = json.loads(out.with_suffix('.json').read_text('utf8'))
    for f, tag in [(fit.base, 'base'), (out, 'file'), (kit, 'source')]:
        assert report[tag] == fit.sha(f.read_bytes())
    # Shell and all switch geometry, UVs, texture images and materials retained.
    assert d['scenes'] == a['scenes'] and d['meshes'] == a['meshes']
    assert buf[:189] == old[:189] and buf[254:258] == old[254:258]
    assert d['materials'][:26] == a['materials'][:26]
    assert d['images'][:4] == a['images'][:4] and d['textures'][:4] == a['textures'][:4]
    assert d['accessors'][:189] == a['accessors'][:189]
    nodes = {n['name']: n for n in d['nodes']}
    boxes, tones = {}, Counter()

    error = 0.
    prefix = 'pbt-dye-sub/' if slug == 'hose' else 'satin-polymer/'
    for n, prev in zip(d['nodes'], a['nodes'], strict=True):
        if prev.get('extras', {}).get('role') != 'key':
            assert n == prev
            continue
        code = prev['name']
        assert code == n['extras']['code'] == n['name']
        assert n['mesh'] == prev['mesh']
        for p in ('x', 'y', 'u', 'v', 'row', 'role', 'profile'):
            assert n['extras'][p] == prev['extras'][p]
        assert n['matrix'] == prev['matrix'] == nodes[code + ' / slider']['matrix'] == nodes[code + ' / fixed']['matrix']
        print_id = mapping.get(code, code)
        paint = donor[print_id]
        assert n['extras']['printId'] == print_id and n['extras']['kit'] == directory
        for p, q in [('legend', 'label'), ('finish', 'color'), ('u', 'w'), ('v', 'h')]:
            assert n['extras'][p] == paint['extras'][q]
        cap = donor[row_fit.get(code, print_id)]
        assert n['extras']['profile'] == cap['extras']['geometry']
        surface = material(d, buf, n)
        assert surface == material(src, parts, paint) and surface['name'].startswith(prefix)
        tones[n['extras']['finish']] += 1
        for attr in ('indices', 'TEXCOORD_0', 'TEXCOORD_1'):
            assert np.array_equal(get(d, buf, n, attr), get(src, parts, cap, attr))
        normals = get(src, parts, cap, 'NORMAL')[:, [0, 2, 1]].copy()
        normals[:, 1] *= -1
        assert np.array_equal(normals, get(d, buf, n, 'NORMAL'))
        v = get(d, buf, n, 'POSITION')
        reference = get(a, old, prev, 'POSITION')[get(a, old, prev, 'indices')]
        triangles = v[get(d, buf, n, 'indices')]
        assert np.isfinite(triangles).all()
        error = max(error, float(np.abs(triangles - reference).max()))
        xy = v[:, :2] + np.asarray(n['matrix'][12:14])
        boxes[code] = xy.min(axis=0), xy.max(axis=0)
    assert len(boxes) == len(fit.mounts(d)) == 80 and error < 1e-5
    assert len({n['extras']['printId'] for n in fit.mounts(d)}) == 80
    gap, key1, key2 = min((float(np.maximum(x[0] - y[1], y[0] - x[1]).max()), i, j)
                          for ((i, x), (j, y)) in combinations(boxes.items(), 2))
    assert gap > 0
    print(slug, prefix, len(boxes), gap, error)
    return dict(file=report['file'], base=report['base'], source=report['source'], tones=tones,
                checkedPairs=3160, clearanceLowerBoundXYmm=gap, closest=[key1, key2],
                maxTriangleCoordinateErrorVsStockMm=error, materialMatches=80, fixedSwitchAndSliderMatches=80,
                unmodifiedNonKeyMaterials=len(d['materials'][:26]), adaptedProfiles=row_fit)


if __name__ == '__main__':
    fit.out.mkdir(exist_ok=True, parents=True)
    configure()
    if '--verify-only' not in sys.argv:
        for slug in fit.sources:
            fit.assemble(slug)
    checks = {name: verify(name) for name in fit.sources}
    (fit.out / 'verified.json').write_text(json.dumps(checks, indent=2), 'utf8')
