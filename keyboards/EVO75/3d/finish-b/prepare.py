"""Prepare EVO75 scene inputs from originals. Writes staging data only."""
import json, shutil, subprocess,sys
from pathlib import Path
fp=Path(__file__).resolve().parent
stage=Path('work/evo-finish-b/inputs')
stage.mkdir(parents=True,exist_ok=True)
outputs=Path('outputs')
for color in ('ice','sage','light','gold','basalt','tyrian'):
    item='EVO75-'+color
    stock=outputs/'Anodized/models'/(item+'.glb') if color!='tyrian' else outputs/'EVO75-Tyrian05/models/EVO75-Tyrian.glb'
    shutil.copyfile(stock,stage/(item+'-stock.glb'))
    shutil.copyfile(outputs/'EVO75-Hose/calibrated'/(item+'.glb'),stage/(item+'.glb'))
subprocess.run([sys.executable,'-B',str(fp/'mix.py')],check=True)
labels=[k for k, in json.loads((fp/'catalog.json').read_text('utf8'))]
assert all((stage/(k+'.glb')).exists() for k in labels)
print(','.join(k[6:] for k in labels))
