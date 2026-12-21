"""Fit TUT Designer base and the four EVO75-specific alternatives; run from workspace root."""
import json
from pathlib import Path
from shutil import copy2
import sys

here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent/'tyrian05/caps'), str(here.parent/'spray-white/caps')]
import capfit
import fit
from audit import read

out=Path('work/evo-dog')
dest=out/'inputs'
sources=Path('outputs/EVO75-Finish-B/models')
overrides=dict(Delete='DeleteR4', PageUp='PgUpR3', PageDown='PgDnR2', ShiftRight='Shift175')
fit.sources={'dog': ('TUT-Designer', overrides)}

def assemble(color):
    fit.base=sources/f'EVO75-{color}-stock.glb'
    fit.out=out/'fit'/color
    fit.out.mkdir(parents=True,exist_ok=True)
    fit.assemble('dog')
    report=capfit.verify('dog')
    scene,buf=read(fit.out/'dog.glb')
    stock,old=read(fit.base)
    for attr in ('images','textures','samplers'):
        assert scene[attr][:4]==stock[attr][:4]
    assert buf[:189]==old[:189] and buf[254:258]==old[254:258]
    assert scene['materials'][:26]==stock['materials'][:26]
    assert len(fit.mounts(scene))==80 and len(set(n['extras']['printId'] for n in fit.mounts(scene)))==80
    assets=json.loads((fit.out/'dog.json').read_text(encoding='utf-8'))['keys']
    assert all(v['key']==v['donorGeometry'] for v in assets.values())
    report.update(stock=fit.base.as_posix(), overrides=overrides, mounts=len(assets), keys=assets)
    destination=dest/f'EVO75-{color}-dog.glb'
    copy2(fit.out/'dog.glb', destination)
    assert fit.sha(destination.read_bytes())==report['file']
    report['filename']=destination.as_posix()
    print(destination,report['tones'])
    return report

if __name__=='__main__':
    dest.mkdir(parents=True,exist_ok=True)
    packed={color:assemble(color) for color in ('light','gold')}
    assert packed['light']['keys']==packed['gold']['keys']
    (out/'fit.json').write_text(json.dumps(packed,indent=2,ensure_ascii=False),encoding='utf-8')
