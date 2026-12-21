"""Build, mount, render and exercise a local Strawberry Pink Yakeylt fitting. Run from the workspace root."""
from pathlib import Path
import json,os,sys,shutil,subprocess
here=Path(__file__).resolve().parent
app=here.parents[4]
caps=app/'library/keycaps'
tools=app/'tools/keycaps'
dest=app.parent/'Yakeylt'
work=app.parent.parent/'work/yakeylt'
sys.path.insert(0,str(tools))
import build,verify
kits={'yakeylt':'TUT-Yakeylt','cream':'TUT-Yakeylt'}
def run(*args,output=None):
    print('>',*args,flush=True)
    result=subprocess.run([str(a) for a in args],stdout=subprocess.PIPE if output else None,check=True)
    if output:
        output.write_bytes(result.stdout)
def js(script,*args,**kwargs):
    run('node',here/(script+'.cjs'),*args,**kwargs)
def save(f,x):
    f.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n','utf8')
def fit(code,what):
    folder=caps/kits[code]
    kit=build.read_kit(folder/'kit.json')
    name=kit['name']; recipe=folder/'3d'
    full=recipe/'model'/(kit['id']+'.glb')
    resvg=app/'vendor/resvg/resvg.exe'
    html=dest/(code+'.html')
    if 'build' in what and code=='yakeylt':
        paint=json.loads((recipe/'finish.json').read_text('utf8'))
        meshes=build.load_geometry([kit],paint)
        build.build_kit(full,folder/'2d',kit,meshes,resvg,paint,recipe)
        report=verify.verify(full,caps,resvg)
        print(report,flush=True)
        save(here/(code+'-full.json'),report)
    if 'build' in what or 'fit' in what:
        run(sys.executable,'-B',here/'fit.py',code)
    if 'build' in what or 'fit' in what or 'viewer' in what:
        js('build',html,code)
    if 'trial' in what:
        os.environ['YAK_SHOTS']='main,-Macro,-Alpha'
        d=work/'trial'
        d.mkdir(exist_ok=True)
        shutil.copyfile(html,d/html.name)
        js('render',d/html.name,code+'-pink')
    if 'render' in what:
        os.environ.pop('YAK_SHOTS',None)
        js('render',html,code+'-pink')
    if 'export' in what:
        js('exercise',html,work,code)
        js('export',html,dest/('QK100-Pink-'+code+'.glb'),work/(code+'-reopen.png'),
            here/'assembled'/('qk100mk2-'+code+'.glb'),output=here/(code+'-export.json'))
        print((here/(code+'-export.json')).read_text('utf8'))
    if 'bake' in what or 'rgb' in what:
        assert code=='yakeylt'
        key='pink-'+code
        stage=work/'native'
        model=stage/'builds'/key
        capture=stage/'capture'
        model.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(here.parent/'builds/stock-pink/layout.json',model/'layout.json')
        if 'bake' in what:
            js('bake',key,capture)
        sys.path.insert(0,str(here.parent/'perspective/rgb'))
        import led,runpy
        led.GROUPS=(key,)
        sys.argv=['led.py',str(capture),key]
        led.main()
        target=stage/'packs'/('qk100mk2-'+code)
        shutil.copytree(model,target,dirs_exist_ok=True)
        sample=work.parent/'relight/verified'
        m=json.loads((sample/'assets/keyboards/qk100mk2-pink/keyboard.json').read_text('utf-8-sig'))
        name='土酱乳酸菌 · 红色个性排' if code=='yakeylt' else '土酱乳酸菌 · 奶油原配'
        m['id']=target.name
        m['name']='QK100 Mk2 草莓粉 · '+name
        m['menu']['keycaps']=name
        save(target/'keyboard.json',m)
        sys.argv=['check.py',str(stage/'check'),'--exe',str(sample/'KeycapPet.exe'),'--group',key,'--pack',str(target)]
        runpy.run_path(str(here.parent/'perspective/rgb/check.py'),run_name='__main__')
if __name__=='__main__':
    code,*what=sys.argv[1:]
    for id in kits if code=='all' else [code]:
        fit(id,what or ['build','render','export'])
