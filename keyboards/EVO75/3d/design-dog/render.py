from pathlib import Path
import runpy,sys
here=Path(__file__).resolve().parent
program=runpy.run_path(str(here.parent/'finish-b/build.py'))
render=program['render']
render.__globals__['models']=Path('work/evo-dog/inputs')
render()
