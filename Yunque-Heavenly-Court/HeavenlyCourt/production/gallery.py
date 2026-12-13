from pathlib import Path
base=Path(__file__).resolve().parent.parent
html="""<!doctype html><html lang="zh-Hans"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>云阙 ｜ 从雪寺到天宫</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#0b151a;color:#e8e6dd;font:16px/1.65 -apple-system,BlinkMacSystemFont,"PingFang SC",sans-serif}main{max-width:1470px;padding:32px 5vw 64px;margin:auto}header{display:flex;align-items:end;justify-content:space-between;gap:20px;flex-wrap:wrap}
h1,h2{font-family:"Songti SC",STSong,serif;letter-spacing:.065em;line-height:1.2;margin:12px 0;font-weight:500}h1{font-size:clamp(34px,5vw,70px)}h2{font-size:clamp(25px,3vw,36px)}section{margin-top:42px;border-top:1px solid #465253;padding:24px 0 0}a{color:#ebca8a;text-underline-offset:6px;text-decoration-thickness:1px}p{color:#b8c8ca;margin:.6em 0;max-width:60em}.sup{font:12px/1.75 ui-monospace,monospace;color:#d8b677;letter-spacing:.14em}a:hover{color:white}
figure{margin:0;display:none}img{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:contain;background:#0a0f15}figcaption{font-size:14px;margin-top:10px;color:#b7c4c4}input{position:absolute;opacity:0;pointer-events:none}
label{display:inline-block;color:#b9c7c9;padding:6px 13px;margin:7px 6px 13px 0;border:1px solid #3a535b;cursor:pointer;font-size:14px}input:checked+label{color:#201708;background:#dfc089;border-color:#dfc089}input:focus-visible+label{outline:2px solid #fff}
input.a:checked~figure.a,input.b:checked~figure.b,input.c:checked~figure.c,input.d:checked~figure.d{display:block}
details{margin-top:23px;border:1px solid #384a50;padding:13px 18px}summary{cursor:pointer;color:#ebca8a}summary:hover{color:white}
.plan{display:grid;grid-template-columns:minmax(350px,1.2fr) 1fr;align-items:center;gap:2vw}svg{max-width:100%;width:100%;height:auto;display:block}svg text{fill:#e7e0d1;font-family:"PingFang SC",sans-serif;font-size:15px}svg .r{font:12px ui-monospace,monospace;fill:#98b6b8}
dl{margin:0 auto}dt{color:#ebca8a;margin-top:12px}dd{margin:2px 0 12px;font-size:14px;color:#acbfc2}.meta{font-size:14px}
@media(max-width:780px){.plan{grid-template-columns:100%}details{padding:10px}dl{margin:0}label{padding:6px 9px;margin-right:3px}section{margin-top:24px}}
nav{font-size:clamp(14px,1.5vw,16px);display:flex;gap:8px 14px;flex-wrap:wrap}nav a{white-space:nowrap}footer{margin-top:36px;border-top:1px solid #465253;padding-top:14px}
</style>
<main><header><div><span class="sup">HEAVENLY COURT　/　山寺与天宫</span><h1>云阙</h1></div><div><span class="sup">BLENDER　 /　 CYCLES　 /　 AgX</span><p>30 秒运镜　·　5 个镜头　·　24 fps</p></div></header>
<p>前两组可以切换天宫精修、初版与原片。第三组保留初版的崖阁机位。点击 720p 静帧查看原图。</p>
<nav><a href="云阙_天宫精修.blend">精修工程</a><a href="preview/HeavenlyCourt_Blocking.mp4">简模运镜</a><a href="reference/vision.jpg">原片天宫分镜</a><a href="制作与盲审.md">制作与盲审</a></nav>"""
html+=(base/'production'/'plan.html').read_text()
data=[
 (621,'云上金身','六重殿宇托起莲台。借近处灯树与远处八角塔的尺寸差，让观者从人的高度见到整尊坐佛。','c05','18.03','../review/R4/F0702.png'),
 (432,'苍龙照壁','将原片中展开的巨幅画壁转成一面弯曲的山墙。龙首、须髯与角枝伸出墙面，移镜时与远处宫阙产生视差。','c03','15.33',None),
 (192,'崖间重阁','从雪阶向上看，前后错开的重檐、崖阁和栈梯将视线引向高处。','c08','26.53','../review/R4/F0064.png')]
for i,(frame,title,desc,ref,ts,old) in enumerate(data):
    html+=f'<section id="shot{frame}"><span class="sup">0{i+1}　/　FRAME {frame:04d}　·　{(frame-1)/24:.2f} s</span><h2>{title}</h2><p>{desc}</p>'
    opts=[('a','天宫初版',f'review/Court/F{frame:04d}.png','天宫初版 · Cycles 预览'),('b','原片',f'reference/{ref}.jpg',f'原片约 {ts} 秒 · 构图参考')]
    if frame in (621,432):
        opts[0]=('a','天宫精修',f'review/Refined/F{frame:04d}.png','天宫精修 · Cycles 预览')
        opts.insert(1,('d','天宫初版',f'review/Court/F{frame:04d}.png','天宫初版 · Cycles 预览'))
    if old:opts.append(('c','前版 R4',old,'R4 · 同题材的前版机位'))
    for k,name,path,cap in opts:
        html+=f'<input type="radio" class="{k}" name="set{i}" id="key{i}{k}" {"checked" if k=="a" else ""}><label for="key{i}{k}">{name}</label>'
    for k,name,path,cap in opts:
        html+=f'<figure class="{k}"><a href="{path}"><img alt="{title} · {name}" src="{path}"></a><figcaption>{cap}</figcaption></figure>'
    html+='</section>'
html+='''<footer><p>原片时间与工程帧号独立。山寺、礼佛坪、桥、天殿与巨佛共用一个三维场景。人物、幻术和卷轴展开的动态效果未复现。</p></footer></main></html>'''
(base/'天宫对照.html').write_text(html)
