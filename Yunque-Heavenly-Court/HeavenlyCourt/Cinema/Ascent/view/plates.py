"""Pack all nine reviewed PNGs, without recompression, as one interactive reference."""
from pathlib import Path
import base64,sys,json
base=Path(__file__).resolve().parents[1];out=Path(sys.argv[1])
if out.exists():raise FileExistsError(out)
names=['雪路初见','入云栈','一炷香','苍龙照壁','须弥金身']
frames=[64,192,314,432,621]
notes=['观察行人、伞面和雪阶边缘。','比较取景高度、柱脚与转折平台。','留意烟柱、烛芯、灰尘与炉耳磨损。','沿龙须看照壁与莲座之间的层次。','检查莲瓣下口、石鼓、远塔和广场。']
sets=[]
for f,name,note in zip(frames,names,notes):
    rows=[]
    for r in range(7,10):
        p=base/f'review/R{r}/F{f:04}.png'
        if p.exists():
            rows.append([r,'data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode()])
    assert rows
    sets.append(dict(title=name,note=note,frame=f,rows=rows))
assert sum(len(s['rows']) for s in sets)==9
page="""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>云阙 · 朝山 | 九张关键帧</title>
<style>
body{color-scheme:dark;background:#10191c;color:#eee6d6;max-width:1520px;width:95%;margin:3vh auto;font:15px/1.6 system-ui,sans-serif}
header,nav,footer,.flex{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:9px}
header{border-bottom:1px solid #3b4748;padding-bottom:18px}
h1{font:400 clamp(25px,3vw,40px) serif;letter-spacing:.08em;margin:0}
small,footer{color:#aebbbd;font-size:14px}nav{margin:15px 0}
button,a{font:inherit;cursor:pointer;padding:.32em .78em;color:#eee0c9;background:transparent;border:1px solid #3b494e;border-radius:4px;text-decoration:none}
button:hover,a:hover{border-color:#d2ac73}
button[aria-pressed=true]{background:#e8ca9a;border-color:#e8ca9a;color:#142329}
main{display:grid;gap:12px;grid-template-columns:repeat(var(--n),minmax(0,1fr))}
figure{margin:0}img{display:block;width:100%;aspect-ratio:16/9;object-fit:contain;cursor:zoom-in}
figcaption{display:flex;justify-content:space-between;align-items:center;margin-top:10px}
footer{border-top:1px solid #344045;margin-top:16px;padding-top:12px}
@media(max-width:940px){main{grid-template-columns:1fr}nav,button,a{font-size:13px}}
</style>
<header><h1>云阙 · 朝山</h1><small>三轮审片　/　九张原图　/　1280 × 720</small></header>
<nav><div class="flex" id="tabs"></div><div class="flex" id="versions"></div></nav>
<main id="display"></main><footer><span id="note"></span><span>点击画面放大　·　左右键切镜</span></footer>
<script>
const shots=PAYLOAD;
const by=id=>document.getElementById(id);
let which=4,choice=9;
function add(id,txt,on,f){
 const b=document.createElement('button');b.textContent=txt;b.setAttribute('aria-pressed',on);
 b.onclick=f;by(id).append(b)
}
function select(i,r=9){
 which=i;const {rows,note,frame,title}=shots[i];choice=rows.some(x=>x[0]===r)||!r?r:rows.at(-1)[0];
 for(const k of ['tabs','versions','display'])by(k).replaceChildren();
 shots.forEach((s,j)=>add('tabs','0'+(j+1)+' '+s.title,i===j,()=>select(j)));
 if(rows.length>1)add('versions','并排',!choice,()=>select(i,0));
 for(const [n,src]of rows){
  add('versions','R'+n,n===choice,()=>select(i,n));
  if(choice&&n!==choice)continue;
  const fig=document.createElement('figure'),im=document.createElement('img'),cap=document.createElement('figcaption'),a=document.createElement('a');
  im.alt=title+' R'+n;im.src=src;im.onclick=()=>{if(document.fullscreenElement)document.exitFullscreen();else if(choice&&im.requestFullscreen)im.requestFullscreen();else select(i,n)};
  cap.textContent='R'+n+'　/　F'+String(frame).padStart(4,'0')+'　'+title;
  a.textContent='保存原图';a.href=src;a.download='R'+n+'-F'+String(frame).padStart(4,'0')+'.png';
  cap.append(a);fig.append(im,cap);by('display').append(fig)
 }
 by('display').style.setProperty('--n',choice?1:rows.length);by('note').textContent=note
}
document.onkeydown=e=>{if(e.key==='ArrowRight')select((which+1)%5);if(e.key==='ArrowLeft')select((which+4)%5)};
select(which);
</script></html>"""
out.write_text(page.replace('PAYLOAD',json.dumps(sets,ensure_ascii=False,separators=(',',':'))))
print(out,out.stat().st_size)
