from pathlib import Path
import re
text=Path("review/盲审记录.md").read_text()
stages=sorted(k.name for k in Path('review').glob('R?') if k.is_dir() and len(list(k.glob('F*.png')))==3)
html="""<!doctype html><html lang="zh-Hans"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>栖云寺 · 雪后  /  关键帧审片</title>
<style>
*{box-sizing:border-box}body{background:#121718;color:#f0efe9;margin:0;font:16px/1.65 system-ui,sans-serif}main{max-width:1400px;margin:auto;padding:3.6vw 4vw 5vw}h1,h2{font-family:'Songti SC',serif;font-weight:500;letter-spacing:.08em;margin:8px 0}h1{font-size:clamp(30px,5vw,60px)}h2{font-size:28px}a{color:#edbd86}p{margin:.5em 0;color:#c4cccd}.tag{font:12px/1.6 ui-monospace,monospace;letter-spacing:.17em;color:#e8b378}
section{margin-top:40px;border-top:1px solid #3c454b;padding-top:22px}input{position:absolute;opacity:0}label{display:inline-block;padding:9px 14px;border:1px solid #675a47;color:#e5c2a1;cursor:pointer;margin:4px 5px 10px 0}input:checked+label{background:#e4bf8e;color:#201810}input:focus-visible+label{outline:2px solid #fff;outline-offset:2px}
figure{display:none;margin:0}img{width:100%;aspect-ratio:16/9;display:block}figcaption{color:#c2c9c8;margin-top:10px}
"""
for r in stages:html+=f'input.v{r}:checked~figure.v{r}{{display:block}}'
html+='''</style><main><div class="tag">SNOWBOUND　/　静帧盲审　　1280 × 720　　CYCLES　·　AgX</div><h1>栖云寺 · 雪后</h1>
<p>选择轮次查看同一机位的变化。点击画面可打开原始 PNG。</p>
<p><a href="盲审记录.md">逐轮审查意见</a>　 <a href="../preview/Blocking.mp4">简模预演</a>　 <a href="../assets/来源.md">素材来源</a></p>'''
for f,name in [('0064','雪径与山门'),('0432','供案与残香'),('0702','莲台与崖壁')]:
    html+=f'<section><div class="tag">FRAME　{f}</div><h2>{name}</h2>'
    for i,r in enumerate(stages):
        stage='初稿' if i==0 else '修改 '+str(i)
        html+=f'<input id="a{f}{r}" name="a{f}" type="radio" class="v{r}" {"checked" if r==stages[-1] else ""}><label for="a{f}{r}">{r}　{stage}</label>'
    for i,r in enumerate(stages):
        p=f'{r}/F{f}.png'
        html+=f'<figure class="v{r}"><a href="{p}"><img src="{p}" alt="{name} {r}"></a><figcaption>{name}　·　{r}　/　{int(f)} 帧</figcaption></figure>'
    html+='</section>'
Path('review/对照审片.html').write_text(html+'</main></html>')
