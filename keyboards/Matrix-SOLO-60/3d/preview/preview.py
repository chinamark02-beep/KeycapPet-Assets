from pathlib import Path
import base64, json, sys
from PIL import Image
out=Path(__file__).resolve().parent
page=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else out/'SOLO60.html'
inline=len(sys.argv)>1
if inline and page==(out/'SOLO60.html'):raise ValueError('Choose a separate path for embedded images')
views=[
 ('left','左前斜视','阳极红上框配黑色快拆拉杆。安可拉的灯沿用原厂高度，浅色和深色键帽均为金属漆。'),
 ('catalog','正视','参照红色实拍的高机位。实拍中的底排已按 SOLO63 定位板换成 6.25U 空格和独立方向键。'),
 ('typing','打字视角','酒红色凸空格和方向键，蓝灰色左右 Shift，灰褐色 Fn。'),
 ('top','俯视','定位板标为 SOLO63。按图中五行轴位各装 14、14、13、14、9 颗键帽，共 64 颗。'),
 ('detail','方向键区','上方向键位于 1U 右 Shift 与 Delete 之间。回车使用安可拉主题图案，退格选用双灯图案。'),
 ('macro','金属漆特写','左 Shift 为 2U。使用独立印花、金属底漆和清漆层，左 Alt 保留人物剪影。'),
 ('side','侧面','上盖下方的楔形开口、枢轴、滑杆和锁扣各自建模。侧面尺寸依据参考图拟合。'),
 ('rear','后侧','红色铭牌位于后沿中央，两侧有银色连接件和分层加工纹。接口位置按兼容规格推断。'),
 ('bottom','底部','深色浮雕、银色铭牌、四角脚贴和两侧红色锁扣。微型刻字按照片近似。')]
imgs=[]
for k,t,desc in views:
 f=out/(k+'.png')
 with Image.open(f) as im:
  width=im.width;im.verify()
 assert width>=1600
 url='data:image/png;base64,'+base64.b64encode(f.read_bytes()).decode() if inline else f.name
 imgs.append('<img draggable="false" id="i'+k+'" alt="'+t+'" src="'+url+'">')
text="""<!DOCTYPE html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Matrix SOLO 60 · 阳极红 × 安可拉的灯</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f6f5f3;color:#211e21;font:15px/1.6 system-ui,"Microsoft YaHei",sans-serif}
main{max-width:1680px;margin:auto;width:94vw;padding:3.5vh 0 2vh}header,.tools,.caption{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
header{margin:0 0 2.4vh}h1{font-size:clamp(20px,2.2vw,36px);line-height:1.18;margin:6px 0;letter-spacing:-.025em;font-weight:635}b{color:#a72932;font:600 12px/1.6 monospace;letter-spacing:.12em}h1 small{font-size:.65em;font-weight:500;margin-left:10px}button{border:1px solid #dad6d4;background:transparent;border-radius:8px;color:inherit;padding:8px 14px;cursor:pointer;font:inherit}button:hover{border-color:#9b2831}button[aria-pressed=true]{background:#802332;color:white;border-color:#802332}
figure{margin:0;background:#e6e5e6;aspect-ratio:7/3;max-height:65vh;position:relative;border-radius:12px;overflow:hidden;cursor:zoom-in;user-select:none;touch-action:manipulation}
figure.zoom{cursor:zoom-out;touch-action:none}img{width:100%;height:100%;object-fit:contain;display:none;position:absolute;inset:0;pointer-events:none}img.active{display:block}nav{display:flex;gap:7px;flex-wrap:wrap;margin-top:2vh}nav button{font-size:14px}
.caption{color:#655d60;font-size:14px;margin-top:1.9vh;border-top:1px solid #e1ddda;padding-top:1.7vh}.caption span{font-family:monospace;color:#857e7c}#prev,#next{width:42px}body.zoom img{transform:scale(2.15)}p{margin:0}
@media(max-width:650px){main{width:96vw}header{padding:0 5px}nav button{padding:5px 10px}h1 small{display:block;margin:6px 0}figure{max-height:none}.tools button{padding:5px 10px}}
</style>
<main><header><div><b>CODE SOLO　/　SOLO63</b><h1>Matrix SOLO 60 <small>阳极红 × 安可拉的灯</small></h1></div>
<div class="tools"><button id="prev" aria-label="上一张">←</button><button id="next" aria-label="下一张">→</button><button id="zoom" aria-pressed="false">放大查看</button></div></header>
<figure id="stage">IMAGES</figure><nav aria-label="选择视角"></nav>
<div class="caption"><p aria-live="polite"></p><span></span></div></main>
<script>
const views=VIEWS,stage=document.querySelector('figure'),z=document.querySelector('#zoom'),nav=document.querySelector('nav');
let ix=0,active,large=false;
function focusAt(e){if(!active)return;const a=stage.getBoundingClientRect(),x=e?(e.clientX-a.x)/a.width:.5,y=e?(e.clientY-a.y)/a.height:.5;active.style.transformOrigin=x*100+'% '+y*100+'%'}
function zoom(yes,e){large=yes;document.body.classList.toggle('zoom',yes);stage.classList.toggle('zoom',yes);z.textContent=yes?'还原大小':'放大查看';z.setAttribute('aria-pressed',String(yes));focusAt(e)}
function show(n){ix=(n+views.length)%views.length;const [key,name,desc]=views[ix];if(active)active.classList.remove('active');active=document.getElementById('i'+key);active.classList.add('active');zoom(false);[...nav.children].forEach((b,j)=>b.setAttribute('aria-pressed',String(ix===j)));document.querySelector('p').textContent=desc;document.querySelector('.caption span').textContent='0'+(ix+1)+' / 09　·　← → 切换视角'}
views.forEach((v,i)=>{const b=document.createElement('button');b.textContent=v[1];b.onclick=()=>show(i);nav.appendChild(b)});
document.querySelector('#prev').onclick=()=>show(ix-1);document.querySelector('#next').onclick=()=>show(ix+1);
stage.onclick=e=>zoom(!large,e);z.onclick=()=>zoom(!large);
stage.onpointermove=e=>{if(large)focusAt(e)};
document.addEventListener('keydown',e=>{if(e.key==='ArrowLeft')show(ix-1);if(e.key==='ArrowRight')show(ix+1);if(e.key==='Escape')zoom(false)});show(0)
</script></html>"""
page.write_text(text.replace('VIEWS',json.dumps(views,ensure_ascii=False)).replace('IMAGES',''.join(imgs)),encoding='utf8')

print('Preview',len(views),page.stat().st_size)
