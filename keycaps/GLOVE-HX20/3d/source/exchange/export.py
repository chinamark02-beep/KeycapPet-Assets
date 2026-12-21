"""Run in Blender. Export key assemblies only, preserving HX20 crown and front UVs.

Run from project root with blender -b --factory-startup --python-exit-code 2
  -P work/hx20/exchange/export.py -- 01 02 03 04 05 06
"""
from collections import Counter
from pathlib import Path
import ast, json, math, os, struct, sys, zlib
import hashlib
import bpy
from mathutils import Matrix
import numpy as np

WORK = Path("work/hx20").resolve()
SOURCE = Path("outputs/HX20-EVO75/blend").resolve()
LIB = Path("outputs/KeycapPet/library/keycaps/GLOVE-HX20").resolve()
DEST = LIB/"3d/model"
DEST.mkdir(exist_ok=True, parents=True)
KIT = json.loads((LIB/"kit.json").read_text('utf-8'))
PARTS = {k['id']:k for k in KIT['keys']}
PAL = ast.literal_eval(next(t.value for t in ast.parse((WORK/'materials.py').read_text('utf-8')).body
                            if isinstance(t,ast.Assign) and t.targets[0].id=='colors'))
TO_Y_UP = Matrix(((1.,0.,0.,0.),(0.,0.,1.,0.),(0.,-1.,0.,0.),(0.,0.,0.,1.)))

def chunk(key,data):
    return struct.pack('>I',len(data))+key+data+struct.pack('>I',zlib.crc32(key+data))

def png(arr):
    h,w,c=arr.shape
    raw=np.zeros((h,1+w*c),dtype=np.uint8)
    raw[:,1:]=arr.reshape(h,w*c)
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6 if c==4 else 2,0,0,0))
            +chunk(b'IDAT',zlib.compress(raw.tobytes(),5))+chunk(b'IEND',b''))

def paint(obj,desc,base):
    # The source image is Non-Color in the .blend. Use its data directly.
    image=obj.data.materials[0].node_tree.nodes['Crown and front'].image
    assert image.colorspace_settings.name == 'Non-Color' and image.packed_file
    assert image.packed_file.data==(WORK/'mask'/(desc['id']+'.png')).read_bytes()
    w,h=image.size
    data=np.empty(w*h*4,np.float32)
    image.pixels.foreach_get(data)
    mask=np.rint(data.reshape(h,w,4)[::-1,:,0]*255).astype('u1')
    assert mask.max()==255 and mask.min()==0
    ink=np.array(PAL[desc['ink']])
    red=desc['color']=='G'
    # Equivalent to shader mixing in linear light, then storing sRGB bytes.
    n=np.arange(256)[:,None]/255.
    def lut(front=False):
        z=(1.-n)*np.array(base)+n*ink*(.84 if front else 1.)
        rgb=np.where(z<=.0031308,z*12.92,1.055*z**(1./2.4)-.055)
        # Portable alpha blending approximates the red optical path in Cycles.
        if red:rgb=np.column_stack((rgb,1.-(1.-n)*(.29 if front else .53)))
        return np.rint(rgb*255.).clip(0,255).astype('u1')
    arr=lut()[mask]
    if desc.get('front'):
        split=round(.72*h)
        arr[split:]=lut(True)[mask[split:]]
    return png(arr)

def collect(seq,key,width,dtype=np.float32):
    a=np.empty((len(seq),width),dtype)
    seq.foreach_get(key,a.reshape(-1))
    return a

class GLB:
    def __init__(self,tag):
        self.doc = {'asset':{'version':'2.0','generator':'KeycapPet · HX20 cap exchange'},
            'scene':0,'scenes':[{'nodes':[],'name':'GLOVE HX-20 · '+KIT['variants'][tag],
                'extras':{'assembly':tag,'lighting':'unpowered','kit':'GLOVE-HX20'}}],
            'samplers':[{'wrapS':33071,'wrapT':33071,'magFilter':9729,'minFilter':9987}]}
        self.buffer=bytearray()
        self.mat_ids={}
        self.geometry={}
    def add(self,key,element):
        values=self.doc.setdefault(key,[])
        values.append(element)
        return len(values)-1
    def blob(self,data,target=None):
        offset=len(self.buffer)
        self.buffer.extend(data)
        self.buffer.extend(bytes((-len(self.buffer))%4))
        v={'buffer':0,'byteOffset':offset,'byteLength':len(data)}
        if target:v['target']=target
        return self.add('bufferViews',v)
    def accessor(self,arr,k):
        indices=k=='index'
        acc={'bufferView':self.blob(arr.tobytes(),34963 if indices else 34962),
            'count':int(arr.size if indices else len(arr)),
            'type':'SCALAR' if indices else 'VEC'+str(arr.shape[1]),
            'componentType':5123 if indices else 5126}
        if k=='POSITION':
            acc.update(min=arr.min(axis=0).tolist(),max=arr.max(axis=0).tolist())
        return self.add('accessors',acc)
    def mat(self,obj,desc):
        part=desc['id'] if desc else obj['component']
        if part in self.mat_ids:return self.mat_ids[part]
        m=obj.data.materials[0]
        bs=m.node_tree.nodes.get("Principled BSDF")
        col=list(m.diffuse_color[:3])
        alpha=1.
        if desc and desc['icon']=='plain':col=list(bs.inputs['Base Color'].default_value[:3])
        if desc and desc['icon']=='plain' and bs.inputs['Base Color'].is_linked:
            col=list(m.node_tree.nodes['Fine variation'].inputs[1].default_value[:3])
        if part=='Ruby':col=[.51,.008,.014];alpha=.56
        pbr={'metallicFactor':0.,'roughnessFactor':bs.inputs['Roughness'].default_value}
        out={'name':'HX20 | '+part,'pbrMetallicRoughness':pbr,'doubleSided':True}
        if desc and desc.get('art'):
            data=paint(obj,desc,col)
            img=self.add('images',{'bufferView':self.blob(data),'name':part,'mimeType':'image/png'})
            tex=self.add('textures',{'source':img,'sampler':0})
            pbr['baseColorTexture']={'index':tex}
            if desc['color']=='G':out['alphaMode']='BLEND'
        else:
            pbr['baseColorFactor']=col+[alpha]
            if alpha<1.:out['alphaMode']='BLEND'
        self.mat_ids[part]=self.add('materials',out)
        return self.mat_ids[part]
    def primitive(self,obj,desc):
        m=obj.data
        pos=collect(m.vertices,'co',3)
        verts=collect(m.loops,'vertex_index',1,np.int32).reshape(-1)
        n=collect(m.corner_normals,'vector',3)
        uv=collect(m.uv_layers['HX20'].data,'uv',2) if desc and desc.get('art') else np.zeros((len(verts),2),np.float32)
        uv[:,1]=1.-uv[:,1]
        tri=collect(m.loop_triangles,'loops',3,np.int32)
        key=hashlib.sha256(b''.join(x.tobytes() for x in (pos,verts,n,uv,tri))).digest()
        if key not in self.geometry:
            data=np.column_stack((pos[verts],n,uv))
            norm=np.linalg.norm(data[:,3:6],axis=1)
            data[norm<1e-7,3:6]=[0,-1.,0.]
            data[:,3:6]/=np.linalg.norm(data[:,3:6],axis=1)[:,None]
            assert np.isfinite(data).all()
            _,refs,inv=np.unique(data.view('V32').reshape(-1),return_index=True,return_inverse=True)
            vertices=data[refs]
            assert len(vertices)<65535
            indices=inv[tri].astype(np.uint16)
            p=vertices[indices,:3]
            area=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
            indices=indices[area>1e-10]
            attrs={'POSITION':self.accessor(vertices[:,:3],'POSITION'),
                   'NORMAL':self.accessor(vertices[:,3:6],'NORMAL')}
            if desc and desc.get('art'):attrs['TEXCOORD_0']=self.accessor(vertices[:,6:],'TEXCOORD_0')
            self.geometry[key]=(attrs,self.accessor(indices,'index'))
        attrs,indices=self.geometry[key]
        return {'attributes':attrs,'indices':indices,'material':self.mat(obj,desc)}
    def node(self,o,desc):
        assert o.type=='MESH' and not o.hide_render and len(o.modifiers)==0
        mesh=self.add('meshes',{'name':o.name,'primitives':[self.primitive(o,desc)]})
        if desc:
            ex={k:o[k] for k in ('code','u','v','row','profile','role','kit','printId','HX_part','HX_window','x','y')}
            ex.update(sheetRow=desc['row'],icon=desc['icon'],colorCode=desc['color'],process=desc['process'])
            matrix=TO_Y_UP@o.matrix_world
        else:
            ex={'component':o['component']}
            matrix=o.matrix_local
        node={'name':o.name,'mesh':mesh,'extras':ex}
        if matrix!=Matrix.Identity(4):
            node['matrix']=[f for v in matrix.transposed() for f in v]
        children=[self.node(c,None) for c in o.children if c.get('component')]
        if children:node['children']=children
        return self.add('nodes',node)
    def write(self,path):
        self.doc['buffers']=[{'byteLength':len(self.buffer)}]
        js=json.dumps(self.doc,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf8')
        js+=b' '*((-len(js))%4)
        path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(self.buffer),len(js),b'JSON')
                        +js+struct.pack('<I4s',len(self.buffer),b'BIN\0')+self.buffer)

for tag in sys.argv[sys.argv.index('--')+1:]:
    source=SOURCE/f'HX20-{tag}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(source))
    sc=bpy.context.scene
    assert sc['HX_assembly']==KIT['variants'][tag]
    sc.frame_set(2)
    bpy.context.view_layer.update()
    glb=GLB(tag)
    assert len(KIT['layouts'][tag])==80
    for code,part in KIT['layouts'][tag].items():
        obj=sc.objects[code]
        assert obj['HX_part']==part and obj.get('role')=='key'
        glb.doc['scenes'][0]['nodes'].append(glb.node(obj,PARTS[part]))
    path=DEST/f'HX20-{tag}.glb'
    glb.write(path)
    print('SAVED',tag,path.stat().st_size, len(glb.doc['nodes']), len(glb.geometry), flush=True)
