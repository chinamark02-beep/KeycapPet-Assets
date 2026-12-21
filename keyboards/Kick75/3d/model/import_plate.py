"""Align NuPhy's millimetre switch-plate 3MF to the Kick75 switch centres."""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

import numpy as np


def square_centres(vertices, faces):
    # The plate has a flat upper face. Group its boundary edges into connected
    # openings and use the simple 14-mm switch squares for registration.
    upper = vertices[:, 1].max()
    triangles = faces[np.all(np.abs(vertices[faces, 1] - upper) < .001, axis=1)]
    edges = Counter(tuple(sorted(edge)) for a, b, c in triangles for edge in ((a, b), (b, c), (c, a)))
    adjacent = defaultdict(set)
    for (a, b), count in edges.items():
        if count == 1:
            adjacent[a].add(b)
            adjacent[b].add(a)
    centres = []
    seen = set()
    for start in adjacent:
        if start in seen:
            continue
        loop, stack = [], [start]
        while stack:
            vertex = stack.pop()
            if vertex in seen:
                continue
            seen.add(vertex)
            loop.append(vertex)
            stack.extend(adjacent[vertex] - seen)
        points = vertices[loop][:, [0, 2]]
        if np.all(np.abs(np.ptp(points, axis=0) - 14) < .05):
            centres.append((points.min(axis=0) + points.max(axis=0)) / 2)
    return np.array(centres)


def main():
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='NuPhy_Kick75_Switch_Plate.3mf')
    parser.add_argument('--output', type=Path, default=here / 'switch-plate.json')
    args = parser.parse_args()
    with ZipFile(args.source) as archive:
        model = ElementTree.fromstring(archive.read('3D/3dmodel.model'))
    if model.get('unit') != 'millimeter' or len(model.findall('.//{*}mesh')) != 1:
        parser.error('Expected one millimetre switch-plate mesh')
    vertices = np.array([[float(v.attrib[k]) for k in 'xyz'] for v in model.findall('.//{*}vertex')])
    faces = np.array([[int(t.attrib[k]) for k in ('v1', 'v2', 'v3')] for t in model.findall('.//{*}triangle')])
    layout = json.loads((here.parents[1] / '2d/source/layout_source.json').read_text(encoding='utf8'))
    keys = np.array([[(key['x'] + key['w'] / 2 - layout['width'] / 2) * 19.05 / layout['pitch']['x'],
                      (key['y'] + key['h'] / 2 - layout['height'] / 2) * 19.05 / layout['pitch']['y']]
                     for key in layout['keys']])
    centres = square_centres(vertices, faces)
    if len(centres) != 76:
        parser.error('Expected 76 square switch openings')
    matches = np.linalg.norm(centres[:, None] - keys[None, :], axis=2).argmin(axis=1)
    shift = np.mean(keys[matches] - centres, axis=0)
    residual = np.linalg.norm(centres + shift - keys[matches], axis=1)
    if len(np.unique(matches)) != 76 or residual.max() >= 1:
        parser.error('Plate does not register to the current layout')
    # Match the assembly datum while retaining the original, unscaled CAD.
    vertices += np.array([shift[0], -4.25, shift[1]])
    mesh = dict(positions=np.round(vertices, 4).ravel().tolist(), indices=faces.ravel().tolist())
    args.output.write_text(json.dumps(mesh, separators=(',', ':')), encoding='utf8')
    print(f'{len(matches)} switches, RMS {np.sqrt(np.mean(residual**2)):.3f} mm, max {residual.max():.3f} mm')


if __name__ == '__main__':
    main()
