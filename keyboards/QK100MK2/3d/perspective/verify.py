"""Verify real projection, appearance and packaged native reconstruction against WebGL."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import numpy as np
from PIL import Image

def read(path):
    return json.loads(path.read_text('utf-8-sig'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def rgba(path):
    with Image.open(path) as im:
        return np.array(im.convert('RGBA'))

def verify(work, release, combination=None, staged_views=False):
    library = Path(__file__).resolve().parents[2]
    keys = {k['code']: k for k in read(library/'3d/studio/layout.json')['keys']}
    dest = work/'native'
    dest.mkdir(exist_ok=True)
    camera = read(library.parents[2]/'src/three/left-view.json')
    az, el, roll = np.deg2rad([camera[t] for t in ('azimuth','elevation','roll')])
    expected = {
        'top': [0,0,1], 'typing': [0,-1,np.tan(np.deg2rad(56))],
        'front': [.42,-1.28,.75], 'left': [np.sin(az),-np.cos(az),np.tan(el)], 'rear': [.55,1.08,-.43]}
    baseline, report = {}, {}
    for item in read(library/'assemblies.json')['assemblies']:
        ident, combo = item['id'], item['combination']
        if combination and combo!=combination:
            continue
        src = work/'capture'/combo
        pbt = combo in ('silver-skyline','silver-supernova','silver-hose')
        pack = release/'assets/keyboards'/ident
        assert read(pack/'keyboard.json')['name'] == item['name']
        assert len(read(pack/'layout.json')['keys']) == len(keys) == 100
        for source in (work/'builds'/combo).rglob('*'):
            if source.is_file() and source.name != 'keyboard.json':
                assert sha(source) == sha(pack/source.relative_to(work/'builds'/combo)), source
        for pose, direction in expected.items():
            if staged_views and not (work/'builds'/combo/'baked'/pose/'view.json').is_file():
                continue
            path = pack/'baked'/pose
            meta = read(src/pose/'camera.json')
            assert meta['sha256'] == sha(work/('Hose.html' if combo=='silver-hose' else 'QK100.html' if pbt else 'Studio.html'))
            view = read(path/'view.json')
            label = combo+'-'+pose
            assert len(meta['lamps']) == 5 and all(l[0] > 0 for l in meta['lamps'][:3])
            m = np.array(meta['matrix'])
            ortho = pose == 'top'
            assert meta['projection'] == ('OrthographicCamera' if ortho else 'PerspectiveCamera')
            assert m.shape == (3,4) and np.allclose(m[2,:3],0) == ortho
            assert np.allclose(meta['dir' if ortho else 'desk'], direction / np.linalg.norm(direction))
            if pose == 'left':
                assert view['leftView'] == meta['leftView'] == camera
                # Reconstruct camera right from the actual projection, in the tilted deck frame.
                up = np.array([0, np.sin(np.deg2rad(7)), np.cos(np.deg2rad(7))])
                d = np.array(meta['dir'])
                horizontal = np.cross(up, d)
                horizontal /= np.linalg.norm(horizontal)
                right = m[0,:3] - view['width']*.5*m[2,:3]
                assert np.allclose(right/np.linalg.norm(right),
                    horizontal*np.cos(roll)+np.cross(d,horizontal)*np.sin(roll)), label
            assert np.isclose(meta['range'], 2.1*np.linalg.norm(2*np.array([207.525,65.405,20.6])),rtol=.01)
            assert (pose == 'rear') == ('panel' not in view)
            if 'panel' in view:
                assert len(view['panel']['codes']) == 53
            assert set(keys) == {k['code'] for k in view['keys']}
            visible = sum(bool(k['frames']) for k in view['keys'])
            assert visible == (16 if pose=='rear' else 100)
            assert all(len(k['frames']) in (0,7) for k in view['keys'])
            geom = [sha(src/pose/'ids.png'),sha(path/'view.json'),meta['matrix']]
            assert baseline.setdefault((pose,pbt),geom) == geom
            def test(state='-', suffix=''):
                png = dest/(label+suffix+'.png')
                subprocess.run([str(release/'KeycapPet.exe'),'--self-test-view',str(pack),pose,
                                str(png),'1680','color','100',state,'off','0'],check=True,timeout=90)
                return rgba(png)
            out = test()
            ref = rgba(src/pose/'rest.png')
            assert out.shape == ref.shape == (720,1680,4)
            mask = (out[:,:,3] > 250) & (ref[:,:,3] > 250)
            mae = float(np.abs(out[mask,:3].astype(float)-ref[mask,:3]).mean())
            assert mae < 2.0, (label,mae)
            assert not np.any(out[[0,-1],:,3]) and not np.any(out[:,[0,-1],3])
            held = test('Escape=6' if pose=='rear' else 'ShiftLeft=6,KeyA=6,Space=3','-down')
            delta = int(np.count_nonzero(np.any(held != out, axis=2)))
            assert delta>0, label
            data = dict(visible=visible,projection=meta['projection'],mae=round(mae,4),changedPixels=delta)
            if pose=='typing' and combo.startswith('stock-'):
                field = {}
                for code in ['KeyA','KeyF','KeyH','KeyL','Quote','Numpad4','Numpad6']:
                    k = keys[code]
                    q = m @ [k['x']+2,-k['y'],6,1]
                    x,y = np.rint(q[:2]/q[2]).astype(int)
                    rgb = np.median(out[y-4:y+5,x-6:x+6,:3],axis=(0,1))
                    field[code] = round(float(rgb @ [.2126,.7152,.0722]),1)
                assert field['KeyH'] > max(field['KeyA'],field['Numpad6'])+10, field
                data['blankCrownLuma'] = field
            report[label] = data
            print(label,visible,round(mae,3),delta,data.get('blankCrownLuma',''),flush=True)
    assert report, 'No matching assembly'
    (work/'verification.json').write_text(json.dumps(report,indent=2), encoding='utf-8')

if __name__=='__main__':
    import argparse
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('work',type=Path)
    cli.add_argument('release',type=Path)
    cli.add_argument('--combination',help='Limit verification to a single staged assembly')
    cli.add_argument('--staged-views',action='store_true',help='Check just the rebuilt views in work/builds')
    args=cli.parse_args()
    verify(args.work.resolve(), args.release.resolve(), args.combination, args.staged_views)
