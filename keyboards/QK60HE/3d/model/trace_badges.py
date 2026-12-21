"""Trace the recessed top badge and its metal islands from the owner's close-up."""
import json
from math import hypot
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


MODEL = Path(__file__).resolve().parent
OWNER = MODEL.parents[1] / 'originals/owner'


def simplify(points, tolerance):
    """Drop points within tolerance of the chord; retain the serif cutouts."""
    start, end = np.array(points[0]), np.array(points[-1])
    chord = end - start
    length = hypot(*chord)
    if length:
        distances = abs((np.array(points)-start) @ np.array([-chord[1], chord[0]])) / length
    else:
        distances = np.linalg.norm(np.array(points)-start, axis=1)
    split = int(distances.argmax())
    if distances[split] <= tolerance:
        return [points[0], points[-1]]
    return simplify(points[:split+1], tolerance)[:-1] + simplify(points[split:], tolerance)


def stencil_loops(image):
    image.thumbnail((530,150), Image.Resampling.LANCZOS)
    pixels = np.pad(np.asarray(image) > 137, 1)
    # Follow the exposed edges of each connected piece of the stencil.
    edges = {}
    for y,x in zip(*np.nonzero(pixels)):
        for dy,dx,a,b in [(-1,0,(x,y),(x+1,y)),(0,1,(x+1,y),(x+1,y+1)),
                          (1,0,(x+1,y+1),(x,y+1)),(0,-1,(x,y+1),(x,y))]:
            if not pixels[y+dy,x+dx]:
                edges.setdefault(a, []).append(b)
    cuts, counters = [], []
    while edges:
        start = next(iter(edges))
        loop = [start]
        while loop[-1] in edges:
            prev = loop[-1]
            loop.append(edges[prev].pop())
            if not edges[prev]:
                del edges[prev]
            if loop[-1] == start:
                break
        area = sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(loop,loop[1:]))/2
        if abs(area) < 35:
            continue
        outlines = simplify(loop, .92)[:-1]
        ring=[[round((x-1)/image.width,5),round((y-1)/image.height,5)] for x,y in outlines]
        (cuts if area>0 else counters).append(ring)
    return cuts,counters


def letter_mask(image, coords, nominal_width, dark, light, rotation=0):
    scale = image.width / nominal_width
    cropped = image.crop(tuple(round(a * scale) for a in coords)).convert('L')
    if rotation:
        cropped = cropped.rotate(rotation, Image.Resampling.BICUBIC, fillcolor=255)
    # Remove dust and keep the bevel on the edges of recessed lettering.
    values = np.asarray(cropped.filter(ImageFilter.MedianFilter(3))).astype(float)
    alpha = Image.fromarray(np.uint8(np.clip((light-values)/(light-dark), 0, 1)*255))
    bounds = alpha.point(lambda n: 255 if n > 72 else 0).getbbox()
    return alpha.crop(bounds)


if __name__ == '__main__':
    close = Image.open(OWNER/'esc-detail.jpg')
    corners = [(78.5,273),(107,279),(130,161),(101.5,155)]
    uv = tuple(v*close.width/1000 for p in corners for v in p)
    badge = close.transform((455,114), Image.Transform.QUAD, uv, Image.Resampling.BICUBIC)
    badge = badge.filter(ImageFilter.MedianFilter(5))
    cuts, islands = stencil_loops(letter_mask(badge,(0, 0, 455, 114),455,125,183))
    masks = {'badge':{'outlines': cuts, 'counters': islands}}
    (MODEL/'engravings.json').write_text(json.dumps(masks, separators=(',', ':'))+'\n',
                                         encoding='utf8')
