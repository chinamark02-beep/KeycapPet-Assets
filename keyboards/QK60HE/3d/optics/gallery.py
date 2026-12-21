"""Comparison sheets. Only scales and lays out the independently rendered views and original drawings."""
from checkviews import *
from pathlib import Path
from PIL import ImageFont
import json
files=root/'QK60HE-F-Review'
files.mkdir(exist_ok=True)
names='整机顶面 整机底面 正前方 后壁 左侧 右侧 左后俯视 右后俯视 左前俯视 右前俯视 左后铭牌 右后横梁 左前角 右前角 左后底面 右后底面 左前底面 右前底面 USB-C 接扣 H键轴体 配重字标'.split()
notes=['标尺取整机宽深与键距，印字跟随超淡粉配色。','已按底视方向展开。前方矩形浅槽依第 18 张保留。','透视相机。观察肩线、短孔上缘与中央长槽。','从后方看，可复核接口和散热槽位置。','侧面图含少量透视，键列有错位。','分色可核对上梁下唇、斜撑内收与楔梁。窗内轴体、刻字定位板与黑色泡棉按实拍复查。','铭牌端头沿外框转折，槽边留了一道窄边。','后梁内沿圆弧与三条刻槽。','前梁分件线及左端斜折。','前梁分件线及右端斜折。','看左端弧形过渡。键帽位置仍有偏差。','观察后壁、锁扣和下层板接缝。远处键帽受投影差影响。','看斜边、双螺钉、短孔内沿。','观察三件交界。螺钉中心与前窗转折仍有偏差。','可见圆盘与后脚垫。','后脚垫与右侧局部轮廓。','足垫、螺孔与配重端部。','这里额外可见总图中省略的矩形框。','斜视图误差较大。端口尺寸与位置以 04 后视图优先。','翻扣齿和后窗。槽深为推定值。','H 键取下后检查方框、十字与透明上盖。','按 02 底面轮廓矢量化。局部线稿的字形有所差异。']
views=[]
def rgb(im,b='#f2f2ef'):
 layer=Image.new('RGB',im.size,b)
 if im.mode=='RGBA':layer.paste(im,mask=im.getchannel('A'))
 else:layer.paste(im)
 return layer
for i in range(1,23):
 no=f'{i:02}';original=next((root/'QK60HE-Linebook/lines').glob(f'{no}-*.jpg'))
 views.append(dict(name=names[i-1],id=no,file=original.name,note=notes[i-1]))
 for kind in ['line','lit','art']:
  name=kind+no+'.png'
  s=Image.open(wd/name)
  if kind=='lit':s=rgb(s,'#efeeeb')
  elif kind=='art':s=s.convert('RGB')
  else:s=s.convert('L')
  s.save(files/name,compress_level=3)
 read(i,Image.open(wd/name).width).save(files/('pair'+no+'.png'),compress_level=3)
(files/'index.html').write_text((base/'compare.html').read_text(encoding='utf8').replace('/*VIEWS*/',json.dumps(views,ensure_ascii=False)),encoding='utf8')
def fit(out,im,x,y,w,h,back='#fff'):
 im.thumbnail((w,h),Image.Resampling.LANCZOS)
 out.paste(rgb(im,back),(round(x+(w-im.width)/2),round(y+(h-im.height)/2)))
def font(size,b=False):return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',size)
def sheet(title,indexes,slug,w=680,h=475):
 gap=16;pad=46;pitch=h+73
 W=pad*2+w*3+2*gap;H=144+pitch*len(indexes)+64
 im=Image.new('RGB',(W,H),'#f1f2ef');d=ImageDraw.Draw(im)
 ink='#133d3b'
 d.text((pad,22),'QK60 HE    /    F      '+title,font=font(42,True),fill=ink)
 d.text((W-pad,34),'ULTRA PALE PINK     /     F  ·  05',font=font(23,True),fill='#7a7773',anchor='ra')
 for j,n in enumerate(['输入线稿','轮廓叠合','F 版三维渲染']):d.text((pad+j*(w+gap),94),n,fill=ink,font=font(25,True))
 d.text((pad+w+gap+150,94),'橙色为输入，青色为模型',fill='#636d6c',font=font(21))
 for k,i in enumerate(indexes):
  q=views[i-1];y=144+k*pitch
  d.text((pad,y),q['id']+'   '+q['name'],fill='#415c5a',font=font(23,True))
  for j,p in enumerate([root/'QK60HE-Linebook/lines'/q['file'],files/('pair'+q['id']+'.png'),files/('lit'+q['id']+'.png')]):
   s=ImageOps.exif_transpose(Image.open(p));x=pad+j*(w+gap)
   if j==0:s=s.convert('L').point(lambda t:max(0,255-1.75*(255-t)))
   r='#ffffff' if j<2 else '#efeeeb'
   d.rectangle((x,y+42,x+w,y+42+h),fill=r);fit(im,s,x,y+42,w,h,r)
 d.text((pad,H-57),'按各张线稿估计相机，未做局部拉伸。重合区域为深色。模型轮廓不含印字和透过键帽看到的轴体。',font=font(21),fill='#536565')
 im.save(root/('QK60HE-F-'+slug+'.jpg'),quality=95,subsampling=0)
sheet('四角斜视',[11,12,13,14],'Corners',710,518)
sheet('六面复核',list(range(1,7)),'Six',828,354)
sheet('前后细节',[19,20,21,22],'Detail',710,530)
cover=rgb(Image.open(wd/'cover.png'),'#f4f4f1')
cover.save(root/'QK60HE-F.jpg',quality=96,subsampling=0)
