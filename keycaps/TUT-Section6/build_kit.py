"""Rebuild the Section 6 plate with the shared TUT outline writer."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'TUT-Admin'))
from press import *

K=Kit(HERE,'tut-section6','土酱对空六课',{'bone':'#e1ded6','teal':'#497e7b','graphite':'#403e3d'},'Soya Design · TUTKEYS · reconstructed from 土酱对空六课.png.')
a=K.add
W,D,Y='#f2f2ec','#333332','#e4c15f'
wh,te,gr='bone','teal','graphite'

def jp(t,c=W,fs=20):
    rows=t.split(' ')
    h=fs*len(rows)+7*(len(rows)-1)
    return lambda w,H:''.join(txt(line,9,(H-h)/2+i*(fs+7),fs,c,w-18,True) for i,line in enumerate(rows))

def pair(s,k,c=W):
    positions=[(13,15,25),(13,68,27),(64,19,20),(61,68,24)]
    def symbol(t,x,y,h):
        sizes={'~':7, chr(96):8, '-':4, '_':4, '=':13, '*':17, chr(39):10, '"':10, ':':18, ';':22, '.':6, ',':12, '。':10, '、':10, '゛':12, '゜':12, '・':8, '「':16, '」':16}
        high=sizes.get(t,h)
        return txt(t,x,y+(h-high)*.5,high,c,25,True)
    return ''.join(symbol(t,x,y,h) for t,(x,y,h) in zip(s+k,positions) if t!=' ')

def kana(t,c):
    return txt(t,12,12,37,W,40,True)+txt(c[-1],57,71,26,W,32,True)+(txt(c[0],59,19,22,W,32,True) if len(c)==2 else '')

def shift(w,h):
    return (l('M9 58L30 34 51 58H42V81H18V58Z',W,4.5)+txt('シフト',62,49,20,W,66,True)) if w>129 else txt('シフト',10,47,20,W,80,True)
def main():
    a('Escape',4,0,0,wh,jp('エス ケープ',D),label='エスケープ')
    for i in range(12):
        t='F'+str(i+1)
        a(t,4,2+i+(i//4)*.5,0,wh,txt(t,10,44,22,D,70))
    for i,t in enumerate(['プリント','スクロール ロック','ポーズ']):
        a(['PrintScreen','ScrollLock','Pause'][i],4,15.75+i,0,wh,jp(t,D,18),label=t)
    for i,(code,up,lo) in enumerate(pairs):
        k=['',' ヌ',' フ','ァア','ゥウ','ェエ','ォオ','ャヤ','ュユ','ョヨ','ヲワ','ロホ',' ヘ'][i]
        a(code,4,i,1.5,wh,pair(up+lo,k,D),label=up+lo+k)
    a('Backspace',4,13,1.5,wh,arrow(32,58,'Left',D)+txt('バックスペース',57,50,19,D,178,True),2)
    tab=l('M12 11V34 M15 23H62 M64 79V104 M10 92H62',W)+p('M13 23L35 12V34Z M61 92L39 81V103Z',W)
    a('Tab',3,0,2.5,te,tab+txt('タブ',13,44,23,W,60,True),1.5)
    for j,(chars,x) in enumerate(letters):
        kanaRows=['タ テ ィイ ス カ ン ナ ニ ラ セ','チ ト シ ハ キ ク マ ノ リ','ッツ サ ソ ヒ コ ミ モ']
        for t,sy in zip(chars,kanaRows[j].split()):
            x=a('Key'+t,3-j,x,2.5+j,te if j<2 else gr,kana(t,sy),shape='homing' if t in 'FJ' else 'standard',label=t+' '+sy)
    for code,x,y,t,sy in [('BracketLeft',11.5,2,'{[','「゛'),('BracketRight',12.5,2,'}]','」゜'),('Backslash',13.5,2,'|\\','￥ム'),('Semicolon',10.75,3,':;',' レ'),('Quote',11.75,3,'"'+chr(39),' ケ'),('Comma',9.25,4,'<,','、ネ'),('Period',10.25,4,'>.','。ル'),('Slash',11.25,4,'?/','・メ')]:
        a(code,5-y,x,y+.5,te if y<4 else gr,pair(t,sy),1.5 if code=='Backslash' else 1,label=t+' '+sy)
    a('CapsLock',2,0,3.5,te,jp('キャップスロック'),1.75)
    a('Enter',2,12.75,3.5,te,arrow(38,58,'Left',W)+l('M51 58H97V39',W,5)+txt('エンター',104,47,21,W,111,True),2.25)
    a('ShiftLeft',1,0,4.5,gr,shift,2.25)
    a('ShiftRight',1,12.25,4.5,gr,shift,2.75)
    for i,code in enumerate(nav):
        t=['イン サート','ホーム','ページ アップ','デリート','エンド','ページ ダウン'][i]
        a(code,4-i//3,15.75+i%3,1.5+i//3,wh if i<3 else te,jp(t,D if i<3 else W,19),label=t)
    for d,x,y in arrows:
        a('Arrow'+d,1,15.75+x,4.5+y,gr,arrow(42,46,d,W))
    mods=['ControlLeft','MetaLeft','AltLeft','Space','AltRight','MetaRight','Fn','ControlRight']
    for y,items in [(5.5,[(i,6.25 if i==3 else 1.25) for i in range(8)]),(6.5,tsangan)]:
        x=0
        for i,w in items:
            word=['コントロール','グラフ','オルト',None,'オルト','グラフ','セレクト','コントロール'][i]
            x=a(mods[i]+('' if y==5.5 else 'Tsangan'),1,x,y,gr,jp(word) if word else None,w,shape='standard' if word else 'space',sec='base' if y==5.5 else 'compat',label=word)
    for i,code in enumerate(pad):
        t=['ナンバー ロック','÷','×','−'][i]
        a(code,4,19.5+i,1.5,wh,jp(t,D,18) if not i else txt(t,12,43,32 if i<3 else 5,D,50),sec='pad',label=t)
    for j,digits in enumerate(['789','456','123','0.']):
        for i,t in enumerate(digits):
            sy={'7':'ホーム','8':'Up','9':'アップ','4':'Left','5':'','6':'Right','1':'エンド','2':'Down','3':'ダウン','0':'インサート','.':'デリート'}[t]
            s=txt(t,12,13,37 if t!='.' else 8,W,47,True)
            if sy:s+=arrow(70,79,sy,W) if sy.isascii() else txt(sy,7,75,19,W,150 if t=='0' else 86,True)
            a('Numpad'+('Decimal' if t=='.' else t),max(1,3-j),19.5+(2 if t=='.' else i),2.5+j,te if j<2 else gr,s,2 if t=='0' else 1,shape='homing' if t=='5' else 'standard',sec='pad',label=t+' '+sy)
    a('NumpadAdd',3,22.5,2.5,te,txt('+',10,115,39,W),1,2,sec='pad')
    a('NumpadEnter',1,22.5,4.5,gr,txt('エンター',7,115,22,W,86,True)+arrow(39,162,'Left',W)+l('M50 162H79V141',W,5),1,2,sec='pad')
    a('Numpad0Extra',1,23.5,5.5,gr,txt('0',9,8,43,W,50,True)+txt('インサート',8,73,19,W,84,True),sec='compat')
    for code,t,x,y in [('Sub','−',23.5,2.5),('Add','+',23.5,3.5),('5','5',24.5,3.5)]:
        a('PadAlt'+code,3 if y==2.5 else 2,x,y,te,txt(t,10,12 if t=='5' else 46,40 if t!='−' else 6,W),sec='compat')

def extra():
    def add(code,r,x,y,c,body,w=1,h=1,shape='standard'):
        return a(code,r,x,y+8.25,c,body,w,h,shape,'compat')
    for i,body in enumerate([pair('|\\','￥ム',D),jp('バック スペース',D),txt('F13',8,47,22,D),l('M23 31L76 85 M23 85L76 31',D,20),jp('半角 全角',D)]):
        add(['R4Pipe','Back1u','F13','Cross','WidthToggle'][i],4,i,0,wh,body)
    for i,(t,code,r) in enumerate([('デリート','Delete',4),('エンド','End',4),('ページ ダウン','PgDn',4),('ページ アップ','PgUp',3),('ページ アップ','PgUp',2),('ページ ダウン','PgDn',2),('エンド','End',1),('ページ ダウン','PgDn',1)]):
        x=[0,1,2,2,1,2,1,2][i]
        add(code+str(r),r,15.75+x,4-r,wh if r==4 else gr if r==1 else te,jp(t,D if r==4 else W))
    add('Back1p5',3,0,1,te,jp('バックスペース'),1.5)
    add('ISOEnter',3,13.75,1,te,txt('エンター',53,70,21,W,109,True)+arrow(74,123,'Left',W)+l('M87 123H128V96',W,6),1.5,2,'iso')
    add('CapsStepped',2,0,2,te,jp('キャップス ロック'),1.75,1,'stepped')
    add('CtrlWide',2,1.75,2,te,jp('コントロール'),1.75)
    add('Select',2,3.5,2,te,jp('セレクト'))
    for i,(t,x) in enumerate([('F',4.75),('J',7.75)]):
        add(t+'Alt',2,x,2,te,kana(t,'ハマ'[i]))
    add('Pipe2',2,12.75,2,te,pair('|\\','￥ム'))
    for i,(x,w) in enumerate([(0,1.25),(8,1),(9,1.75),(10.75,2),(12.75,2.25)]):
        add('AltShift'+str(i),1,x,3,gr,shift,w)
    for i,body in enumerate([pair('|\\','￥ム'),pair('><',''),jp('コント'),jp('オルト'),jp('カナ'),kana('B','コ')]):
        add(['Pipe1','LtGt','Ctrl1','Alt1','Kana','BExtra'][i],1,1.25+i,3,gr,body)
    x=0
    for i,w in enumerate([2,2.25,2.75]):
        x=a('Split'+str(i),1,x,12.25,gr,None,w,shape='space',sec='space')

def badges():
    def n(code,row,x,y,col,pic,w=1,h=1,shape='standard'):
        return a(code,row,x,y+14,col,pic,w,h,shape,'novel')
    diamond=p('M50 20L72 56 50 92 28 56Z',W)
    special=txt('特',50,22,72,W,80,True,True)+l('M12 52Q5 23 28 19 M68 92Q85 83 88 59',Y,6)
    for i,c in enumerate([wh,te,te,gr]):
        n('Diamond'+str(i),4-i,0,i,c,diamond.replace(W,D) if not i else diamond)
    n('SpecialWhite',4,1,0,wh,special.replace(W,'#507d79'))
    n('SpecialGreen',3,1,1,te,special)
    n('Six',4,2,0,wh,''.join(l(f'M{x} 15L{x+6} 29',D,4) for x in range(7,84,10))+txt('SECTION',7,33,12,D,86,True)+box(7,51,86,49,D)+txt('6',50,56,38,W,53,True,True))
    n('Agency',2,1,2,te,txt('対ホロウ六課',9,30,35,W,275,True)+txt('◆ H.S.O.S.6 ◆',79,81,13,Y,185,True),2.25)
    body=txt('VI',42,12,111,W,116,True)+circle(98,123,55,'#426866')+g(special,'translate(29 52) scale(1.4)')+txt('H.S.O.S.6',47,190,14,Y,110,True)+''.join(g(diamond,f'translate({x} 211) scale(.36)') for x in range(37,128,20))
    n('SpecialISO',3,3.25,1,te,body,1.5,2,'iso')
    n('AgencyBar',2,4.75,2,te,txt('対ホロウ六課',10,26,27,W,202,True)+box(9,70,140,23,Y),1.75)
    head=box(18,30,215,80,W,4)+txt('ン　　ナ',27,49,40,D,194,True)
    for x in [78,162]:
        head+=box(x,19,29,94,D,14)+txt('×',x+4,26,20,W,24,True)
    head+=p('M32 112L126 63 220 112 177 135H73Z','#1f5b58')+p('M59 124L39 174 125 192 211 174 191 124Z',W)+box(55,121,141,57,D,17)
    for x in [92,158]:
        head+=circle(x,150,16,Y)+circle(x,150,10,D)
    head+=l('M54 192L30 214V238 M198 192L222 214V238',D,16)+box(60,198,130,42,'#305452',9)+box(69,205,51,11,Y)+box(70,222,103,8,D)+g(diamond,'translate(100 69) scale(.49)')
    n('Assistant',1,6.5,1,te,head,2,2)
    four=''.join(p(f'M{x} {y-9}l16 9 -16 9 -16 -9Z',W) for x,y in [(50,44),(50,72),(30,58),(70,58)])
    for j in range(2):
        x=1
        for i in range(6):
            w=(1.25 if j==0 else 1.5) if i<4 else 1
            if i<4:
                word='機密' if i<2 else '除悪'
                pic=txt(word,69 if not j else 88,31,42,W,82,True,True)
                pic+=box(57,85,23,3,Y if i==2 else W) if not j else p('M13 49L22 56 13 63Z M162 49L153 56 162 63Z',Y if i==0 else W)
            else:pic=four if not j else g(four,'rotate(90 50 58)')
            x=n('Stamp'+str(j)+str(i),1,x,3+j,gr,pic,w)
if __name__=='__main__':
    main();extra();badges();K.finish()
