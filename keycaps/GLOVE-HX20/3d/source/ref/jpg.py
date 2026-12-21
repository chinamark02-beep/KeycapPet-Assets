"""Supplementary scans. Use marked frame coordinates only, do not mix exposures."""
from measure import *
def path(n):return src/f'GLOVE HX20 ({n}).jpg'
def sample(n,anchors):
    frame=np.array(Image.open(path(n)).convert('RGB'))
    measures={}
    def collect(key,rects,condition=None):
        pixels=np.concatenate([frame[t:b,l:r].reshape(-1,3) for l,t,r,b in rects])
        if condition is not None: pixels=pixels[condition(pixels)]
        measures[key]=describe(pixels)
    def point(key,x,y,hw,hh,condition=None):
        collect(key,[(x-hw,y-hh,x+hw+1,y+hh+1)],condition)
    for key,(x,y,u,v) in anchors.items():
        if n==3:
            point(key+'.top',x,y-24,5,7)
            point(key+'.led',x,y,4,4)
            point(key+'.wall',u-25,v-2,5,4)
            point(key+'.ledge',round((x+u)/2),round((y+v)/2),4,1)
            point(key+'.ledFront',u,v,4,1)
            point(key+'.dots',x,y-57,32,19,lambda a: a[:,1]>210)
        elif n==2:
            point(key+'.top',x+(10 if key=='W' else 7),y-17,4,5,lambda a:(a[:,1]<76)&(a[:,0]<75))
            point(key+'.led',x,y-2,3,2)
            point(key+'.wall',u-15,v-1,4,4)
            point(key+'.ledge',round(x*.67+u*.33),round(y*.67+v*.33),3,1)
            point(key+'.ledFront',u,v,3,3)
            point(key+'.dots',x+16,y-39,23,13,lambda a:a[:,1]>145)
    if anchors:
        for region in ['top','wall','dots','led','ledge','ledFront']:
            medians=np.array([measures[k+'.'+region]['median'] for k in anchors])
            measures['alpha.'+region]={'n':len(anchors),'median':np.median(medians,0).round(1).tolist(),'mean':medians.mean(0).round(1).tolist()}
    if n==3:
        collect('glove.top',[(658,484,677,557),(856,484,877,558),(708,486,716,498),(740,487,747,497)])
        collect('glove.wall',[(649,581,881,588)])
        collect('glove.grille',[(x-1,487,x+2,496) for x in (690,701,721,736,761,772,792,807,833,847)])
        collect('glove.legend',[(685,505,849,535)],lambda a:a[:,1]>224)
        collect('back.top',[(691,220,727,296)])
        collect('printer.top',[(593,603,747,611),(612,679,731,685)])
        collect('printer.wall',[(585,704,760,709)])
    if n==2:
        collect('tab.top',[(683,901,726,909),(700,942,756,950)])
        collect('printer.top',[(663,985,681,991),(663,1027,681,1033)])
        collect('printer.wall',[(611,1052,643,1062)])
        collect('shift.top',[(647,1076,675,1115)])
    if n==1:
        collect('tab.top',[(381,226,393,235),(408,236,428,246),(418,192,429,201)])
        collect('printer.top',[(429,302,438,315),(512,252,532,261)])
        collect('rec.top',[(902,258,918,268),(944,275,972,282)])
    for key,row in measures.items():
        if len(key.split('.')[0])>1:print(n,key,row['median'])
    return dict(filename=path(n).name,sha256=hashlib.sha256(path(n).read_bytes()).hexdigest(),size=[frame.shape[1],frame.shape[0]],window_xyxy=anchors,samples=measures)
if __name__=='__main__':
    close3={'8':(71,301,93,332),'9':(200,300,217,329),'0':(330,297,343,329),'-':(460,298,467,327),'=':(591,297,593,327),'I':(148,432,158,454),'O':(274,432,282,453),'P':(400,432,407,454),'[':(528,432,532,453),']':(656,432,657,453),'K':(182,560,192,580),'L':(309,560,317,581),';':(435,560,440,578)}
    close2={'1':(838,896,833,916),'2':(937,920,934,937),'Q':(829,994,823,1010),'W':(926,1026,921,1040),'A':(790,1083,787,1098),'S':(892,1119,887,1132),'Z':(780,1178,776,1194),'X':(880,1220,876,1235)}
    data=dict(notes='sRGB photo samples. Different cameras and exposures. JPG 3 shows subdued red windows, exact backlight status unknown. led = crown lens, ledge = upper shoulder, ledFront = lower red slit. alpha.* summarize key medians. window_xyxy stores crown and front sample centers.',photos={3:sample(3,close3),2:sample(2,close2),1:sample(1,{})})
    (out/'reference-jpg.json').write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf-8')
