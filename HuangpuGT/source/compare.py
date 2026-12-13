"""Build an offline, pixel-aligned comparison of real first-edition camera samples."""
from base64 import b64encode
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build/HuangpuGT_Comparisons.html"
BASE = ROOT / "docs/images/Cinema"


def media(name):
    return "data:image/jpeg;base64," + b64encode((BASE / name).read_bytes()).decode()


SHOTS = [
    ("0385", "福州路", "查看车门腰线、轮圈、滨江绿篱和环球金融中心顶部的梯形开口。"),
    ("0493", "外滩", "对照汇丰大楼入口、石阶、拱门与柱头。新楼的檐口遮住了部分钟面。"),
    ("0060", "发车", "观察引擎盖上的反光、前格栅和驾驶席。"),
    ("0682", "驾驶席", "核对手套、方向盘、仪表与挡风玻璃外的视线。"),
]
data = [dict(frame=f, name=name, description=desc, old=media(f"First{f}.jpg"),
             new=media(f"Now{f}.jpg")) for f,name,desc in SHOTS]
page = """<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>浦江昼行 · 首版同机位对照</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#111314;color:#f4efe8;font:15px/1.55 system-ui,sans-serif}
main{width:min(96vw,152vh,1660px);margin:2vh auto 4vh}header,nav,footer{display:flex;align-items:center;flex-wrap:wrap;gap:8px}
h1{font-size:clamp(19px,2vw,28px);letter-spacing:.04em;margin:0 auto 0 0;font-weight:580}
small,p{color:#b3b8bb}small{font:12px monospace;letter-spacing:.08em}
nav{padding:16px 0 10px}button{cursor:pointer;padding:7px 14px;background:#232629;border:1px solid #424649;border-radius:5px;font:inherit;color:inherit}
button[aria-pressed=true]{background:#f2e8d3;color:#28231e;border-color:#f2e8d3}
button:focus-visible,input:focus-visible{outline:3px solid #e0ad71;outline-offset:2px}
#stage{position:relative;aspect-ratio:16/9;overflow:hidden;--cut:50%;isolation:isolate;background:#1d2022}
img{position:absolute;width:100%;height:100%;inset:0;pointer-events:none}
#old{clip-path:inset(0 calc(100% - var(--cut)) 0 0)}
#seam{position:absolute;top:0;bottom:0;left:var(--cut);width:2px;background:#fff;box-shadow:0 0 4px #222}
#seam:after{position:absolute;top:50%;transform:translate(-50%,-50%);content:'‹  ›';background:#fffc;border-radius:50%;color:#171717;font:bold 22px/36px sans-serif;text-align:center;width:36px}
input{position:absolute;inset:0;cursor:ew-resize;width:100%;height:100%;margin:0;opacity:0;touch-action:pan-y}
#stage:focus-within{outline:2px solid #e7ba83}footer{justify-content:space-between;margin:8px 0 0}
#caption{margin:6px 0;color:#e4d5c0}p{margin:5px 0}#frame{margin-left:auto}
</style><main><header><h1>浦江昼行 · 首版同机位对照</h1><small>GODOT 4.7.2 &nbsp; / &nbsp; FORWARD+ &nbsp; / &nbsp; 2560 × 1440</small></header>
<nav id="nav"><small id="frame"></small></nav>
<section id="stage"><img id="new" alt="新版"><img id="old" alt="首版"><div id="seam"></div>
<input type="range" min="0" max="100" value="50" step=".1" aria-label="画面中首版所占百分比"></section>
<footer><button data-x="100">首版 · c823564</button><button data-x="50">左右对照</button><button data-x="0">新版</button></footer>
<p id="caption"></p><p>拖动分隔线，左侧为首版，右侧为新版。也可点击按钮查看整幅画面。两版均使用相同的首版相机表，在同一台云端机器上以 Vulkan 重渲。原始影片使用 Metal。</p>
</main><script>
const shots=DATA_HERE;
const el=id=>document.getElementById(id);
const range=document.querySelector("input");
function split(v){
  range.value=v;el("stage").style.setProperty("--cut",v+"%");
  el("seam").hidden=v==0||v==100;
  document.querySelectorAll("[data-x]").forEach(b=>b.setAttribute("aria-pressed",b.dataset.x==v));
}
function show(i){
  const s=shots[i];el("old").src=s.old;el("new").src=s.new;
  el("caption").textContent=s.description;el("frame").textContent="F "+s.frame+" / "+(+s.frame/60).toFixed(3)+" s";
  document.querySelectorAll("nav button").forEach((b,j)=>b.setAttribute("aria-pressed",i===j));
}
shots.forEach((s,i)=>{const b=document.createElement("button");b.textContent=s.name;b.onclick=()=>show(i);el("nav").insertBefore(b,el("frame"))});
document.querySelectorAll("[data-x]").forEach(b=>b.onclick=()=>split(b.dataset.x));
range.oninput=()=>split(range.value);
show(0);split(50);
</script></html>"""
OUT.parent.mkdir(exist_ok=True)
OUT.write_text(page.replace("DATA_HERE", json.dumps(data,ensure_ascii=False)),encoding="utf-8")
print(OUT, OUT.stat().st_size)
