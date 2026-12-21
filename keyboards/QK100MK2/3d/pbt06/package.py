"""Verify source, ink, fitted geometry and light tests, then pack the two kits."""
from pathlib import Path
import base64,hashlib,json,struct,sys
from zipfile import ZipFile,ZIP_DEFLATED
import numpy as np
here=Path(__file__).resolve().parent
repo=here.parents[4]
sys.path.insert(0,str(repo/'tools/keycaps'))
from verify import Model
work,out=map(Path,sys.argv[1:3])
read=lambda p:json.loads(p.read_text('utf8'))
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
fit=read(here/'fit.json')
review={r['model']:r for r in map(json.loads,(work/'verify.jsonl').read_text('utf-8-sig').splitlines())}
report=dict(kits=review,assembly=read(work/'interaction.json'),angles={},samples={})
folderlist=[]
def prim(model):
    d=model.doc
    return {n['name']:d['meshes'][n['mesh']]['primitives'][0] for n in d['nodes'] if 'mesh' in n}
def ink(model,pr):
    mat=model.doc['materials'][pr['material']]
    base=mat['pbrMetallicRoughness']
    if 'baseColorTexture' not in base:return base['baseColorFactor']
    t=base['baseColorTexture']['index']
    im=model.doc['textures'][t]['source']
    return bytes(model.view(model.doc['images'][im]['bufferView']))
def render_summary(data,slug):
    sample={}
    for a in data[slug]:
        if a['params']!=[1,1]:continue
        values={}
        for code,c in a['keys'].items():
            values.setdefault(fit[slug][code]['color'],[]).append(c)
        sample[a['pose']]={color:'#'+''.join('%02x'%int(x) for x in np.median(rgb,axis=0)) for color,rgb in values.items()}
    return sample
for slug,directory,model in [('nova','Monster-Supernova','qk100mk2-supernova-color03'),('skyline','TUT-Skyline','qk100mk2-skyline')]:
    home=repo/'library/keycaps'/directory
    ident=directory.lower()
    full=home/'3d/model'/(ident+'.glb')
    arranged=here/'assembled'/(model+'.glb')
    for filename in ['Keycaps.html','QK100.html']:
        assert base64.b64encode(full.read_bytes()) in (out/filename).read_bytes()
    kit=read(home/'kit.json')
    rec=review[ident]
    rec.update(name=kit['name'],sha256=sha(full),fitted=read(arranged.with_suffix('.json')),fittedSha256=sha(arranged))
    rec['sources']={p.name:sha(p) for p in (home/'originals').glob('*.png')}
    assert len(rec['sources'])==(2 if slug=='nova' else 1)
    assert rec['keys']==len(kit['keys'])
    assert rec['verifiedSourcePrints']==len(list((home/'2d/art').glob('*.svg')))
    rec['lightDelta']={}
    response=read(work/'review'/(ident+'-light-response.json'))
    for color in sorted({s['color'] for s in response}):
        rec['lightDelta'][color]=max(abs(x-y) for s in response if s['color']==color for x,y in zip(s['first'],s['second']))
    assert min(rec['lightDelta'].values())>=3
    assert report['assembly'][slug]['travel']==report['assembly'][slug]['atRest']==100
    cat,placed=Model(full),Model(arranged)
    assert cat.doc['scenes'][0]['extras']['paint']==placed.doc['scenes'][0]['extras']['paint']==read(home/'3d/finish.json')
    source,picked=prim(cat),prim(placed)
    assert len(picked)==100 and len(source)==len(kit['keys'])
    for code,slot in fit[slug].items():
        assert ink(cat,source[slot['art']])==ink(placed,picked[code])
        for attr in ('POSITION','NORMAL','TEXCOORD_0','TEXCOORD_1'):
            assert np.array_equal(cat.accessor(source[slot['shape']]['attributes'][attr]),placed.accessor(picked[code]['attributes'][attr]))
    if slug=='nova':
        assert sum(s['art'].startswith('C03') for s in fit[slug].values())==48
    rec['adjustedRows']=[k for k,v in fit[slug].items() if v['fitRow']!=v['row']]
    report['angles'][slug]={}
    for suffix in ['','-Top','-Front','-Left','-Panel','-Detail']:
        shot=out/('QK100-'+slug+suffix+'.png')
        report['angles'][slug][shot.name]=sha(shot)
    report['samples'][slug]={s:render_summary(read(work/(s+'.json')),slug) for s in ['trial','second']}
    folderlist.append((home,arranged))
assert sum(z['verifiedSourcePrints'] for z in review.values())==324
assert sum(z['keys'] for z in review.values())==333
(here/'results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf8')
archive=out/'PBT-Keycaps.zip'
with ZipFile(archive,'w',compression=ZIP_DEFLATED,compresslevel=6) as z:
    for home,arranged in folderlist:
        for f in sorted(home.rglob('*')):
            if f.is_file() and f.suffix in {'.json','.svg','.glb','.md','.png','.py'}:
                z.write(f,'keycaps/'+home.name+'/'+f.relative_to(home).as_posix())
        z.write(arranged,'QK100-Mk2/'+arranged.name)
    for name in ['results.json','fit.json']:
        z.write(here/name,'QK100-Mk2/'+name)
    for name in ['Compare.png','QK100.html','Keycaps.html']:
        z.write(out/name,name)
    for f in sorted((repo/'src/three/licenses').glob('*.txt')):
        z.write(f,'licenses/'+f.name)
    z.writestr('说明.txt','''QK100 Mk2 阳极亮银 · PBT 热升华键帽

双击 QK100.html 切换两套试装和原配，拖动旋转，键盘试敲。Keycaps.html 可查看全套与单颗，双击键帽放大。

QK100-Mk2 内的两份 GLB 为按实际模型键位排好的 100 颗键帽，未合并外壳。超新星使用橙红 Esc 的 Color 03 组合，完整 Base 01 和米白 Esc 存于独立套件。End、Delete、PgUp 和 PgDn 沿用原键印花并借用同套目标排高。天际线的 PgDn 选用 R2 的 CDU。fit.json 逐键列出印花和帽形来源。

keycaps 下的每份 3d/model 包含全套独立 GLB。印花、表面法线和粗糙度已嵌入。建议使用支持 KHR_materials_specular 的 glTF 2.0 查看器。3d/finish.json 保存材料配方，2d/art 保存矢量印花，kit.json 记录清单。生成脚本与完整项目配合使用。

尺寸采用原厂高度 CAD 拟合，按图重绘字体、图标和配色。材质种类按用户说明，具体反射参数与颜色未经实物测量。
''')
with ZipFile(archive) as z:
    assert z.testzip() is None
    for ext,total in [('.glb',4),('.svg',324),('.html',2)]:
        assert sum(n.endswith(ext) for n in z.namelist())==total
    print('Verified',len(z.namelist()),'entries, bytes',archive.stat().st_size)
