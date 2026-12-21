from geometry import *
# RGB values are diffuse reflectance, in linear sRGB. Mask UV 0 is shared with GLB.
colors={
 'K':(.049,.033,.026),'L':(.081,.062,.050),'M':(.223,.162,.114),
 'A':(.42,.035,.024),'C':(.386,.175,.049),'G':(.685,.002,.012),
 'B':(.99,.944,.857),'D':(.99,.944,.857),'T':(.174,.135,.096),
 'chalk':(.676,.712,.69),'red':(.456,.028,.018),'hazel':(.253,.149,.081)}
def basic(name,col,rough=.42,spec=.34):
 mat=bpy.data.materials.new(name);mat.use_nodes=True
 tree=mat.node_tree
 bs=tree.nodes.get('Principled BSDF')
 bs.location=(330,70);tree.nodes.get('Material Output').location=(640,70)
 bs.inputs['Base Color'].default_value=(*col,1)
 bs.inputs['Roughness'].default_value=rough
 bs.inputs['IOR'].default_value=1.54
 bs.inputs['Specular IOR Level'].default_value=spec
 mat.diffuse_color=(*col,1)
 return mat,bs
def link(t,src,dest):
 if hasattr(src,'is_output'):t.links.new(src,dest)
 else:dest.default_value=src
def node(t,typ,title,x,y):
 n=t.nodes.new('ShaderNode'+typ);n.label=title;n.location=(x,y);n.name=title
 return n
def maths(t,op,x,y,a,b):
 n=node(t,'Math',op,x,y);n.operation=op;link(t,a,n.inputs[0]);link(t,b,n.inputs[1]);return n.outputs[0]
def mix(t,x,y,f,a,b,name='Pigment',op='MIX'):
 n=node(t,'MixRGB',name,x,y);n.blend_type=op
 for i,v in enumerate((f,a,b)):link(t,v,n.inputs[i])
 return n.outputs[0]
def drive(v,p):
 v.default_value=p
 d=v.driver_add('default_value').driver
 a=d.variables.new();a.name='board';a.targets[0].id_type='SCENE';a.targets[0].id=sc;a.targets[0].data_path='["HX_Backlight"]'
 d.expression=f'board*{p}'
def glass(t,bs,rgb,f):
 out=t.nodes.get('Material Output')
 out.location=(930,50)
 tr=node(t,'BsdfTransparent','Tinted optical path',360,350)
 tr.inputs[0].default_value=(*rgb,1)
 add=node(t,'MixShader','Pigment / transmission',670,240)
 link(t,f,add.inputs[0]);link(t,bs.outputs[0],add.inputs[1]);link(t,tr.outputs[0],add.inputs[2]);link(t,add.outputs[0],out.inputs[0])
def material(d):
 col=d['color'];g=col=='G'
 m,bs=basic('HX20 | '+d['id'],colors[col],.34 if g else .418,.165 if g else (.212 if col in 'KL' else .155))
 t=m.node_tree
 tex=node(t,'TexCoord','Mould coordinates',-1440,-100)
 noise=node(t,'TexNoise','Fine ABS stipple',-952,-410)
 noise.inputs['Scale'].default_value=8.6;noise.inputs['Detail'].default_value=2
 link(t,tex.outputs['Object'],noise.inputs['Vector'])
 bump=node(t,'Bump','Tool texture',-28,-430)
 bump.inputs['Distance'].default_value=.000052 if not g else .000009
 bump.inputs['Strength'].default_value=.42
 link(t,noise.outputs['Fac'],bump.inputs['Height']);link(t,bump.outputs[0],bs.inputs['Normal'])
 bc=(*colors[col],1)
 if d['icon']=='plain':bc=(.081,.058,.05,1);bs.inputs['Specular IOR Level'].default_value=.273
 mask=None
 if d.get('art'):
  img=node(t,'TexImage','Crown and front',-1130,275)
  img.image=bpy.data.images.load(str(X/'mask'/(d['id']+'.png')),check_existing=True)
  img.image.colorspace_settings.name='Non-Color';img.interpolation='Linear';img.extension='EXTEND'
  link(t,tex.outputs['UV'],img.inputs[0]);mask=img.outputs[0]
  ink=(*colors[d['ink']],1)
  if d.get('front'):
   xy=node(t,'SeparateXYZ','Crown / skirt',-1130,580)
   link(t,tex.outputs['UV'],xy.inputs[0])
   f=maths(t,'LESS_THAN',-897,590,xy.outputs['Y'],.28)
   ink=mix(t,-682,546,f,ink,tuple(v*.84 for v in ink[:3])+(1,),'Side screen print')
  bc=mix(t,-367,260,mask,bc,ink,'Two-shot ABS' if d['process']=='double-shot' else 'White silkscreen')
  if g:
   f=maths(t,'SUBTRACT',-345,644,1,mask)
   # The thicker skirt transmits less than the crown.
   thickness=maths(t,'MULTIPLY',-606,825,maths(t,'GREATER_THAN',-855,845,xy.outputs['Y'],.299),maths(t,'GREATER_THAN',-855,953,xy.outputs['X'],.021))
   fac=maths(t,'ADD',-182,828,maths(t,'MULTIPLY',-391,805,thickness,.23),.504)
   glass(t,bs,(1,.40,.32),maths(t,'MULTIPLY',-99,677,f,fac))
   bs.inputs['Coat Weight'].default_value=.16
   bs.inputs['Coat Roughness'].default_value=.21
 grit=maths(t,'MULTIPLY',-706,-225,noise.outputs['Fac'],.86 if not g else .32)
 grit=maths(t,'ADD',-482,-206,grit,.57 if not g else .84)
 bc=mix(t,38,72,1.,bc,grit,'Fine variation','MULTIPLY')
 link(t,bc,bs.inputs['Base Color'])
 bs.inputs['Coat Weight'].default_value=.061 if g else .014
 bs.inputs['Coat Roughness'].default_value=.31
 return m
def optic():
 mats={}
 m,b=basic('HX | smoked ruby light guide',(.175,.062,.056),.335,.09)
 glass(m.node_tree,b,(1,.53,.41),.634)
 mats['Ruby']=m
 for key,powr,shade in [('Mouth',7.7,(1,.00001,.00001)),('Core',6.48,(1,.017,.00001)),('Inner',.83,(1,.00002,.00001))]:
  m,b=basic('HX | '+key, (.46,.001,.006) if key=='Inner' else (.31,.02,.037),.34,.2)
  m.cycles.emission_sampling='NONE'
  link(m.node_tree,(*shade,1),b.inputs['Emission Color'])
  if key=='Mouth':
   t=m.node_tree
   tex=node(t,'TexCoord','Guide',-987,10)
   sp=node(t,'SeparateXYZ','Window length',-755,0);link(t,tex.outputs['Generated'],sp.inputs[0])
   lut=node(t,'ValToRGB','Focus at exit',-530,-33);link(t,sp.outputs['Y'],lut.inputs[0])
   r=lut.color_ramp
   r.elements[0].color=(.065,)*3+(1,);r.elements[1].color=(.12,)*3+(1,)
   for x,a in ((.22,.23),(.63,1.),(.78,1.15)):
    e=r.elements.new(x);e.color=(a,a,a,1)
   s=maths(t,'MULTIPLY',-143,-50,lut.outputs['Color'],1)
   drive(s.node.inputs[1],powr);link(t,s,b.inputs['Emission Strength'])
  else:drive(b.inputs['Emission Strength'],powr)
  mats[key]=m
 mats['Ribs']=basic('HX | inner ABS ribs',(.064,.004,.005),.42,.19)[0]
 return mats
def internal(o,d,opt):
 # Grid in the second shot sits behind the tinted shell and moves with its parent.
 wid=12.05+19.05*(o['u']-1)
 horiz=d['icon'] in ['rec125','push','drive','tape','rec']
 count=round(wid/(2.5 if horiz else 2.38))
 rows=5 if horiz else 6
 for part in ['Inner','Ribs']:
  pts=[];polys=[]
  def patch(cx,cz,w,h,depth):
   a=len(pts)
   for dx,dz in [(-1,-1),(1,-1),(1,1),(-1,1)]:
    v=surface(o,False,cz+dz*h*.5,cx+dx*w*.5)
    v.y+=depth
    pts.append(v)
   polys.append([a,a+1,a+2,a+3])
  if part=='Inner':
   for i in range(12):patch((i-5.5)*wid/12,1.3,wid/12+.006,13.3,.86)
  else:
   for i in range(count):
    for j in range(rows):
     x=((i+.5)/count-.5)*wid*.845
     if count>=6 and i%2==0:x+=.33
     z=1.57+((j+.5)/rows-.5)*12.4
     patch(x,z,1.49 if horiz else .57,.57 if horiz else 1.32,.68)
  ob=child(o,part+' | '+o.name,mesh('Lattice',(pts,polys)))
  ob.data.materials.append(opt[part])
  ob['component']=part
def install(tag):
 sc['HX_Backlight']=1.
 sc.id_properties_ui('HX_Backlight').update(min=0.,max=1.,description='0 off / 1 on. Powers internal emitters only.')
 opt=optic()
 fitted=cat['layouts'][tag]
 mats={}
 keys={code:sc.objects[code] for code in fitted}
 for code,label in fitted.items():
  o=keys[code];d=designs[label]
  assert o['u']==d['w'] and o['profile'][:2]=='R'+str(d['row']),code
  o['HX_part']=label;o['HX_window']=bool(d['led']);o['printId']=label
  for m in list(o.children):
   kind=m.get('component')
   if not kind:continue
   if kind=='Recessed' and d['led']:o.data=m.data.copy()
   if d['led'] and kind!='Recessed':
    m.hide_render=False
    if not m.data.materials:m.data.materials.append(opt[kind])
   else:bpy.data.objects.remove(m,do_unlink=True)
  if label not in mats:mats[label]=material(d)
  o.data.materials.append(mats[label])
  if d['color']=='G':internal(o,d,opt)
  assert len(o.data.materials)==1
 # Narrow the rim on the ABS without changing the case lights.
 capset=bpy.data.collections.new('HX | ABS receivers')
 chassis=bpy.data.collections.new('EVO | shell receivers')
 for ob in sc.objects:
  if ob.type=='MESH':
   (capset if ob.get('role')=='key' or ob.get('component') else chassis).objects.link(ob)
 for ob in list(sc.objects):
  if ob.type!='LIGHT':continue
  ob.light_linking.receiver_collection=chassis
  preset={'Silk':(4.03,(-203,34,324),238,186),'Right fill':(1.59,(161,43,237),165,162),'Side strip':(.16,(-209,46,69),174,16),'Rear strip':(1.27,(-61,190,165),354,58),'Long kicker':(.062,(-26,-243,43),288,22)}
  if ob.name not in preset:continue
  power,pos,w,h=preset[ob.name]
  n=ob.copy();n.data=ob.data.copy();n.name='ABS | '+ob.name
  sc.collection.objects.link(n);n.light_linking.receiver_collection=capset
  n.data.energy=power;n.data.size=w*.001;n.data.size_y=h*.001
  n.location=Vector(pos)*.001
  n.rotation_euler=(-n.location).to_track_quat('-Z','Y').to_euler()
  n.hide_set(True)
 novs=bpy.data.collections.new('HX | side lettering')
 for k,o in keys.items():
  if designs[fitted[k]].get('front') or k in ('Space','AltLeft','AltRight'):novs.objects.link(o)
 l=bpy.data.lights.new('Ink | grazing card','AREA')
 l.shape='RECTANGLE';l.size=.33;l.size_y=.06;l.energy=.31
 strip=bpy.data.objects.new(l.name,l);sc.collection.objects.link(strip)
 strip.location=(0,-.163,.054);strip.rotation_euler=(-strip.location).to_track_quat('-Z','Y').to_euler()
 strip.light_linking.receiver_collection=novs;strip.hide_set(True)
 # Interior red bounce follows the same electronic switch as the light guide.
 for key,o in keys.items():
  if not (o['HX_window'] or designs[fitted[key]]['color']=='G'):continue
  l=bpy.data.lights.new('PCB | '+key,'POINT')
  l.color=(1,.015,.004);l.shadow_soft_size=.00135

  l.energy=.00023
  drv=l.driver_add('energy').driver;a=drv.variables.new();a.name='pcb';a.targets[0].id_type='SCENE';a.targets[0].id=sc;a.targets[0].data_path='["HX_Backlight"]'
  drv.expression='pcb*0.00052' if o['HX_window'] else 'pcb*0.00049'
  led=bpy.data.objects.new(l.name,l);sc.collection.objects.link(led)
  led.location=o.matrix_world@Vector((0,1.44,-7.15));led.hide_set(True)
 sc['HX_assembly']=cat['variants'][tag]
 bpy.context.view_layer.update()
 return keys
