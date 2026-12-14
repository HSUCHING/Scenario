"""Offline review. Embed the phone recording and the seven original stills, with no remote requests."""
from pathlib import Path
from base64 import b64encode,b64decode
import re,sys
root=Path(__file__).resolve().parents[1]
out=Path(sys.argv[1])
if out.exists():raise FileExistsError(out)
src=[root/'yunque-r18-mobile.mp4']+sorted((root/'review').glob('R*/F*.png'))
assert len(src)==8
def embed(p):
    mime='video/mp4' if p.suffix=='.mp4' else 'image/png'
    return f'data:{mime};base64,'+b64encode(p.read_bytes()).decode()
page='''<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>云阙 · 渡愿　离线审片</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#10181b;color:#f0e6d4;font:15px/1.58 system-ui,"PingFang SC","Microsoft YaHei",sans-serif}
main{width:min(94%,1110px);margin:auto;padding:24px 0 5vh}
header,.line,nav{display:flex;flex-wrap:wrap;align-items:center;gap:12px;justify-content:space-between}
header{margin-bottom:17px}
h1,h2{font-family:"Songti SC","Noto Serif CJK SC",serif;font-weight:500;letter-spacing:.12em;line-height:1.2;margin:0}
h1{font-size:clamp(25px,4vw,38px)}
small{font:600 12px/1.4 system-ui;color:#e4bc87;letter-spacing:.13em}
p{color:#bbcacb;margin:9px 0 17px}
a{color:#efd2a5;text-underline-offset:5px}
video,img{display:block;width:100%;aspect-ratio:16/9;background:#060b0c;border:1px solid #465252}
video{max-height:65vh}nav{margin:15px 0;gap:5px}
button{border:1px solid #4a5758;padding:11px 10px;border-radius:3px;background:#182427;color:inherit;font:inherit;cursor:pointer}
nav button{display:flex;justify-content:center;gap:8px;flex:1;white-space:nowrap}
time,output{font:14px/1.6 ui-monospace,monospace;color:#c5b18d}
button:hover,button[aria-current=true]{border-color:#e4bc87;background:#352e28;color:#ffdbac}
button:focus-visible,a:focus-visible{outline:2px solid #f3c285;outline-offset:3px}
#legend{font-size:15px;flex:1;padding:0 6px}
section{padding-top:25px;margin-top:28px;border-top:1px solid #425357}
#picks{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:12px}
#picks button{font-size:14px;padding:7px 10px}
#still img[hidden]{display:none}
@media(max-width:720px){main{padding-top:15px}nav button{font-size:13px;display:block;padding:8px 4px}time{display:block;font-size:11px}p{font-size:13px}.line{gap:6px}#legend{font-size:13px}#picks button{font-size:12px}}
</style>
<main><header><h1>云阙 · 渡愿</h1><small>R18　／　30 秒三维动作预演</small></header>
<video id="film" muted playsinline controls autoplay loop preload="auto" src="MOVIE"></video>
<nav aria-label="从指定镜头播放"></nav>
<div class="line"><output id="count">F001</output><span id="legend"></span><button id="audio">打开声音</button><button id="slow">半速</button></div>
<p>点画面下方的镜头名可跳转播放。若未自动播放，点视频中的播放键。<a id="save" download="yunque-r18-mobile.mp4">另存手机 MP4</a></p>
<p>这段录屏保留摄影机、骨架与表情动画。几何、光照和雾经过简化，画质请看下面的 Cycles 静帧。高清成片尚未渲染。</p>
<section><div class="line"><h2>七张审片原图</h2><small>1280 × 720　／　CYCLES</small></div>
<p>点选轮次和帧号查看原图。R16、R17 对应各自当时的工程，机位与表演有差异。</p>
<div id="picks"></div><div id="still">PLATES</div></section></main>
<script>
const get=id=>document.getElementById(id),v=get('film'),nav=document.querySelector('nav');
const scenes=[[0,'雪路','两人回望，伞下行人拾级而上'],[5,'悬栈','崖畔两人沿不同的栈道登高'],[11,'一炷香','交换目光，先后行礼'],[15,'龙壁','抬头循声，五鹤掠过盘龙'],[22,'金身','仰望莲座，幡动，群鹤归云']];
get('save').href=v.src;
function button(parent,label,click){
 const b=document.createElement('button');b.innerHTML=label;b.onclick=click;parent.appendChild(b);return b
}
const chapters=scenes.map(([t,s])=>button(nav,'<time>00:'+String(t).padStart(2,'0')+'</time>'+s,()=>{
 v.currentTime=t;v.play().catch(()=>{});refresh()
}));
function refresh(){
 let i=0;while(i+1<scenes.length&&v.currentTime>=scenes[i+1][0])i++;
 chapters.forEach((b,j)=>b.setAttribute('aria-current',String(j===i)));
 get('count').textContent='F'+String(Math.min(720,1+Math.floor(v.currentTime*24))).padStart(3,'0');
 get('legend').textContent=scenes[i][2]
}
v.addEventListener('timeupdate',refresh);refresh();
get('audio').onclick=()=>{v.muted=!v.muted;v.play().catch(()=>{})};
v.addEventListener('volumechange',()=>{get('audio').textContent=v.muted?'打开声音':'静音'});
get('slow').onclick=()=>{v.playbackRate=v.playbackRate===1?.5:1;get('slow').textContent=v.playbackRate===1?'半速':'原速'};
const plates=Array.from(get('still').children);
const picks=plates.map((el,i)=>button(get('picks'),el.alt,()=>{
 plates.forEach((p,j)=>{p.hidden=i!==j;picks[j].setAttribute('aria-current',String(i===j))})
}));
picks[5].click()
</script></html>'''
plates=''.join(f'<img hidden loading="lazy" alt="{p.parent.name} · {p.stem}" src="{embed(p)}">' for p in src[1:])
page=page.replace('MOVIE',embed(src[0])).replace('PLATES',plates)
out.write_text(page)
payloads=re.findall(r'src="data:[^;]+;base64,([^"]+)"',out.read_text())
assert len(payloads)==len(src)
for p,blob in zip(src,payloads):assert b64decode(blob,validate=True)==p.read_bytes(),p
print('Verified',len(payloads),'embedded files,',out.stat().st_size,'bytes')
