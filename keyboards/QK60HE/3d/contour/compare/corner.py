"""Screenshots of a B regression case and its correction. No camera retouching."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import sys
before, after, target = map(Path, sys.argv[1:])
width, gap, margin = 728, 14, 32
frame_h=round(width/1.45)
stages=[("frontTip","斜视  /  翼片、前梁和双沉孔角件"),("frontTop","俯视  /  三条分件线交点"),("frontSide","侧视  /  梁面连续性")]
paper=Image.new('RGB',(2*width+2*margin+gap,145+len(stages)*(frame_h+54)+20),'#f6f5f1')
ink=ImageDraw.Draw(paper)
def label(x,y,c,n,bold=False,color='#282927'):
    ink.text((x,y),c,font=ImageFont.truetype('msyhbd.ttc' if bold else 'msyh.ttc',n),fill=color)
label(margin,18,'QK60 HE   /   右前角',36,True)
label(margin+width+gap,30,'同一机位与灯光   ·   Three.js 局部放大',22,False,'#586660')
ink.line((margin,85,paper.width-margin,85),fill='#c7c9c2',width=2)
label(margin,96,'B   /   本次修正前',26,True)
label(margin+width+gap,96,'B   /   本次修正后',26,True,'#1d7067')
for i,(name,caption) in enumerate(stages):
    y=145+i*(frame_h+54)
    for j,folder in enumerate((before,after)):
        with Image.open(folder/(name+'.png')) as im:
            assert im.size==(860,593)
            paper.paste(im.convert('RGB').resize((width,frame_h),Image.Resampling.LANCZOS),(margin+j*(width+gap),y+40))
    label(margin,y+2,f'{i+1:02d}   {caption}',21,False,'#586660')
paper.save(target,quality=96,subsampling=0)
