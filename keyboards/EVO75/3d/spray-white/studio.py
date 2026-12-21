"""Use the series watch studio and project lens presets, with a dedicated non-metal powder shader."""
from pathlib import Path
here=Path(__file__).resolve().parent
series=here.parents[4]/'src/three/series/studio.py'
source=series.read_text('utf-8')
hook=" elif n in ('anod','base.bottom'):"
assert source.count(hook)==1
source=source.replace(hook,""" elif n.startswith('Powder |'):
  value(bs,'Metallic',0.0); value(bs,'Coat Weight',.022);value(bs,'Coat Roughness',.38)
  value(bs,'IOR',1.49); value(bs,'Specular IOR Level',.318)
  grain(m,bs,8840,.000018,.365)
  variation(m,bs,8290,.938,1.034)
"""+hook)
source=source.replace("prefs.compute_device_type='OPTIX'","try:prefs.compute_device_type='OPTIX'\nexcept TypeError:pass")
source=source.replace('if spp>=24:save()',"""if 'save' in options:
 sc.cycles.samples=48
 sc.cycles.adaptive_threshold=.012
 save()""")
source=source.replace('# Fixed nominal envelope', '''
# Keep the oblique highlight across the white caps directional. Narrow reflections on red metal.
for key,scale in {'Right fill':.55, 'Silk':.74, 'Side strip':1.14, 'East ribbon':.63, 'West window':1.16, 'Low rake':.51, 'Front lift':.65,'Long kicker':.68, 'Rear strip':.62, 'Axial flash':.72, 'Return line':.61, 'Front silver card':.55}.items():
 sc.objects[key].data.energy*=scale
sc.objects['West window'].data.size*=.78
sc.objects['West window'].data.size_y*=.67
sc.objects['West window'].location.x=-.133
sc.objects['West window'].rotation_euler=(Vector((-.058,-.021,0))-sc.objects['West window'].location).to_track_quat('-Z','Y').to_euler()
sc.objects['Silk'].data.size_y*=.63
sc.objects['Silk'].location.y=-.123
sc.objects['Silk'].rotation_euler=(Vector((-.095,0,.008))-sc.objects['Silk'].location).to_track_quat('-Z','Y').to_euler()
lamp('Crown strip',(199,139,96),(79,33,1),172,8,.27,(.99,.99,1.0)).rotation_euler.rotate_axis('Z',-.39)
# Fixed nominal envelope''')
exec(compile(source,str(series),'exec'),dict(__file__=str(series),__name__='__main__'))
