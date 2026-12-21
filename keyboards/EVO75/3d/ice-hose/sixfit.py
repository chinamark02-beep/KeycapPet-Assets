"""Assemble the six first-generation EVO75 finishes with identical Rubber Hose caps."""
import json
import shutil
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / 'spray-white/caps'))
import fit
import audit
sys.path.insert(0, str(here.parent / 'tyrian05/caps'))
import capfit
fit.sources = {'hose': ('Monster-Rubber-Hose', dict(
    F1='NovelCheer', F2='NovelLashes', F3='NovelHorns', F4='NovelFist', ShiftRight='Shift175'))}


out = Path('outputs/EVO75-Hose')
work = Path('work/ice-hose/sixfit')
variants = ('ice', 'light', 'gold', 'sage', 'basalt', 'tyrian')
controls = {
    'ice': Path('outputs/EVO75-Ice-Hose/models/EVO75-Hose.glb'),
    'tyrian': Path('outputs/EVO75-Tyrian05/TryOn/models/EVO75-Hose.glb'),
}

def assemble_basalt():
    # Basalt has an extra signal material. Keep all original mesh assignments
    # and move the verified 80-key data to the stock cap slots (starting at 27).
    body, chunks = audit.read(fit.base)
    donor, parts = audit.read(work/'ice/hose.glb')
    assert body['materials'][11]['name'] == 'signal'
    assert body['materials'][26]['name'] == 'EVO75 plate'
    assert len(body['materials']) == 107 and len(donor['materials']) == 106
    assert len(body['accessors']) == len(donor['accessors']) == 254
    for dest, key in zip(fit.mounts(body),fit.mounts(donor),strict=True):
        assert dest['name']==key['name'] and dest['matrix']==key['matrix']
        dp, kp = fit.primitive(body,dest), fit.primitive(donor,key)
        assert dp == dict(kp,material=kp['material']+1)
        assert dest['extras']['profile'] == key['extras']['profile']
        dest['extras'].update({k:key['extras'][k] for k in ('printId','kit','legend','finish')})
    body['materials'][27:] = donor['materials'][26:]
    body['accessors'][189:] = donor['accessors'][189:]
    body['bufferViews'][189:254] = donor['bufferViews'][189:254]
    chunks[189:254] = parts[189:254]
    assert body['samplers'][:4]==donor['samplers'][:4]
    for k in ('textures','images','samplers'):
        body[k][4:] = donor[k][4:]
    body['bufferViews'][258:] = donor['bufferViews'][258:]
    chunks[258:] = parts[258:]
    for e in donor.get('extensionsUsed',[]):
        if e not in body['extensionsUsed']:
            body['extensionsUsed'].append(e)
    target = fit.out/'hose.glb'
    fit.write(target,body,chunks)
    report = json.loads((work/'ice/hose.json').read_text('utf8'))
    report.update(base=fit.sha(fit.base.read_bytes()),file=fit.sha(target.read_bytes()))
    (fit.out/'hose.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')


def assemble(color):
    src = Path('outputs/Anodized/models') / f'EVO75-{color}.glb'
    if color == 'tyrian':
        src = Path('outputs/EVO75-Tyrian05/models/EVO75-Tyrian.glb')
    fit.base = audit.base = src
    fit.out = audit.out = work / color
    fit.out.mkdir(exist_ok=True, parents=True)
    if color == 'basalt':
        assemble_basalt()
    else:
        fit.assemble('hose')
    check = capfit.verify('hose')
    count = 27 if color == 'basalt' else 26
    a,av = audit.read(src)
    b,bv = audit.read(fit.out/'hose.glb')
    assert a['materials'][:count] == b['materials'][:count]
    assert a['samplers'][:4] == b['samplers'][:4]
    check.update(model=src.as_posix(), body=fit.sha(src.read_bytes()), unmodifiedNonKeyMaterials=count)
    glb = fit.out / 'hose.glb'
    if color in controls and controls[color].exists():
        reference, ref_buf = audit.read(controls[color])
        diff = [key['name'] for key,prev in zip(fit.mounts(b),fit.mounts(reference),strict=True)
                if audit.material(b,bv,key) != audit.material(reference,ref_buf,prev)]
        assert diff == ['Escape','F1','F2','F3','F4'], diff
        check['changedVersusFistEsc'] = diff
    order = ['Escape','F1','F2','F3','F4']
    group = {node['name']:node['extras'] for node in fit.mounts(b) if node['name'] in order}
    assert list(group)==order
    assert [n['finish'] for n in group.values()]==['pearl','mint','berry','lilac','sky']
    assert [n['legend'] for n in group.values()]==['Esc','cheer','lashes','horns','fist']
    assert all(n['profile']=='R4-1x1-standard' for n in group.values())
    check.update(mounts=len(fit.mounts(b)),compatibility=fit.sources['hose'][1],
                 triangles=sum(len(audit.get(b,bv,n,'indices'))//3 for n in fit.mounts(b)),
                 row=[n['printId'] for n in group.values()])
    dest = out / 'models' / f'EVO75-{color}.glb'
    tmp = dest.with_suffix('.pending')
    shutil.copy2(glb, tmp)
    tmp.replace(dest)
    assert fit.sha(dest.read_bytes()) == check['file']
    sheet = json.loads((fit.out / 'hose.json').read_text('utf8'))
    check.update(source=sheet['source'])
    (out / 'check/fit' / (color+'.json')).write_text(json.dumps(sheet,indent=2,ensure_ascii=False), 'utf8')
    print(color, 'verified', dest, flush=True)
    return check, sheet['keys']

if __name__ == '__main__':
    for d in [out / 'models', out / 'check/fit']:
        d.mkdir(parents=True, exist_ok=True)
    results = {}
    for color in variants:
        results[color], keys = assemble(color)
        if color == variants[0]:
            common = keys
        assert keys == common
    assert len({result['source'] for result in results.values()}) == 1
    (out / 'check/fit/verified.json').write_text(json.dumps(results,indent=2), 'utf8')
