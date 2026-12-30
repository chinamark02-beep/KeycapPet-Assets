"""Blender -b --factory-startup --python-exit-code 2 -P check.py -- EVO80 Owner.blend Ancore.blend report.json

Reimport the reference GLB independently, then reopen each saved project. All
coordinates are in mm. Compare vertices, not the inflated boxes of tilted keys.
"""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
import numpy as np


HERE = Path(__file__).resolve().parent
VIEWS = ('typing', 'top', 'left', 'front', 'rear')
R = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
PROPS = 'code keyId matrix cherryRow widthU capType capSurface sourceModel provenance'.split()
OWNER = {'matte PBT': 33, 'metallic paint': 54, 'gold plated': 1}


def read(path):
    return json.loads(path.read_text('utf-8-sig'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def difference(actual, expected, label, tolerance=.0001):
    a, b = np.asarray(actual, dtype=float), np.asarray(expected, dtype=float)
    assert a.shape == b.shape, (label, a.shape, b.shape)
    error = float(np.max(np.abs(a-b)))
    assert error <= tolerance, (label, error, tolerance)
    return error


def vertices(obj):
    mesh = obj.data
    assert len(mesh.polygons) and not obj.hide_render, obj.name
    xyz = np.empty(len(mesh.vertices)*3, dtype=np.float32)
    mesh.vertices.foreach_get('co', xyz)
    assert np.isfinite(xyz).all(), obj.name
    return xyz.reshape(-1, 3)


def textures(socket):
    """Find the files that actually feed a shader input, including via Mix nodes."""
    pending = [link.from_node for link in socket.links]
    visited, images = set(), set()
    while pending:
        node = pending.pop()
        if node in visited:
            continue
        visited.add(node)
        if node.type == 'TEX_IMAGE':
            assert node.image and node.image.packed_file, node.name
            images.add(node.image)
        else:
            pending.extend(link.from_node for port in node.inputs for link in port.links)
    return images


def snapshot(scene, mapping, kit=False):
    parents = [o for o in scene.objects if o.name.startswith('Key.')]
    keys = {o['code']: o for o in parents}
    assert len(parents) == len(keys) == len(set(mapping.values())) == 88 and keys.keys() == mapping.keys()
    assert len({p['matrix'] for p in parents}) == 88
    roots = {p.parent for p in parents}
    assert len(roots) == 1 and None not in roots
    # Never include the studio floor, cards or lighting in the measured object.
    meshes = [m for m in roots.pop().children_recursive if m.type == 'MESH']
    coords = {m.name: vertices(m) for m in meshes}
    parts, caps, labels, poses, children_names, finishes = {}, {}, {}, {}, set(), {}
    legends, hashes = {}, {}
    spiral = None
    for code, key in keys.items():
        assert key.type == 'EMPTY' and key.name == 'Key.'+code and key['keyId'] == code, code
        labels[code] = {k: key[k] for k in PROPS}
        poses[code] = np.array(key.matrix_world)
        children = list(key.children)
        assert len(children) == (2 if code == 'Escape' and not kit else 1), code
        finish = finishes[code] = key['finish']
        for obj in children:
            assert obj.type == 'MESH' and not obj.children, obj.name
            children_names.add(obj.name)
            difference(obj.matrix_basis, np.eye(4), obj.name+' local pose', 1e-6)
            difference(obj.matrix_parent_inverse, np.eye(4), obj.name+' parent inverse', 1e-6)
            difference(obj.matrix_world, poses[code], obj.name+' mounted pose')
            material = obj.active_material
            assert material and material.use_nodes, obj.name
            name = material.name
            shader = next(n for n in material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
            metal = shader.inputs['Metallic']
            if kit:
                assert key['kitId'] == obj['id'] == mapping[code], code
                assert obj['cad']['cadRow'] == key['cherryRow'] and abs(obj['w']-key['widthU']) < .002, code
                token = obj['id'] if obj.get('art') else 'blank'
                assert name == f"metallic-lacquer/{obj['color']}/{token}", (code, name)
            else:
                assert f'/ {code} / {finish}' in name, (code, name)
            if not metal.is_linked:
                value = metal.default_value
                assert {'matte PBT': value == 0, 'gold plated': value > .9,
                        'metallic paint': 0 < value < 1}[finish], (code, finish, value)
            if 'spiral' in obj.name.lower():
                assert code == 'Escape' and finish == 'gold plated' and spiral is None, obj.name
                spiral = coords[obj.name]
            else:
                assert code not in caps, code
                # The second UV set can split shared vertices at seams.
                # Compare every face corner in winding order at full precision.
                indices = np.empty(len(obj.data.loops), dtype=np.int32)
                obj.data.loops.foreach_get('vertex_index', indices)
                caps[code] = coords[obj.name][indices]
                if (kit and obj.get('art')) or (not kit and code != 'Escape'):
                    images = textures(shader.inputs['Base Color'])
                    assert obj.data.uv_layers and images, (code, 'legend')
                    for image in images:
                        if image not in hashes:
                            hashes[image] = hashlib.sha256(image.packed_file.data).hexdigest()
                    legends[code] = sorted(hashes[i] for i in images)
    assert caps.keys() == keys.keys()
    assert Counter(finishes.values()) == ({'metallic paint': 88} if kit else OWNER)
    if not kit:
        assert spiral is not None and len(spiral) > 100 and np.ptp(spiral[:, 2]) > .01
        assert spiral[:, 2].max() > caps['Escape'][:, 2].max(), 'Esc relief must stand proud'
    low, high = np.full(3, np.inf), np.full(3, -np.inf)
    for obj in meshes:
        pose = np.array(obj.matrix_world)
        world = coords[obj.name] @ pose[:3, :3].T + pose[:3, 3]
        low, high = np.minimum(low, world.min(0)), np.maximum(high, world.max(0))
        if obj.name not in children_names:
            parts[obj.name] = world
    assert abs(high[0]-low[0]-357) < .2 and 39 < high[2]-low[2] < 44, (low, high)
    return dict(labels=labels, poses=poses, caps=caps, spiral=spiral, finishes=finishes, legends=legends,
                parts=parts, bounds=np.array([low, high]), meshCount=len(meshes))


def compare(actual, reference, kit):
    mismatch = actual['parts'].keys() ^ reference['parts'].keys()
    assert not mismatch, ('chassis parts', len(mismatch), sorted(mismatch)[:6])
    case_error = max(difference(v, reference['parts'][k], k) for k, v in actual['parts'].items())
    difference(actual['bounds'], reference['bounds'], 'assembly bounds')
    if not kit:
        assert actual['finishes'] == reference['finishes']
        assert actual['legends'] == reference['legends'], 'owner legend images'
        difference(actual['spiral'], reference['spiral'], 'Esc relief')
    peak = Counter()
    deltas = {}
    for code, pose in actual['poses'].items():
        expected = reference['labels'][code].copy()
        # Ancore replaces the raised Esc spiral but keeps the same CAD row.
        if kit and code == 'Escape':
            expected['capType'] = 'cylindrical'
        assert actual['labels'][code] == expected, (code, actual['labels'][code], expected)
        base = reference['poses'][code]
        pos = difference(pose[:3, 3], base[:3, 3], code+' position')
        rot = difference(pose[:3, :3], base[:3, :3], code+' rotation and scale', 1e-6)
        v, v0 = actual['caps'][code], reference['caps'][code]
        err = difference(v, v0, code+' vertices')
        size = np.ptp(v, axis=0).astype(float) - np.ptp(v0, axis=0)
        if np.any(size):
            deltas[code] = size.round(9).tolist()
        for key, value in dict(positionMm=pos, basis=rot, vertexMm=err, sizeMm=float(np.abs(size).max())).items():
            peak[key] = max(peak[key], value)
    return dict(maxAbs=dict(peak, chassisVertexMm=case_error), capSizeDeltaXYZmm=deltas)


def cameras(scene, specs, poses):
    cameras = {o.name: o for o in scene.objects if o.type == 'CAMERA'}
    assert set(VIEWS).union({'bottom'}) <= cameras.keys(), sorted(cameras)
    markers = [m for m in scene.timeline_markers if m.camera]
    assert len(markers) == len(cameras) == len({m.frame for m in markers})
    assert {m.camera.name for m in markers} == cameras.keys()
    frame = scene.frame_current
    records = {}
    for marker in sorted(markers, key=lambda m: m.frame):
        obj = marker.camera
        name, data = obj.name, obj.data
        assert scene.frame_start <= marker.frame <= scene.frame_end, name
        scene.frame_set(marker.frame)
        assert scene.camera == obj, (name, scene.camera.name)
        record = records[name] = dict(frame=marker.frame)
        underside = name in ('rear', 'bottom')
        assert scene.objects['Studio | graphite sweep'].hide_render == underside, name
        assert scene.objects['Weight silk'].hide_render != underside, name
        assert scene.render.film_transparent == underside, name
        if underside:
            assert obj.matrix_world.translation.z < 0, name
        if name not in VIEWS:
            continue
        meta = specs[name]
        target = R @ np.array(meta['matrix']).reshape(4, 4).T
        record['matrixError'] = difference(obj.matrix_world, target, name+' transform')
        assert data.sensor_fit == 'HORIZONTAL' and data.sensor_width == 36
        assert not data.shift_x and not data.shift_y
        if meta['ortho']:
            assert data.type == 'ORTHO'
            difference(data.ortho_scale, meta['ortho'], name+' span')
        else:
            assert data.type == 'PERSP'
            lens = 36/(2*math.tan(math.radians(meta['fov']/2))*1680/720)
            difference(data.lens, lens, name+' lens')
        axis = R[:3, :3] @ meta['axis']
        assert poses.keys() == meta['pos'].keys(), name
        for code, matrix in poses.items():
            difference(matrix[:3, 2], axis, code+' switch axis', 1e-6)
    scene.frame_set(frame)
    return records


def main(base, owner, ancore, output):
    mapping = read(HERE/'ancore-light.json')
    specs = read(base/'camera.json')
    source = base/'EVO80.glb'
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source), merge_vertices=False, import_shading='NORMALS')
    bpy.context.view_layer.update()
    baseline = snapshot(bpy.context.scene, mapping)
    report = dict(blender=bpy.app.version_string, modelSha256=sha(source), camerasSha256=sha(base/'camera.json'))
    for label, path in [('owner', owner), ('ancore', ancore)]:
        bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
        scene = bpy.context.scene
        assert scene.render.engine == 'CYCLES'
        assert scene.unit_settings.system == 'METRIC' and abs(scene.unit_settings.scale_length-.001) < 1e-8
        images = [i for i in bpy.data.images if i.source == 'FILE']
        assert images and not bpy.data.libraries
        for image in images:
            assert image.packed_file and image.packed_file.size and min(image.size) > 0, image.name
        model = snapshot(scene, mapping, kit=label == 'ancore')
        info = report[label] = dict(sha256=sha(path), packedImages=len(images), keyCount=len(model['poses']),
            texturedCaps=len(model['legends']),
            meshCount=model['meshCount'], chassisMeshes=len(model['parts']), finishes=dict(Counter(model['finishes'].values())),
            envelopeMm=np.diff(model['bounds'], axis=0)[0].round(7).tolist(),
            reliefVertices=len(model['spiral']) if model['spiral'] is not None else 0,
            cameras=cameras(scene, specs, model['poses']), vsGlb=compare(model, baseline, label == 'ancore'))
        if label == 'owner':
            first = model
        else:
            info['vsOwner'] = compare(model, first, True)
        print('Reopened', label, info['keyCount'], info['finishes'], info['vsGlb']['maxAbs'], flush=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)+'\n', 'utf8')


if __name__ == '__main__':
    main(*(Path(p).resolve() for p in sys.argv[sys.argv.index('--')+1:]))
