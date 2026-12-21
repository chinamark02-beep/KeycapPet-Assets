def registered():
 r=json.loads((Path(configDir).parent/'anodized/register.json').read_text('utf8'))
 f,cx,cy,w,h=[r[k] for k in ('focalPx','cx','cy','width','height')]
 if 'wide-proof' in options:
  w2,h2=w*1320/1200,h*622/510
  cx+=(w2-w)*.5;cy+=(h2-h)*.5;w,h=w2,h2
 M=Matrix([r['world'][i:i+4] for i in (0,4,8,12)]).transposed()
 T=bpy.data.objects['01.frame'].matrix_world @ Matrix.Rotation(math.pi/2,4,'X')
 m=T@M
 m=Matrix.Translation(m.translation)@m.to_quaternion().to_matrix().to_4x4()
 add('match',20,47)
 o=cams['match'];o.matrix_world=m
 c=o.data;c.lens=36*f/w;c.clip_end=12;c.shift_x=(w/2-cx)/w;c.shift_y=(cy-h/2)/w
 height=round(width*h/w)
 meta['match']=dict(matrix=[list(v) for v in m],aspect=width/height,width=width,height=height,lens=c.lens,ortho=0,shift=[c.shift_x,c.shift_y],distance=m.translation.length)
 print('REGISTER',T,m,flush=True)
registered()
