"""Blender CLI. Reset each scene and retain the device kernel cache for all finishes."""
from pathlib import Path
import sys,runpy
f=Path(__file__).resolve().with_name('studio.py')
source,output,width,samples,poses,finishes,*extra=sys.argv[sys.argv.index('--')+1:]
if 'neutral' in extra:
 f=f.parent/'neutral.py'
for key in finishes.split(','):
 name='EVO75-'+key
 rig=['blue-studio','ice'] if 'neutral' not in extra else ['strips','tryon']+['cal']
 sys.argv=['blender','--',str(Path(source)/(name+'.glb')),output,name,width,samples,poses,*rig,*extra]
 runpy.run_path(str(f),run_name='__main__')
if 'with-original' in extra:
 ctrl=Path('work/ice-hose')
 sys.argv=['blender','--',str(ctrl/'control-model/EVO75-ice.glb'),str(ctrl/'stock-silk'),'EVO75-ice',width,'20','left,typing','strips','tryon','cal','neutral']
 runpy.run_path(str(f),run_name='__main__')
